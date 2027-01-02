# BUG-0021 · Android 进城计时与重复查询（DD4-R1）

[Issue #4](https://github.com/MHRelink/MHGU-Dundorma-Restoration-Expansion/issues/4) 报告进城约 39 秒、离开只需 1–2 秒。**已复现的是计时错误，不是手机上的黑屏。** 不能把计时修正后的数字当作游戏提速。

## 结论与验证

1. **关联任务**：与 [TASK-0005](TASK-0005_RELINK_TOWNS.md) 共用城镇 API。这里验证的是 #4 附件中的 V2，不是 v9.4；不改变后者的验收状态。
2. **目标**：正确区分引擎步长、实际经过时间和旧玩家消失的时刻，减少传送途中的重复地点查询。
3. **改动范围**：本仓库只保留交接文档、台账与看板。文末的补丁应用于附件的 `DundormaV2/`，修改 `src/dundorma_town.c`、`src/mock_test.c` 和 `src/build_v2.py`，另附独立时钟测试。没有游戏资源或编译产物。
4. **计时修正**：原 `on_host_frame` 把 `dt` 乘以 1000。对应版本 [forge.c](https://github.com/MHRelink/MHGUXX-Relink/blob/76d24a67bf49527a5f92de0612b1996d3fde723b/runtime/forge.c#L2181-L2200) 从 +0x68 取的是 [60 Hz 帧步长](https://github.com/MHRelink/MHGUXX-Relink/blob/76d24a67bf49527a5f92de0612b1996d3fde723b/runtime/hle/fastload.c#L35-L36)，[传入 host.frame 时未换算](https://github.com/MHRelink/MHGUXX-Relink/blob/76d24a67bf49527a5f92de0612b1996d3fde723b/runtime/runtime_mod.c#L8966)。改用单调时钟采样，游戏计数器和传送条件不依赖此时钟。
5. **新发现**：跨村时 `arm_dundorma_spawn` 预先放行出生点逻辑，原计时因此可能直接将请求到抵达的整段时间归为 load。补丁独立观察旧玩家消失或更换；观察不到时显示 NA，而非假定 fade 为零。
6. **已验证修正**：同一帧的位置结果用于抵达和出生点判断，仍逐帧核对完整键和区域。已缓存 slot 时，加载前 600 帧暂缓 HUD 列表刷新。贝鲁纳保持同一玩家的 39 帧模拟中，地点查询 78→39，额外列表查询 3→0。另两条跨村模拟的地点查询仍为 39 次。
7. **仍待确认**：#4 的实际等待时间、具体慢在哪一步尚不明确。load 终点为宿主返回目标地点，不代表纯 I/O，也不等于玩家按键首次生效。
8. **构建**：Linux x86-64、NDK r27d、API 28、ABI 17，ARM64 构建通过，无编译警告或错误；去符号后 `libdundorma_relink.so` 42,296 字节，SHA-256 为 `11f9489ee16f100391d918a8831a833659c6f6cb6f933cfefad1e9e2ff28f339`。未构建 Windows DLL，不是正式发布包。
9. **测试**：原有 77 项加 17 项回归均通过；另在 Linux 真实单调时钟下验证注册的帧回调，休眠 120 ms 读数为 120 ms。复现方式见下。
10. **等级**：Android 仅 L3 构建，Linux 模拟验证 L4。没有 L5/L6 结论。
11. **证据**：输入与结果见下表；补丁里的 72–78 号断言覆盖三条进城路径、帧停顿、长等待与跨 32 位时间边界。
12. **回归**：本次没有执行 v9.4 的 8 项发版回归，也未启动游戏或读写存档。未取代 BUG-0017 的真机验收。
13. **其他系统**：保持音频等待、NPC 和 ARC 路由、原版地点与存档格式不变，不将自定义城镇视为固定的原版地点 4。
14. **下一步**：同机同 APK、相同 MOD 组合、离线存档副本，从贝鲁纳及可可特分别测首次和再次进入。用秒表记录点击到能走动，附 `timing:`、`prof:` 和有的话 `progress:`，并验证出生点、NPC、音乐和返村。异常即退出，恢复原 .so 并重启。

| 离线输入 | 原版 load 读数 | DD4-R1 请求至确认（req） |
|---|---:|---:|
| 39 帧，dt=1，测试时钟经过 650 ms | 39,000 ms | 650 ms |
| 同序列，中间另停 38,350 ms | 39,000 ms | 39,000 ms |
| 1,170 帧，dt=2，每秒 30 帧 | 2,340,000 ms | 39,000 ms |

前两项另有 17 ms 关图时间，计入 total、不计入 req。若未观察到玩家切换，不比较 fade 和 load；以 req 及各阶段明细为准。长时间仍有帧回调时，约每 2 秒最多记录一次进度，最多 30 条。若没有帧回调，恢复后的 max_dt 可用来定位大段停顿。clock=invalid 时本次计时作废。

## 如何应用和复测

以 leonchuang996 在 #4 提供的 `Dundorma_V2_v2.0.0.zip` 为基准，原包 SHA-256：`31cac7b5abacc646baa54ee8befbcd16335ccd62d59fef96652c88ab1e3b4704`。不要对 v9.4、其他同名包或本仓库根目录执行补丁。

复制**本 Markdown 原文件**到单独解压的 `DundormaV2/` 工作副本，保留文件名。以下命令在该目录下运行。Git 会读取文末的统一差异。使用 Relink 提交 `76d24a67bf49527a5f92de0612b1996d3fde723b` 的 runtime 目录作为 RELINK_RUNTIME；ANDROID_NDK_HOME 指向 NDK r27d。两者应在本机预先设置。测试时钟仅用于 mock，禁止编入正式插件。

```sh
git apply --check BUG-0021_ANDROID_TIMING.md
git apply BUG-0021_ANDROID_TIMING.md
sh dd4/test.sh
sh dd4/build.sh
```

构建输出只在当前目录，不会自动安装。请先核对版本、完全退出游戏并另存原文件，再仅替换 `runtime_mods/dundorma-relink/libdundorma_relink.so`。保留其余文件和启用配置。要撤销源码改动，在干净的补丁副本中使用 `git apply -R BUG-0021_ANDROID_TIMING.md`。

## 可应用的补丁

<details>
<summary>展开 DD4-R1 源码差异、编译与测试入口</summary>

```diff
diff --git a/src/build_v2.py b/src/build_v2.py
index eb790e3..6bc306a 100644
--- a/src/build_v2.py
+++ b/src/build_v2.py
@@ -1240,7 +1240,7 @@ def step_sources() -> dict:
 def step_mock() -> dict:
     exe = WORK / "mock_v2.exe"
     run([CLANG, "-std=c11", "-O1", "-Wall", "-Wextra", *INCLUDES,
-         "-o", exe, WORK / "mock_test.c", *C_SOURCES])
+         "-DDD_TEST_CLOCK", "-o", exe, WORK / "mock_test.c", *C_SOURCES])
     out = run([exe])
     print(out, end="")
     assert "MOCK_V2_RESULT=PASS" in out
diff --git a/src/dundorma_town.c b/src/dundorma_town.c
index 44f5dad..c5495ec 100644
--- a/src/dundorma_town.c
+++ b/src/dundorma_town.c
@@ -12,6 +12,16 @@
 #include <stddef.h>
 #include <stdio.h>
 #include <string.h>
+#ifndef _WIN32
+#if defined(__ANDROID__) && defined(__has_include) && !__has_include(<time.h>) && defined(__aarch64__)
+/* The original V2 minimal ARM64 sysroot omits time.h. Bionic LP64. */
+struct timespec { long tv_sec; long tv_nsec; };
+extern int clock_gettime(int, struct timespec *);
+#define CLOCK_MONOTONIC 1
+#else
+#include <time.h>
+#endif
+#endif

 #include "mod_native.h"
 #include "mod_native_content.h"
@@ -134,20 +144,48 @@ static uint32_t     g_await_bherna_bgm;
 static int          g_quest_from_dd;

 /* 传送分阶段毫秒计时遥测 */
-static uint32_t     g_time_ms;
-static uint32_t     g_t_trigger_ms;
-static uint32_t     g_t_closed_ms;
-static uint32_t     g_t_request_ms;
-static uint32_t     g_t_unload_ms;
+/* Relink host.frame dt is an engine step in 60 Hz units, not seconds.
+ * One time domain for menu, phase callbacks and confirmation. Keep time out
+ * of all gameplay gates. Never replace a missed clock read with a frame. */
+static uint64_t     g_time_ms;
+static uint64_t     g_last_frame_ms;
+static uint32_t     g_diag_queries;
+static uint32_t     g_diag_last_report;
+static uint32_t     g_diag_from;
+static int          g_diag_clock_error;
+static uint64_t dd_now_ms(void) {
+    uint64_t now;
+#ifdef DD_TEST_CLOCK
+    extern uint64_t dd_test_ms;
+    now = dd_test_ms;
+#elif defined(_WIN32)
+    now = GetTickCount64();
+#else
+    struct timespec t;
+    if (clock_gettime(CLOCK_MONOTONIC, &t) != 0) {
+        g_diag_clock_error = 1;
+        return g_time_ms;
+    }
+    now = (uint64_t)t.tv_sec * 1000u + (uint64_t)t.tv_nsec / 1000000u;
+#endif
+    /* Zero is reserved for 'not observed'. */
+    return (g_time_ms = now + 1u);
+}
+static uint64_t     g_pending_trigger_ms;
+static uint64_t     g_pending_closed_ms;
+static uint64_t     g_t_trigger_ms;
+static uint64_t     g_t_closed_ms;
+static uint64_t     g_t_request_ms;
+static uint64_t     g_t_unload_ms;
 static uint32_t     g_wait_fade_calls;
 static float        g_wait_fade_max_t;

-/* 零侵入分阶段/分状态加载耗时分析器（仅只读观察 f_8bd720 / f_20fc1c / f_8bce00） */
+/* 分阶段/分状态加载耗时分析器（仅只读观察 f_8bd720 / f_20fc1c / f_8bce00） */
 enum { DD_DIAG_PRE = 0, DD_DIAG_LV = 1, DD_DIAG_SC = 2, DD_DIAG_EN = 3, DD_DIAG_DONE = 4 };
 static int          g_diag_running;
 static int          g_diag_phase;
 static uint32_t     g_diag_sub;
-static uint32_t     g_diag_mark_ms;
+static uint64_t     g_diag_mark_ms;
 static uint32_t     g_diag_pre_ms;
 static uint32_t     g_diag_lv_ms[10];
 static uint32_t     g_diag_sc_ms[13];
@@ -155,7 +193,9 @@ static uint32_t     g_diag_en_ms[4];
 static uint32_t     g_diag_frames;
 static uint32_t     g_diag_max_dt_ms;

-static void diag_reset(uint32_t now_ms) {
+static void diag_reset(uint64_t now_ms) {
+    g_diag_queries = 0u;
+    g_diag_last_report = 0u;
     g_diag_pre_ms = 0u;
     memset(g_diag_lv_ms, 0, sizeof(g_diag_lv_ms));
     memset(g_diag_sc_ms, 0, sizeof(g_diag_sc_ms));
@@ -172,10 +212,11 @@ static void diag_stop(void) {
     g_diag_running = 0;
 }

-static void diag_switch(int new_phase, uint32_t new_sub, uint32_t now_ms) {
+static void diag_switch(int new_phase, uint32_t new_sub) {
     if (!g_diag_running) return;
     if (new_phase == g_diag_phase && new_sub == g_diag_sub) return;
-    uint32_t dt_ms = now_ms - g_diag_mark_ms;
+    uint64_t now_ms = dd_now_ms();
+    uint32_t dt_ms = (uint32_t)(now_ms - g_diag_mark_ms);
     switch (g_diag_phase) {
     case DD_DIAG_PRE: g_diag_pre_ms += dt_ms; break;
     case DD_DIAG_LV:  g_diag_lv_ms[g_diag_sub < 10u ? g_diag_sub : 9u] += dt_ms; break;
@@ -251,7 +292,7 @@ int dd_register(const RmHostApi *api) {
         g_missing = kNames[0];
         return -1;
     }
-    /* 第一版不启用 NPC 注册：manifest 不含 npc 字段，资源包不提供 npc.arc */
+    /* This V2 package registers npc.arc on carrier 1. */
     int rc = p_submit(api, DD_MANIFEST, (uint32_t)strlen(DD_MANIFEST));
     if (rc != 0) {
         dlogf("[dundorma-v2] towns batch rejected (rc=%d); entry hidden", rc);
@@ -282,13 +323,17 @@ uint32_t dd_slot_cached_for_draw(void) {
     return g_ready ? __atomic_load_n(&g_cached_slot, __ATOMIC_ACQUIRE) : 0u;
 }

+static int is_dundorma(const RmTownV1 *row) {
+    return row->slot && row->area == 0 && strcmp(row->key, DD_FULL_KEY) == 0;
+}
+
 int dd_here(const RmHostApi *api) {
     if (!g_ready || !p_query) return 0;
     RmTownV1 row;
     memset(&row, 0, sizeof(row));
     row.size = (uint32_t)sizeof(row);
     if (p_query(api, 0, &row) != 0) return 0;
-    return (row.slot && row.area == 0 && strcmp(row.key, DD_FULL_KEY) == 0) ? 1 : 0;
+    return is_dundorma(&row);
 }

 /* 只发起一次请求。0 = 已排队（抵达须 dd_here 再确认），-1 = 未发起。
@@ -576,7 +621,7 @@ static void hook_village_leave_before(RmCallHandle *call, const RmHostApi *api,
     api->call_arg(api, call, 0, &area);
     if (area < 0x10000u) return;
     if (api->guest_read_u32(api, area + 4u, &w4) != 0) return;
-    diag_switch(DD_DIAG_LV, (w4 >> 8) & 0xFFu, g_time_ms);
+    diag_switch(DD_DIAG_LV, (w4 >> 8) & 0xFFu);
 }

 static void hook_scene_load_before(RmCallHandle *call, const RmHostApi *api, void *user) {
@@ -586,7 +631,7 @@ static void hook_scene_load_before(RmCallHandle *call, const RmHostApi *api, voi
     api->call_arg(api, call, 0, &sc);
     if (sc < 0x10000u) return;
     if (api->guest_read_u32(api, sc + 0xDCu, &st) != 0) return;
-    diag_switch(DD_DIAG_SC, st, g_time_ms);
+    diag_switch(DD_DIAG_SC, st);
 }

 static void hook_village_load_before(RmCallHandle *call, const RmHostApi *api, void *user) {
@@ -596,18 +641,24 @@ static void hook_village_load_before(RmCallHandle *call, const RmHostApi *api, v
     api->call_arg(api, call, 0, &area);
     if (area < 0x10000u) return;
     if (api->guest_read_u32(api, area + 0xBCu, &st) != 0) return;
-    diag_switch(DD_DIAG_EN, st, g_time_ms);
+    diag_switch(DD_DIAG_EN, st);
 }

-static uint32_t read_player_ptr(const RmHostApi *api) {
+static uint32_t observe_player(const RmHostApi *api, int *observed) {
+    if (observed) *observed = 0;
     if (!api || !api->guest_read_u32) return 0u;
     uint32_t base = dd_game_base(api);
     uint32_t gctrl = 0u, splay = 0u, pl_slot = 0u, pl = 0u;
     if (api->guest_read_u32(api, base + DD_OFF_GAME_PTR, &gctrl) != 0 || gctrl < 0x10000u) return 0u;
     if (api->guest_read_u32(api, base + DD_OFF_SPLAYER_PTR, &splay) != 0 || splay < 0x10000u) return 0u;
     if (api->guest_read_u32(api, gctrl + 0x30u, &pl_slot) != 0 || pl_slot >= 4u) return 0u;
-    if (api->guest_read_u32(api, splay + 0x1Cu + 4u * pl_slot, &pl) != 0 || pl < 0x08000000u) return 0u;
-    return pl;
+    if (api->guest_read_u32(api, splay + 0x1Cu + 4u * pl_slot, &pl) != 0) return 0u;
+    if (observed) *observed = pl == 0u || pl >= 0x08000000u;
+    return pl >= 0x08000000u ? pl : 0u;
+}
+
+static uint32_t read_player_ptr(const RmHostApi *api) {
+    return observe_player(api, NULL);
 }

 static void arm_dundorma_spawn(const RmHostApi *api, uint32_t from_retail) {
@@ -618,11 +669,17 @@ static void arm_dundorma_spawn(const RmHostApi *api, uint32_t from_retail) {
     g_spawn_enforce_left = 0u;
     g_spawn_applied = 0;
     g_await_bherna_bgm = 0u;
-    g_t_request_ms = g_time_ms;
+    if (!g_pending_trigger_ms) g_diag_clock_error = 0;
+    g_diag_from = from_retail;
+    g_t_trigger_ms = g_pending_trigger_ms;
+    g_t_closed_ms = g_pending_closed_ms;
+    g_pending_trigger_ms = g_pending_closed_ms = 0u;
+    g_t_request_ms = dd_now_ms();
+    g_last_frame_ms = g_t_request_ms;
     g_t_unload_ms = 0u;
     g_wait_fade_calls = 0u;
     g_wait_fade_max_t = 0.0f;
-    diag_reset(g_time_ms);
+    diag_reset(g_t_request_ms);
 }

 /* 空闲帧轻量分片预热扫描 sResource（完整扫遍所有 base_v01 实例，避免漏掉龙历院研究员实例） */
@@ -840,6 +897,7 @@ void town_cancel_queue(void) {
     g_await_bherna_bgm = 0u;
     g_t_trigger_ms = 0u;
     g_t_closed_ms = 0u;
+    g_pending_trigger_ms = g_pending_closed_ms = 0u;
     g_t_request_ms = 0u;
     g_t_unload_ms = 0u;
     diag_stop();
@@ -1159,10 +1217,10 @@ static void mbox_poll(const RmHostApi *api, uint32_t slot) {

     if (mb.trigger_seq != g_mbox_last_seq) {
         g_mbox_last_seq = mb.trigger_seq;
-        g_t_trigger_ms = g_time_ms;
-        g_t_closed_ms = 0u;
-        g_t_request_ms = 0u;
-        g_t_unload_ms = 0u;
+        /* Only an accepted request may replace the active timing window. */
+        if (!g_diag_running) g_diag_clock_error = 0;
+        g_pending_trigger_ms = dd_now_ms();
+        g_pending_closed_ms = 0u;
         api->guest_write_u32(api, g_mbox_addr + (uint32_t)offsetof(DdWorldmapMailbox, ack_seq), mb.trigger_seq);
         if (mb.worldmap_open != 0u) {
             if (RM_HOST_HAS_FIELD(api, guest_call) && api->guest_call) {
@@ -1173,7 +1231,7 @@ static void mbox_poll(const RmHostApi *api, uint32_t slot) {
             g_wait_map_frames = 0u;
             dlogf("[dundorma-v2] worldmap trigger seq=%u -> closing map first", mb.trigger_seq);
         } else {
-            g_t_closed_ms = g_time_ms;
+            g_pending_closed_ms = dd_now_ms();
             dlogf("[dundorma-v2] worldmap trigger seq=%u -> queue Dundorma", mb.trigger_seq);
             town_queue_from_map();
         }
@@ -1184,7 +1242,7 @@ static void mbox_poll(const RmHostApi *api, uint32_t slot) {
         if (mb.worldmap_open == 0u || g_wait_map_frames >= DD_WMAP_CLOSE_WAIT) {
             g_wait_map_close = 0;
             g_wait_map_frames = 0u;
-            g_t_closed_ms = g_time_ms;
+            g_pending_closed_ms = dd_now_ms();
             dlog("[dundorma-v2] worldmap closed -> queue Dundorma");
             town_queue_from_map();
         }
@@ -1194,12 +1252,28 @@ static void mbox_poll(const RmHostApi *api, uint32_t slot) {
 static void on_host_frame(const RmHostApi *api, void *user, const char *name, double dt) {
     (void)user; (void)name;
     g_frame++;
-    uint32_t dt_ms = (dt > 0.0 && dt < 60.0) ? (uint32_t)(dt * 1000.0 + 0.5) : 17u;
-    g_time_ms += dt_ms;
+    (void)dt;
     if (g_diag_running) {
+        uint64_t now = dd_now_ms();
+        uint32_t dt_ms = (uint32_t)(now - g_last_frame_ms);
+        g_last_frame_ms = now;
         g_diag_frames++;
         if (dt_ms > g_diag_max_dt_ms) g_diag_max_dt_ms = dt_ms;
     }
+    if (g_diag_running && !g_diag_clock_error) {
+        uint32_t elapsed = (uint32_t)(g_time_ms - g_t_request_ms);
+        if (elapsed >= 2000u && elapsed - g_diag_last_report >= 2000u &&
+            g_diag_last_report < 60000u) {
+            g_diag_last_report = elapsed;
+            const char *phase = g_diag_phase == DD_DIAG_LV ? "lv" :
+                                g_diag_phase == DD_DIAG_SC ? "sc" :
+                                g_diag_phase == DD_DIAG_EN ? "en" : "pre";
+            dlogf("[dundorma-v2] progress: req=%ums %s%u held=%ums fr=%u max_dt=%ums player_changed=%u",
+                  (unsigned)elapsed, phase, (unsigned)g_diag_sub,
+                  (unsigned)(g_time_ms - g_diag_mark_ms), (unsigned)g_diag_frames,
+                  (unsigned)g_diag_max_dt_ms, (unsigned)(g_t_unload_ms != 0));
+        }
+    }
     if (g_cooldown) g_cooldown--;

     int overlay_open = entry_menu_open();
@@ -1208,7 +1282,10 @@ static void on_host_frame(const RmHostApi *api, void *user, const char *name, do
         entry_frame(api, 0, overlay_open);
         return;
     }
-    if ((g_frame % DD_SLOT_REFRESH) == 1 || !g_cached_slot) {
+    /* A pending request already owns its slot. Keep querying the live
+     * location every frame. Resume HUD refresh even on a stuck request. */
+    int refresh_hud = !g_diag_running || g_diag_frames > 600u;
+    if (!g_cached_slot || (refresh_hud && (g_frame % DD_SLOT_REFRESH) == 1)) {
         uint32_t s = dd_slot(api);   /* 运行期动态查询，跨启动只认完整键 */
         if (s != g_cached_slot)
             dlogf("[dundorma-v2] slot -> %u (%s)", s, s ? DD_FULL_KEY : "unregistered");
@@ -1223,6 +1300,9 @@ static void on_host_frame(const RmHostApi *api, void *user, const char *name, do
     entry_frame(api, slot, overlay_open);
     consume_pending(api);                  /* 游戏线程消费一次，失败不重试 */

+    if (!g_wait_map_close && !g_wait_walkable && !g_hop_active)
+        g_pending_trigger_ms = g_pending_closed_ms = 0u;
+
     /* 加载途中反复核验全部 base_v01==7，并持续确保 gctrl+0x50 != 1 防止 sVillage 跳过东多尔玛 BGM */
     if (g_await_arrival) {
         if (g_base_v01_num > 0 && g_base_v01_patched) {
@@ -1286,20 +1366,23 @@ static void on_host_frame(const RmHostApi *api, void *user, const char *name, do
         }
     }

-    if (g_await_arrival && dd_here(api)) {
+    /* Share one live reply with the spawn gate, only in this frame.
+     * A failed location query alone is NOT a measured player unload. */
+    RmTownV1 arrival;
+    int have_location = g_await_arrival && current_location(api, &arrival) == 0;
+    if (g_diag_running && g_await_arrival && g_diag_frames) ++g_diag_queries;
+    if (have_location && is_dundorma(&arrival)) {
+        diag_switch(DD_DIAG_DONE, 0u);
         /* 保持 base_v01=7 直到离村，防止东多尔玛二次刷新或子区重载刷出贝鲁纳村民 */
         patch_npc_names(api, 1);
         g_in_dundorma = 1;
         dlog("[dundorma-v2] dd_here confirmed: arrived at " DD_FULL_KEY);
-        if (g_t_request_ms != 0u) {
-            diag_switch(DD_DIAG_DONE, 0u, g_time_ms);
+        if (g_diag_running) {
             diag_stop();
-            uint32_t t0 = g_t_trigger_ms ? g_t_trigger_ms : g_t_request_ms;
-            uint32_t tc = g_t_closed_ms ? g_t_closed_ms : t0;
-            uint32_t tu = g_t_unload_ms ? g_t_unload_ms : g_t_request_ms;
-            uint32_t total_ms = g_time_ms - t0;
-            uint32_t fade_ms = tu - g_t_request_ms;
-            uint32_t load_ms = g_time_ms - tu;
+            uint64_t t0 = g_t_trigger_ms ? g_t_trigger_ms : g_t_request_ms;
+            uint64_t tc = g_t_closed_ms ? g_t_closed_ms : t0;
+            uint32_t total_ms = (uint32_t)(g_diag_mark_ms - t0);
+            uint32_t req_ms = (uint32_t)(g_diag_mark_ms - g_t_request_ms);

             uint32_t lv_sum = 0u, lv_top = 0u;
             for (uint32_t i = 0u; i < 10u; ++i) {
@@ -1321,14 +1404,19 @@ static void on_host_frame(const RmHostApi *api, void *user, const char *name, do
                 if (g_diag_en_ms[i] > g_diag_en_ms[en_top]) en_top = i;
             }

-            dlogf("[dundorma-v2] timing: total=%ums (close=%ums walk=%ums fade=%ums load=%ums waitf=%u/%.1f)",
-                  (unsigned)total_ms,
-                  (unsigned)(tc - t0),
-                  (unsigned)(g_t_request_ms - tc),
-                  (unsigned)fade_ms,
-                  (unsigned)load_ms,
-                  (unsigned)g_wait_fade_calls,
-                  g_wait_fade_max_t);
+            char split[80];
+            if (g_t_unload_ms) {
+                snprintf(split, sizeof(split), "fade=%ums load=%ums split=player",
+                         (unsigned)(g_t_unload_ms - g_t_request_ms),
+                         (unsigned)(g_diag_mark_ms - g_t_unload_ms));
+            } else {
+                snprintf(split, sizeof(split), "fade=NA load=NA split=unobserved");
+            }
+            dlogf("[dundorma-v2] timing: total=%ums (close=%ums walk=%ums %s waitf=%u/%.1f) req=%ums from=%u q_after_request=%u clock=%s",
+                  (unsigned)total_ms, (unsigned)(tc - t0), (unsigned)(g_t_request_ms - tc),
+                  split, (unsigned)g_wait_fade_calls, g_wait_fade_max_t,
+                  (unsigned)req_ms, (unsigned)g_diag_from, (unsigned)g_diag_queries,
+                  g_diag_clock_error ? "invalid" : "mono");
             {
                 char sc_buf[192];
                 int pos = 0;
@@ -1348,7 +1436,7 @@ static void on_host_frame(const RmHostApi *api, void *user, const char *name, do
                       (unsigned)g_diag_frames,
                       (unsigned)g_diag_max_dt_ms);
             }
-            if (total_ms > 3000u && RM_HOST_HAS_FIELD(api, notify) && api->notify) {
+            if (!g_diag_clock_error && total_ms > 3000u && RM_HOST_HAS_FIELD(api, notify) && api->notify) {
                 char diag[192];
                 snprintf(diag, sizeof(diag),
                          "总%.1fs pre=%.1f lv=%.1f(%u) sc=%.1f(s%u:%.1f,s%u:%.1f) en=%.1f(%u) fr=%u max=%ums",
@@ -1436,19 +1524,18 @@ static void on_host_frame(const RmHostApi *api, void *user, const char *name, do
         uint32_t base = dd_game_base(api);
         uint32_t gctrl = 0u;
         uint8_t town = 0u, area = 0u;
-        uint32_t pl = read_player_ptr(api);
-        if (!g_spawn_saw_unload) {
-            RmTownV1 loc_tmp;
-            if (pl == 0u || pl != g_depart_pl_ptr || current_location(api, &loc_tmp) != 0) {
-                g_spawn_saw_unload = 1;
-                g_t_unload_ms = g_time_ms;
-            }
-        }
-        if ((g_spawn_saw_unload || g_in_dundorma) &&
+        int observed;
+        uint32_t pl = observe_player(api, &observed);
+        /* The cross-village spawn shortcut is not an unload timestamp. */
+        if (g_diag_running && observed && !g_t_unload_ms && g_depart_pl_ptr && pl != g_depart_pl_ptr)
+            g_t_unload_ms = dd_now_ms();
+        if (!g_spawn_saw_unload && (pl == 0u || pl != g_depart_pl_ptr ||
+            (g_await_arrival && !have_location)))
+            g_spawn_saw_unload = 1;
+        if (pl >= 0x08000000u && (g_spawn_saw_unload || g_in_dundorma) &&
             api->guest_read_u32(api, base + DD_OFF_GAME_PTR, &gctrl) == 0 && gctrl >= 0x10000u &&
             api->guest_read_bytes(api, gctrl + 0x4cu, &town, 1) == 0 && town == 1u &&
-            api->guest_read_bytes(api, gctrl + 0x4du, &area, 1) == 0 && area == 0u &&
-            pl >= 0x08000000u) {
+            api->guest_read_bytes(api, gctrl + 0x4du, &area, 1) == 0 && area == 0u) {
             float cur[3] = { 0.0f, 0.0f, 0.0f };
             if (api->guest_read_bytes(api, pl + DD_OFF_OBJ_POS, cur, 12) == 0) {
                 const float kSpawnX = -280.0f;
@@ -1509,6 +1596,7 @@ RM_NATIVE_EXPORT const char *rmod_last_error(void) { return ""; }
 int town_init(const RmHostApi *api) {
     if (!api || api->version < 17u) return -1;
     g_api = api;
+    dlog("[dundorma-v2] DD4-R1 monotonic timing, shared location query");
     dd_register(api);                     /* 失败仅降级，不算 mod 初始化失败 */
     api->event_add(api, "host.frame", 0, on_host_frame, NULL, &g_ev_handle);
     entry_init(api);                      /* 缺 rm_native_hud_add / 纹理时静默关闭 */
@@ -1588,9 +1676,11 @@ void town_shutdown(void) {
     g_spawn_applied = 0;
     g_await_bherna_bgm = 0u;
     g_quest_from_dd = 0;
-    g_time_ms = 0u;
+    g_time_ms = g_last_frame_ms = 0u;
+    g_diag_clock_error = 0;
     g_t_trigger_ms = 0u;
     g_t_closed_ms = 0u;
+    g_pending_trigger_ms = g_pending_closed_ms = 0u;
     g_t_request_ms = 0u;
     g_t_unload_ms = 0u;
     g_wait_fade_calls = 0u;
diff --git a/src/mock_test.c b/src/mock_test.c
index db323fa..5b26e00 100644
--- a/src/mock_test.c
+++ b/src/mock_test.c
@@ -8,6 +8,8 @@
 #include <math.h>
 #ifdef _WIN32
 #include <windows.h>
+#else
+#include <dlfcn.h>
 #endif
 #include "mod_native.h"
 #include "mod_native_content.h"
@@ -17,6 +19,15 @@
 #include "dundorma_mbox.h"

 static int g_checks, g_failed;
+uint64_t dd_test_ms = 1000;
+static RmEventFn saved_frame;
+static unsigned q_live, q_list, scans, progress_count;
+static int player_absent, unreadable;
+static char timing_log[320], profile_log[320];
+static void mock_step(const RmHostApi *api, unsigned elapsed, double engine_step) {
+    dd_test_ms += elapsed;
+    saved_frame(api, NULL, "host.frame", engine_step);
+}
 #define CHECK(cond, name) do { \
     g_checks++; \
     if (cond) printf("CHECK ok  : %s\n", name); \
@@ -143,6 +154,7 @@ RM_NATIVE_EXPORT int rm_native_town_query_v1(const RmHostApi *api, uint32_t inde
     out->size = (uint32_t)sizeof(*out);
     out->version = 1;
     if (index == 0) {
+        q_live++;
         if (mock_query0_fail) return -1;
         if (mock_at_dundorma) {
             out->slot = 3; out->area = 0; out->generation = 7;
@@ -154,6 +166,7 @@ RM_NATIVE_EXPORT int rm_native_town_query_v1(const RmHostApi *api, uint32_t inde
         }
         return 0;
     }
+    q_list++;
     if (index == 1) {
         out->slot = 3;
         strcpy(out->key, DD_FULL_KEY);
@@ -288,6 +301,9 @@ static int mock_asset_read(const RmHostApi *api, const char *path, void **out, i
 }
 static void mock_log(const RmHostApi *api, int level, const char *msg) {
     (void)api; (void)level;
+    if (strstr(msg, "timing:")) snprintf(timing_log, sizeof(timing_log), "%s", msg);
+    if (strstr(msg, "prof:")) snprintf(profile_log, sizeof(profile_log), "%s", msg);
+    if (strstr(msg, "progress:")) progress_count++;
     if (log_count < 32) snprintf(log_lines[log_count++], 200, "%s", msg);
 }
 static void mock_notify(const RmHostApi *api, const char *title, const char *msg) {
@@ -298,6 +314,7 @@ static void mock_notify(const RmHostApi *api, const char *title, const char *msg
 static int mock_event_add(const RmHostApi *api, const char *name, int prio, RmEventFn fn,
                           void *user, int *out_handle) {
     (void)api; (void)prio; (void)fn; (void)user;
+    saved_frame = fn;
     events++;
     if (strcmp(name, "host.frame") != 0) return -1;
     if (out_handle) *out_handle = 1;
@@ -369,7 +386,7 @@ static int mock_guest_read_u32(const RmHostApi *api, uint32_t addr, uint32_t *ou
     if (addr == MOCK_BASE_V01_OBJ2 + 0x64u) { *out = (uint32_t)mock_base_v01_cnt2; return 0; }
     if (addr == MOCK_GAME_OBJ + 28u)        { *out = mock_game_mode; return 0; }
     if (addr == MOCK_GAME_OBJ + 0x30u)      { *out = 0u; return 0; }
-    if (addr == MOCK_SPLAYER_OBJ + 0x1Cu)   { *out = MOCK_PLAYER_OBJ; return 0; }
+    if (addr == MOCK_SPLAYER_OBJ + 0x1Cu)   { if (unreadable) return -1; *out = player_absent ? 0u : MOCK_PLAYER_OBJ; return 0; }
     if (addr == MOCK_NPC_OBJ + 0x16C0u)     { *out = mock_npc_id_test; return 0; }
     if (addr == MOCK_LOBBY_OBJ + 920u)      { *out = mock_lobby_pending; return 0; }
     if (addr == MOCK_SEL_OBJ + 0xD68u)      { *out = mock_sel_d68; return 0; }
@@ -386,6 +403,7 @@ static int mock_guest_read_bytes(const RmHostApi *api, uint32_t addr, void *out,
     if (mock_guest_world_on) {
         if (addr >= MOCK_SRES_OBJ + 0x40u && addr < MOCK_SRES_OBJ + 0x33CF0u) {
             memset(out, 0, (size_t)len);
+            scans++;
             if (addr == MOCK_SRES_OBJ + 0x40u && len >= 8) {
                 uint32_t p1 = MOCK_BASE_V01_OBJ;
                 uint32_t p2 = MOCK_BASE_V01_OBJ2;
@@ -743,7 +761,11 @@ int main(void) {
     RmHostApi broken;
     fill_api(&broken);
     broken.asset_read = (int (*)(const RmHostApi *, const char *, void **, int *))
+#ifdef _WIN32
         GetProcAddress(GetModuleHandleA("kernel32.dll"), "GetModuleHandleA");
+#else
+        dlsym(RTLD_DEFAULT, "fopen");
+#endif
     int actions_before = setting_actions;
     CHECK(town_init(&broken) == 0, "31 mod still loads when town exports missing");
     CHECK(dd_api_ready() == 0 && dd_api_missing() != NULL && entry_ready() == 0,
@@ -1219,28 +1241,28 @@ int main(void) {
     CHECK(mock_leave_obs_hook_fn != NULL && mock_scene_obs_hook_fn != NULL && mock_vload_obs_hook_fn != NULL,
           "71a load profiler observer hooks installed");
     town_queue(DD_DEST_TOWN);
-    town_frame(&api); /* 触发 arm_dundorma_spawn -> diag_reset */
+    mock_step(&api, 17u, 1.0); /* 触发 arm_dundorma_spawn -> diag_reset */
     /* 模拟 f_8bd720 substate 4 运行 3 帧 */
     mock_dist_args[0] = MOCK_AREA_OBJ;
     mock_area_leave_w4 = (4u << 8);
     mock_leave_obs_hook_fn(NULL, &api, NULL);
-    for (int i = 0; i < 3; ++i) town_frame(&api);
+    for (int i = 0; i < 3; ++i) mock_step(&api, 17u, 1.0);
     /* 模拟 f_20fc1c state 1 运行 5 帧 */
     mock_dist_args[0] = MOCK_SCENE_OBJ;
     mock_scene_st = 1u;
     mock_scene_obs_hook_fn(NULL, &api, NULL);
-    for (int i = 0; i < 5; ++i) town_frame(&api);
+    for (int i = 0; i < 5; ++i) mock_step(&api, 17u, 1.0);
     /* 模拟 f_20fc1c state 4 运行 200 帧 (200 * 17ms = 3400ms > 3000ms) */
     mock_scene_st = 4u;
     mock_scene_obs_hook_fn(NULL, &api, NULL);
-    for (int i = 0; i < 200; ++i) town_frame(&api);
+    for (int i = 0; i < 200; ++i) mock_step(&api, 17u, 1.0);
     /* 模拟 f_8bce00 state 2 运行 2 帧 */
     mock_dist_args[0] = MOCK_AREA_OBJ;
     mock_area_load_st = 2u;
     mock_vload_obs_hook_fn(NULL, &api, NULL);
-    for (int i = 0; i < 2; ++i) town_frame(&api);
+    for (int i = 0; i < 2; ++i) mock_step(&api, 17u, 1.0);
     mock_at_dundorma = 1;
-    town_frame(&api); /* 抵达并弹出诊断 toast */
+    mock_step(&api, 17u, 1.0); /* 抵达并弹出诊断 toast */
     CHECK(strstr(mock_last_notify_msg, "sc=") != NULL &&
           strstr(mock_last_notify_msg, "s4:") != NULL &&
           strstr(mock_last_notify_msg, "lv=") != NULL &&
@@ -1249,6 +1271,86 @@ int main(void) {

     town_shutdown();

+    /* Same world-map mailbox and registered host.frame as production.
+     * The load window is 39 steps at 60 Hz, then a genuine long stall.
+     * Neither input changes the number of times the request is sent. */
+    for (int v = 1; v <= 3; ++v) {
+        town_shutdown();
+        mock_cur_retail = v; mock_game_town = (uint8_t)v;
+        mock_at_dundorma = mock_query0_fail = player_absent = 0;
+        mock_mbox_present = mock_guest_world_on = 1;
+        mock_game_mode = 2; mock_lobby_pending = 0; mock_game_area = 0;
+        mock_base_v01_cnt = mock_base_v01_cnt2 = 32;
+        memset(&mock_mbox, 0, sizeof mock_mbox);
+        memcpy(mock_mbox.magic, DD_MBOX_MAGIC, DD_MBOX_MAGIC_LEN);
+        mock_mbox.version = DD_MBOX_VERSION;
+        mock_last_notify_msg[0] = timing_log[0] = profile_log[0] = 0;
+        progress_count = 0;
+        town_init(&api);
+        for (int j=0; j<115; ++j) {
+            mock_mbox.heartbeat++;
+            mock_step(&api, 17, 1.0);
+        }
+        int prev_requests = request_calls;
+        mock_mbox.worldmap_open = 1;
+        ++mock_mbox.trigger_seq;
+        mock_step(&api, 16, 1.0);
+        mock_mbox.worldmap_open = 0;
+        mock_step(&api, 17, 1.0);
+        q_live = q_list = scans = 0;
+        for (unsigned j=1; j<=39; j++) {
+            unreadable = (v==2 && j==3);
+            if (j==6 && v!=1) { player_absent = 1; mock_query0_fail = 1; }
+            if (j==7) {
+                mock_dist_args[0] = MOCK_SCENE_OBJ;
+                mock_scene_st = 4;
+                mock_scene_obs_hook_fn(NULL, &api, NULL);
+            }
+            if (j==39) {
+                mock_query0_fail = player_absent = 0;
+                mock_game_town = 1;
+                mock_at_dundorma = 1;
+            }
+            unsigned delta = (j*1000u)/60u - ((j-1u)*1000u)/60u;
+            if (j==22 && v==3) delta += 38350u;
+            mock_step(&api, delta, 1.0);
+        }
+        printf("CASE from=%d live=%u list=%u scans=%u progress=%u %s %s\n",
+               v, q_live, q_list, scans, progress_count, timing_log, profile_log);
+        CHECK(request_calls == prev_requests + 1 && req_slot == 3 && req_retail == 0, "72 single direct request");
+        CHECK(q_live == 39 && q_list == 0, "73 once per frame, no catalogue refresh in transit");
+        CHECK(strstr(timing_log, v==3 ? "total=39017ms" : "total=667ms") &&
+              strstr(timing_log, v==3 ? "req=39000ms" : "req=650ms"), "74 clock and menu time");
+        CHECK(strstr(timing_log, v==1 ? "fade=NA load=NA" :
+                     (v==2 ? "fade=100ms load=550ms" : "fade=100ms load=38900ms")), "75 independent unload observation");
+        CHECK(v==3 ? (mock_last_notify_msg[0]!=0 && progress_count==1 &&
+              strstr(profile_log, "s4:38900") && strstr(profile_log, "max_dt=38366ms")) :
+              (mock_last_notify_msg[0]==0 && progress_count==0), "76 distinguish real stalls from 39 ticks");
+    }
+    town_shutdown();
+
+    /* Frame time vs real time at 30 FPS; callbacks continue normally. */
+    mock_mbox_present = mock_at_dundorma = mock_query0_fail = 0;
+    mock_cur_retail = 2; mock_game_town = 2; mock_lobby_pending = 0;
+    player_absent = 0; progress_count = 0;
+    timing_log[0] = profile_log[0] = mock_last_notify_msg[0] = 0;
+    dd_test_ms = 4294967000ull;
+    town_init(&api);
+    town_queue(DD_DEST_TOWN);
+    mock_step(&api, 0, 2.0);
+    mock_query0_fail = 1;
+    for (unsigned j=1; j<=1170; ++j) {
+        if (j==1170) {
+            mock_query0_fail = 0; mock_game_town = mock_at_dundorma = 1;
+        }
+        mock_step(&api, j*1000/30 - (j-1)*1000/30, 2.0);
+    }
+    printf("LONG: %s %s progress=%u\n", timing_log, profile_log, progress_count);
+    CHECK(strstr(timing_log, "total=39000ms") && strstr(profile_log,"fr=1170")
+          && strstr(profile_log,"max_dt=34ms"), "77 real 39 s with normal 30 FPS across 32-bit wrap");
+    CHECK(strstr(timing_log,"split=unobserved") && progress_count==19 && mock_last_notify_msg[0],
+          "78 failed location polls do not invent an unload; rate-limited progress");
+    town_shutdown();
     mock_guest_world_on = 0;
     mock_mbox_present = 0;

diff --git a/dd4/clock_smoke.c b/dd4/clock_smoke.c
new file mode 100644
--- /dev/null
+++ b/dd4/clock_smoke.c
@@ -0,0 +1,36 @@
+/* Linux integration smoke test. No DD_TEST_CLOCK: invoke the actual registered
+ * host.frame callback with a real delay and deliberately unrelated engine dt. */
+#include <time.h>
+#define main dd_test_suite
+#include "mock_test.c"
+#undef main
+extern int rmod_init(const RmHostApi *);
+extern void rmod_shutdown(void);
+static unsigned long long elapsed_ms(void) {
+    struct timespec ts;
+    if (clock_gettime(CLOCK_MONOTONIC, &ts)) return 0;
+    return (unsigned long long)ts.tv_sec*1000u + ts.tv_nsec/1000000u;
+}
+int main(void) {
+    RmHostApi api; fill_api(&api);
+    mock_mbox_present = mock_guest_world_on = 1;
+    memcpy(mock_mbox.magic, DD_MBOX_MAGIC, DD_MBOX_MAGIC_LEN);
+    mock_mbox.version = DD_MBOX_VERSION;
+    mock_cur_retail = mock_game_town = 2;
+    if (rmod_init(&api) || !saved_frame) return 1;
+    for (int j=0; j<15; ++j) { mock_mbox.heartbeat++; saved_frame(&api, NULL, "host.frame", 1.0); }
+    ++mock_mbox.trigger_seq;
+    unsigned long long start = elapsed_ms();
+    saved_frame(&api, NULL, "host.frame", 1.0);
+    struct timespec ts = {0, 120000000};
+    if (nanosleep(&ts,NULL)) return 2;
+    mock_at_dundorma = mock_game_town = 1;
+    saved_frame(&api, NULL, "host.frame", 39.0);
+    unsigned elapsed = (unsigned)(elapsed_ms() - start), received = 0;
+    rmod_shutdown();
+    printf("elapsed=%ums %s\n",elapsed,timing_log);
+    return request_calls!=1 || !strstr(timing_log,"clock=mono") ||
+        sscanf(timing_log,"[dundorma-v2] timing: total=%ums",&received)!=1 ||
+        received < 115u || received > elapsed + 2u || received+5u < elapsed ||
+        mock_last_notify_msg[0] != 0;
+}
diff --git a/dd4/test.sh b/dd4/test.sh
new file mode 100644
--- /dev/null
+++ b/dd4/test.sh
@@ -0,0 +1,10 @@
+#!/bin/sh
+set -eu
+: "${RELINK_RUNTIME:?Set RELINK_RUNTIME to the Relink runtime directory (76d24a67)}"
+src=${1:-src}
+here=$(dirname "$0")
+CC=${CC:-cc}
+"$CC" -std=c11 -O2 -D_GNU_SOURCE -DDD_TEST_CLOCK -I"$RELINK_RUNTIME" -rdynamic "$src/dundorma_entry.c" "$src/dundorma_town.c" "$src/mock_test.c" -ldl -lm -o ./dd4_mock
+./dd4_mock
+"$CC" -std=c11 -O2 -D_GNU_SOURCE -I"$RELINK_RUNTIME" -I"$src" -rdynamic "$src/dundorma_entry.c" "$src/dundorma_town.c" "$here/clock_smoke.c" -ldl -lm -o ./dd4_smoke
+./dd4_smoke
diff --git a/dd4/build.sh b/dd4/build.sh
new file mode 100644
--- /dev/null
+++ b/dd4/build.sh
@@ -0,0 +1,9 @@
+#!/bin/sh
+set -eu
+: "${ANDROID_NDK_HOME:?Set ANDROID_NDK_HOME (r27d)}"
+: "${RELINK_RUNTIME:?Set RELINK_RUNTIME to the Relink runtime directory (76d24a67)}"
+BIN="$ANDROID_NDK_HOME/toolchains/llvm/prebuilt/linux-x86_64/bin"
+src=${1:-src}
+out=${2:-libdundorma_relink.so}
+"$BIN/aarch64-linux-android28-clang" -shared -O2 -std=c11 -Wall -Wextra -fPIC -fvisibility=hidden -mno-outline-atomics -fstack-protector-strong -I"$RELINK_RUNTIME" -Wl,-z,relro,-z,now,-z,noexecstack,-z,max-page-size=16384,--no-undefined,--hash-style=gnu,--build-id=sha1,-soname,libdundorma_relink.so -o "$out" "$src/dundorma_town.c" "$src/dundorma_entry.c" -ldl -lc
+"$BIN/llvm-strip" --strip-unneeded "$out"
```

</details>
