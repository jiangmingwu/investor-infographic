# 公司经营分析图片当前标准（Editorial Pro v2 + 五道硬门禁）

> **全机与仓库唯一现行权威合同（2026-12-29 固化定型）**：  
> 所有新建与更新的上市公司四页经营分析图，一律采用 **Editorial Pro v2** 版式与 **强制五道关口独立复核机制**（见 [`skills/investor-infographic/references/editorial-pro-v2-standard.md`](../skills/investor-infographic/references/editorial-pro-v2-standard.md) 与 [`skills/investor-infographic/references/five-gate-verification-protocol.md`](../skills/investor-infographic/references/five-gate-verification-protocol.md)）。  
> 旧「技能包二（`investor-infographic-2`）」已永久废弃删除；历史 2026-10-03 运通试稿（[`sketch_refs/amex_approved_20261002/`](../sketch_refs/amex_approved_20261002/)）仅作为旧排版归档查阅，不再作为默认标准。若历史文件与本文件冲突，以本文件与 `skills/investor-infographic/SKILL.md` 为准。

---

## 一、默认交付与引擎入口

- **上市公司经营分析（默认 Editorial Pro v2 四页手绘标准）**：
  - 统一渲染引擎：`scripts/top10_renderer.py`（`960px` CSS 自适应真实高度，`@3x` → `2880px` 宽超清 PNG）；
  - Chrome 无头渲染器：`scripts/render_html_chrome.mjs`；
  - 五道门禁审计与放行程序：`scripts/post_render_auditor.py`；
  - 固定顺序四页：
    1. `01_<公司>_公司档案.png`（P1）
    2. `02_<公司>_经营之道.png`（P2）
    3. `03_<公司>_经营全景.png`（P3）
    4. `04_<公司>_管理文化.png`（P4）
  - 旧版公司橙色长图（`company_infographic.py`）仅在明确点名或维护历史批次时生成。
- **投资人 / 基金 / 13F 持仓分析（三图组）**：
  - 继续使用 `investor_infographic.py`（1 张暖橙色长图，2400px 宽）+ 2 张手绘横图（`*_sketch1.html` / `*_sketch2.html`），交付前同样必过 `scripts/post_render_auditor.py --mode holding --verify-release`。

---

## 二、Editorial Pro v2 视觉与四页硬规范

- **画布与配色**：暖档案纸底 `#F6F3EC` + `24px × 24px` 淡网格 + `1px` 细线白底卡片（`#FFFEFB`）；一企三色克制主题（深墨主字 `ink` + 品牌强调色 `accent` + 暖铜辅助色 `bronze`）；`tabular-nums` 等宽数字。
- **顶部唯一财年/季度标注**：每页仅在最顶部 `.masthead-bar .period-badge` 唯一展示财报起止季度（四页完全一致）；正文区块内部 `.sec-period-pill` 必须为 `0`。
- **P1｜公司档案**：固定九项基础信息（3×3，含创始人/创立主体）、4 张核心业务卡、上市以来美元股价走势 SVG（**2D 几何防撞自检**：`curve y ∈ [10, 190]`、`rect.x >= 56.0`、`rect.x + w <= 806.0`、框距曲线/参考线 `>= 5.0px`、框间距 `>= 8.0px`、0 引线交叉）、3 张行业地位卡、6 节点历史时间轴。
- **P2｜经营之道**：定制 4 节点复利飞轮 SVG、1–5 张（通常 4 张）量化护城河卡片（**正文 HTML 严禁出现 `行业含义：` 前缀**；底稿 `research_packet.json` 保留 `industry_meaning` 字段供 Schema 校验）、3 项 2026 战略动作、2 条经核实管理层语录。
- **P3｜经营全景**：6 张顶栏核心指标卡、5 年营收/净利/利润率双轴柱折图（标准四舍五入，禁银行家舍入）、100.00% 严格勾稽分部表（`.seg-row` 固定 `186px 1fr 54px 74px 86px 158px`；TTM 表内若借用单季同比增速须显性标出 `Q3+XX%`）、ROIC（**必须含短期/当期到期+长期全债务**，金融/净现金例外可用 ROE/ROTCE）/ 2026 CapEx / 近 10 年或可比期股息率均值（与当前股息率共享同一证券标识）、亮点 vs 风险卡、重要股东条形榜（按持股比例**严格降序**，剥离未行权期权/RSU，区隔被动指数与主动/创始人）。
- **P4｜管理文化**：对称组织对比 SVG（左顶 `<rect x="38" y="40" width="320" height="28">` 防溢出）、1–3 项（推荐 2 项）经核实管理/人才/组织实践（仅留 `做法：` + 高亮 `案例/数字`，**严禁出现 `可借鉴机制与边界` 区块**）。

---

## 三、全球数据口径与品牌硬红线

1. **全美元（USD）主展示**：营收、利润、现金流、市值、持仓、CapEx、分红、回购、债务等一律以美元（USD）为主口径；非美元报表附带日期基准汇率（例：A 股前 10 统一使用 2026-12-24 收盘 `1 USD = 6.6703 CNY`），禁止将裸原币置于美元前。
2. **2026 财年/滚动年口径**：完整财年大部分月份落在 2026 年的取 **FY2026** 年报，其余取 **2026 滚动年（2025 Q4–2026 Q3）**；重大同一控制下并表重述且上年年报未重述时，取纯净重述可比期并在页脚透明披露。中资银行 PB 须明确区分普通股归母净资产口径与含其他权益工具的总权益口径。
3. **官方原版 Logo 双校验**：来源 URL、获取日期与 64 位 SHA-256 强制字节一致，且须检查非透明有效区域分辨率与清晰度（优先官方矢量 SVG）。
4. **独立居中署名与页脚**：每张图底部含可审计紧凑页脚（按 `<br>` 分段，每行 `<= ~82` 汉字等宽，零单字孤行），最后一行必须是独立居中的 `by 江明`（与页脚同字体/字号/颜色，严禁与来源行合并）。自动邮件保持暂停。
5. **实体与 Fail-Closed 底线**：显式 `as_of` 日期不可用机器时间覆盖历史；榜单实体与排名严格唯一；缺失数据/Logo/字体立即抛错中断，禁止静默降级或复用旧缓存 HTML。

---

## 四、强制五道关口独立复核机制（跨大模型通用，零自审自签）

任何批次交付前必须依次通过全部五道关口，详情与跨工具执行矩阵见 [`five-gate-verification-protocol.md`](../skills/investor-infographic/references/five-gate-verification-protocol.md)：

1. **关口 1｜一手源反算与 Logo 校验**：SEC XBRL / 官方年报 / Yahoo Finance 原始行情与分红独立验算 + Logo SHA-256。
2. **关口 2｜跨页一致性与数学勾稽**：分部 100% 闭环、股东降序与期权剥离、四页数字统一、USD 主口径。
3. **关口 3｜中文校对与禁用词扫描**：配对标点、错字、零省略号（`...`/`…`）、零 `行业含义：` / `可借鉴机制与边界`、独立 `by 江明`。
4. **关口 4｜Chrome 真实 DOM 几何审计**：`scripts/post_render_auditor.py <目录> --strict` 校验零溢出、顶部唯一时间胶囊、SVG 零重叠、Range API 逐行零孤行。
5. **关口 5｜独立隔离双盲复核与放行硬门禁**：
   - 由两位不共享制作记忆的独立复核员分别完成 `text_data_auditor`（纯文本/算术/一手源对抗核查）与 `visual_qa_auditor`（仅读 `<= 250KB` 轻量 `review/*_preview.jpg`，严禁 `read_file` 多 MB 原 PNG）；
   - 将双方真实 `subagent_conversation_id`、`status: "PASS"`、`p0_count: 0`、`p1_count: 0` 与最新全部 PNG SHA-256 写入 `review/independent_signoff.json`（`top10_renderer.py` 每次重渲会自动重置为 `PENDING`，防旧签收单复用）；
   - 唯一合法放行命令（必须返回 **`RELEASE APPROVED` 且 `exit 0`**）：
     ```bash
     python3 scripts/post_render_auditor.py "<输出目录>" --verify-release
     # 基金/投资人持仓图加参数：--mode holding
     ```
