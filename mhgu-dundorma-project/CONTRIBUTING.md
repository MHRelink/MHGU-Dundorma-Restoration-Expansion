# 贡献与协作规范（Contributing）

感谢参与 **MHGU Dundorma Restoration & Expansion** 企划协作。

## 1. 验证等级纪律（`L0`–`L6`）

所有任务状态变更与 PR 汇报必须严格区分验证等级，**禁止**将源码检查、构建通过或 Mock 测试描述为实机验证：

| 等级 | 含义 |
|---|---|
| `L0` | 仅构思 / 文档规划 |
| `L1` | 源码或反汇编证据确认 |
| `L2` | 静态解析 / 资源解构验证 |
| `L3` | 目标产物构建验证（含仅进程启动存活） |
| `L4` | Mock / 离线测试验证 |
| `L5` | 局部实机验证 |
| `L6` | 完整实机验收与回归通过 |

详见 [`04_TEST_AND_ACCEPTANCE/ACCEPTANCE_CRITERIA.md`](04_TEST_AND_ACCEPTANCE/ACCEPTANCE_CRITERIA.md)。

## 2. 单源更新流程

本项目以 `00_PROJECT_CONTROL/build_and_validate_pcs.py` 为单源生成与校验入口：

1. 在 `00_PROJECT_CONTROL/build_and_validate_pcs.py` 中更新 `TASKS`、`BUGS` 或相关数据（保持与 `02_TASK_TRACKER/TASK_REGISTER.json`、`03_ISSUE_TRACKER/BUG_REGISTER.json` 同步）。
2. 运行生成与 9 项一致性校验：
   ```bash
   python 00_PROJECT_CONTROL/build_and_validate_pcs.py --validate
   ```
3. 确认输出包含 `ALL 9/9 CONSISTENCY CHECKS PASSED (0 errors)!`，且 `00_PROJECT_CONTROL/PROJECT_DASHBOARD.html` 与 `../docs/index.html` 已同步刷新。
4. 提交 Pull Request；GitHub Actions 会自动复跑该校验。

## 3. 严禁提交的文件

- 游戏本体、ROM、解包资源与音频（`.arc`、`.cci`、`.mod`、`.tex`、`.mrl`、`.lmt`、`.opus`、`.mca` 等）。
- 编译产物与发行压缩包（`.dll`、`.so`、`.exe`、`.zip` 等）。
- 本机绝对路径链接（请始终使用仓库相对路径）。

## 4. Issue 与 Agent 交接模板

- 提交缺陷或阻塞：使用 `.github/ISSUE_TEMPLATE/bug_report.md`（与 `BUG_REGISTER` 字段一致）。
- Agent / 协作者阶段交接：使用 `.github/ISSUE_TEMPLATE/agent_task_handoff.md`（遵循 14 项必填结构）。
