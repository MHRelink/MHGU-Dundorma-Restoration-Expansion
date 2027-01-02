# 东多尔玛企划变更日志（CHANGELOG）

| 日期 | 版本 | 主要变更 | 对应产物 / 证据 |
|---|---|---|---|
| 2027-01-02 | DD4-R1 | 记录 #4 附件 V2 的计时和跨村分段问题，提供可应用的修正及回归测试。Android 构建 L3，模拟测试 L4，进城黑屏待真机复测。 | [BUG-0021](../05_AGENT_HANDOFF/BUG-0021_ANDROID_TIMING.md) |
| 2026-12-30 | 接入交接 | 更正 GU 地点 5 的归属，补充 Relink PR #79 注册示例、私有资源迁移和往返用例。未变更 v9.4 运行包。 | [TASK-0005](../05_AGENT_HANDOFF/TASK-0005_RELINK_TOWNS.md) |
| 2026-12-30 | `PCS v1.0` | 建立东多尔玛企划总控系统（`00_PROJECT_CONTROL`–`06_ARCHIVE`），完成 38 项任务、20 项问题与历史报告映射，9/9 一致性校验通过；未修改游戏代码与资源。 | `PROJECT_CONTROL_SYSTEM_INITIALIZATION_REPORT.md` |
| 2026-12-30 | `v9.4.0` | 看板娘恢复双手(`grp=4`)并转正面(`345°`)；修复 `npc050`/`npc049` ARC 贴图顺序解决白模；加工担当改 `cct_1[51]` 坐姿移至绿框；道具商移至绿框；纳古力少女移至炉火旁；西门出发口/道具箱 ACN 微调；恢复无条件 `VA_VILLAGE_RESET` 修复 `FS:1/1/0` BGM 静音。 | `dist/MHGU_Relink_Dundorma_v9.4.0.zip` (`47,527,095 B`, SHA256 `6354c7cf...188bd`) |
| 2026-12-29 | `v9.3.0` | 替换错误少女模型为男龙人 `npc049`；新增第 7 名 NPC 纳古力村少女 `npc050`（`base_v01` 6→7，`NpcName[6]`）；看板娘去多余书本、道具商去苹果并切 `cct_1[51]`；龙人紫垫居中；西门出发口与道具箱触发初版。*(注：本版引入 `FS:1/1/0` 静音与 `npc002` 断手回归，已在 v9.4.0 修复。)* | `dist/MHGU_Relink_Dundorma_v9.3.0.zip` (`47,536,511 B`) |
| 2026-12-29 | `v9.2.0` | 解析 `com.arc:npcID` 发现 4U 6 名 NPC 原生动画在 `com_0`；修复 `npc002` 误拼 `cct_1[61..65]` 导致的骨骼缺失；完成 `0x55E4F8` 商店分发器静态反汇编与 16 xref 审计。 | `dist/MHGU_Relink_Dundorma_v9.2.0.zip` (`47,494,823 B`) |
| 2026-12-29 | `v9.1.0` | 修复 `P0-03` 就座后猫饭 UI 落到地底（`fix_seat_camera_anchor` 重定向旧相机预设锚 `+0x5C0/+0x5D0` 至 `+0x530/+0x540`），启用 `-DDUNDORMA_DEBUG=0` 与 8 项回归。 | `phase91a/build_v910/release/MHGU_Relink_Dundorma_v9.1.0.zip` (`47,487,017 B`) |
| 2026-12-29 | `v9.0.0` | *(指令声明基准)* 南桥“就座”移至 4U 餐桌；隐藏 `kitchen03` group 10 静态食物；还原原版 `snd_npc004` + `npc051_vo_*` 语音；世界地图卡片改为双向（⑨↔①）；跨村切场前调用 `VA_WMAP_CLOSE`。 | `dist/MHGU_Relink_Dundorma_v9.0.0.zip` (`47,487,326 B`) |
| 2026-12-28 | `v8.0.0` | 转码真实 `bgm_machi.mca` → `dundorma_bgm.opus`；强制 244 网格 `lod=255` 与 `mid=50000/low=100000`；移除铁匠带位移的 `cct_1[42]`；南街出生点落地。 | `dist/MHGU_Relink_Dundorma_v8.0.0.zip` (`47,487,409 B`) |
| 2026-12-28 | `v7.0.0` | 重算 144B 世界空间视锥包络（修建筑靠近消失）；恢复原版 1102B `bgm_v01` STQR；初版 19 段 4U 动作拼接。 | `dist/MHGU_Relink_Dundorma_v7.0.0.zip` (`46,147,588 B`) |
| 2026-12-28 | `v6.0.0` | 双端跨平台 Windows `.dll` + Android ARM64 `.so` 打通；6 MiB 分片 `api->asset_read`；合并 4 栋 4U 核心建筑；`base_v01` 32→6 + `NpcName` 内存补丁。 | `dist/MHGU_Relink_Dundorma_v6.0.0.zip` (`46,086,564 B`) |
| 2026-12-26–28 | `v1.0–v5.0` | 早期 Relink 接入、场景/NPC/对话/世界地图迭代包（均已在 `v6.0–v9.4` 中演进替代）。 | `dist/MHGU_Relink_Dundorma_v1.0.0..v5.0.0.zip` |
