# TASK-0005 · 东多尔玛接入 Relink 自定义村庄

**交接状态为 DEFERRED。** 本仓库保存项目记录。以下是给原作者的接入代码及验收步骤，未修改 `phase94` 运行包。上游 [Relink PR #79](https://github.com/MHRelink/MHGUXX-Relink/pull/79) 在 Windows 上验证的是 Azure Terrace。东多尔玛的场景、NPC 和设施仍待原工程验证。

This is an integration handoff for the v9.4 maintainer. The public tracker contains no phase94 implementation or converted assets. The upstream demo exercised Azure Terrace. All Dundorma-specific tests below remain pending.

## 地点与资源归属

GU 1.4.0 的贝鲁纳村为 `1/0`，自宅为 `1/1`，随从广场为 `5/0`，对应 `aVillage05`。MH4U 的 `v05a00` 仅标识来源。使用 `carrier=1` 复用场景类，依靠完整键 `dundorma-relink/dundorma` 区分地点。原版地点 5 和任务地图编号均不分配给东多尔玛，也不向存档写入临时槽号。

在 `phase94/build_dundorma_v94_assets.py` 及 `build_v940_release.py` 中，按旧拦截器实际匹配的文件核对下表。目标根目录为 `mods/<资源包名>/romfs/nativeNX/arc/rtown/dundorma-relink/dundorma/`。写入转换后的完整 GU ARC，保留包内资源引用。若旧版只保留分片，按数字顺序无缺号重组。先核对实际用途和内容，再映射文件名。

| 原版请求 | 旧工程候选输入 | 私有目标 |
| --- | --- | --- |
| `village/v01/v01.arc` | 核对 `dundorma_cam.arc` 是否承载完整村庄主包，若只是相机数据须先合入主包 | `v.arc` |
| `village/v01/a00.arc` | `dundorma_town.arc` 合并室外场景 | `a00.arc` |
| `npc/v01.arc` | `dundorma_npc.arc`，仅在 NPC 表生命周期已处理后开启 | `npc.arc` |

清除**本项目**输出中旧的全局 `village/v01`、`npc/v01.arc` 覆盖，并从 `phase94/src/dundorma_relink.c` 移除相应四处文件拦截及旧分片读写路径。保留其他 MOD 的文件。禁用旧版再启用接入版，不能让两套路由同时生效。不要重定向公用包、全局音乐、`v05` 或自宅。资源目录与同名 Runtime Mod 必须一起启用。

## 可移植的 C11 接口示例

使用 [#79 的头文件](https://github.com/MHRelink/MHGUXX-Relink/blob/76d24a67/runtime/mod_native_content.h)及[示例](https://github.com/MHRelink/MHGUXX-Relink/tree/76d24a67/sdk/runtime-mod/examples/town)。保持原 `mod.ini` 的 `id = dundorma-relink`。把以下代码并入单个编译单元，保存一个静态 `DdTowns` 实例。在原有 `rmod_init` 内只登记一次。若已有内容批次，可以把 `towns` 合并到该批次，避免重复提交。

```c
#ifndef _GNU_SOURCE
#define _GNU_SOURCE
#endif
#include <string.h>
#include "mod_native.h"
#include "mod_native_content.h"
#include "mod_native_lookup.h"

typedef struct {
    RmNativeTownQueryV1 query;
    RmNativeTownRequestV1 request;
} DdTowns;

static inline int dd_register(DdTowns *t, const RmHostApi *api) {
    static const char json[] =
        "{\"towns\":[{\"key\":\"dundorma\",\"name\":\"Dundorma\","
        "\"carrier\":1}]}";
    *t = (DdTowns){0};
    RmNativeRegisterContentFn submit = (RmNativeRegisterContentFn)
        rm_native_lookup(api, "rm_native_register_content_v1");
    RmNativeTownQueryV1 query = (RmNativeTownQueryV1)
        rm_native_lookup(api, "rm_native_town_query_v1");
    RmNativeTownRequestV1 travel = (RmNativeTownRequestV1)
        rm_native_lookup(api, "rm_native_town_request_v1");
    if (!submit || !query || !travel || submit(api, json, sizeof json - 1))
        return -1;
    *t = (DdTowns){query, travel};
    return 0;  // queued, host validation still pending
}

static inline uint32_t dd_slot(const DdTowns *t, const RmHostApi *api) {
    RmTownV1 row = {.size = sizeof row};
    if (t->query)
        for (uint32_t i = 1; !t->query(api, i, &row); ++i)
            if (!strcmp(row.key, "dundorma-relink/dundorma")) return row.slot;
    return 0;
}

enum DdDestination { DD_TOWN, DD_BHERNA = 1, DD_RANCH = 5 };

// 1 = at the requested outdoor destination, 0 = elsewhere, -1 = unavailable
static inline int dd_arrived(const DdTowns *t, const RmHostApi *api, enum DdDestination to) {
    RmTownV1 row = {.size = sizeof row};
    if (!t->query || t->query(api, 0, &row)) return -1;
    if (row.area != 0) return 0;
    if (to == DD_TOWN)
        return row.slot != 0 && !strcmp(row.key, "dundorma-relink/dundorma");
    return (to == DD_BHERNA || to == DD_RANCH) &&
           row.slot == 0 && row.retail == (uint32_t)to;
}

static inline int dd_travel(const DdTowns *t, const RmHostApi *api, enum DdDestination to) {
    if (!t->request) return -1;
    if (to == DD_TOWN) {
        uint32_t slot = dd_slot(t, api);
        return slot ? t->request(api, slot, 0) : -1;
    }
    if ((to != DD_BHERNA && to != DD_RANCH) || dd_arrived(t, api, DD_TOWN) != 1) return -1;
    return t->request(api, 0, (uint32_t)to);
}
```

1. 任一导出缺失或登记失败时关闭村庄功能，提示用户检查宿主和资源包。ABI v17 本身不能保证存在这两个导出。等内容队列处理完，`dd_slot` 非零时才显示入口。枚举放在需要时，不能把槽号写死为 1。
2. 将原有 HUD 卡片、F9 和触控动作排队，关闭世界地图后在游戏线程消费一次。`DD_TOWN` 前往东多尔玛，`DD_BHERNA` 和 `DD_RANCH` 从东多尔玛返回。请求返回 0 只代表排队成功。失败或取消时尊重原版命令，不要逐帧重试。加载后在游戏线程用 `dd_arrived(t, api, to) == 1` 确认到达，to 使用本次请求的目标。返回原版时须同时匹配零槽、目标地点和室外区域，避免误认其他村庄或自宅。查询返回 -1 时禁止以真值判断。
3. **七人 NPC 表仍需原作者处理。** `npc:true` 只选择对应资源包，不能自动设置 `base_v01` 数量或 `NpcName_chS`。示例默认省略 `npc`，先用原版 NPC 表验收空载场景。完成下述切换和恢复逻辑并备齐私有 `npc.arc` 后，才在村庄对象中加入 `"npc":true`。完整接入时，须在 NPC 构建前按已提交目的地配置，在离开、失败和卸载时恢复本模块原值。当前位置查询只覆盖可行走阶段，不足以承担加载前切换。若原有准备时机无法区分目的地，需先补上游生命周期接口，不能提前全局改表。
4. 相机、BGM、设施与交互同样需要区分地点。仅凭 `retail == 1` 无法判断是否在东多尔玛。任务出发与返回、独立原生场景类及多人同步另行验证。

## 交给原作者的验收表

| 关联项 | 在隔离存档上执行 | 通过条件 | 状态 |
| --- | --- | --- | --- |
| TASK-0005 / BUG-0014 | 贝鲁纳 → 东多尔玛 → 随从广场 → 东多尔玛 → 贝鲁纳 | 两方向均可移动。记录完整键、场景提交及 ARC 路径。仅东多尔玛命中私有资源 | 未测 |
| TASK-0031 / BUG-0019 | 东多尔玛从原版世界地图选择①，再打开地图 | ①可返回，回到真正的贝鲁纳后置灰。原版自宅仍可进出 | 未测 |
| D01 / D03 / D08 | 交替进入两个地点，进自宅，再退出重载 | 贝鲁纳恢复原版 NPC、相机、音乐和设施。东多尔玛七人、碰撞及交互正确 | 未测 |
| D12 | 缺主包、缺室外包、缺已声明的 NPC 包、旧宿主、禁用、交换加载顺序 | 不误入其他槽，保留原版地点及存档。无全局拦截回退 | 未测 |
| D01 / D12 | 已接任务、菜单取消、已有移动指令、联机 | 不抢占原版出发与移动，不残留私有资源 | 未测 |

更新任务状态时分别记录 Windows 与 Android 的实测范围。保留 `phase182` 历史事实，将当时的空槽推断视为已更正。
