#!/usr/bin/env node

import { spawn } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";

const [htmlPath, outputPath, widthArg, heightArg, scaleArg, chromePath] = process.argv.slice(2);
if (!htmlPath || !outputPath || !widthArg || !heightArg || !scaleArg || !chromePath) {
  throw new Error("usage: render_html_chrome.mjs HTML PNG WIDTH HEIGHT SCALE CHROME");
}

const width = Number(widthArg);
const height = Number(heightArg);
const scale = Number(scaleArg);
const profile = mkdtempSync(join(tmpdir(), "investor-infographic-chrome-"));
const chrome = spawn(
  chromePath,
  [
    "--headless=new",
    "--hide-scrollbars",
    "--disable-gpu",
    "--no-first-run",
    "--no-default-browser-check",
    "--remote-debugging-port=0",
    `--user-data-dir=${profile}`,
    "about:blank",
  ],
  { stdio: ["ignore", "ignore", "pipe"] },
);
// 必须在 spawn 时就挂上监听：等到 finally 再注册，进程可能已经退出，
// "exit" 不会补发，于是白等整个超时。
const chromeExited = new Promise(resolve => chrome.once("exit", resolve));
const chromeIsRunning = () => chrome.exitCode === null && chrome.signalCode === null;
const settle = ms => Promise.race([chromeExited, new Promise(r => setTimeout(r, ms))]);

function devtoolsEndpoint() {
  return new Promise((resolve, reject) => {
    let stderr = "";
    const timer = setTimeout(() => reject(new Error(`Chrome DevTools timeout: ${stderr}`)), 15000);
    chrome.stderr.setEncoding("utf8");
    chrome.stderr.on("data", chunk => {
      stderr += chunk;
      const match = stderr.match(/DevTools listening on (ws:\/\/\S+)/);
      if (match) {
        clearTimeout(timer);
        resolve(match[1]);
      }
    });
    chrome.once("error", error => {
      clearTimeout(timer);
      reject(error);
    });
    chrome.once("exit", code => {
      if (code !== null && code !== 0) {
        clearTimeout(timer);
        reject(new Error(`Chrome exited before DevTools was ready: ${code}\n${stderr}`));
      }
    });
  });
}

function openCdp(url) {
  return new Promise((resolve, reject) => {
    const socket = new WebSocket(url);
    socket.addEventListener("open", () => resolve(socket), { once: true });
    socket.addEventListener("error", reject, { once: true });
  });
}

function cdpClient(socket) {
  let sequence = 0;
  const pending = new Map();
  const listeners = [];

  socket.addEventListener("message", event => {
    const message = JSON.parse(event.data);
    if (message.id) {
      const promise = pending.get(message.id);
      if (!promise) return;
      pending.delete(message.id);
      if (message.error) promise.reject(new Error(JSON.stringify(message.error)));
      else promise.resolve(message.result ?? {});
      return;
    }
    for (let index = listeners.length - 1; index >= 0; index -= 1) {
      const listener = listeners[index];
      if (listener.method === message.method && (!listener.sessionId || listener.sessionId === message.sessionId)) {
        listeners.splice(index, 1);
        clearTimeout(listener.timer);
        listener.resolve(message.params ?? {});
      }
    }
  });

  function send(method, params = {}, sessionId = undefined) {
    const id = ++sequence;
    socket.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
    return new Promise((resolve, reject) => pending.set(id, { resolve, reject }));
  }

  function waitFor(method, sessionId, timeoutMs = 15000) {
    return new Promise((resolve, reject) => {
      const listener = { method, sessionId, resolve, reject, timer: undefined };
      listener.timer = setTimeout(() => {
        const index = listeners.indexOf(listener);
        if (index >= 0) listeners.splice(index, 1);
        reject(new Error(`CDP event timeout: ${method}`));
      }, timeoutMs);
      listeners.push(listener);
    });
  }

  return { send, waitFor };
}

try {
  const socket = await openCdp(await devtoolsEndpoint());
  const { send, waitFor } = cdpClient(socket);
  const { targetId } = await send("Target.createTarget", { url: "about:blank" });
  const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });

  await send("Page.enable", {}, sessionId);
  await send("Runtime.enable", {}, sessionId);
  await send(
    "Emulation.setDeviceMetricsOverride",
    { width, height, screenWidth: width, screenHeight: height, deviceScaleFactor: scale, mobile: false },
    sessionId,
  );

  const loaded = waitFor("Page.loadEventFired", sessionId);
  await send("Page.navigate", { url: pathToFileURL(htmlPath).href }, sessionId);
  await loaded;
  await send(
    "Runtime.evaluate",
    {
      expression: "document.fonts.ready.then(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))))",
      awaitPromise: true,
      returnByValue: true,
    },
    sessionId,
  );
  const layoutResult = await send(
    "Runtime.evaluate",
    {
      expression: `(() => {
        const footer = document.querySelector("footer");
        const inspected = [...document.querySelectorAll(".strap,.metric,.capital-card,.signal,.holder-row,footer")];
        const horizontalOverflow = inspected
          .filter(element => element.scrollWidth > element.clientWidth + 1)
          .map(element => element.className || element.tagName);
        // 页脚可能是 <footer>，也可能是 div.footer；后者在部分模板里是 fixed/absolute，
        // 会脱离文档流钉在视口底部——此时正文变长不会把它推走，而是直接压在它上面。
        const footerBox = footer || document.querySelector(".footer");
        const footerStyle = footerBox ? getComputedStyle(footerBox) : null;
        const footerOutOfFlow = footerStyle
          ? footerStyle.position === "fixed" || footerStyle.position === "absolute"
          : false;
        const footerRect = footerBox ? footerBox.getBoundingClientRect() : null;

        // flowBottom 只统计正文：排除页脚自身及其子节点，否则脱流页脚会掩盖正文越界。
        let flowBottom = 0;
        let flowBottomTag = null;
        for (const element of document.body.querySelectorAll("*")) {
          if (footerBox && (element === footerBox || footerBox.contains(element))) continue;
          const rect = element.getBoundingClientRect();
          if (rect.width === 0 && rect.height === 0) continue;
          const style = getComputedStyle(element);
          if (style.visibility === "hidden" || style.display === "none") continue;
          if (rect.bottom > flowBottom) {
            flowBottom = rect.bottom;
            flowBottomTag = element.className || element.tagName;
          }
        }
        const contentBottom = Math.max(flowBottom, footerRect ? footerRect.bottom : 0);
        const contentBottomTag = footerRect && footerRect.bottom >= flowBottom
          ? (footerBox.className || footerBox.tagName)
          : flowBottomTag;
        return {
          footerBottom: footer ? footer.getBoundingClientRect().bottom : null,
          footerTop: footerRect ? footerRect.top : null,
          footerOutOfFlow,
          flowBottom,
          flowBottomTag,
          contentBottom,
          contentBottomTag,
          viewportHeight: innerHeight,
          documentWidth: document.documentElement.scrollWidth,
          viewportWidth: innerWidth,
          horizontalOverflow,
        };
      })()`,
      returnByValue: true,
    },
    sessionId,
  );
  const layout = layoutResult.result.value;
  // 有 <footer> 的模板仍以 footer 为准（行为不变）；没有则退到内容底边。
  const bottom = layout.footerBottom === null ? layout.contentBottom : layout.footerBottom;
  if (!bottom || bottom > layout.viewportHeight + 1) {
    throw new Error(`content clipping: ${JSON.stringify(layout)}`);
  }
  // 脱流页脚不会被正文推走，只会被正文压住——高度检查看不出来，必须单独查重叠。
  if (layout.footerOutOfFlow && layout.footerTop !== null && layout.flowBottom > layout.footerTop + 1) {
    throw new Error(`footer overlapped by content: ${JSON.stringify(layout)}`);
  }
  if (layout.documentWidth > layout.viewportWidth + 1 || layout.horizontalOverflow.length) {
    throw new Error(`horizontal text overflow: ${JSON.stringify(layout)}`);
  }
  const { data } = await send(
    "Page.captureScreenshot",
    { format: "png", fromSurface: true, captureBeyondViewport: false },
    sessionId,
  );
  writeFileSync(outputPath, Buffer.from(data, "base64"));
  await send("Browser.close");
  socket.close();
} finally {
  // 必须等 Chrome 真正退出再删 profile。不等的话，大图（scale=3/4）刷盘未完成时目录仍在写入，
  // rmSync 抛 ENOTEMPTY，于是一次「PNG 已成功写出」的渲染被报成失败并中断整批。
  if (chromeIsRunning()) {
    chrome.kill("SIGTERM");
    await settle(5000);
  }
  if (chromeIsRunning()) {
    chrome.kill("SIGKILL");
    await settle(2000);  // SIGKILL 之后同样要等，否则照样在写入中删目录
  }
  try {
    rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 100 });
  } catch (error) {
    // 清理失败只是留下一个临时目录，绝不能盖掉「截图已成功」这个结果。
    process.emitWarning(`chrome profile 未能清理（不影响截图）：${profile} ${error.message}`);
  }
}
