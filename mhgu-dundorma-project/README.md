# MHGU Dundorma Restoration & Expansion — Project Control System

Monster Hunter Generations Ultimate (Switch `v1.4.0` / `MHGUXX-Relink 0.30.0-preview` / Native ABI `17`) 东多尔玛（MH4U Dundorma）移植与 G5–G10 扩展企划的**统一项目管理中枢（PCS v1.0）**。

> [!IMPORTANT]
> 本仓库仅同步**项目管理文档、任务/问题台账、验收标准、交互式仪表盘与 CI 校验脚本**。
> 严禁提交任何受版权保护的游戏原始文件或编译二进制产物（`.arc`、`.cci`、`.dll`、`.so`、`.exe`、`.opus`、`.mca`、`.mod`、`.tex`、`.mrl`、`.lmt` 等，已通过 `.gitignore` 拦截）。

[东多尔玛自定义村庄接入交接 / Custom town integration handoff](05_AGENT_HANDOFF/TASK-0005_RELINK_TOWNS.md) · [Relink PR #79](https://github.com/MHRelink/MHGUXX-Relink/pull/79) · 待原工程接入与实测 / Pending integration and in-game testing.

---

[Android 进城计时修正与复测（#4，DD4-R1）](05_AGENT_HANDOFF/BUG-0021_ANDROID_TIMING.md) · 适用于 Issue 附件 V2，未验证真机提速。

## 当前快照

| 指标 | 当前值 |
|---|---|
| 目标宿主 | `MHGUXX-Relink 0.30.0-preview`（Native ABI `17`） |
| 目标游戏 | MHGU Switch `v1.4.0`（Build ID `FB08F1D20FD1204FE7070672777F869B`） |
| 声明基线 / 实际工作区最新包 | `v9.0.0`（基线） / **`v9.4.0`**（最新已构建） |
| 任务总数 | **38**（`BACKLOG`: **3** | `BLOCKED`: **6** | `CLOSED`: **1** | `DEFERRED`: **6** | `READY`: **3** | `REOPENED`: **1** | `REVIEW`: **9** | `VERIFIED`: **9**） |
| 问题总数 | **21**（`P0`: **9** | `P1`: **7** | `P2`: **5**） |
| 问题分类 | Confirmed Defect: **12** | Current Limitation: **2** | Design Gap: **1** | Suspected Defect: **1** | Technical Blocker: **3** | Unverified Feature: **2** |
| 一致性校验 | `python 00_PROJECT_CONTROL/build_and_validate_pcs.py --validate` → **9/9 PASS** |

---

## 范围边界（五个保留区 / 六个排除区）

### 保留的五大功能区
1. 城镇入口与观测站（Town Entrance and Observation Station）
2. 中央广场（Central Plaza）
3. 武器加工屋（Weapon Workshop）
4. 大长老殿（Elder Hall）
5. 餐饮区（Dining Area）

### 明确不实现的六个区域
- Public Tavern / Gathering Area
- Assembly Theater
- Riverside Area
- Wyceum
- Wyporium
- Hunter Residence

---

## 仓库目录导航

| 路径 | 说明 |
|---|---|
| [`00_PROJECT_CONTROL/MASTER_PLAN.md`](00_PROJECT_CONTROL/MASTER_PLAN.md) | 项目总纲、目标、范围、架构、里程碑与路线图 |
| [`00_PROJECT_CONTROL/WBS_WORK_BREAKDOWN.md`](00_PROJECT_CONTROL/WBS_WORK_BREAKDOWN.md) | 12 个工作领域（`D01`–`D12`）的工作分解结构 |
| [`00_PROJECT_CONTROL/DEPENDENCY_MAP.md`](00_PROJECT_CONTROL/DEPENDENCY_MAP.md) | 领域与任务依赖关系图 |
| [`00_PROJECT_CONTROL/PROJECT_DASHBOARD.md`](00_PROJECT_CONTROL/PROJECT_DASHBOARD.md) | Markdown 版项目状态仪表盘 |
| [`docs/index.html`](../docs/index.html) / [`00_PROJECT_CONTROL/PROJECT_DASHBOARD.html`](00_PROJECT_CONTROL/PROJECT_DASHBOARD.html) | 零依赖交互式 HTML 仪表盘（可启用 GitHub Pages 直接预览） |
| [`00_PROJECT_CONTROL/CHANGELOG.md`](00_PROJECT_CONTROL/CHANGELOG.md) | 总控系统变更记录 |
| [`00_PROJECT_CONTROL/build_and_validate_pcs.py`](00_PROJECT_CONTROL/build_and_validate_pcs.py) | 单源生成器与 9 项一致性校验脚本（跨平台路径） |
| [`02_TASK_TRACKER/TASK_REGISTER.json`](02_TASK_TRACKER/TASK_REGISTER.json) / [`.md`](02_TASK_TRACKER/TASK_REGISTER.md) | 统一任务台账（`TASK-0001`–`TASK-0038`） |
| [`03_ISSUE_TRACKER/BUG_REGISTER.json`](03_ISSUE_TRACKER/BUG_REGISTER.json) / [`.md`](03_ISSUE_TRACKER/BUG_REGISTER.md) | 统一问题台账（`BUG-0001`–`BUG-0020`） |
| [`03_ISSUE_TRACKER/TECHNICAL_BLOCKERS.md`](03_ISSUE_TRACKER/TECHNICAL_BLOCKERS.md) | 技术阻塞清单（`BLK-0001`–`BLK-0008`） |
| [`03_ISSUE_TRACKER/KNOWN_LIMITATIONS.md`](03_ISSUE_TRACKER/KNOWN_LIMITATIONS.md) | 已知限制清单（`LIM-0001`–`LIM-0007`） |
| [`04_TEST_AND_ACCEPTANCE/ACCEPTANCE_CRITERIA.md`](04_TEST_AND_ACCEPTANCE/ACCEPTANCE_CRITERIA.md) | `L0`–`L6` 验证等级与测试用例（`TC-0001`–`TC-0024`） |
| [`05_AGENT_HANDOFF/AGENT_REPORT_TEMPLATE.md`](05_AGENT_HANDOFF/AGENT_REPORT_TEMPLATE.md) | 多 Agent 接力汇报模板（14 项必填） |
| [`06_ARCHIVE/PHASE_REPORTS/HISTORICAL_PHASE_MIGRATION_MAP.md`](06_ARCHIVE/PHASE_REPORTS/HISTORICAL_PHASE_MIGRATION_MAP.md) | 历史 Phase 报告迁移索引 |
| [`PROJECT_CONTROL_SYSTEM_INITIALIZATION_REPORT.md`](PROJECT_CONTROL_SYSTEM_INITIALIZATION_REPORT.md) | 总控系统初始化报告 |

---

## 启用 GitHub Pages 仪表盘

1. 进入仓库 **Settings → Pages**。
2. **Source** 选择 **Deploy from a branch**。
3. **Branch** 选择 `main`（或你的默认分支），目录选择 `/docs`，点击 **Save**。
4. 发布后即可通过 GitHub Pages 直接交互浏览 `docs/index.html`（与 `00_PROJECT_CONTROL/PROJECT_DASHBOARD.html` 由同一脚本自动同步）。

---

## 贡献与校验快速开始

在仓库的 `mhgu-dundorma-project/` 目录执行以下命令。

```bash
python 00_PROJECT_CONTROL/build_and_validate_pcs.py --validate
```

所有 Pull Request 会由 [`.github/workflows/validate-pcs.yml`](../.github/workflows/validate-pcs.yml) 自动运行该 9 项一致性校验。
详细流程请见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

---

## 许可

本仓库的项目管理文档、台账、验收标准、仪表盘与校验脚本以**木兰宽松许可证，第 2 版**发布（MulanPSL-2.0，全文见仓库根目录 [LICENSE](../LICENSE)）。
