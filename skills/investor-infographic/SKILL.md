---
name: investor-infographic
description: 全机唯一权威中文持仓与公司经营分析信息图技能包（Editorial Pro v2 标准 + 强制五道关口独立双复核）。用于生成投资人/基金 13F 持仓图（1 张橙色长图 + 2 张手绘横图）和上市公司经营分析四页图（公司档案、经营之道、经营全景、管理文化），默认全美元 USD 主口径、官方 Logo SHA-256 核验、独立居中底栏 by 江明。旧「技能包二」已永久删除。
---

# Investor Infographic（全机唯一权威标准 · Editorial Pro v2 + 五道硬门禁）

本技能是江明本机（Antigravity / Codex / Claude Code / Cursor / OpenClaw / Hermes）**唯一生效**的中文金融信息图制作与复核标准。所有旧副本与旧「技能包二（`investor-infographic-2`）」已永久废弃删除，其他大模型一律通过本目录（及其软链）执行完全一致的制作与复核流程。

---

## 一、核心路径与可执行工具

| 类别 | 绝对路径 |
|---|---|
| 唯一权威技能源（SSOT） | `/Users/jiangming/.agents/skills/investor-infographic` |
| 本地模板与引擎根目录 | `/Users/jiangming/templates` |
| 成品输出根目录 | `/Users/jiangming/持仓分析` |
| **新版公司经营分析统一目录（2026-12-25+）** | `/Users/jiangming/持仓分析/公司经营分析_谷歌Antigravity新版标准_2026-12-25/` |
| Editorial Pro v2 四页统一渲染引擎 | `/Users/jiangming/templates/scripts/top10_renderer.py` |
| Chrome 无头渲染脚本 | `/Users/jiangming/templates/scripts/render_html_chrome.mjs` |
| **五道门禁审计与放行程序（硬门禁）** | `/Users/jiangming/templates/scripts/post_render_auditor.py` |
| 底稿 Schema 校验器 | `/Users/jiangming/.agents/skills/investor-infographic/scripts/validate_company_packet.py` |
| 投资人/基金 13F 橙色长图引擎 | `/Users/jiangming/templates/investor_infographic.py` |
| 历史公司橙色引擎（仅按需调用） | `/Users/jiangming/templates/company_infographic.py` |
| 官方 Logo 资产库 | `/Users/jiangming/templates/assets/company_logos/` |
| 历史行情与分红库 | `/Users/jiangming/templates/data/market_history/` |
| 40 家标杆批量构建脚本镜像 | `/Users/jiangming/持仓分析/公司经营分析_谷歌Antigravity新版标准_2026-12-25/_engine/` |
| GPT Image 2 可选视觉增强脚本 | `/Users/jiangming/.agents/skills/investor-infographic/scripts/generate_gpt_image.py` |

> **40 家已签收标杆**：上述新版总目录下 `01_全球市值前30（美股及海外）/`（30 家 · 120 张 PNG）与 `02_A股市值前10（中国国内上市）/`（10 家 · 40 张 PNG）全部通过五道硬门禁与双独立复核签收（`RELEASE APPROVED`），新增公司可直接参照其 `research_packet.json` 与 `_engine/` 构建脚本。

---

## 二、模式路由

1. **上市公司经营分析（默认 Editorial Pro v2 四页手绘标准）**：
   - 触发词：公司经营全解析、经营分析图、市值排名公司、护城河/财务/管理文化四页图；
   - 固定输出 4 张 `@3x` 超清 PNG（`960px` CSS → `2880px` 宽）：
     1. `01_<公司>_公司档案.png`
     2. `02_<公司>_经营之道.png`
     3. `03_<公司>_经营全景.png`
     4. `04_<公司>_管理文化.png`
   - 动手前必读：[editorial-pro-v2-standard.md](references/editorial-pro-v2-standard.md) 与 [management-culture-evidence.md](references/management-culture-evidence.md)。
2. **投资人 / 基金 / 13F 持仓分析（三图组）**：
   - 触发词：持仓图、持仓分析、13F 持仓长图、投资人/基金经理持仓图片；
   - 固定输出：1 张暖橙色长图（`investor_infographic.py`，`2400px` 宽）+ 2 张手绘横图（`*_sketch1.html` 投资之道 + `*_sketch2.html` 持仓全景，Chrome 无头 `@4x` 渲染）。
   - 数据模块规范见 [template-system.md](references/template-system.md)。

---

## 三、不可妥协的全局制作铁律

1. **全美元（USD）主展示口径**：营收、利润、现金流、市值、持仓金额、CapEx、分红、回购、债务等一律以 **美元（USD）** 为主展示金额；非美元财报须按标注日期的汇率折算并写明汇率基准与日期（A 股/港股/欧股/韩股/台股/沙特等均不得将裸原币置于美元前）。
2. **官方原版 Logo 字节级与清晰度双校验**：必须从公司官网、品牌页、IR 或年报获取官方原版 Logo，登记来源 URL、获取日期与 64 位 SHA-256，并目检非透明有效区域分辨率（禁止自绘徽章、股票代码方框或第三方糊图）。
3. **2026 财年/滚动年口径 & 顶部唯一时间标注**：
   - 若公司完整财年大部分月份落在 2026 年，取完整 **FY2026** 年报；否则取覆盖 2026 主体时间的最新滚动年（`2025 Q4–2026 Q3`）；若遇重大同一控制下并表重述且上年年报未重述，取纯净重述可比期并在页脚透明披露；
   - **起止季度仅在每页最顶部 `.masthead-bar .period-badge` 唯一展示**，正文区块内部零重复胶囊（`.sec-period-pill == 0`）。
4. **去冗余与排版硬红线**：
   - **P2 经营之道**：正文 HTML **严禁出现 `行业含义：` 前缀**（底稿 `research_packet.json` 仍保留 `industry_meaning` 字段以兼容校验脚本）；
   - **P4 管理文化**：仅留 `做法：` 与高亮 `案例/数字`，正文 **严禁出现 `可借鉴机制与边界` 区块**，不加“适合谁/投资建议”；
   - **P1 股价图 SVG**：强制通过 2D 防撞几何自检（`curve y ∈ [10, 190]`、`rect.x >= 56.0`、`rect.x + w <= 806.0`、框距曲线与参考线 `>= 5.0px`、框间距 `>= 8.0px`、0 引线交叉）；
   - **零省略号截断、零单字孤行**：全文禁止 `...` / `…`，页脚按 `<br>` 分行每行 `<= ~82` 汉字等宽；
   - **独立居中署名**：每张最终图片最底部必须保留独立居中的 `by 江明` 行（与数据来源注脚同字体、同字号、同颜色，严禁合并到来源行）。
5. **实体与证券口径底线（Fail-Closed）**：
   - 显式 `as_of` 日期不可偷换为当天机器时间；
   - 榜单实体与排名严格唯一；
   - 配对当前股息率与近 10 年（或可比期）均值必须共享同一 `(company_id, security_id)`；
   - 缺少数据源/官方 Logo/字体时立即报错停机，禁止静默降级或复用旧缓存 HTML。
6. **自动邮件保持暂停**：未经老大当次明确授权，严禁打包或发送 Gmail / 外部消息。

---

## 四、强制五道关口独立复核机制（代码级写死，跨大模型通用）

完整协议与跨工具矩阵见 [five-gate-verification-protocol.md](references/five-gate-verification-protocol.md)。**任何一批图片在交付前必须依次通过全部五道关口，缺一不可**：

1. **Stage 1｜一手底稿锁定**：拉取 SEC EDGAR XBRL / 官方年报公告 / Yahoo Finance 原始行情与 10 年分红 / 官网原版 Logo SHA-256，生成完整 `research_packet.json`（格式见 [company-research-schema.md](references/company-research-schema.md)）。
2. **Stage 2｜渲染前 Schema 硬校验**：
   ```bash
   python3 /Users/jiangming/.agents/skills/investor-infographic/scripts/validate_company_packet.py <research_packet.json>
   ```
3. **Stage 3｜确定性渲染 + 内联关口 1–4 严格审计**：
   - 调用 `top10_renderer.py` 输出 `@3x` PNG + 轻量 `review/*_preview.jpg`（`<= 1280px`、`<= 250KB`）；
   - 渲染器自动将 `review/independent_signoff.json` 重置为 `PENDING` 并绑定最新 PNG SHA-256（任何改图重渲均会使旧签收单自动失效），同时立即运行 `post_render_auditor.py <输出目录> --strict`（关口 1–4 出现任意 P0/P1 直接中断）。
4. **Stage 4｜关口 5 独立隔离双盲复核（严禁作者自审自签）**：
   - 必须在**不共享制作记忆**的两个独立复核上下文（子智能体 / 只读 `reviewer` / 独立空白对话）中分别执行：
     - **`text_data_auditor`**：仅读纯文本 `review/rendered_text_dump.txt` + `research_packet.json` + HTML + 一手源（零图片），对抗核查算术、ROIC 全债务口径、银行普通股 PB、期权剥离、分部 100% 闭环、USD 口径与中文错字；
     - **`visual_qa_auditor`**：**仅读 `<= 250KB` 轻量 `review/*_preview.jpg` 与 `contact_sheet_4up.jpg`**（严禁 `read_file` 多 MB 原 PNG），核查 Logo 清晰度、图表防撞、对齐留白、页脚 `<br>` 零孤行与 `by 江明`；
   - 任一复核员检出 P0/P1 必须回炉修复并重渲，直至双方均返回 `PASS (P0=0, P1=0)`，再将真实 `subagent_conversation_id` 与最新全部 PNG SHA-256 写入 `review/independent_signoff.json`。
5. **Stage 5｜放行硬门禁命令（交付前必跑）**：
   ```bash
   # 上市公司经营分析四页图
   python3 /Users/jiangming/templates/scripts/post_render_auditor.py \
     "<输出目录>" --verify-release

   # 投资人 / 基金 13F 持仓分析图
   python3 /Users/jiangming/templates/scripts/post_render_auditor.py \
     "<持仓输出目录>" --mode holding --verify-release
   ```
   **硬红线**：未看到 **`RELEASE APPROVED`（exit 0）** 前，严禁向老大宣布任务完成或交付图片。

---

## 五、投资人 / 基金 13F 持仓图工作流

1. 核实最新季度 SEC 13F 申报或发行方每日持仓（如 ETF 类）；
2. 准备 `/Users/jiangming/templates/data_<slug>.py`（结构见 `/Users/jiangming/templates/data_template.py`），所有金额换算 USD 并注明日期与汇率口径，底栏包含独立 `by 江明` 行；
3. 生成暖橙色长图与两张手绘横图：
   ```bash
   cd /Users/jiangming/templates
   python3 investor_infographic.py data_<slug> "/Users/jiangming/持仓分析/<目录>/<名称>_橙色长图.png"
   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
     --headless --screenshot="/Users/jiangming/持仓分析/<目录>/<名称>_手绘_投资之道.png" \
     --window-size=1200,750 --force-device-scale-factor=4 \
     "file:///Users/jiangming/templates/sketch_refs/<slug>_sketch1.html"
   ```
4. 压缩生成轻量 JPG 预览图，完成关口 5 独立双复核后运行 `post_render_auditor.py "<持仓输出目录>" --mode holding --verify-release`（exit 0）。

---

## 六、可选 GPT Image 2 视觉增强层

- 仅用于生成手绘人物肖像、主题背景、纸纹或封面氛围图（参考 [gpt-image-2-layer.md](references/gpt-image-2-layer.md)）；
- **严禁**让生图模型直接绘制持仓表、精确百分比、财务曲线、小号中文标签或公司 Logo——全部数据、中文文本与图表必须由 Pillow 或 HTML/SVG/Chrome 确定性渲染。

---

## 七、配套参考文档索引

- **Editorial Pro v2 完整制作与视觉规范（主标准）**：[references/editorial-pro-v2-standard.md](references/editorial-pro-v2-standard.md)
- **五道关口独立复核协议与跨模型执行矩阵（必读硬门禁）**：[references/five-gate-verification-protocol.md](references/five-gate-verification-protocol.md)
- **公司研究底稿 JSON Schema**：[references/company-research-schema.md](references/company-research-schema.md)
- **管理文化选材与证据审核规范**：[references/management-culture-evidence.md](references/management-culture-evidence.md)
- **本地模板系统与 13F 持仓图数据结构**：[references/template-system.md](references/template-system.md)
- **GPT Image 2 可选图层规范**：[references/gpt-image-2-layer.md](references/gpt-image-2-layer.md)
- **历史运通试稿参考（仅作旧单家排版归档查阅，已被 Editorial Pro v2 取代为默认）**：[references/approved-original-layout.md](references/approved-original-layout.md)
