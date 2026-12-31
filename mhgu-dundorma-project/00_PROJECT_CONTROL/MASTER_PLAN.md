# 东多尔玛企划总纲（MASTER_PLAN）

> 版本：`PCS v1.0` | 更新日期：`2026-12-30`  
> 目标游戏：*Monster Hunter Generations Ultimate*（Switch `v1.4.0`，Build ID `FB08F1D20FD1204FE7070672777F869B`）  
> 目标宿主：**`MHGUXX-Relink 0.30.0-preview`**（Native ABI **`17`**，Windows x86_64 `.dll` + Android AArch64 `.so`）

> [!IMPORTANT]
> **基线差异记录（交叉核对实际磁盘）**：本次指令指定的开发基线为 **`v9.0.0`**（`dist/MHGU_Relink_Dundorma_v9.0.0.zip`，`47,487,326 B`）；经检查当前工作区与 `runtime_mods/dundorma-relink/`，实际最新已构建安装版本为 **`v9.4.0`**（`dist/MHGU_Relink_Dundorma_v9.4.0.zip`，`47,527,095 B`，SHA256 `6354c7cf57bacb53747123e381737be05c54363feab8434402f12ceadfc188bd`）。本总控体系按实际代码与资源记录全部演进差异（`v9.0 → v9.1 → v9.2 → v9.3 → v9.4`），请项目负责人确认正式认定版本。

---

## 1. 项目背景
本项目经过 Phase 0–1.8、Phase 1.8.2 资源解构及 Relink Native Mod `v1.0`–`v9.4` 多轮迭代，已积累大量源码、资源、转换器、反汇编证据与实机反馈。为解决缺乏统一追踪导致的重复试错、状态混淆与交接断层，特建立本总控体系。

## 2. 最终目标
在 MHGU `v1.4.0` 中完整复原 *Monster Hunter 4 Ultimate* 东多尔玛体验，并在此基础上逐步扩展大长老殿、村 11–14 星与集会所 G5–G10 任务体系（保持原版 GU 内容、存档与联机完全兼容）。

## 3. 项目范围（仅保留 5 大功能区域）
1. **城镇入口与观测站**（Town Entrance & Observation Station）
2. **中央广场**（Central Plaza）
3. **武具工坊**（Weapon Workshop）
4. **大长老殿**（Elder Hall）
5. **露天食堂**（Dining Area）

## 4. 不包含的内容（严格排除）
以下 6 个区域明确排除，**不得以任何别名重新引入**：
- 公共酒馆 / 集会区域（Public Tavern / Gathering Area）
- 集会剧场（Assembly Theater）
- 河岸区域（Riverside Area）
- 龙人研究院（Wyceum）
- 龙人商人异地交易所（Wyporium）
- 猎人小屋（Hunter Residence）
- 同时排除：已停止的 Forge `.nro` 标准插件迁移路线；修改原版 `exefs/main`；修改原版 `system` 存档格式；覆写原版 137 个怪物槽位（`0..136`）。

## 5. 当前工程基线
- **代码主线**：`phase94/src/dundorma_relink.c`（保留 `phase91a` P0-03 相机锚修复 + `-DDUNDORMA_DEBUG=0`）
- **资产构建**：`phase94/build_dundorma_v94_assets.py`（基于 `phase16/build_dundorma_v9_assets.py` 合并场景）
- **交付脚本**：`phase94/build_v940_release.py`（Win64 DLL + Android ARM64 SO + 8 项回归 + SHA256）
- **历史保留**：所有 `phase06`–`phase182`、`phase91a`、`phase92`、`phase93`、`phase94` 目录与报告全部保留未删。

## 6. 技术架构
- **宿主接口层**：MHGUXX-Relink `0.30.0-preview` Native ABI v17（`rmod_init` / `guest_call` / `hook_add_addr` / `hle_register` / `api->asset_read`）。
- **文件系统劫持层**：4-GOT 槽位 HLE `nn::fs` 拦截（`0x01A38280/5C/58/68`），6 MiB 自动分片拼接（规避 8 MiB 单文件上限）。
- **运行时内存补丁层**：`sResource`（`0x02326A64`）补丁 `base_v01` 计数（`32 → 7`）与 `NpcName_chS[0..6]` 指针表，切村/退出自动还原。
- **场景与资源层**：当前使用 `v01` 作为运行时载体并替换为合并的 4U 东多尔玛主场景（4 栋核心建筑）、`dundorma_cam.arc`、`dundorma_npc.arc`（7 名 NPC + `com_0` / `cct_1` 骨骼匹配动画）、`dundorma_bgm.opus`（`bgm_machi.mca`）。
- **跨平台构建层**：`llvm-mingw` 同时输出 Windows x86_64 `.dll` 与 Android AArch64 `.so`（16KB 页对齐、`LIBC` 版本化、`--no-undefined`）。

## 7. 最终功能清单（分期分级）

| 功能项 | 归属领域 | 分级 | 当前状态 |
|---|---|---|---|
| 东多尔玛完整城镇场景与 4 栋核心建筑 | D01 | 当前必须实现 | `VERIFIED`（L6） |
| 近/远距防消失 LOD 与视锥包络 | D01 | 当前必须实现 | `VERIFIED`（L6） |
| 餐桌吃前隐藏静态食物 | D01 | 当前必须实现 | `VERIFIED`（L5） |
| 西侧城门出发口 + GU 3D 蓝箱与触发 | D01 | 当前必须实现 | `REVIEW` / `BLOCKED` |
| [Relink 自定义村庄接入](../05_AGENT_HANDOFF/TASK-0005_RELINK_TOWNS.md)，保留 GU 地点 1 和 5 | D01 | 原工程迁移待办 | `DEFERRED` |
| 7 名核心 NPC 模型、骨骼动画、站位、朝向、语音 | D03 | 当前必须实现 | `REVIEW` / `REOPENED`（地下NPC） |
| 看板娘/道具商/龙人/加工担当/纳古力少女交互与对话 | D04 | 当前必须实现 | `REVIEW`（L5部分） |
| 道具屋 / 武具屋 / 加工屋 / 餐饮区四大设施完整闭环 | D05 | 当前必须实现 | `READY`（待实机L5/L6） |
| 4U 猎人吃饭动作 + 4U 猫饭动态模型（`v05a00_demo*.arc`） | D02/D05 | 后续实现 | `BLOCKED`（待提取转换） |
| 摄像机跟随、就座菜单相机锚、吃饭过场相机 | D06 | 当前必须实现 | `REVIEW` / `REOPENED` |
| 主城 BGM 播放与跨村立即硬切无重叠 | D07 | 当前必须实现 | `REVIEW` / `BLOCKED` |
| 环境音、剧情态 BGM(F)、危机态 BGM(I) | D07 | 暂缓实现 | `DEFERRED` |
| 世界地图双向切换卡片（⑨东多尔玛 ↔ ①贝鲁纳村） | D08 | 当前必须实现 | `VERIFIED`（L5） |
| 大长老殿（`v00a01`）单机独立场景 | D09 | 后续实现 | `BACKLOG`（L2） |
| G5–G10 任务扩展（先 `10050001` 单机闭环） | D10 | 后续实现 | `BLOCKED` |
| 村 11–14 星任务扩展 | D10 | 后续实现 | `BACKLOG` |
| 独立进度存档 `DundormaExpansionSave` | D11 | 后续实现 | `BACKLOG`（L4 Mock） |
| 大长老殿多人联机与进度同步 | D11 | 未来扩展 | `DEFERRED` |
| Windows 与 Android 双端兼容、构建与回归 | D12 | 当前必须实现 | Win `L5`启动 / Android `BLOCKED(Runtime)` |
| 欧版 4U LMD → GU GMD 全量对话转换器 | D04 | 暂缓实现 | `DEFERRED` |

## 8. 主要工作领域（12 个）
`D01` 场景与地图 | `D02` 资源解构与转换 | `D03` NPC体系 | `D04` NPC交互与剧情 | `D05` 商店和设施 | `D06` 摄像机与玩家控制 | `D07` 音频系统 | `D08` 世界地图 | `D09` 大长老殿 | `D10` 任务与进度 | `D11` 存档与多人 | `D12` 工程、构建和发布。

## 9. 阶段划分
- **S1（已完成历史）**：Phase 0–1.8 资源/二进制/ABI 逆向与 POC 基建。
- **S2（已完成历史）**：Relink `v1.0`–`v9.0` 东多尔玛主城落地（4 栋建筑 + 6 NPC + BGM + 双向世界地图）。
- **S3（当前阶段）**：`v9.1`–`v9.4+` 实机精修与总控落地（NPC 骨骼/贴图/朝向、地下 NPC、BGM 硬切、西门出发+蓝箱、四大设施回归）。
- **S4（后续）**：4U 吃饭过场接入 + 大长老殿（`v00a01`）单机集成。
- **S5（后续）**：G5–G10 / 村 11–14 星任务系统与独立存档闭环（先 `10050001`）。
- **S6（未来扩展）** 包括怪物扩容（`SpeciesActor::register`）、东多尔玛独立逻辑槽和多人联机同步。

## 10. 关键里程碑
- **M1（已达成）**：Relink 0.30.0 ABI v17 双端 `.dll` + `.so` 加载与 4-GOT FS 拦截打通。
- **M2（已达成）**：4 栋 4U 核心建筑合并 + `lod=255` 防消失 + 主城 BGM 转码完成。
- **M3（当前冲刺）**：7 名 NPC 实机视觉/位置/语音/设施全 PASS + 地下 NPC 清零 + 跨村 BGM 硬切 + 西门出发/道具箱可用。
- **M4（后续）**：4U 吃饭过场 + 大长老殿单机进入/退出。
- **M5（后续）**：`10050001` 单机接取→出发→结算→独立存档重启恢复。
- **M6（未来）**：多人大长老殿与 G5–G10 联机同步。

## 11. 验收标准
统一采用 `L0`–`L6` 分级（见 `04_TEST_AND_ACCEPTANCE/ACCEPTANCE_CRITERIA.md`）。只有达到 **`L6`（完整实机验收及回归）** 的事项才可视为玩家体验已完成；编译通过（`L3`）或仅启动存活（`L5` 启动）绝不等同于功能完成。

## 12. 当前已知限制
详见 `03_ISSUE_TRACKER/KNOWN_LIMITATIONS.md`（`LIM-0001`–`LIM-0007`）：`v01` 载体限制、静态铁锅无骨骼、137 个原版怪物槽位全占、欧版 4U `ja=0`、Android freestanding `math.h`、Relink 8 MiB 单文件上限、无自动化渲染视觉回归 CI。

## 13. 项目长期路线
`v9.x 主城收尾` → `4U 吃饭过场 + 蓝箱` → `大长老殿单机` → `G5(10050001) + 独立存档闭环` → `村 11–14 星 / G5–G10 内容拓展` → `SpeciesActor 怪物扩容 / 独立 v05 激活` → `多人联机同步`。
