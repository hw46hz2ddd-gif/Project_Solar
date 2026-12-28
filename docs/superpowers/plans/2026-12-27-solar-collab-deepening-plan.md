# 上海闵行屋面光伏项目：三端协同深化与政策核验实施计划

> **For agentic workers:** Execute task-by-task using `superpowers:executing-plans` and verify with `superpowers:verification-before-completion`.

**Goal:** 完成 2026-12-27 政策文号全量实查同步，新建三部门协同实操包（`21` 号文档），并将 `pm-workbench.html`、`presentation.html` 与 `index.html` 升级为可分部门筛选、可填报阶段 0 数据、可现场推演财务、可离线 75/25 评标的协同工具包。

**Architecture:** 所有前端交付物保持 100% 纯离线单文件 HTML（零外部 CDN/网络请求），数据通过 `localStorage` 持久化并统一纳入 JSON 备份导入/导出；文档层新增 `21` 号文档并在 `build_portal.py` 注册后一键重建 `index.html`。

**Tech Stack:** Markdown, Vanilla HTML/CSS/ES6+, Inline SVG, Python 3 (`build_portal.py`), Node.js (`node --check`).

**Spec:** `docs/superpowers/specs/2026-12-27-solar-collab-deepening-design.md`

## Global Constraints
- 零外部 CDN 或网络请求（`http://`/`https://` 仅允许作为文档正文引用，不得出现在 `<script src>` / `<link href>` / `@import`）。
- 保留已锁定基线：`D5 = 30 kg/㎡`、`D1`（A 丙 / B 丁 / C 丙）、`602.64 kWp DC / 550 kW AC`、75/25 评标口径（技术 45 / 商务 30 / 价格 25，评标基准价 = 有效报价去最高最低后均价 × 0.98）。
- 严禁虚构尚未采回的 `D2/D3/D4/D6` 现场实测值。

## Review Focus
- `pm-workbench.html` 复选框切换不得重复绑定事件或重复触发计算。
- 评标计算器在有效投标家数 `< 3`（如部分标被红线一票否决后仅剩 1–2 家）或全部废标时不得产生 `NaN` / `Infinity`。
- 汇报页在操作 A1 滑块时按方向键/空格不得误触发幻灯片翻页。
- JSON 导入旧版备份（不含新增 `phase0` 或 `bids` 字段）时必须向后兼容、不报错。
- 所有内联 `<script>` 必须通过 `node --check` 语法校验。

---

### Task 1: 新建 `21` 号文档并全量同步政策文号
- **Files:**
  - Create: `docs/21-policy-verification-and-dept-collab-pack.md`
  - Modify: `docs/MASTER-REPORT-shanghai-minhang-pv-prep-guide.md`, `docs/08-shanghai-permitting-grid-and-gec-guide.md`, `docs/18-executive-qa-script-and-kickoff-emails.md`, `docs/19-formal-letters-insurance-and-legal-clauses.md`
- **Steps:**
  - [ ] 创建 `docs/21-policy-verification-and-dept-collab-pack.md`（含 2026-12-27 政策文号实查台账 + 厂务/财务/采购三部门深度实操与填报手册）。
  - [ ] 修正 `MASTER-REPORT` 中 `279 号` 文年份笔误，在 `MASTER-REPORT`、`08`、`18`、`19` 中补入 `沪发改价管〔2026〕42 号`（废止 `2025〕29 号`）与核验结论。
  - [ ] Verify: `grep` 确认零 `沪发改能源〔2025〕.*279` 笔误，且 `沪发改价管〔2026〕42` 已在目标文档出现。

### Task 2: 升级 `pm-workbench.html` 为跨部门协同工作台
- **Files:**
  - Modify: `pm-workbench.html`
- **Steps:**
  - [ ] 清除 `cb.addEventListener("change")` 内重复嵌套脚本，校准器新增可调余电结算价（默认 `0.25` 元/度）。
  - [ ] 在顶部与左侧导航加入部门视角切换（全部 / 厂务 / 财务 / 采购 / PM）及 `data-roles` 章节标注。
  - [ ] 在第 11 章新增 `Phase-0` 现场数据（D2/D3/D4/D6）结构化填报区，支持本地持久化、JSON 备份兼容及一键复制 Markdown 交接汇总。
  - [ ] 新增第 13 章（`#ch13`）：EPC 75/25 评标打分与一票否决红线计算器（3–5 家动态录分、去极值 × 0.98 公式、废标联动、一键复制评标纪要）。
  - [ ] 为第 4 章 3 张移交单与第 10 章变更单补齐一键复制按钮。
  - [ ] Verify: 提取 `<script>` 运行 `node --check` 零报错，确认仅存在单一 `function runCalc()`。

### Task 3: 升级 `presentation.html`（A1 实时推演 + A4 跨部门分工 + 进度条）
- **Files:**
  - Modify: `presentation.html`
- **Steps:**
  - [ ] 同步 2026 最新政策文号（`沪发改价管〔2026〕42 号`、`14 号文` 到期、`GB/T 29319-2024`），顶部增加演示进度条。
  - [ ] 在备用页 A1 增加财务敏感性实时推演滑块（电价、自用率、EPC 单价、含防水总投资），实时刷新关键指标与 25 年现金流对比 SVG 曲线；键盘翻页排除表单控件焦点。
  - [ ] 新增备用页 A4（厂务 / 财务 / 采购 4 周协同攻坚分工与交付物一页图），同步更新总览弹窗计数。
  - [ ] Verify: 提取 `<script>` 运行 `node --check` 零报错。

### Task 4: 更新 `build_portal.py` 重建 `index.html` 并执行全量验收
- **Files:**
  - Modify: `build_portal.py`
  - Regenerate: `index.html`
- **Steps:**
  - [ ] 在 `build_portal.py` 的 `DOC_CATALOG` 注册 `21-policy-verification-and-dept-collab-pack.md`，并更新文档总数与卡片展示。
  - [ ] 运行 `python3 build_portal.py` 重建 `index.html`。
  - [ ] 运行全量验收脚本：`node --check` 校验 3 个 HTML 文件的所有脚本、零外部 CDN 检查、跨文档关键数据与文号一致性检查。
