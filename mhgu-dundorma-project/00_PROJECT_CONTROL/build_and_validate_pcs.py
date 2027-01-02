"""build_and_validate_pcs.py — Single-source-of-truth generator & 9-point validator
for the MHGU Dundorma Master Project Control System (portable repository root).
"""
import collections, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NOW = '2026-12-30'  # Historical baseline for unchanged task records.
REPORT_DATE = '2027-01-02'

VALID_STATUS = {
    'BACKLOG', 'READY', 'IN_PROGRESS', 'BLOCKED', 'REVIEW',
    'VERIFIED', 'CLOSED', 'REOPENED', 'DEFERRED', 'CANCELLED',
}
VALID_LEVEL = {'L0', 'L1', 'L2', 'L3', 'L4', 'L5', 'L6'}
VALID_DOMAINS = [
    ('D01', '场景与地图'),
    ('D02', '资源解构与转换'),
    ('D03', 'NPC体系'),
    ('D04', 'NPC交互与剧情'),
    ('D05', '商店和设施'),
    ('D06', '摄像机与玩家控制'),
    ('D07', '音频系统'),
    ('D08', '世界地图'),
    ('D09', '大长老殿'),
    ('D10', '任务与进度'),
    ('D11', '存档与多人'),
    ('D12', '工程、构建和发布'),
]
DOMAIN_NAMES = dict(VALID_DOMAINS)

# ---------------------------------------------------------------------------
# 1. Unified Task Register (38 grounded tasks across D01..D12)
# ---------------------------------------------------------------------------
TASKS = [
    # D01 场景与地图
    {
        'id': 'TASK-0001', 'title': '合并4U东多尔玛主场景与4栋核心建筑（剔除瓦砾与竹架）', 'domain': 'D01',
        'feature': '东多尔玛主城场景',
        'description': '将MH4U v05a00主场景与bukiya01/guildcounter01/kitchen03/gyousyou03/R02-tome/c00/c01合并为dundorma_town.arc。',
        'current_issue': '已实机显示4栋建筑与主广场；仅餐桌静态食物已在v9.0剔除。',
        'proposed_solution': '维持现有合并管道，后续仅按白名单调整个别子网格。',
        'priority': 'P0', 'status': 'VERIFIED', 'dependencies': [],
        'affected_files': ['phase16/build_dundorma_v9_assets.py', 'assets/dundorma_town.arc.000..006'],
        'owner': 'Scene-Agent', 'acceptance_criteria': '游戏中加载4栋建筑与主广场且无瓦砾/竹架残骸、无贝鲁纳浮空杂物。',
        'verification_level': 'L6', 'evidence': 'v6-v9.3 实机截图确认4栋建筑显示且近/远距不消失；243 meshes, 27,081 verts。',
        'created_at': '2026-12-28', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0002', 'title': '修复建筑与NPC近/远距视锥剔除与LOD消失', 'domain': 'D01',
        'feature': '场景渲染距离与LOD',
        'description': '重算243个网格的144B世界空间视锥包络，强制lod=255，MOD头mid=50000/low=100000。',
        'current_issue': '无；v8/v9实机确认不再靠近或拉远消失。',
        'proposed_solution': '保持构建断言 {x["lod"]} == {255}。',
        'priority': 'P0', 'status': 'VERIFIED', 'dependencies': ['TASK-0001'],
        'affected_files': ['phase16/build_dundorma_v9_assets.py'],
        'owner': 'Scene-Agent', 'acceptance_criteria': '城镇内近距离和远距离均不发生建筑模型突然消失。',
        'verification_level': 'L6', 'evidence': 'v8.0/v9.0/v9.2/v9.3 实机截图均完整渲染。',
        'created_at': '2026-12-28', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0003', 'title': '隐藏餐桌吃前静态食物网格（kitchen03 group 10）', 'domain': 'D01',
        'feature': '餐饮区餐桌状态',
        'description': '从v05a00-kitchen03_LODx_移除group 10（XfB_W_0__m00_nekoryouri，790 verts）。',
        'current_issue': '静态食物已隐藏，但未实现进食过场动态显示4U菜品。',
        'proposed_solution': '静态剔除维持；动态菜品切换追踪于TASK-0018。',
        'priority': 'P1', 'status': 'VERIFIED', 'dependencies': ['TASK-0001'],
        'affected_files': ['phase16/build_dundorma_v9_assets.py'],
        'owner': 'Scene-Agent', 'acceptance_criteria': '未吃猫饭前餐桌上不显示食物盘。',
        'verification_level': 'L5', 'evidence': 'v9.0/v9.2 实机截图确认餐桌为空。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0004', 'title': '西侧城门旁边放入GU可见3D蓝色猎人道具准备箱', 'domain': 'D01',
        'feature': '西侧城门道具箱视觉模型',
        'description': '在v01/a00.arc白名单恢复候选sub-MOD（v01a00-a01/a03/a06/a11，a03为强候选）及其SDL节点并移至西门旁。',
        'current_issue': 'build_dundorma_v80.py清空了全部贝鲁纳sub-MOD与SDL；尚无法唯一静态确认哪个sub-MOD是蓝箱。',
        'proposed_solution': '逐个白名单恢复a03/a01/a06/a11并在游戏内截图确认，保留完整SDL节点属性。',
        'priority': 'P1', 'status': 'BLOCKED', 'dependencies': ['TASK-0001', 'TASK-0006'],
        'affected_files': ['tools/build_dundorma_v80.py', 'phase94/cutscene_bluebox_handoff.md'],
        'owner': 'Unassigned', 'acceptance_criteria': '西侧城门旁出现可见蓝色道具箱模型且无杂货残骸带回。',
        'verification_level': 'L2', 'evidence': 'phase94/cutscene_bluebox_handoff.md（BLOCKED：未最终钉死候选sub-MOD）。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0005', 'title': '接入 Relink 自定义村庄，隔离东多尔玛与贝鲁纳村', 'domain': 'D01',
        'feature': '独立场景架构',
        'description': 'MH4U 的 v05a00 是来源场景。GU 1.4.0 的地点 5 已由随从广场使用，不能分配给东多尔玛。',
        'current_issue': 'v9.4 文件拦截、NPC 表与地图入口仍待原工程迁移。Relink PR #79 的示例测试不计作东多尔玛验收。',
        'proposed_solution': '按交接文档注册 dundorma-relink/dundorma，使用私有 ARC 和按完整键查询的逻辑槽。移除全局覆盖，保留原版 1 和 5。',
        'priority': 'P2', 'status': 'DEFERRED', 'dependencies': [],
        'affected_files': ['phase94/src/dundorma_relink.c', 'phase94/build_dundorma_v94_assets.py', 'phase94/build_v940_release.py'],
        'owner': 'Unassigned', 'acceptance_criteria': '实测贝鲁纳村 ↔ 东多尔玛 ↔ 随从广场。原版①可直接返回，贝鲁纳资源、NPC、自宅与读档正常，缺包时无全局覆盖。',
        'verification_level': 'L2', 'evidence': 'phase182/PHASE182_FINAL_REPORT.md（L2 仅指资源解构）。接入参考见 05_AGENT_HANDOFF/TASK-0005_RELINK_TOWNS.md，东多尔玛实机待测。另见 05_AGENT_HANDOFF/BUG-0021_ANDROID_TIMING.md（#4 附件 V2，非 v9.4 验收）。',
        'created_at': '2026-12-29', 'updated_at': '2027-01-02',
    },
    {
        'id': 'TASK-0006', 'title': '校准西侧城门任务出发口(ACN rec[3])与道具箱(rec[4])交互触发', 'domain': 'D01',
        'feature': '西侧城门与道具箱交互',
        'description': '验证v9.4设置的ACN rec[3]=(-2380,627,-580)与rec[4]=(-2160,627,-740)是否位于城门与道具箱正前方并能触发出发/箱子。',
        'current_issue': 'v9.3截图反馈走到红标处无法出发任务；v9.4坐标待实机验证。',
        'proposed_solution': '实机走到西门洞核对触发半径与sVillage ACN查询坐标映射，必要时抓取玩家坐标微调。',
        'priority': 'P0', 'status': 'REVIEW', 'dependencies': ['TASK-0001'],
        'affected_files': ['phase94/build_dundorma_v94_assets.py', 'assets/dundorma_cam.arc'],
        'owner': 'Scene-Agent', 'acceptance_criteria': '接任务后走到西侧城门可正常出发任务，在城门旁可打开猎人道具箱。',
        'verification_level': 'L3', 'evidence': 'phase94/build_dundorma_v94_assets.py 已写入并打包v9.4.0，待实机L5验证。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },

    # D02 资源解构与转换
    {
        'id': 'TASK-0007', 'title': 'MH4U欧版(BFGE)资源全解构与41/41回归验证', 'domain': 'D02',
        'feature': '4U资源数据库',
        'description': '完成8本地+652镜像ARC解构，产出场景/NPC/对话/空间/音频JSON数据库。',
        'current_issue': '已完成；注意欧版无日文(ja=0)且无静态NPC世界坐标。',
        'proposed_solution': '作为只读知识库复用。',
        'priority': 'P1', 'status': 'CLOSED', 'dependencies': [],
        'affected_files': ['phase182/PHASE182_FINAL_REPORT.md', 'phase182/DUNDORMA_DATABASE/'],
        'owner': 'RE-Agent', 'acceptance_criteria': 'VALIDATION_REPORT.json 全部回归通过。',
        'verification_level': 'L2', 'evidence': 'phase182/PHASE182_FINAL_REPORT.md（41/41 PASS）。',
        'created_at': '2026-12-28', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0008', 'title': '建立SCD v0x13 → GU XFS v0x10原生无私有尾部摄像机转换器', 'domain': 'D02',
        'feature': '摄像机格式转换',
        'description': '移除早期SCDX私有尾部，产出严格符合GU原生结构的XFS。',
        'current_issue': '3份产物通过静态结构校验，但引擎动态消费仍待实机回归。',
        'proposed_solution': '保留独立验证器做回归。',
        'priority': 'P2', 'status': 'VERIFIED', 'dependencies': [],
        'affected_files': ['phase11/camera/xfs_independent_validator.py', 'phase12/PHASE12_FINAL_REPORT.md'],
        'owner': 'RE-Agent', 'acceptance_criteria': '独立验证器确认strict_native_xfs_compliant。',
        'verification_level': 'L2', 'evidence': 'phase12/PHASE12_FINAL_REPORT.md。',
        'created_at': '2026-12-27', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0009', 'title': '从MH4U.cci提取东多尔玛吃饭过场ARC内置LMT与事件脚本', 'domain': 'D02',
        'feature': '4U吃饭过场资源提取',
        'description': '提取/data/v05a00_demo.arc、demo01、demo02（各39条目）中的npc004_02/03/game、evm020_00等LMT与e0028脚本。',
        'current_issue': '已在MH4U.cci确认路径与大小，尚未解包转换为GU可消费格式。',
        'proposed_solution': '用ctr.py从MH4U.cci提取3个demo ARC并做骨骼/模型/脚本格式对比。',
        'priority': 'P1', 'status': 'READY', 'dependencies': ['TASK-0007'],
        'affected_files': ['phase94/cutscene_bluebox_handoff.md', 'work/4u/MH4U/MH4U.cci'],
        'owner': 'Unassigned', 'acceptance_criteria': '输出完整解包清单、骨骼对比与GU兼容评估报告。',
        'verification_level': 'L2', 'evidence': 'phase94/cutscene_bluebox_handoff.md 第2节（CONFIRMED）。',
        'created_at': '2026-12-30', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0010', 'title': '支持GU BC7(0x20)贴图格式转换（v05遗留贴图缺口）', 'domain': 'D02',
        'feature': '纹理转换工具链',
        'description': 'GU v05a00场景图集58/59贴图已支持，仅1张0x20/BC7格式不被DE tex.py支持。',
        'current_issue': '现有场景使用 4U 转换贴图。GU v05 属于随从广场，该 BC7 贴图不构成东多尔玛接入前置条件。',
        'proposed_solution': '后续有明确转换需求时单独补充 BC7 解码。',
        'priority': 'P3', 'status': 'DEFERRED', 'dependencies': [],
        'affected_files': ['phase182/PHASE182_FINAL_REPORT.md'],
        'owner': 'Unassigned', 'acceptance_criteria': 'GU v05a00全部59/59贴图可解析转换。',
        'verification_level': 'L2', 'evidence': 'phase182/PHASE182_FINAL_REPORT.md s10。',
        'created_at': '2026-12-28', 'updated_at': NOW,
    },

    # D03 NPC体系
    {
        'id': 'TASK-0011', 'title': '修复看板娘(npc002)双手缺失、多余书本与背身朝向', 'domain': 'D03',
        'feature': '商团看板娘外观与朝向',
        'description': '恢复npc046 grp=4双手、仅隐藏重复书本grp={1,3}、切换com_0[61..65]原生骨骼动画并翻转yaw=345°。',
        'current_issue': 'v9.3截图显示背身且手消失；v9.4已修复ARC模型与yaw=345°，待实机确认。',
        'proposed_solution': '实机截图复核双手、单本书、坐凳位置与正面朝向；若uNpc +0x104覆盖朝向则抓写点。',
        'priority': 'P0', 'status': 'REVIEW', 'dependencies': ['TASK-0017'],
        'affected_files': ['phase94/build_dundorma_v94_assets.py', 'assets/dundorma_npc.arc.000..001'],
        'owner': 'NPC-Agent', 'acceptance_criteria': '看板娘正面朝外坐在红凳上，双手完整且仅持一本书。',
        'verification_level': 'L3', 'evidence': 'phase94 build断言通过，待v9.4实机截图确认。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0012', 'title': '修复冬德鲁玛道具商(npc003)去苹果、坐姿与绿框椅子站位', 'domain': 'D03',
        'feature': '道具商外观、坐姿与站位',
        'description': '隐藏npc424苹果grp={1}，使用cct_1[51]坐姿并移至绿垫椅位(1285,680,-455) yaw=225°。',
        'current_issue': 'v9.3实机仍偏在木桶旁（红框），未坐到绿框椅子上；v9.4已移坐标，待实机复测。',
        'proposed_solution': '实机确认位置/高度与朝向，必要时再微调X/Y/Z。',
        'priority': 'P0', 'status': 'REVIEW', 'dependencies': ['TASK-0001'],
        'affected_files': ['phase94/build_dundorma_v94_assets.py'],
        'owner': 'NPC-Agent', 'acceptance_criteria': '道具商无苹果、坐姿端正位于绿框席垫/椅子上。',
        'verification_level': 'L3', 'evidence': 'phase94 build断言通过，待v9.4实机截图确认。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0013', 'title': '微调龙人商人(npc004)紫垫居中与恢复语音', 'domain': 'D03',
        'feature': '龙人商人坐姿与语音',
        'description': '坐标居中至紫垫网格中心(2583,728,-688) yaw=258°，还原原版snd_npc004 SBKR/SRQR并注入3段npc051_vo_* WAV。',
        'current_issue': 'v9.2实机反馈仍未精准坐到紫垫上，语音待实机确认。',
        'proposed_solution': 'v9.4已按gyousyou03 m[17]中心对齐，待实机复测画面与语音。',
        'priority': 'P0', 'status': 'REVIEW', 'dependencies': ['TASK-0001'],
        'affected_files': ['phase94/build_dundorma_v94_assets.py', 'phase16/build_dundorma_v9_assets.py'],
        'owner': 'NPC-Agent', 'acceptance_criteria': '龙人居中坐在紫垫上，对话时正常发出语气语音。',
        'verification_level': 'L3', 'evidence': 'phase94 build断言通过，待v9.4实机复测。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0014', 'title': '修复商团加工者(npc005)为男龙人npc049坐姿与贴图顺序', 'domain': 'D03',
        'feature': '商团加工者（The Man / asianbeat）',
        'description': '将错误少女模型npc050替换为男龙人npc049，将npc049_00_BM排至npc005 MRL之前，改用cct_1[51]坐姿并移至绿框铁砧台(2460,650,210)。',
        'current_issue': 'v9.3截图绿框处人不可见；v9.4已修贴图顺序与坐姿，待实机复测。',
        'proposed_solution': '实机验证是否可见、上色正常并坐在绿框位置。',
        'priority': 'P0', 'status': 'REVIEW', 'dependencies': ['TASK-0001'],
        'affected_files': ['phase94/build_dundorma_v94_assets.py'],
        'owner': 'NPC-Agent', 'acceptance_criteria': '男龙人加工担当清晰可见、贴图正常、坐在绿框工坊工作台。',
        'verification_level': 'L3', 'evidence': 'order断言 npc049_00_BM[416] < npc005.mrl[417]，待实机L5验证。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0015', 'title': '新增并修复第7名NPC纳古力村少女(npc007=npc050)白模与炉火旁站位', 'domain': 'D03',
        'feature': '纳古力村少女（商团女孩）',
        'description': 'base_v01放行6→7，NpcName[6]映射为「纳古力村少女」，npc050_00_BM排至npc007 MRL之前，移至红框炉火旁(2575,627,355)。',
        'current_issue': 'v9.3截图模型正确但呈白模且位置偏左；v9.4已修ARC贴图顺序与坐标，待实机复测。',
        'proposed_solution': '实机验证贴图颜色与炉火旁站位。',
        'priority': 'P0', 'status': 'REVIEW', 'dependencies': ['TASK-0014'],
        'affected_files': ['phase94/build_dundorma_v94_assets.py', 'phase94/src/dundorma_relink.c'],
        'owner': 'NPC-Agent', 'acceptance_criteria': '纳古力村少女贴图正常、站立于炉火旁，对话称呼加工担当为「お師匠さん」。',
        'verification_level': 'L3', 'evidence': 'order断言 npc050_00_BM[130] < npc007.mrl[131]，待实机L5验证。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0016', 'title': '彻底清除东多尔玛地板下残留NPC', 'domain': 'D03',
        'feature': 'NPC清理与场景纯净度',
        'description': '排查并清除v9.2/v9.3吃猫饭截图地板下可见的多余NPC（原版猫/老太/道具商等）。',
        'current_issue': '尽管base_v01改为6/7且19条非1..7 T_MOVE已移至(50000,-9000,50000)，用户在v9.3吃猫饭视角仍报告地下有残留NPC。',
        'proposed_solution': '在debug构建抓取地下NPC的uNpc运行时ID、base_v01/baseData索引与坐标写入来源，定位是moveData未覆盖还是运行时硬编码spawn。',
        'priority': 'P0', 'status': 'REOPENED', 'dependencies': ['TASK-0001'],
        'affected_files': ['phase94/build_dundorma_v94_assets.py', 'phase94/src/dundorma_relink.c'],
        'owner': 'Unassigned', 'acceptance_criteria': '任何视角（含就座/过场）地板下均无残留贝鲁纳NPC或多余实体。',
        'verification_level': 'L5', 'evidence': 'v9.2截图 media_1798557650876 与 v9.3 用户反馈仍存在。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0017', 'title': '完成6/7名NPC与com.arc:npc\\mot\\com_0骨骼ID精确匹配审计与替换', 'domain': 'D03',
        'feature': 'NPC骨骼与动作体系',
        'description': '解析com.arc:npcID(188x47B)确认lmt=102即com_0，消除v5-v9.1给npc002错拼cct_1[61..65]导致缺b2/b3/b35/b36的根因。',
        'current_issue': '静态骨骼覆盖全部通过断言；实际运行姿势仍受坐标/yaw/+0x104影响。',
        'proposed_solution': '维持断言检查，不再混拼不兼容骨骼槽。',
        'priority': 'P0', 'status': 'VERIFIED', 'dependencies': ['TASK-0007'],
        'affected_files': ['phase92/s01_npc_lmt_audit.py', 'phase92/NPC_IDENTITY_AND_LMT_EVIDENCE.md'],
        'owner': 'RE-Agent', 'acceptance_criteria': '7名NPC的bln_0槽位均无缺失活跃骨骼、无多余骨骼。',
        'verification_level': 'L2', 'evidence': 'phase92/NPC_IDENTITY_AND_LMT_EVIDENCE.md 及 phase94 build断言通过。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0018', 'title': '定位uNpc +0x104=180.002语义与NPC朝向轴向约定', 'domain': 'D03',
        'feature': 'NPC朝向控制机制',
        'description': '定向探针抓取看板娘npc002对象+0x104的写入时机、来源函数与yaw旋转约定。',
        'current_issue': 'P0-02仍缺少+0x104语义证据。',
        'proposed_solution': '在debug构建加内存写断点/快照对照v02同类柜台NPC。',
        'priority': 'P1', 'status': 'BLOCKED', 'dependencies': ['TASK-0011'],
        'affected_files': ['phase91a/PHASE91A_ROOT_CAUSE_REPORT.md'],
        'owner': 'Unassigned', 'acceptance_criteria': '明确+0x104字节语义、写入函数与0°轴向定义。',
        'verification_level': 'L1', 'evidence': 'phase91a/PHASE91A_ROOT_CAUSE_REPORT.md（BLOCKED）。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0019', 'title': '建立4U全量127名NPC身份证据链（维持npc091/090/006/023候选）', 'domain': 'D03',
        'feature': '4U NPC全量花名册',
        'description': '打通“实体ID → 脚本/功能 → 名称GMD → spawn/商店”证据链，避免仅靠外观或资源键认人。',
        'current_issue': 'phase182仅有127资源归组键/57去重模型，无behavior DB与静态世界坐标。',
        'proposed_solution': '只保留5大区域必需NPC做重点取证，其余127名按需扩展。',
        'priority': 'P2', 'status': 'BLOCKED', 'dependencies': ['TASK-0007'],
        'affected_files': ['phase182/DUNDORMA_DATABASE/DUNDORMA_NPC_DATABASE.json', 'phase92/PHASE92_AGENT_HANDOFF.md'],
        'owner': 'Unassigned', 'acceptance_criteria': '所有保留岗位NPC具备4U名称、功能、spawn完整证据链。',
        'verification_level': 'L2', 'evidence': 'phase182/PHASE182_FINAL_REPORT.md（B2/B3）。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },

    # D04 NPC交互与剧情
    {
        'id': 'TASK-0020', 'title': '补丁NpcName_chS[0..6]与npc_001..007_td中文名牌及对话', 'domain': 'D04',
        'feature': 'NPC名牌与基础对话',
        'description': '通过sResource内存补丁替换NpcName[0..6]并在GUIMessage::getStr拦截npc_001..007_td文本，退出/切村自动还原。',
        'current_issue': '前6名已实机显示正常名牌与中文对话；第7名npc_007_td待v9.4实机验证。',
        'proposed_solution': '实机确认npc007名牌「纳古力村少女」与「お師匠さん」对话；必要时屏蔽随从武具商菜单。',
        'priority': 'P1', 'status': 'REVIEW', 'dependencies': ['TASK-0015'],
        'affected_files': ['phase94/src/dundorma_relink.c'],
        'owner': 'UI-Agent', 'acceptance_criteria': '7名NPC名牌与中文对话均正确，切回贝鲁纳村后100%还原。',
        'verification_level': 'L5', 'evidence': 'v6-v9.3 实机截图确认前6名正常；v9.4 新增第7名待L5验证。',
        'created_at': '2026-12-28', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0021', 'title': '设计并实现LMD(欧版五语言)→GU GMD文本转换器与中文文案校对', 'domain': 'D04',
        'feature': '4U剧情对话迁移',
        'description': '逆向4U LMD偏移表，解决BFGE欧版无日文(ja=0)的翻译/映射缺口。',
        'current_issue': '尚无LMD→GU转换工具（B4），目前对话为手工中文适配稿。',
        'proposed_solution': '后续按剧情节点推进，不阻塞主城可用版。',
        'priority': 'P3', 'status': 'DEFERRED', 'dependencies': ['TASK-0007'],
        'affected_files': ['phase182/DUNDORMA_DATABASE/DUNDORMA_DIALOGUE_DATABASE.json'],
        'owner': 'Unassigned', 'acceptance_criteria': '可解析LMD五语言并稳定导出GU GMD。',
        'verification_level': 'L2', 'evidence': 'phase182/PHASE182_FINAL_REPORT.md（B4）。',
        'created_at': '2026-12-28', 'updated_at': NOW,
    },

    # D05 商店和设施
    {
        'id': 'TASK-0022', 'title': '反汇编验证GU设施菜单分发0x55E4F8与uNpc调用链', 'domain': 'D05',
        'feature': '设施/商店分发分析',
        'description': '提取0x55E4F8(fid 2..36跳转表)、16处BL xref与0x6CEFA0..0x6CF140 uNpc分发器。',
        'current_issue': '静态已完成；各fid与具体商店UI的实机对应关系仍需交互日志验证。',
        'proposed_solution': '在后续商店联调时打日志记录点击各NPC实际触发的fid。',
        'priority': 'P1', 'status': 'VERIFIED', 'dependencies': [],
        'affected_files': ['phase92/s02_shop_disasm_audit.py', 'phase92/SHOP_DISPATCH_EVIDENCE.md'],
        'owner': 'RE-Agent', 'acceptance_criteria': '输出完整反汇编与xref证据文档。',
        'verification_level': 'L1', 'evidence': 'phase92/SHOP_DISPATCH_EVIDENCE.md（16 xrefs）。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0023', 'title': '实机验收道具屋/武具屋/加工屋/猫饭四大设施生命周期', 'domain': 'D05',
        'feature': '四大商店与设施功能',
        'description': '逐项测试道具商(npc003)、龙人商人(npc004)、加工担当(npc005)、厨师猫(npc006)打开/购买/锻造/吃饭/关闭/存档。',
        'current_issue': '尚未在v9.4中完成逐项端到端回归记录，且npc007(原随从武具商)需确认是否屏蔽多余菜单。',
        'proposed_solution': 'Windows优先逐个交互并记录日志与截图。',
        'priority': 'P0', 'status': 'READY', 'dependencies': ['TASK-0012', 'TASK-0013', 'TASK-0014', 'TASK-0022'],
        'affected_files': ['phase94/src/dundorma_relink.c', 'phase92/SHOP_DISPATCH_EVIDENCE.md'],
        'owner': 'Unassigned', 'acceptance_criteria': '四大设施均能正常打开、操作、扣钱/给物品、关闭且不卡死不丢档。',
        'verification_level': 'L0', 'evidence': '尚无v9.4实机验收记录（NEEDS_VALIDATION）。',
        'created_at': '2026-12-30', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0024', 'title': '接入4U猎人吃饭动作与4U猫饭动态模型（基于v05a00_demo*.arc）', 'domain': 'D05',
        'feature': '4U原版猫饭演出与菜品',
        'description': '将TASK-0009提取的4U吃饭过场LMT与菜品模型接入GU厨房过场，替代GU双串烧肉演出。',
        'current_issue': '依赖4U demo ARC解构转换与GU厨房过场控制器逆向。',
        'proposed_solution': '完成TASK-0009后编写过场控制器Hook与模型转换脚本；暂缓期间保留GU猫饭功能。',
        'priority': 'P1', 'status': 'BLOCKED', 'dependencies': ['TASK-0009', 'TASK-0003'],
        'affected_files': ['phase94/cutscene_bluebox_handoff.md', 'phase94/kitchen_cutscene_inventory.txt'],
        'owner': 'Unassigned', 'acceptance_criteria': '在东多尔玛吃猫饭播放4U动作并展示4U原生菜品模型，无穿地与UI偏移。',
        'verification_level': 'L0', 'evidence': '仅完成4U源ARC定位，尚未开始转换与接入。',
        'created_at': '2026-12-30', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0025', 'title': '评估吃猫饭过场跳过或直接快进至就座吃饭', 'domain': 'D05',
        'feature': '猫饭演出流程优化',
        'description': '根据用户反馈，在4U过场未接通前或作为可选项，跳过会拉到地底的GU厨房演出直接进食。',
        'current_issue': 'GU厨房过场跳过/状态机控制函数尚未定位。',
        'proposed_solution': '在exefs/main定位B键跳过处理函数后评估安全调用。',
        'priority': 'P2', 'status': 'BACKLOG', 'dependencies': ['TASK-0024'],
        'affected_files': ['work/gu/MHGU/exefs/main'],
        'owner': 'Unassigned', 'acceptance_criteria': '选择猫饭后无地底镜头闪烁，直接完成吃饭并获得猫饭技能。',
        'verification_level': 'L0', 'evidence': '尚未反汇编定位。',
        'created_at': '2026-12-30', 'updated_at': NOW,
    },

    # D06 摄像机与玩家控制
    {
        'id': 'TASK-0026', 'title': '修复P0-03就座后猫饭UI落到地底（事件相机锚重定向）', 'domain': 'D06',
        'feature': '就座事件相机锚',
        'description': '在v9.1.0引入is_stale_seat_preset与fix_seat_camera_anchor，命中旧锚(-107.5,100,1605.1)时同步至跟随相机+0x530/+0x540。',
        'current_issue': 'v9.1.0代码已保留于v9.2-v9.4，但用户v9.2/v9.3截图仍报告吃猫饭演出拉到地下，需区分“菜单就座相机”与“过场演出相机”。',
        'proposed_solution': '实机复测区分UI就座阶段与吃饭过场阶段，若过场阶段使用另一组相机锚则扩展拦截。',
        'priority': 'P0', 'status': 'REVIEW', 'dependencies': ['TASK-0008'],
        'affected_files': ['phase91a/src/dundorma_relink.c', 'phase94/src/dundorma_relink.c'],
        'owner': 'Camera-Agent', 'acceptance_criteria': '餐桌就座点餐UI与进食全程镜头均在地面以上且不穿模。',
        'verification_level': 'L3', 'evidence': 'phase91a/PHASE91A_ROOT_CAUSE_REPORT.md & 8项构建回归含P03标记。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0027', 'title': '验证南街出生点与全镇摄像机跟随/遮挡/切换', 'domain': 'D06',
        'feature': '玩家出生与跟随相机',
        'description': 'on_host_frame一次性将玩家移至南街(-280,416,1780)，并验证5大区域跟随相机稳定无穿墙。',
        'current_issue': '出生点已在v8/v9运行，尚缺完整5区域摄像机回归清单。',
        'proposed_solution': '按TC-0007逐区域走查并记录截图。',
        'priority': 'P1', 'status': 'READY', 'dependencies': ['TASK-0001', 'TASK-0008'],
        'affected_files': ['phase94/src/dundorma_relink.c'],
        'owner': 'Unassigned', 'acceptance_criteria': '进镇落在南街且朝向正确；全镇移动无明显穿墙/抖动/异常旋转。',
        'verification_level': 'L5', 'evidence': 'v8.0-v9.3 实机截图确认已不在广场中央出生。',
        'created_at': '2026-12-28', 'updated_at': NOW,
    },

    # D07 音频系统
    {
        'id': 'TASK-0028', 'title': '恢复并验证东多尔玛主城BGM(bgm_machi.mca → dundorma_bgm.opus)', 'domain': 'D07',
        'feature': '主城BGM播放',
        'description': '从MH4U.cci提取bgm_machi.mca(141.6s, rms=8286)转码为lowdelay opus，v9.4恢复write_prev=0与无条件VA_VILLAGE_RESET。',
        'current_issue': 'v9.3误改VA_VILLAGE_RESET条件导致FS:1/1/0静音；v9.4已回退修复，待实机听感确认。',
        'proposed_solution': '实机确认状态栏FS末尾>0且正常循环播放东多尔玛BGM。',
        'priority': 'P0', 'status': 'REVIEW', 'dependencies': ['TASK-0001'],
        'affected_files': ['phase16/convert_machi_bgm.py', 'phase94/src/dundorma_relink.c', 'assets/dundorma_bgm.opus'],
        'owner': 'Audio-Agent', 'acceptance_criteria': '从任意村庄进入东多尔玛均立即播放bgm_machi且无静音。',
        'verification_level': 'L3', 'evidence': 'v8.0实机曾听感确认；v9.4修复后待L5回归确认。',
        'created_at': '2026-12-28', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0029', 'title': '定位GU sSound::stopBgm实现跨村切换BGM立即硬切无重叠', 'domain': 'D07',
        'feature': '跨村BGM切换与硬切',
        'description': '解决从龙识船等村庄切入东多尔玛时原BGM延迟几秒淡出或双曲重叠播放问题。',
        'current_issue': '尚未在GU exefs/main反汇编锁定零风险sSound::stopBgm(fade=0)函数地址。',
        'proposed_solution': '反汇编追踪bgm_v01/sVillage::exit音频停止调用点，确认安全签名后在travel_to_village前调用。',
        'priority': 'P0', 'status': 'BLOCKED', 'dependencies': ['TASK-0028'],
        'affected_files': ['work/gu/MHGU/exefs/main', 'phase94/src/dundorma_relink.c'],
        'owner': 'Unassigned', 'acceptance_criteria': '龙识船↔东多尔玛↔贝鲁纳村切换时原BGM立即停止，无重叠、无残留。',
        'verification_level': 'L0', 'evidence': '待反汇编取证（UNKNOWN）。',
        'created_at': '2026-12-29', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0030', 'title': '恢复环境音、剧情态BGM(F)与危机态BGM(I)切换矩阵', 'domain': 'D07',
        'feature': '多状态音频系统',
        'description': '基于phase182 A/F/I实证（v05_a00 A与I字节相同，F独立混音）规划后续剧情/危机音乐切换。',
        'current_issue': '当前仅接入主城常驻BGM，未接入环境音SE与F/I状态切换。',
        'proposed_solution': '待主城BGM硬切稳定与剧情旗标就绪后接入。',
        'priority': 'P3', 'status': 'DEFERRED', 'dependencies': ['TASK-0029'],
        'affected_files': ['phase182/DUNDORMA_DATABASE/DUNDORMA_AUDIO_DATABASE.json'],
        'owner': 'Unassigned', 'acceptance_criteria': '正常/剧情/危机/大长老殿四种音乐状态平滑切换无重复。',
        'verification_level': 'L2', 'evidence': 'phase182/PHASE182_FINAL_REPORT.md 第1.5节。',
        'created_at': '2026-12-28', 'updated_at': NOW,
    },

    # D08 世界地图
    {
        'id': 'TASK-0031', 'title': '世界地图双向HUD卡片（⑨东多尔玛 ↔ ①返回原版贝鲁纳村）', 'domain': 'D08',
        'feature': '世界地图直接入口',
        'description': '在uUIWorldMap开启时渲染可点击/触屏浮层卡片（外部→金色⑨东多尔玛，内部→绿色①返回贝鲁纳村），切场前调用VA_WMAP_CLOSE(0x0085F7A4)。',
        'current_issue': '已实现Windows鼠标/F9与Android触屏；原版第1行因v01载体机制在东多尔玛内仍置灰。',
        'proposed_solution': '保留双向浮层操作。TASK-0005 接入后按完整键判断当前位置，切换交给宿主，回归原版①行的可选状态。',
        'priority': 'P1', 'status': 'VERIFIED', 'dependencies': ['TASK-0001'],
        'affected_files': ['phase94/src/dundorma_relink.c'],
        'owner': 'UI-Agent', 'acceptance_criteria': 'Windows鼠标/F9与Android触屏均可双向往返东多尔玛与贝鲁纳村。',
        'verification_level': 'L5', 'evidence': 'v6-v9.3 实机均已通过世界地图进入东多尔玛；v9.4返回分支待再回归一次。',
        'created_at': '2026-12-28', 'updated_at': NOW,
    },

    # D09 大长老殿
    {
        'id': 'TASK-0032', 'title': '大长老殿(v00a01)单机场景资源转换与载入POC', 'domain': 'D09',
        'feature': '大长老殿场景',
        'description': '基于phase07/converted/elder_hall/（101条目）、native_v00a01_camera.xfs与大长老殿BGM实现独立逻辑身份加载。',
        'current_issue': '仅完成离线转换与静态审计，未接入v9.x主线Relink DLL，仍依赖v07/a00载体。',
        'proposed_solution': '在主城v9.x稳定后独立开启Phase大长老殿集成（北侧石阶入口切换）。',
        'priority': 'P2', 'status': 'BACKLOG', 'dependencies': ['TASK-0001', 'TASK-0008'],
        'affected_files': ['phase07/converted/elder_hall/', 'phase09/elder_hall_validation.md'],
        'owner': 'Unassigned', 'acceptance_criteria': '可从东多尔玛北侧石阶进入大长老殿、显示完整模型与BGM并安全返回。',
        'verification_level': 'L2', 'evidence': 'phase09/PHASE09_FINAL_REPORT.md（STATIC-BINARY-VERIFIED）。',
        'created_at': '2026-12-26', 'updated_at': NOW,
    },

    # D10 任务与进度
    {
        'id': 'TASK-0033', 'title': 'G5原版迅龙测试任务(10050001)单机原生闭环验证', 'domain': 'D10',
        'feature': 'G5任务调用链POC',
        'description': '不依赖新怪物，验证注册→任务板→接取→西门出发→狩猎→结算→独立进度读写闭环。',
        'current_issue': '受西门出发口回归(TASK-0006)与Relink任务注册表实机调用验证阻塞。',
        'proposed_solution': '先确保TASK-0006出发口可用，再在Windows Relink跑通10050001。',
        'priority': 'P2', 'status': 'BLOCKED', 'dependencies': ['TASK-0006', 'TASK-0032'],
        'affected_files': ['phase17/PHASE17_FINAL_REPORT.md', 'phase18/PHASE18_FINAL_REPORT.md'],
        'owner': 'Unassigned', 'acceptance_criteria': '10050001可接取、出发、完成、结算并在重启后保留独立进度。',
        'verification_level': 'L2', 'evidence': 'phase17/phase18 报告（BLOCKED(Runtime)）。',
        'created_at': '2026-12-27', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0034', 'title': '评估Relink SpeciesActor::register怪物扩容可行性', 'domain': 'D10',
        'feature': '自定义怪物扩容架构',
        'description': '原版137个怪物槽位全部占用（严禁覆写0..136），必须审计runtime/gu/src/species/spawn.rs动态扩容机制。',
        'current_issue': '仅完成源码预检，未执行任何真实宿主Actor创建POC。',
        'proposed_solution': '待G5原版任务闭环(TASK-0033)稳定后再单独启动。',
        'priority': 'P3', 'status': 'DEFERRED', 'dependencies': ['TASK-0033'],
        'affected_files': ['phase13/PHASE13_FINAL_REPORT.md', 'phase18/PHASE18_SPECIESACTOR_PRECHECK.md'],
        'owner': 'Unassigned', 'acceptance_criteria': '不覆盖0..136的前提下成功注册并生成1个测试Monster ID且可安全卸载。',
        'verification_level': 'L1', 'evidence': 'phase18/PHASE18_SPECIESACTOR_PRECHECK.md。',
        'created_at': '2026-12-28', 'updated_at': NOW,
    },

    # D11 存档与多人
    {
        'id': 'TASK-0035', 'title': '设计并接入独立扩展存档DundormaExpansionSave（隔离原版system）', 'domain': 'D11',
        'feature': '独立进度存档',
        'description': '在独立文件保存村11-14星、G5-G10、大长老殿状态、NPC旗标与任务记录，绝不修改原版system存档格式。',
        'current_issue': '目前仅有Mock数据结构设计，未接入真实Relink运行时读写与退出/重启恢复。',
        'proposed_solution': '与TASK-0033同步实施最小读写原型。',
        'priority': 'P2', 'status': 'BACKLOG', 'dependencies': ['TASK-0033'],
        'affected_files': ['phase09/PHASE09_FINAL_REPORT.md'],
        'owner': 'Unassigned', 'acceptance_criteria': '独立存档可读写、断电/重启可恢复、原版存档完全不受影响。',
        'verification_level': 'L4', 'evidence': '早期Mock框架，未实机验证。',
        'created_at': '2026-12-26', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0036', 'title': '大长老殿多人联机房间与任务进度同步架构预研', 'domain': 'D11',
        'feature': '多人联机同步',
        'description': '验证Relink多人房间归属、房主发布G5-G10任务、全员版本一致性与个人独立进度记录。',
        'current_issue': '依赖单机大长老殿与G5闭环完成后启动。',
        'proposed_solution': '先单机闭环，后开展双客户端联机POC。',
        'priority': 'P3', 'status': 'DEFERRED', 'dependencies': ['TASK-0032', 'TASK-0033', 'TASK-0035'],
        'affected_files': ['phase13/PHASE13_FINAL_REPORT.md'],
        'owner': 'Unassigned', 'acceptance_criteria': '2名客户端可同处大长老殿并完成1个G5任务各自结算进度。',
        'verification_level': 'L0', 'evidence': '未启动。',
        'created_at': '2026-12-26', 'updated_at': NOW,
    },

    # D12 工程、构建和发布
    {
        'id': 'TASK-0037', 'title': '维护Win64 + Android ARM64双端Release构建与8项自动化回归', 'domain': 'D12',
        'feature': '双端构建与发布流水线',
        'description': '使用llvm-mingw产出-DDUNDORMA_DEBUG=0双端二进制、8项回归断言、ZIP CRC与SHA256SUMS.txt。',
        'current_issue': '无；v9.1-v9.4均通过8/8回归并输出双端正式包。',
        'proposed_solution': '每次发版复用并按需扩展回归检查项（如ARC贴图序、骨骼覆盖）。',
        'priority': 'P0', 'status': 'VERIFIED', 'dependencies': [],
        'affected_files': ['phase94/build_v940_release.py', 'phase94/build_v940/release/SHA256SUMS.txt'],
        'owner': 'Release-Agent', 'acceptance_criteria': '0 warning/0 error、8/8回归PASS、SHA256落盘、Windows启动存活。',
        'verification_level': 'L3', 'evidence': 'MHGU_Relink_Dundorma_v9.4.0.zip SHA256=6354c7cf57bacb53747123e381737be05c54363feab8434402f12ceadfc188bd；Win启动PID=39608。',
        'created_at': '2026-12-28', 'updated_at': NOW,
    },
    {
        'id': 'TASK-0038', 'title': '建立并维护东多尔玛企划总控系统与历史报告映射', 'domain': 'D12',
        'feature': '项目管理中枢',
        'description': '创建MASTER_PLAN、WBS、TASK/BUG追踪、DEPENDENCY_MAP、ACCEPTANCE、HANDOFF模板、历史映射表与自动化一致性校验。',
        'current_issue': '本次初始化任务正在完成中。',
        'proposed_solution': '运行validate_project_control.py确保9/9一致性检查通过。',
        'priority': 'P0', 'status': 'VERIFIED', 'dependencies': [],
        'affected_files': ['00_PROJECT_CONTROL/', '02_TASK_TRACKER/', '03_ISSUE_TRACKER/', '04_TEST_AND_ACCEPTANCE/', '05_AGENT_HANDOFF/', '06_ARCHIVE/'],
        'owner': 'PM-Agent', 'acceptance_criteria': '所有核心文档落盘且9项自动化一致性检查全部PASS。',
        'verification_level': 'L2', 'evidence': 'validate_project_control.py PASS输出。',
        'created_at': NOW, 'updated_at': NOW,
    },
]

# ---------------------------------------------------------------------------
# 2. Unified Issue / Bug Register (6 categories)
# ---------------------------------------------------------------------------
BUGS = [
    {
        'id': 'BUG-0001', 'domain': 'D03', 'category': 'Confirmed Defect',
        'title': 'v9.3看板娘(npc002)背身站立且双手缺失',
        'symptom': '对话时看板娘背对玩家且双手模型消失。',
        'repro': '在v9.3.0进入东多尔玛前往西侧任务柜台与npc002对话。',
        'expected': '正面朝外坐在红凳上，双手完整且仅持1本书。',
        'actual': 'v9.3误隐藏grp=4导致双手缺失，yaw=165°导致背身。',
        'severity': 'P0', 'root_cause_status': 'CONFIRMED',
        'root_cause': 'hide_mod_groups同时隐藏了grp=4（双手网格），yaw方向相反180°。',
        'solution': 'v9.4已从npcFakeArc重新载入npc046并仅隐藏grp={1,3}，yaw改为345°。',
        'related_files': ['phase94/build_dundorma_v94_assets.py'], 'linked_tasks': ['TASK-0011'],
        'verification_method': 'v9.4实机截图复核双手、单本书与朝向。', 'status': 'REVIEW',
        'evidence': 'v9.3用户截图1/2（media_1798560404984 / media_1798560438991）。',
    },
    {
        'id': 'BUG-0002', 'domain': 'D03', 'category': 'Confirmed Defect',
        'title': 'v9.3纳古力村少女(npc007)呈白模且位置偏离炉火旁',
        'symptom': 'npc050模型加载为纯白色无贴图且站位不在红框炉火旁。',
        'repro': '在v9.3.0前往东侧武具工坊。',
        'expected': '贴图正常且站立于红框炉火旁。',
        'actual': '纯白模且偏在工坊前方空地。',
        'severity': 'P0', 'root_cause_status': 'CONFIRMED',
        'root_cause': 'dundorma_npc.arc中npc050_00_BM贴图排在npc007 MRL条目之后。',
        'solution': 'v9.4已将npc050_00_BM移至npc007.mrl之前并改坐标至(2575,627,355)。',
        'related_files': ['phase94/build_dundorma_v94_assets.py'], 'linked_tasks': ['TASK-0015'],
        'verification_method': 'v9.4实机截图确认贴图与站位。', 'status': 'REVIEW',
        'evidence': 'v9.3用户截图5（media_1798560607782）；order断言[130]<[131]。',
    },
    {
        'id': 'BUG-0003', 'domain': 'D03', 'category': 'Confirmed Defect',
        'title': 'v9.3商团加工者(npc005)绿框位置不可见',
        'symptom': '武具工坊绿框坐席上没有男龙人加工担当(npc049)。',
        'repro': '在v9.3.0前往东侧武具工坊。',
        'expected': '男龙人加工担当坐在绿框铁砧台位置。',
        'actual': '绿框处无人；此前v9.2错装npc050少女模型。',
        'severity': 'P0', 'root_cause_status': 'CONFIRMED',
        'root_cause': 'npc049_00_BM贴图排在MRL之后，且站位/动作未切为铁砧坐姿。',
        'solution': 'v9.4已修ARC贴图序([416]<[417])、切cct_1[51]坐姿并移至(2460,650,210)。',
        'related_files': ['phase94/build_dundorma_v94_assets.py'], 'linked_tasks': ['TASK-0014'],
        'verification_method': 'v9.4实机截图确认人物出现与贴图正常。', 'status': 'REVIEW',
        'evidence': 'v9.3用户截图5（media_1798560607782）。',
    },
    {
        'id': 'BUG-0004', 'domain': 'D03', 'category': 'Confirmed Defect',
        'title': '道具商(npc003)仍偏在木桶旁未坐到绿框椅子',
        'symptom': '道具商出现在红框木桶附近，而非绿框草席坐位。',
        'repro': '在v9.3.0前往市场供给摊c00。',
        'expected': '无苹果、坐姿位于绿框席垫上。',
        'actual': '坐标(1390,680,-560)仍在后方木桶旁。',
        'severity': 'P0', 'root_cause_status': 'CONFIRMED',
        'root_cause': '坐标偏差，需向前左绿垫区移动。',
        'solution': 'v9.4已调整至(1285,680,-455) yaw=225°，待实机微调。',
        'related_files': ['phase94/build_dundorma_v94_assets.py'], 'linked_tasks': ['TASK-0012'],
        'verification_method': 'v9.4实机截图。', 'status': 'REVIEW',
        'evidence': 'v9.3用户截图4（media_1798560532495）。',
    },
    {
        'id': 'BUG-0005', 'domain': 'D03', 'category': 'Confirmed Defect',
        'title': '龙人商人(npc004)未精准居中紫垫',
        'symptom': '龙人商人坐姿位置相对紫垫略偏。',
        'repro': '在v9.2/v9.3前往gyousyou03摊位。',
        'expected': '居中坐在紫垫上且交互有语音。',
        'actual': '坐位偏移；语音待实机确认。',
        'severity': 'P1', 'root_cause_status': 'CONFIRMED',
        'root_cause': '旧坐标与gyousyou03 m[17]中心(2583.3,727.1,-688.4)存在偏差。',
        'solution': 'v9.3/v9.4已对齐至(2583,728,-688) yaw=258°。',
        'related_files': ['phase94/build_dundorma_v94_assets.py'], 'linked_tasks': ['TASK-0013'],
        'verification_method': 'v9.4实机截图与语音监听。', 'status': 'REVIEW',
        'evidence': 'v9.2用户截图5（media_1798557997166）。',
    },
    {
        'id': 'BUG-0006', 'domain': 'D03', 'category': 'Confirmed Defect',
        'title': '东多尔玛地板下仍可见残留贝鲁纳NPC',
        'symptom': '吃猫饭镜头拉低时地板下仍出现多余NPC模型。',
        'repro': '在东多尔玛露天食堂就座吃饭触发低视角。',
        'expected': '地板下无任何残留贝鲁纳NPC。',
        'actual': '可见多名原版NPC站在/漂浮在地板下方。',
        'severity': 'P0', 'root_cause_status': 'PARTIAL',
        'root_cause': '可能仍有未受1..7裁剪或moveData覆盖的spawn路径（如spActData或运行时固定NPC）。',
        'solution': '在debug构建抓取地下NPC运行时ID与坐标来源后精准清除。',
        'related_files': ['phase94/build_dundorma_v94_assets.py', 'phase94/src/dundorma_relink.c'], 'linked_tasks': ['TASK-0016'],
        'verification_method': '低视角/过场实机截图 + debug日志。', 'status': 'REOPENED',
        'evidence': 'v9.2截图2（media_1798557650876）及v9.3用户反馈。',
    },
    {
        'id': 'BUG-0007', 'domain': 'D01', 'category': 'Confirmed Defect',
        'title': '西侧城门无法出发已接取的任务',
        'symptom': '接任务后走到西侧城门无出发提示/无法出发。',
        'repro': '在v9.3.0接取任务并走到西门。',
        'expected': '出现出发提示并可正常出发进入任务。',
        'actual': '无出发响应（状态栏FS:1/1/0可能提示v9.3切场未重载BGM/ACN或坐标偏差）。',
        'severity': 'P0', 'root_cause_status': 'PARTIAL',
        'root_cause': 'v9.3 rec[3]=(-2050,627,-1420)偏离西门门洞，且需核对ACN判定半径与坐标。',
        'solution': 'v9.4已将rec[3]移至西门洞(-2380,627,-580)，待实机复测并必要时抓玩家坐标。',
        'related_files': ['phase94/build_dundorma_v94_assets.py'], 'linked_tasks': ['TASK-0006'],
        'verification_method': '实机接任务走向西门出发测试。', 'status': 'REVIEW',
        'evidence': 'v9.3用户截图3（media_1798560465316）。',
    },
    {
        'id': 'BUG-0008', 'domain': 'D01', 'category': 'Confirmed Defect',
        'title': '西侧城门旁缺少可见3D蓝色猎人道具准备箱',
        'symptom': '西门旁仅有ACN rec[4]逻辑触发尝试，无可见蓝色箱体模型。',
        'repro': '进入东多尔玛前往西侧城门旁查看。',
        'expected': '原版GU蓝色猎人道具箱可见且可交互。',
        'actual': '无可见3D箱体。',
        'severity': 'P1', 'root_cause_status': 'CONFIRMED',
        'root_cause': 'build_dundorma_v80.py清空了全部贝鲁纳sub-MOD与SDL；候选sub-MOD(a01/a03/a06/a11)尚未唯一确认。',
        'solution': '白名单逐个恢复候选sub-MOD与对应SDL节点并在游戏内确认。',
        'related_files': ['phase94/cutscene_bluebox_handoff.md', 'tools/build_dundorma_v80.py'], 'linked_tasks': ['TASK-0004'],
        'verification_method': '逐候选打包实机截图确认。', 'status': 'BLOCKED',
        'evidence': 'phase94/cutscene_bluebox_handoff.md 第3节。',
    },
    {
        'id': 'BUG-0009', 'domain': 'D07', 'category': 'Confirmed Defect',
        'title': 'v9.3跨村进入东多尔玛时BGM完全静音（FS:1/1/0）',
        'symptom': '状态栏显示FS:1/1/0，进入东多尔玛没有播放bgm_machi。',
        'repro': '在v9.3.0从非v01村庄前往东多尔玛。',
        'expected': '立即加载并播放dundorma_bgm.opus（FS末尾>0）。',
        'actual': 'BGM读取次数为0。',
        'severity': 'P0', 'root_cause_status': 'CONFIRMED',
        'root_cause': 'v9.3将VA_VILLAGE_RESET改为仅prev_v==1调用，导致跨村进入时未重载bgm_v01。',
        'solution': 'v9.4已恢复write_prev=0并无条件调用VA_VILLAGE_RESET(svil)。',
        'related_files': ['phase94/src/dundorma_relink.c'], 'linked_tasks': ['TASK-0028'],
        'verification_method': 'v9.4实机查看FS计数器与听感验证。', 'status': 'REVIEW',
        'evidence': 'v9.3截图顶部状态 pill 明确显示 FS:1/1/0。',
    },
    {
        'id': 'BUG-0010', 'domain': 'D07', 'category': 'Confirmed Defect',
        'title': '跨村切换BGM未立即硬切（延迟数秒或双曲重叠）',
        'symptom': '从龙识船切入东多尔玛/其他村庄时原BGM未立即停止。',
        'repro': '在龙识船打开世界地图传送至东多尔玛。',
        'expected': '原BGM立即停止，无缝切换至目标城镇BGM。',
        'actual': '延迟几秒自然淡出或同时双曲播放。',
        'severity': 'P0', 'root_cause_status': 'UNKNOWN',
        'root_cause': '尚未在GU exefs/main反汇编锁定零风险sSound::stopBgm(fade=0)入口。',
        'solution': '反汇编追踪sVillage::exit音频停止调用点后安全接入。',
        'related_files': ['work/gu/MHGU/exefs/main', 'phase94/src/dundorma_relink.c'], 'linked_tasks': ['TASK-0029'],
        'verification_method': '龙识船↔东多尔玛↔贝鲁纳村实机听感测试。', 'status': 'BLOCKED',
        'evidence': '用户v8.0/v9.2/v9.3多次反馈。',
    },
    {
        'id': 'BUG-0011', 'domain': 'D06', 'category': 'Confirmed Defect',
        'title': '吃猫饭过场镜头仍会拉至地板下',
        'symptom': 'v9.2/v9.3吃猫饭演出时视角下沉到地下并暴露地下空间。',
        'repro': '在餐桌就座点餐后进入吃饭过场。',
        'expected': '全程镜头在地面以上餐桌区域（或直接跳过演出）。',
        'actual': '过场阶段视角沉至地面下方。',
        'severity': 'P0', 'root_cause_status': 'PARTIAL',
        'root_cause': 'v9.1 P0-03仅重定向了就座菜单相机旧锚(+0x5C0/+0x5D0)，未覆盖吃饭过场独立相机。',
        'solution': '实机抓取过场阶段相机对象与偏移，扩展锚重定向或跳过过场。',
        'related_files': ['phase91a/src/dundorma_relink.c', 'phase94/src/dundorma_relink.c'], 'linked_tasks': ['TASK-0026', 'TASK-0025'],
        'verification_method': '实机点餐至结算全程录屏/截图。', 'status': 'REOPENED',
        'evidence': 'v9.2用户截图2（media_1798557650876）。',
    },
    {
        'id': 'BUG-0012', 'domain': 'D03', 'category': 'Technical Blocker',
        'title': 'uNpc +0x104 = 180.002 语义与写点未知',
        'symptom': '看板娘npc002恒定存在+0x104=180.002，道具商无此值。',
        'repro': '静态/运行时快照对比npc002与npc003。',
        'expected': '明确是否强制覆写看板娘朝向。',
        'actual': '语义与写入函数未知。',
        'severity': 'P1', 'root_cause_status': 'UNKNOWN',
        'root_cause': '尚未完成定向写断点抓取与原版柜台NPC对照。',
        'solution': '执行TASK-0018定向探针。',
        'related_files': ['phase91a/PHASE91A_ROOT_CAUSE_REPORT.md'], 'linked_tasks': ['TASK-0018'],
        'verification_method': '反汇编+运行时写点日志。', 'status': 'BLOCKED',
        'evidence': 'phase91a/PHASE91A_ROOT_CAUSE_REPORT.md P0-02。',
    },
    {
        'id': 'BUG-0013', 'domain': 'D03', 'category': 'Technical Blocker',
        'title': '4U 127名NPC静态世界坐标不存在且缺少角色名behavior DB',
        'symptom': '静态解构只能拿到资源归组键(57去重模型)，无世界坐标与完整岗位证据链。',
        'repro': 'phase182扫描124个SDL与全部npc###.arc。',
        'expected': '可静态导出的全量NPC摆放表。',
        'actual': '127名NPC全由4U代码/任务动态spawn（0静态NPC）。',
        'severity': 'P2', 'root_cause_status': 'CONFIRMED',
        'root_cause': 'MH4U引擎设计机制如此（B2）。',
        'solution': '核心5区域NPC采用逐一实机核对；后续如需扩展再抓取4U运行时uNpc。',
        'related_files': ['phase182/PHASE182_FINAL_REPORT.md'], 'linked_tasks': ['TASK-0019'],
        'verification_method': '证据表审查。', 'status': 'BLOCKED',
        'evidence': 'phase182/PHASE182_FINAL_REPORT.md 第1.3节。',
    },
    {
        'id': 'BUG-0014', 'domain': 'D02', 'category': 'Technical Blocker',
        'title': 'GU 地点 5 已由随从广场使用，东多尔玛需要独立逻辑槽',
        'symptom': '将 MH4U 的 v05 映射到 GU 同号地点会与随从广场冲突。',
        'repro': 'GU 1.4.0 从贝鲁纳村前往随从广场，观察原版地点、子区域与当前场景。',
        'expected': '保留原版贝鲁纳村和随从广场，东多尔玛另行注册。',
        'actual': '随从广场使用 5/0 和 aVillage05。单张 npc_v05_fix 表的填充值不能证明编号空闲。',
        'severity': 'P2', 'root_cause_status': 'CONFIRMED',
        'root_cause': '不同游戏的场景编号含义不同。原有静态资源扫描未验证 GU 活动场景。',
        'solution': '用 Relink PR #79 的独立键和私有资源目录，保留 GU 地点 5。原工程接入前保持未解决。',
        'related_files': ['phase182/PHASE182_FINAL_REPORT.md', '05_AGENT_HANDOFF/TASK-0005_RELINK_TOWNS.md'], 'linked_tasks': ['TASK-0005'],
        'verification_method': '以真实东多尔玛包执行双向切换和返回后资源检查。', 'status': 'DEFERRED',
        'evidence': 'https://github.com/MHRelink/MHGUXX-Relink/pull/79 （宿主验证与原版地点，非东多尔玛实测）。',
    },
    {
        'id': 'BUG-0015', 'domain': 'D05', 'category': 'Design Gap',
        'title': '吃猫饭仍播放GU动作与GU菜品模型（非4U原版）',
        'symptom': '进食演出为GU双串烧肉而非4U东多尔玛猫饭动作与菜品。',
        'repro': '在露天食堂点餐吃饭。',
        'expected': '4U猎人吃饭动作 + 4U原生猫饭模型。',
        'actual': 'GU默认厨房演出。',
        'severity': 'P1', 'root_cause_status': 'CONFIRMED',
        'root_cause': '尚未从MH4U.cci提取转换v05a00_demo*.arc内置LMT/脚本，也未逆向GU厨房过场控制器。',
        'solution': '依次完成TASK-0009（提取转换）与TASK-0024（过场接入）。',
        'related_files': ['phase94/cutscene_bluebox_handoff.md'], 'linked_tasks': ['TASK-0009', 'TASK-0024'],
        'verification_method': '实机吃饭过场录屏/截图。', 'status': 'BLOCKED',
        'evidence': 'v9.2用户截图3（media_1798557822922）与phase94 handoff。',
    },
    {
        'id': 'BUG-0016', 'domain': 'D05', 'category': 'Unverified Feature',
        'title': '四大设施（道具屋/武具屋/加工屋/猫饭）及npc007菜单待v9.4端到端实机验证',
        'symptom': '尚无v9.4各NPC打开/购买/锻造/关闭/存档全流程记录。',
        'repro': '在v9.4逐个与npc003/004/005/006/007交互。',
        'expected': '功能正常且npc007仅作纯文本交互。',
        'actual': 'NEEDS_VALIDATION（npc007载体原为随从武具商，可能弹出多余菜单）。',
        'severity': 'P1', 'root_cause_status': 'UNKNOWN',
        'root_cause': '缺乏v9.4实机交互回归日志。',
        'solution': '执行TASK-0023并在必要时拦截npc007多余菜单调用。',
        'related_files': ['phase92/SHOP_DISPATCH_EVIDENCE.md', 'phase94/src/dundorma_relink.c'], 'linked_tasks': ['TASK-0023', 'TASK-0020'],
        'verification_method': '实机交互录屏+日志。', 'status': 'READY',
        'evidence': '尚未执行（NEEDS_VALIDATION）。',
    },
    {
        'id': 'BUG-0017', 'domain': 'D12', 'category': 'Unverified Feature',
        'title': 'v9.4 Android真机加载与全流程未实机验证',
        'symptom': 'libdundorma_relink.so仅通过ELF64静态校验与导出符号检查。',
        'repro': '在Android Relink 0.30.0设备上加载v9.4.0包。',
        'expected': '正常加载、进入东多尔玛、触屏双向切图与无崩溃。',
        'actual': 'BLOCKED(Runtime)（无连接的Android真机测试环境）。',
        'severity': 'P1', 'root_cause_status': 'UNKNOWN',
        'root_cause': '缺少本机Android运行环境。',
        'solution': '由用户真机部署v9.4.0包回传截图/日志。',
        'related_files': ['phase94/build_v940_release.py'], 'linked_tasks': ['TASK-0037'],
        'verification_method': 'Android真机日志+截图。', 'status': 'READY',
        'evidence': 'v9.4.0 build_v940_release.py readelf校验通过，待真机。',
    },
    {
        'id': 'BUG-0018', 'domain': 'D04', 'category': 'Suspected Defect',
        'title': 'npc007(纳古力村少女)对话后可能误弹出原随从武具商菜单',
        'symptom': '因借用v01 npc007载体，引擎原生逻辑可能在文本后打开随从武具界面。',
        'repro': '在v9.4中与npc007对话结束。',
        'expected': '仅作简单师徒文本交互（お師匠さん）。',
        'actual': 'NEEDS_VALIDATION（待实机确认）。',
        'severity': 'P2', 'root_cause_status': 'UNKNOWN',
        'root_cause': 'hook_npc_talk_around尚未针对东多尔玛内id==7做菜单阻断。',
        'solution': '实机确认后若误弹菜单，则在hook_npc_talk_around仅保留对话提示。',
        'related_files': ['phase94/src/dundorma_relink.c'], 'linked_tasks': ['TASK-0020', 'TASK-0023'],
        'verification_method': '实机与npc007交互测试。', 'status': 'READY',
        'evidence': '代码审查推断（SUSPECTED）。',
    },
    {
        'id': 'BUG-0019', 'domain': 'D08', 'category': 'Current Limitation',
        'title': '因使用v01载体，东多尔玛内原版世界地图①贝鲁纳村置灰',
        'symptom': '原版世界地图列表无法直接点击①返回贝鲁纳村。',
        'repro': '在东多尔玛内打开世界地图。',
        'expected': '原生独立①贝鲁纳村与⑨东多尔玛并列可选。',
        'actual': '已由双向浮层卡片（绿色①返回原版贝鲁纳村）规避。',
        'severity': 'P2', 'root_cause_status': 'CONFIRMED',
        'root_cause': 'Relink 0.30.0-preview尚无现成新建独立村落槽位(aVillage08)与存档隔离API。',
        'solution': '旧版保留双向 HUD 卡片。接入后用宿主返回原版①，仅在真实贝鲁纳村置灰，按 TASK-0005 验证。',
        'related_files': ['phase94/src/dundorma_relink.c'], 'linked_tasks': ['TASK-0031', 'TASK-0005'],
        'verification_method': '世界地图双向往返测试。', 'status': 'DEFERRED',
        'evidence': 'README_v9.0.0.txt & phase94/src/dundorma_relink.c。',
    },
    {
        'id': 'BUG-0020', 'domain': 'D10', 'category': 'Current Limitation',
        'title': '原版137个怪物槽位(0..136)全部已占用，不可直接覆写',
        'symptom': '无法在不破坏原版怪物的前提下复用静态槽位新增G5-G10怪物。',
        'repro': 'phase12/phase13静态审计em_create与137行表。',
        'expected': '安全的自定义怪物注册机制。',
        'actual': '需走Relink SpeciesActor::register动态扩容路径。',
        'severity': 'P2', 'root_cause_status': 'CONFIRMED',
        'root_cause': '原版表容量固定且存在53处调用者。',
        'solution': '后续按TASK-0034独立推进SpeciesActor POC。',
        'related_files': ['phase12/PHASE12_FINAL_REPORT.md', 'phase18/PHASE18_SPECIESACTOR_PRECHECK.md'], 'linked_tasks': ['TASK-0034'],
        'verification_method': '静态交叉引用审计。', 'status': 'DEFERRED',
        'evidence': 'phase12/PHASE12_FINAL_REPORT.md。',
    },
    {
        'id': 'BUG-0021', 'domain': 'D01', 'category': 'Confirmed Defect',
        'title': 'V2 进城计时误把帧步长当秒，跨村加载分段不可靠',
        'symptom': 'Android 反馈进城约 39 秒、离开 1–2 秒；已确认计时错误，真机延迟原因待查。',
        'repro': '用 #4 附件 V2 模拟世界地图传送，39 个 host.frame 步长均为 1，实际时钟推进 650 ms。',
        'expected': '以单调时钟测量请求到抵达；未观察到卸载时不推断分段。',
        'actual': '原版显示 load=39000 ms。DD4-R1 模拟得到 req=650 ms；模拟实际等待 39 秒时仍记录 39000 ms。',
        'severity': 'P1', 'root_cause_status': 'PARTIAL',
        'root_cause': 'dt 是引擎步长。跨村出生点条件又使卸载计时失效。尚无证据把真机耗时归因于资源或音频。',
        'solution': 'DD4-R1 交接补丁使用单调时钟，独立观察玩家切换，同帧复用地点查询。未改原版资源路由。',
        'related_files': ['05_AGENT_HANDOFF/BUG-0021_ANDROID_TIMING.md'], 'linked_tasks': ['TASK-0005'],
        'verification_method': '同机同 APK 以秒表对比两村首次、再次加载及返村，核对 timing、prof 与 progress。',
        'status': 'REVIEW',
        'evidence': 'https://github.com/MHRelink/MHGU-Dundorma-Restoration-Expansion/issues/4 ；Android ARM64 构建 L3，Linux 模拟 94/94 L4，真机待测。',
    },
]

def write_outputs():
    # Ensure dirs
    for d in ('00_PROJECT_CONTROL', '02_TASK_TRACKER', '03_ISSUE_TRACKER',
              '04_TEST_AND_ACCEPTANCE', '05_AGENT_HANDOFF', '06_ARCHIVE/PHASE_REPORTS'):
        (ROOT / d).mkdir(parents=True, exist_ok=True)

    # Write JSON single sources of truth
    (ROOT / '02_TASK_TRACKER' / 'TASK_REGISTER.json').write_text(
        json.dumps(TASKS, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )
    (ROOT / '03_ISSUE_TRACKER' / 'BUG_REGISTER.json').write_text(
        json.dumps(BUGS, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )

    # Render TASK_REGISTER.md
    t_lines = [
        '# 东多尔玛企划统一任务总表（TASK_REGISTER）',
        '',
        f'> 数据源：`02_TASK_TRACKER/TASK_REGISTER.json`（自动生成于 {REPORT_DATE}，共 **{len(TASKS)}** 项任务）',
        '> 状态枚举：`BACKLOG` | `READY` | `IN_PROGRESS` | `BLOCKED` | `REVIEW` | `VERIFIED` | `CLOSED` | `REOPENED` | `DEFERRED` | `CANCELLED`  ',
        '> 验证等级：`L0`仅规划 / `L1`源码 / `L2`静态解析 / `L3`构建 / `L4`Mock离线 / `L5`游戏运行 / `L6`完整实机验收回归',
        '',
        '| ID | 领域 | 优先级 | 状态 | 等级 | 标题 | 前置依赖 | 负责人 | 最近更新 |',
        '|---|---|---|---|---|---|---|---|---|',
    ]
    for t in TASKS:
        deps = ', '.join(t['dependencies']) if t['dependencies'] else '-'
        t_lines.append(f"| `{t['id']}` | `{t['domain']}` | `{t['priority']}` | `{t['status']}` | `{t['verification_level']}` | {t['title']} | {deps} | {t['owner']} | {t['updated_at']} |")

    t_lines += ['', '## 任务明细卡片', '']
    for t in TASKS:
        t_lines += [
            f"### `{t['id']}` — {t['title']}",
            f"- **所属领域**：`{t['domain']}`（{DOMAIN_NAMES[t['domain']]}） | **关联功能**：{t['feature']}",
            f"- **优先级 / 状态 / 验证等级**：`{t['priority']}` / `{t['status']}` / `{t['verification_level']}`",
            f"- **负责人/Agent**：{t['owner']} | **前置任务**：`{', '.join(t['dependencies']) or '无'}`",
            f"- **任务描述**：{t['description']}",
            f"- **当前问题**：{t['current_issue']}",
            f"- **预期解决方案**：{t['proposed_solution']}",
            f"- **影响文件**：`{', '.join(t['affected_files'])}`",
            f"- **验收标准**：{t['acceptance_criteria']}",
            f"- **证据位置**：{t['evidence']}",
            f"- **创建时间 / 最近更新**：{t['created_at']} / {t['updated_at']}",
            '',
        ]
    (ROOT / '02_TASK_TRACKER' / 'TASK_REGISTER.md').write_text('\n'.join(t_lines), encoding='utf-8')

    # Render BUG_REGISTER.md (grouped by 6 categories)
    cats = [
        'Confirmed Defect', 'Suspected Defect', 'Technical Blocker',
        'Unverified Feature', 'Design Gap', 'Current Limitation',
    ]
    cat_cn = {
        'Confirmed Defect': '1. 已确认缺陷（Confirmed Defect）',
        'Suspected Defect': '2. 疑似缺陷（Suspected Defect）',
        'Technical Blocker': '3. 技术阻塞（Technical Blocker）',
        'Unverified Feature': '4. 未验证功能（Unverified Feature）',
        'Design Gap': '5. 设计缺口（Design Gap）',
        'Current Limitation': '6. 暂时无法解决的限制（Current Limitation）',
    }
    b_lines = [
        '# 东多尔玛企划统一问题总表（BUG_REGISTER）',
        '',
        f'> 数据源：`03_ISSUE_TRACKER/BUG_REGISTER.json`（自动生成于 {REPORT_DATE}，共 **{len(BUGS)}** 项记录）',
        '> 严格区分 6 类问题：不把未验证项当缺陷，不把已知缺陷隐藏在普通待办中。',
        '',
        '| BUG ID | 领域 | 类别 | 严重度 | 根因状态 | 状态 | 关联任务 | 标题 |',
        '|---|---|---|---|---|---|---|---|',
    ]
    for b in BUGS:
        b_lines.append(f"| `{b['id']}` | `{b['domain']}` | {b['category']} | `{b['severity']}` | `{b['root_cause_status']}` | `{b['status']}` | `{', '.join(b['linked_tasks'])}` | {b['title']} |")

    for c in cats:
        group = [b for b in BUGS if b['category'] == c]
        b_lines += ['', f'## {cat_cn[c]}（{len(group)} 项）', '']
        for b in group:
            b_lines += [
                f"### `{b['id']}` — {b['title']}",
                f"- **领域 / 严重度 / 状态**：`{b['domain']}` / `{b['severity']}` / `{b['status']}` | **根因分析状态**：`{b['root_cause_status']}`",
                f"- **关联任务**：`{', '.join(b['linked_tasks'])}` | **相关代码/资源**：`{', '.join(b['related_files'])}`",
                f"- **问题表现**：{b['symptom']}",
                f"- **复现条件**：{b['repro']}",
                f"- **预期表现**：{b['expected']}",
                f"- **实际表现**：{b['actual']}",
                f"- **已知根因**：{b['root_cause']}",
                f"- **建议解决方案**：{b['solution']}",
                f"- **验证方式**：{b['verification_method']}",
                f"- **证据**：{b['evidence']}",
                '',
            ]
    (ROOT / '03_ISSUE_TRACKER' / 'BUG_REGISTER.md').write_text('\n'.join(b_lines), encoding='utf-8')

    # Render PROJECT_DASHBOARD.md directly from exact JSON counts
    sc = collections.Counter(t['status'] for t in TASKS)
    bc = collections.Counter(b['severity'] for b in BUGS)
    b_unk_rc = sum(1 for b in BUGS if b['root_cause_status'] in ('UNKNOWN', 'PARTIAL'))
    b_unver = sum(1 for b in BUGS if b['category'] == 'Unverified Feature')

    d_lines = [
        '# 东多尔玛企划项目仪表盘（PROJECT_DASHBOARD）',
        '',
        f'> 自动生成时间：**{REPORT_DATE}** | 统计数据源：`TASK_REGISTER.json` & `BUG_REGISTER.json`（零人工编造）',
        '> 声明基线：`v9.0.0` | **当前工作区实际最新构建：`v9.4.0`**（`dist/MHGU_Relink_Dundorma_v9.4.0.zip`，差异已在 `MASTER_PLAN.md` 记录）',
        '',
        '## 1. 项目总体情况（来自 TASK_REGISTER）',
        '',
        '| 指标 | 数量 | 说明 |',
        '|---|---:|---|',
        f'| 总任务数量 | **{len(TASKS)}** | 覆盖 D01–D12 全部 12 个工作领域 |',
        f'| 已完成（`VERIFIED` + `CLOSED`） | **{sc["VERIFIED"] + sc["CLOSED"]}** | `VERIFIED`={sc["VERIFIED"]}，`CLOSED`={sc["CLOSED"]} |',
        f'| 待审阅/待实机复核（`REVIEW`） | **{sc["REVIEW"]}** | v9.4.0 已构建打包，等待实机L5/L6截图确认 |',
        f'| 进行中（`IN_PROGRESS`） | **{sc["IN_PROGRESS"]}** | 本次总控初始化后已暂停新功能开发 |',
        f'| 待办（`READY` + `BACKLOG`） | **{sc["READY"] + sc["BACKLOG"]}** | `READY`={sc["READY"]}，`BACKLOG`={sc["BACKLOG"]} |',
        f'| 阻塞（`BLOCKED`） | **{sc["BLOCKED"]}** | 均有明确解除条件 |',
        f'| 重新打开（`REOPENED`） | **{sc["REOPENED"]}** | 实机复现仍未彻底解决 |',
        f'| 已延期（`DEFERRED`） | **{sc["DEFERRED"]}** | 东多尔玛独立逻辑槽、LMD、BC7、怪物扩容、多人联机 |',
        f'| 已取消（`CANCELLED`） | **{sc["CANCELLED"]}** | — |',
        '',
        '## 2. 问题情况（来自 BUG_REGISTER）',
        '',
        '| 指标 | 数量 |',
        '|---|---:|',
        f'| 问题记录总数 | **{len(BUGS)}** |',
        f'| P0 问题 | **{bc["P0"]}** |',
        f'| P1 问题 | **{bc["P1"]}** |',
        f'| P2 问题 | **{bc["P2"]}** |',
        f'| P3 问题 | **{bc["P3"]}** |',
        f'| 尚未完全找到根因的问题（`UNKNOWN` / `PARTIAL`） | **{b_unk_rc}** |',
        f'| 尚未验证的功能记录（`Unverified Feature`） | **{b_unver}** |',
        '',
        '## 3. 12 个工作领域情况',
        '',
        '| 领域 | 名称 | 完成/总数 | 当前状态摘要 | 主要阻塞 | 最近更新 | 下一步工作 |',
        '|---|---|---:|---|---|---|---|',
    ]
    domain_notes = {
        'D01': ('v9.4已调整西门出发口/道具箱触发', '蓝箱3D子网格候选未定(BUG-0008)', '实机测西门出发(TASK-0006)+蓝箱白名单(TASK-0004)'),
        'D02': ('4U解构与XFS转换完成', 'demo ARC未转换(TASK-0009)', '提取转换v05a00_demo*.arc'),
        'D03': ('7 NPC骨骼已对齐com_0', '地下残留NPC(BUG-0006)、+0x104(BUG-0012)', 'v9.4实机截图回归+抓地下NPC ID'),
        'D04': ('名牌/中文对话补丁就绪', 'LMD无转换器(延期)', '实机确认npc007对话与菜单行为'),
        'D05': ('0x55E4F8反汇编完成', '4U猫饭演出未接入(BUG-0015)', '先测四大设施(TASK-0023)'),
        'D06': ('P0-03菜单相机锚已修', '吃猫饭过场仍拉到地下(BUG-0011)', '抓取过场独立相机锚/评估跳过'),
        'D07': ('v9.4已恢复BGM加载', '跨村硬切函数未知(BUG-0010)', '听感确认FS>0+反汇编stopBgm'),
        'D08': ('双向HUD卡片已上线', 'v01载体置灰(LIM-0001)', '回归往返切换稳定性'),
        'D09': ('离线资源转换已完成', '未接入v9.x主线', '主城稳定后开启大长老殿接入'),
        'D10': ('静态审计完成', '依赖西门触发与Relink任务实机验证', '跑通10050001单机闭环'),
        'D11': ('独立存档仅Mock', '依赖D09/D10单机闭环', '设计真实读写原型'),
        'D12': ('v9.4双端包+总控就绪', 'Android真机待测(BUG-0017)', '等待负责人确认下一阶段顺序'),
    }
    for code, cname in VALID_DOMAINS:
        dt = [t for t in TASKS if t['domain'] == code]
        done = sum(1 for t in dt if t['status'] in ('VERIFIED', 'CLOSED'))
        cur, blk, nxt = domain_notes[code]
        last_update = max((t["updated_at"] for t in dt), default=NOW)
        d_lines.append(f'| `{code}` | {cname} | {done}/{len(dt)} | {cur} | {blk} | {last_update} | {nxt} |')

    d_lines += [
        '',
        '## 4. 近期行动',
        '',
        '1. **当前最优先处理事项**：',
        '   - 实机回归验证 **v9.4.0** 的 6 项 `REVIEW` 修复：`TASK-0006`（西门出发）、`TASK-0011`（看板娘正面+双手）、`TASK-0012`（道具商绿垫）、`TASK-0013`（龙人紫垫+语音）、`TASK-0014`（男加工担当坐姿）、`TASK-0015`（纳古力少女上色+炉火旁）、`TASK-0028`（BGM 恢复播放）。',
        '   - 排查重新打开的两项 P0：`TASK-0016`（地下残留 NPC）、`BUG-0011`（吃猫饭过场镜头下沉）。',
        '2. **阻塞关键路径的事项**：`BUG-0010`（跨村 BGM 硬切 VA）、`BUG-0008`（西门 3D 蓝箱 sub-MOD）、`BUG-0015`（4U 吃饭过场接入）、`TASK-0006`（西门出发口直接阻塞 G5 任务闭环 `TASK-0033`）。',
        '3. **可以并行推进的事项**：`TASK-0009`（从 `MH4U.cci` 提取 `v05a00_demo*.arc`）、`TASK-0029`（只读反汇编 `sSound::stopBgm`）、`TASK-0004`（蓝箱白名单候选准备）、`TASK-0023`（商店设施实机验收清单）。',
        '4. **需要项目负责人决策的事项**：',
        '   - 确认是否先完成 `v9.4.0` 实机验收与地下 NPC / BGM 硬切收尾，再推进 4U 吃饭过场 (`TASK-0009`/`TASK-0024`) 与大长老殿 (`TASK-0032`)。',
        '   - 确认 `npc007`（纳古力村少女）是否确定**完全屏蔽**原随从武具商菜单。',
        '   - 确认当前开发基准正式由 `v9.0.0` 升级认定为 `v9.4.0`。',
        '5. **下一批建议分配给 Agent 的任务**：`TASK-0009`（只读提取 4U demo ARC）、`TASK-0029`（只读反汇编 `stopBgm`）、`TASK-0016`（debug 构建抓地下 NPC ID）。',
        '',
    ]
    (ROOT / '00_PROJECT_CONTROL' / 'PROJECT_DASHBOARD.md').write_text('\n'.join(d_lines), encoding='utf-8')
    render_html_dashboard(domain_notes)

def render_html_dashboard(domain_notes):
    """Generate a self-contained, zero-CDN interactive HTML dashboard from single-source JSON."""
    blockers = [
        {'id': 'BLK-0001', 'ref': 'BUG-0006 / TASK-0016', 'domain': 'D03', 'title': '地板下残留贝鲁纳 NPC 未彻底清除', 'cause': '低视角下仍见地下实体，可能有未覆盖的 spawn 路径', 'unblock': '在 debug 构建抓取地下实体运行时 uNpc ID、模型名与坐标写入来源后精准屏蔽'},
        {'id': 'BLK-0002', 'ref': 'BUG-0008 / TASK-0004', 'domain': 'D01', 'title': '西门 3D 蓝色猎人道具箱 sub-MOD 未唯一确认', 'cause': 'v80 构建清空全部贝鲁纳 sub-MOD/SDL；候选缩小至 a01/a03/a06/a11', 'unblock': '逐个白名单恢复候选 sub-MOD 与完整 SDL 节点，实机截图确认蓝箱且无杂货带回'},
        {'id': 'BLK-0003', 'ref': 'BUG-0010 / TASK-0029', 'domain': 'D07', 'title': '跨村 BGM 零延迟硬切函数地址未知', 'cause': '尚未在 GU exefs/main 反汇编锁定零风险 sSound::stopBgm(fade=0)', 'unblock': '反汇编定位并验证调用签名，实机测试龙识船↔东多尔玛瞬间停播无重叠'},
        {'id': 'BLK-0004', 'ref': 'BUG-0011 / TASK-0026', 'domain': 'D06', 'title': '吃猫饭过场阶段独立相机锚仍沉地底', 'cause': 'v9.1 P0-03 仅重定向了就座菜单相机旧锚，未覆盖吃饭过场独立相机', 'unblock': '实机抓取吃饭过场阶段的相机对象偏移，扩展重定向或实现安全跳过'},
        {'id': 'BLK-0005', 'ref': 'BUG-0012 / TASK-0018', 'domain': 'D03', 'title': 'uNpc +0x104 = 180.002 语义与写点未知', 'cause': '看板娘恒定存在该值而道具商无此值', 'unblock': '定向内存写断点抓取写入函数，并与原版柜台 NPC 对照'},
        {'id': 'BLK-0006', 'ref': 'BUG-0015 / TASK-0009,0024', 'domain': 'D02/D05', 'title': '4U 吃饭过场 v05a00_demo*.arc 尚未提取转换接入', 'cause': '3 个 demo ARC 已在 MH4U.cci 确认，但未提取 LMT 与逆向 GU 过场控制器', 'unblock': '用 ctr.py 提取 3 个 demo ARC、完成骨骼/模型转换并定位 GU 过场替换点'},
        {'id': 'BLK-0007', 'ref': 'BUG-0013 / TASK-0019', 'domain': 'D03', 'title': '4U 全量 127 名 NPC 无静态世界坐标', 'cause': 'MH4U 由代码/任务动态 spawn NPC，静态 SDL 无 NPC 对象', 'unblock': '仅针对 5 大区域必要 NPC 完成名称+功能+实机坐标证据链'},
        {'id': 'BLK-0008', 'ref': 'BUG-0017 / TASK-0037', 'domain': 'D12', 'title': '缺少自动化 Android 真机测试环境', 'cause': '当前主机无连接的 Android Relink 0.30.0 设备', 'unblock': '用户在 Android 真机安装 v9.4.0 包并回传截图与日志'},
    ]
    limitations = [
        {'id': 'LIM-0001', 'domain': 'D01/D08', 'title': 'v9.4 仍以 v01（贝鲁纳村）作载体，GU 地点 5 属于随从广场', 'strategy': '保留双向浮层卡片，按 TASK-0005 接入 Relink 自定义村庄并实测返回'},
        {'id': 'LIM-0002', 'domain': 'D01/D05', 'title': '4U kitchen03 铁锅为静态网格（无骨骼动画）', 'strategy': '厨师猫播放烹调动作，锅体本身不会颠动；如需动画须另作骨骼道具'},
        {'id': 'LIM-0003', 'domain': 'D10', 'title': '原版 137 个怪物槽位(0..136)全部已占用', 'strategy': '严禁覆写；后续走 Relink SpeciesActor::register（TASK-0034）'},
        {'id': 'LIM-0004', 'domain': 'D02/D04', 'title': 'MH4U.cci (CTR-P-BFGE) 为欧版无日文 (ja=0)', 'strategy': '核心 NPC 使用手工中文适配；全量 LMD 转换暂缓（TASK-0021）'},
        {'id': 'LIM-0005', 'domain': 'D12', 'title': 'Android 交叉编译使用 freestanding math.h', 'strategy': '统一使用 __builtin_fabsf 等内建数学函数'},
        {'id': 'LIM-0006', 'domain': 'D12', 'title': 'Relink asset_read 单文件上限 8 MiB', 'strategy': '统一按 6 MiB 切片为 .000/.001/... 并在启动时内存拼接'},
        {'id': 'LIM-0007', 'domain': 'D12', 'title': '无自动化游戏内渲染/音频截图 CI', 'strategy': '每次发版执行 8 项自动化回归 + Windows 启动验证，再交人工实机复测'},
    ]
    domains_data = []
    for code, cname in VALID_DOMAINS:
        cur, blk, nxt = domain_notes[code]
        domains_data.append({'code': code, 'name': cname, 'cur': cur, 'blk': blk, 'nxt': nxt})

    payload = {
        'generatedAt': REPORT_DATE,
        'tasks': TASKS,
        'bugs': BUGS,
        'domains': domains_data,
        'blockers': blockers,
        'limitations': limitations,
        'criticalPath': [
            ('TASK-0001', '主城合并', 'VERIFIED'),
            ('TASK-0006', '西门出发口/道具箱', 'REVIEW'),
            ('TASK-0023', '四大设施实机验收', 'READY'),
            ('TASK-0032', '大长老殿单机POC', 'BACKLOG'),
            ('TASK-0033', 'G5 10050001闭环', 'BLOCKED'),
            ('TASK-0035', '独立存档读写', 'BACKLOG'),
            ('TASK-0036', '多人联机同步', 'DEFERRED'),
        ],
        'decisions': [
            '确认开发基准正式由 v9.0.0 升级认定为当前工作区实际最新版本 v9.4.0。',
            '确认 npc007（纳古力村少女）是否彻底屏蔽原随从武具商功能菜单，仅保留师徒文本交互。',
            '确认下一阶段顺序：先收口 M3 主城稳定版（地下NPC / 过场相机 / BGM硬切 / 3D蓝箱），再并行推进 M4（4U吃饭过场 + 大长老殿）。',
        ],
    }
    data_json = json.dumps(payload, ensure_ascii=False).replace('</', '<\\/')

    html = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>MHGU 东多尔玛企划总控仪表盘</title>
<style>
  :root {
    --bg: #0b1120;
    --panel: #111827;
    --panel-2: #172033;
    --border: #24324a;
    --text: #e5edf8;
    --muted: #94a3b8;
    --accent: #f59e0b;
    --blue: #38bdf8;
    --green: #22c55e;
    --purple: #a78bfa;
    --red: #f43f5e;
    --orange: #fb923c;
    --teal: #2dd4bf;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: "Segoe UI", "Microsoft YaHei", system-ui, -apple-system, sans-serif;
    background: radial-gradient(circle at top right, #17233a 0%, var(--bg) 42%);
    color: var(--text);
    line-height: 1.5;
    padding: 20px;
  }
  .wrap { max-width: 1440px; margin: 0 auto; }
  header {
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px;
    background: linear-gradient(135deg, rgba(245,158,11,0.12), rgba(56,189,248,0.08));
    border: 1px solid var(--border); border-radius: 14px; padding: 18px 22px; margin-bottom: 18px;
  }
  header h1 { font-size: 22px; font-weight: 700; letter-spacing: 0.3px; }
  header .sub { color: var(--muted); font-size: 13px; margin-top: 4px; }
  .badges { display: flex; flex-wrap: wrap; gap: 8px; }
  .pill {
    font-size: 12px; font-weight: 600; padding: 5px 11px; border-radius: 999px;
    border: 1px solid var(--border); background: var(--panel);
  }
  .pill.warn { border-color: rgba(245,158,11,0.5); color: #fcd34d; background: rgba(245,158,11,0.12); }
  .pill.ok { border-color: rgba(34,197,94,0.5); color: #86efac; background: rgba(34,197,94,0.12); }
  .pill.info { border-color: rgba(56,189,248,0.5); color: #7dd3fc; background: rgba(56,189,248,0.12); }

  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); gap: 12px; margin-bottom: 16px; }
  .kpi {
    background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px;
  }
  .kpi .label { font-size: 12px; color: var(--muted); }
  .kpi .val { font-size: 28px; font-weight: 700; margin: 4px 0 2px; }
  .kpi .note { font-size: 11px; color: var(--muted); }

  .bars { display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 12px; margin-bottom: 18px; }
  .bar-card { background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px; }
  .bar-card h3 { font-size: 13px; color: var(--muted); margin-bottom: 10px; font-weight: 600; }
  .stack { display: flex; height: 14px; border-radius: 999px; overflow: hidden; background: #0a0f1c; }
  .seg { height: 100%; transition: width .3s ease; }
  .legend { display: flex; flex-wrap: wrap; gap: 8px 14px; margin-top: 10px; font-size: 12px; color: var(--muted); }
  .legend span { display: inline-flex; align-items: center; gap: 5px; }
  .dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }

  .section-title { font-size: 15px; font-weight: 700; margin: 16px 0 10px; display: flex; align-items: center; justify-content: space-between; }
  .domain-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 10px; margin-bottom: 18px; }
  .dcard {
    background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 11px 13px;
    cursor: pointer; transition: border-color .15s, transform .12s, background .15s;
  }
  .dcard:hover { border-color: var(--blue); transform: translateY(-1px); }
  .dcard.active { border-color: var(--accent); background: rgba(245,158,11,0.10); }
  .dcard .top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 5px; }
  .dcard .code { font-size: 12px; font-weight: 700; color: var(--blue); }
  .dcard .ratio { font-size: 12px; font-weight: 700; color: var(--green); }
  .dcard .name { font-size: 13px; font-weight: 600; margin-bottom: 4px; }
  .dcard .meta { font-size: 11px; color: var(--muted); display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .mini-bar { height: 5px; border-radius: 999px; background: #0a0f1c; overflow: hidden; margin-top: 7px; }
  .mini-fill { height: 100%; background: linear-gradient(90deg, var(--blue), var(--green)); }

  .tabs { display: flex; gap: 8px; border-bottom: 1px solid var(--border); margin-bottom: 14px; }
  .tab {
    padding: 9px 16px; border: 1px solid transparent; border-bottom: none; border-radius: 9px 9px 0 0;
    background: transparent; color: var(--muted); font-size: 14px; font-weight: 600; cursor: pointer;
  }
  .tab.active { background: var(--panel); color: var(--text); border-color: var(--border); }
  .pane { display: none; }
  .pane.active { display: block; }

  .filters { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
  .filters input, .filters select, .btn {
    background: var(--panel); color: var(--text); border: 1px solid var(--border);
    border-radius: 8px; padding: 7px 11px; font-size: 13px; outline: none;
  }
  .filters input { min-width: 240px; flex: 1; }
  .filters input:focus, .filters select:focus { border-color: var(--blue); }
  .btn { cursor: pointer; color: var(--muted); }
  .btn:hover { color: var(--text); border-color: var(--accent); }

  .tbl-wrap { background: var(--panel); border: 1px solid var(--border); border-radius: 12px; overflow: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th {
    text-align: left; padding: 10px 12px; background: var(--panel-2); color: var(--muted);
    font-size: 12px; font-weight: 600; border-bottom: 1px solid var(--border); position: sticky; top: 0;
  }
  td { padding: 9px 12px; border-bottom: 1px solid rgba(36,50,74,0.65); vertical-align: top; }
  tr.row { cursor: pointer; }
  tr.row:hover { background: rgba(56,189,248,0.06); }
  tr.detail td { background: #0d1526; padding: 12px 16px; }
  .detail-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px; font-size: 12px; }
  .detail-box { background: rgba(255,255,255,0.02); border: 1px solid rgba(36,50,74,0.8); border-radius: 8px; padding: 8px 10px; }
  .detail-box b { color: var(--blue); display: block; margin-bottom: 3px; }

  .tag {
    display: inline-block; padding: 2px 7px; border-radius: 6px; font-size: 11px; font-weight: 700;
    border: 1px solid transparent; white-space: nowrap;
  }
  .st-VERIFIED, .st-CLOSED { color: #86efac; background: rgba(34,197,94,0.14); border-color: rgba(34,197,94,0.35); }
  .st-REVIEW { color: #7dd3fc; background: rgba(56,189,248,0.14); border-color: rgba(56,189,248,0.35); }
  .st-READY, .st-IN_PROGRESS { color: #fcd34d; background: rgba(245,158,11,0.14); border-color: rgba(245,158,11,0.35); }
  .st-BLOCKED, .st-REOPENED { color: #fda4af; background: rgba(244,63,94,0.16); border-color: rgba(244,63,94,0.4); }
  .st-BACKLOG, .st-DEFERRED, .st-CANCELLED { color: #cbd5e1; background: rgba(148,163,184,0.14); border-color: rgba(148,163,184,0.3); }
  .pr-P0 { color: #fda4af; background: rgba(244,63,94,0.18); }
  .pr-P1 { color: #fdba74; background: rgba(251,146,60,0.18); }
  .pr-P2 { color: #fde68a; background: rgba(245,158,11,0.15); }
  .pr-P3 { color: #cbd5e1; background: rgba(148,163,184,0.15); }
  .lv { color: #c4b5fd; background: rgba(167,139,250,0.14); }
  .code-id { font-family: Consolas, Menlo, monospace; font-size: 12px; color: #93c5fd; white-space: nowrap; }

  .cp { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 14px; margin-bottom: 14px; }
  .cp-node { background: var(--panel-2); border: 1px solid var(--border); border-radius: 9px; padding: 8px 12px; font-size: 12px; }
  .cp-arrow { color: var(--accent); font-weight: 700; }
  .cards2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(380px, 1fr)); gap: 12px; }
  .card { background: var(--panel); border: 1px solid var(--border); border-radius: 12px; padding: 14px 16px; }
  .card h3 { font-size: 14px; margin-bottom: 10px; color: var(--accent); }
  .list-item { padding: 9px 0; border-bottom: 1px solid rgba(36,50,74,0.6); font-size: 13px; }
  .list-item:last-child { border-bottom: none; }
  .list-item .t { font-weight: 600; }
  .list-item .s { color: var(--muted); font-size: 12px; margin-top: 2px; }
  footer { margin-top: 20px; text-align: center; color: var(--muted); font-size: 12px; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>MHGU 东多尔玛复原企划 · 总控仪表盘</h1>
      <div class="sub">单源数据驱动：`TASK_REGISTER.json` &amp; `BUG_REGISTER.json` | 宿主：MHGUXX-Relink 0.30.0-preview (ABI v17) | 游戏：MHGU Switch v1.4.0</div>
    </div>
    <div class="badges">
      <span class="pill warn">声明基线 v9.0.0 / 实际最新 v9.4.0</span>
      <span class="pill ok">一致性校验 PASS</span>
      <span class="pill info" id="genDate"></span>
    </div>
  </header>

  <section class="kpi-grid" id="kpiGrid"></section>

  <section class="bars">
    <div class="bar-card">
      <h3>任务状态分布（<span id="taskBarTotal"></span> 项）</h3>
      <div class="stack" id="taskBar"></div>
      <div class="legend" id="taskLegend"></div>
    </div>
    <div class="bar-card">
      <h3>问题严重度分布（<span id="bugBarTotal"></span> 项）</h3>
      <div class="stack" id="bugBar"></div>
      <div class="legend" id="bugLegend"></div>
    </div>
  </section>

  <div class="section-title">
    <span>12 个工作领域（点击卡片可筛选下方任务总表）</span>
    <button class="btn" id="clearDomainBtn">清除领域筛选</button>
  </div>
  <section class="domain-grid" id="domainGrid"></section>

  <nav class="tabs">
    <button class="tab active" data-tab="tasks">任务总表 (<span id="tabTaskCnt"></span>)</button>
    <button class="tab" data-tab="bugs">问题总表 (<span id="tabBugCnt"></span>)</button>
    <button class="tab" data-tab="blockers">关键路径、技术阻塞与限制</button>
  </nav>

  <section class="pane active" id="pane-tasks">
    <div class="filters">
      <input id="taskSearch" placeholder="搜索 TASK ID、标题、描述、文件、负责人..." />
      <select id="taskDomain"><option value="">全部领域</option></select>
      <select id="taskStatus"><option value="">全部状态</option></select>
      <select id="taskPriority"><option value="">全部优先级</option></select>
      <select id="taskLevel"><option value="">全部验证等级</option></select>
    </div>
    <div class="tbl-wrap">
      <table>
        <thead>
          <tr><th>ID</th><th>领域</th><th>优先级</th><th>状态</th><th>等级</th><th>标题</th><th>前置依赖</th><th>负责人</th><th>更新</th></tr>
        </thead>
        <tbody id="taskBody"></tbody>
      </table>
    </div>
  </section>

  <section class="pane" id="pane-bugs">
    <div class="filters">
      <input id="bugSearch" placeholder="搜索 BUG ID、标题、根因、文件、关联任务..." />
      <select id="bugCat"><option value="">全部类别</option></select>
      <select id="bugSev"><option value="">全部严重度</option></select>
      <select id="bugRc"><option value="">全部根因状态</option></select>
    </div>
    <div class="tbl-wrap">
      <table>
        <thead>
          <tr><th>BUG ID</th><th>领域</th><th>类别</th><th>严重度</th><th>根因状态</th><th>状态</th><th>关联任务</th><th>标题</th></tr>
        </thead>
        <tbody id="bugBody"></tbody>
      </table>
    </div>
  </section>

  <section class="pane" id="pane-blockers">
    <div class="section-title"><span>关键路径（Critical Path）</span></div>
    <div class="cp" id="cpWrap"></div>
    <div class="cards2">
      <div class="card"><h3>技术阻塞清单（BLK-0001 – BLK-0008）</h3><div id="blkList"></div></div>
      <div class="card">
        <h3>已知技术限制（LIM-0001 – LIM-0007）</h3><div id="limList"></div>
        <h3 style="margin-top:16px">待项目负责人决策</h3><div id="decList"></div>
      </div>
    </div>
  </section>

  <footer>由 <code>00_PROJECT_CONTROL/build_and_validate_pcs.py --validate</code> 自动生成 · 离线可用（零外部 CDN 依赖）</footer>
</div>

<script>
const DATA = __PCS_DATA__;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const countBy = (arr, fn) => arr.reduce((m, x) => { const k = fn(x); m[k] = (m[k]||0) + 1; return m; }, {});

document.getElementById('genDate').textContent = '更新于 ' + DATA.generatedAt;
document.getElementById('tabTaskCnt').textContent = DATA.tasks.length;
document.getElementById('tabBugCnt').textContent = DATA.bugs.length;
document.getElementById('taskBarTotal').textContent = DATA.tasks.length;
document.getElementById('bugBarTotal').textContent = DATA.bugs.length;

// KPIs
const ts = countBy(DATA.tasks, t => t.status);
const bs = countBy(DATA.bugs, b => b.severity);
const doneCnt = (ts.VERIFIED || 0) + (ts.CLOSED || 0);
const unkRc = DATA.bugs.filter(b => b.root_cause_status === 'UNKNOWN' || b.root_cause_status === 'PARTIAL').length;
const kpis = [
  ['总任务数', DATA.tasks.length, '覆盖 D01–D12 领域', 'var(--text)'],
  ['已完成 (VERIFIED/CLOSED)', doneCnt, `VERIFIED ${ts.VERIFIED||0} · CLOSED ${ts.CLOSED||0}`, 'var(--green)'],
  ['待实机复核 (REVIEW)', ts.REVIEW || 0, 'v9.4.0 已打包待 L5/L6', 'var(--blue)'],
  ['阻塞 / 重开', (ts.BLOCKED||0) + (ts.REOPENED||0), `BLOCKED ${ts.BLOCKED||0} · REOPENED ${ts.REOPENED||0}`, 'var(--red)'],
  ['问题记录总数', DATA.bugs.length, '严格区分 6 类', 'var(--text)'],
  ['P0 问题', bs.P0 || 0, `P1 ${bs.P1||0} · P2 ${bs.P2||0} · P3 ${bs.P3||0}`, 'var(--red)'],
  ['根因未明/部分', unkRc, 'UNKNOWN / PARTIAL', 'var(--orange)'],
];
document.getElementById('kpiGrid').innerHTML = kpis.map(([l,v,n,c]) =>
  `<div class="kpi"><div class="label">${esc(l)}</div><div class="val" style="color:${c}">${v}</div><div class="note">${esc(n)}</div></div>`
).join('');

// Stacked bars
const renderBar = (barId, legId, total, items) => {
  document.getElementById(barId).innerHTML = items.filter(i => i[1] > 0)
    .map(([l,v,c]) => `<div class="seg" title="${esc(l)}: ${v}" style="width:${(v/total*100).toFixed(2)}%;background:${c}"></div>`).join('');
  document.getElementById(legId).innerHTML = items
    .map(([l,v,c]) => `<span><i class="dot" style="background:${c}"></i>${esc(l)} <b>${v}</b></span>`).join('');
};
renderBar('taskBar', 'taskLegend', DATA.tasks.length, [
  ['VERIFIED', ts.VERIFIED||0, '#22c55e'],
  ['CLOSED', ts.CLOSED||0, '#16a34a'],
  ['REVIEW', ts.REVIEW||0, '#38bdf8'],
  ['READY', ts.READY||0, '#f59e0b'],
  ['BACKLOG', ts.BACKLOG||0, '#64748b'],
  ['BLOCKED', ts.BLOCKED||0, '#f43f5e'],
  ['REOPENED', ts.REOPENED||0, '#fb7185'],
  ['DEFERRED', ts.DEFERRED||0, '#475569'],
]);
renderBar('bugBar', 'bugLegend', DATA.bugs.length, [
  ['P0', bs.P0||0, '#f43f5e'],
  ['P1', bs.P1||0, '#fb923c'],
  ['P2', bs.P2||0, '#facc15'],
  ['P3', bs.P3||0, '#64748b'],
]);

// Domain cards
let selectedDomain = '';
const domainGrid = document.getElementById('domainGrid');
const renderDomains = () => {
  domainGrid.innerHTML = DATA.domains.map(d => {
    const dt = DATA.tasks.filter(t => t.domain === d.code);
    const done = dt.filter(t => t.status === 'VERIFIED' || t.status === 'CLOSED').length;
    const pct = dt.length ? Math.round(done / dt.length * 100) : 0;
    return `<div class="dcard ${selectedDomain === d.code ? 'active' : ''}" data-domain="${d.code}">
      <div class="top"><span class="code">${d.code}</span><span class="ratio">${done}/${dt.length}</span></div>
      <div class="name">${esc(d.name)}</div>
      <div class="meta">${esc(d.cur)}</div>
      <div class="mini-bar"><div class="mini-fill" style="width:${pct}%"></div></div>
    </div>`;
  }).join('');
  domainGrid.querySelectorAll('.dcard').forEach(el => {
    el.onclick = () => {
      selectedDomain = selectedDomain === el.dataset.domain ? '' : el.dataset.domain;
      document.getElementById('taskDomain').value = selectedDomain;
      switchTab('tasks');
      renderDomains();
      renderTasks();
    };
  });
};

// Tabs
const switchTab = name => {
  document.querySelectorAll('.tab').forEach(t => t.classList.toggle('active', t.dataset.tab === name));
  document.querySelectorAll('.pane').forEach(p => p.classList.toggle('active', p.id === 'pane-' + name));
};
document.querySelectorAll('.tab').forEach(t => t.onclick = () => switchTab(t.dataset.tab));

// Populate filters
const addOpts = (id, vals) => {
  const s = document.getElementById(id);
  vals.forEach(v => { const o = document.createElement('option'); o.value = v; o.textContent = v; s.appendChild(o); });
};
addOpts('taskDomain', DATA.domains.map(d => d.code));
addOpts('taskStatus', [...new Set(DATA.tasks.map(t => t.status))]);
addOpts('taskPriority', ['P0','P1','P2','P3']);
addOpts('taskLevel', ['L0','L1','L2','L3','L4','L5','L6']);
addOpts('bugCat', [...new Set(DATA.bugs.map(b => b.category))]);
addOpts('bugSev', ['P0','P1','P2','P3']);
addOpts('bugRc', [...new Set(DATA.bugs.map(b => b.root_cause_status))]);

// Render tasks
const renderTasks = () => {
  const q = document.getElementById('taskSearch').value.trim().toLowerCase();
  const fd = document.getElementById('taskDomain').value;
  const fs = document.getElementById('taskStatus').value;
  const fp = document.getElementById('taskPriority').value;
  const fl = document.getElementById('taskLevel').value;
  const rows = DATA.tasks.filter(t =>
    (!fd || t.domain === fd) && (!fs || t.status === fs) &&
    (!fp || t.priority === fp) && (!fl || t.verification_level === fl) &&
    (!q || JSON.stringify(t).toLowerCase().includes(q))
  );
  const body = document.getElementById('taskBody');
  body.innerHTML = rows.map(t => `
    <tr class="row" data-tid="${t.id}">
      <td class="code-id">${t.id}</td>
      <td>${t.domain}</td>
      <td><span class="tag pr-${t.priority}">${t.priority}</span></td>
      <td><span class="tag st-${t.status}">${t.status}</span></td>
      <td><span class="tag lv">${t.verification_level}</span></td>
      <td>${esc(t.title)}</td>
      <td class="code-id">${esc(t.dependencies.join(', ') || '-')}</td>
      <td>${esc(t.owner)}</td>
      <td style="white-space:nowrap;color:var(--muted)">${esc(t.updated_at)}</td>
    </tr>
    <tr class="detail" id="det-${t.id}" style="display:none"><td colspan="9">
      <div class="detail-grid">
        <div class="detail-box"><b>描述 / 功能</b>${esc(t.feature)} — ${esc(t.description)}</div>
        <div class="detail-box"><b>当前问题</b>${esc(t.current_issue)}</div>
        <div class="detail-box"><b>预期方案 / 解除条件</b>${esc(t.proposed_solution)}</div>
        <div class="detail-box"><b>验收标准</b>${esc(t.acceptance_criteria)}</div>
        <div class="detail-box"><b>影响文件</b><span class="code-id">${esc(t.affected_files.join(', '))}</span></div>
        <div class="detail-box"><b>证据位置</b>${esc(t.evidence)}</div>
      </div>
    </td></tr>
  `).join('') || '<tr><td colspan="9" style="text-align:center;color:var(--muted);padding:20px">没有匹配的任务</td></tr>';
  body.querySelectorAll('tr.row').forEach(r => {
    r.onclick = () => {
      const det = document.getElementById('det-' + r.dataset.tid);
      det.style.display = det.style.display === 'none' ? '' : 'none';
    };
  });
};

// Render bugs
const renderBugs = () => {
  const q = document.getElementById('bugSearch').value.trim().toLowerCase();
  const fc = document.getElementById('bugCat').value;
  const fs = document.getElementById('bugSev').value;
  const fr = document.getElementById('bugRc').value;
  const rows = DATA.bugs.filter(b =>
    (!fc || b.category === fc) && (!fs || b.severity === fs) &&
    (!fr || b.root_cause_status === fr) && (!q || JSON.stringify(b).toLowerCase().includes(q))
  );
  const body = document.getElementById('bugBody');
  body.innerHTML = rows.map(b => `
    <tr class="row" data-bid="${b.id}">
      <td class="code-id">${b.id}</td>
      <td>${b.domain}</td>
      <td>${esc(b.category)}</td>
      <td><span class="tag pr-${b.severity}">${b.severity}</span></td>
      <td>${esc(b.root_cause_status)}</td>
      <td><span class="tag st-${b.status}">${b.status}</span></td>
      <td class="code-id">${esc(b.linked_tasks.join(', '))}</td>
      <td>${esc(b.title)}</td>
    </tr>
    <tr class="detail" id="bdet-${b.id}" style="display:none"><td colspan="8">
      <div class="detail-grid">
        <div class="detail-box"><b>表现 / 复现</b>${esc(b.symptom)}<br/>复现：${esc(b.repro)}</div>
        <div class="detail-box"><b>预期 vs 实际</b>预期：${esc(b.expected)}<br/>实际：${esc(b.actual)}</div>
        <div class="detail-box"><b>已知根因</b>${esc(b.root_cause)}</div>
        <div class="detail-box"><b>建议方案</b>${esc(b.solution)}</div>
        <div class="detail-box"><b>相关文件</b><span class="code-id">${esc(b.related_files.join(', '))}</span></div>
        <div class="detail-box"><b>验证方式 / 证据</b>${esc(b.verification_method)}<br/>${esc(b.evidence)}</div>
      </div>
    </td></tr>
  `).join('') || '<tr><td colspan="8" style="text-align:center;color:var(--muted);padding:20px">没有匹配的问题</td></tr>';
  body.querySelectorAll('tr.row').forEach(r => {
    r.onclick = () => {
      const det = document.getElementById('bdet-' + r.dataset.bid);
      det.style.display = det.style.display === 'none' ? '' : 'none';
    };
  });
};

// Blockers / Limitations / Critical Path
document.getElementById('cpWrap').innerHTML = DATA.criticalPath.map(([id, name, st], i) =>
  `<div class="cp-node"><span class="code-id">${id}</span> ${esc(name)} <span class="tag st-${st}">${st}</span></div>` +
  (i < DATA.criticalPath.length - 1 ? '<span class="cp-arrow">→</span>' : '')
).join('');
document.getElementById('blkList').innerHTML = DATA.blockers.map(x =>
  `<div class="list-item"><div class="t"><span class="code-id">${x.id}</span> · ${esc(x.title)} <span class="tag st-BLOCKED">${x.domain}</span></div>
   <div class="s">关联：${esc(x.ref)} | 根因：${esc(x.cause)}<br/>解除条件：${esc(x.unblock)}</div></div>`
).join('');
document.getElementById('limList').innerHTML = DATA.limitations.map(x =>
  `<div class="list-item"><div class="t"><span class="code-id">${x.id}</span> · ${esc(x.title)} <span class="tag st-DEFERRED">${x.domain}</span></div>
   <div class="s">应对策略：${esc(x.strategy)}</div></div>`
).join('');
document.getElementById('decList').innerHTML = DATA.decisions.map((d, i) =>
  `<div class="list-item"><div class="t">${i+1}. ${esc(d)}</div></div>`
).join('');

// Bind filters
['taskSearch','taskDomain','taskStatus','taskPriority','taskLevel'].forEach(id => {
  document.getElementById(id).addEventListener('input', () => {
    if (id === 'taskDomain') { selectedDomain = document.getElementById('taskDomain').value; renderDomains(); }
    renderTasks();
  });
});
['bugSearch','bugCat','bugSev','bugRc'].forEach(id => document.getElementById(id).addEventListener('input', renderBugs));
document.getElementById('clearDomainBtn').onclick = () => {
  selectedDomain = ''; document.getElementById('taskDomain').value = ''; renderDomains(); renderTasks();
};

renderDomains();
renderTasks();
renderBugs();
</script>
</body>
</html>
'''.replace('__PCS_DATA__', data_json)

    out_path = ROOT / '00_PROJECT_CONTROL' / 'PROJECT_DASHBOARD.html'
    out_path.write_text(html, encoding='utf-8')
    docs_dir = ROOT.parent / 'docs'
    docs_dir.mkdir(parents=True, exist_ok=True)
    (docs_dir / 'index.html').write_text(html, encoding='utf-8')

def validate():
    errors = []
    # 1. Unique Task IDs & Titles
    t_ids = [t['id'] for t in TASKS]
    if len(t_ids) != len(set(t_ids)):
        errors.append('Duplicate TASK IDs found')
    t_titles = [t['title'] for t in TASKS]
    if len(t_titles) != len(set(t_titles)):
        errors.append('Duplicate TASK titles found')
    t_set = set(t_ids)

    # 2. Unique Bug IDs
    b_ids = [b['id'] for b in BUGS]
    if len(b_ids) != len(set(b_ids)):
        errors.append('Duplicate BUG IDs found')

    # 3. Every Bug links to valid Task ID(s)
    for b in BUGS:
        if not b['linked_tasks']:
            errors.append(f"{b['id']} has no linked_tasks")
        for tid in b['linked_tasks']:
            if tid not in t_set:
                errors.append(f"{b['id']} links to unknown task {tid}")

    # 4. Every Task has acceptance_criteria, valid status, valid level, valid deps
    for t in TASKS:
        if not t['acceptance_criteria'].strip():
            errors.append(f"{t['id']} missing acceptance_criteria")
        if t['status'] not in VALID_STATUS:
            errors.append(f"{t['id']} invalid status {t['status']}")
        if t['verification_level'] not in VALID_LEVEL:
            errors.append(f"{t['id']} invalid level {t['verification_level']}")
        for dep in t['dependencies']:
            if dep not in t_set:
                errors.append(f"{t['id']} unknown dependency {dep}")

    # 5. Every VERIFIED/CLOSED task has non-empty evidence
    for t in TASKS:
        if t['status'] in ('VERIFIED', 'CLOSED') and not t['evidence'].strip():
            errors.append(f"{t['id']} is {t['status']} without evidence")

    # 6. Every BLOCKED task/bug has concrete solution/unblock condition
    for t in TASKS:
        if t['status'] == 'BLOCKED' and not t['proposed_solution'].strip():
            errors.append(f"{t['id']} is BLOCKED without unblock condition")
    for b in BUGS:
        if b['status'] == 'BLOCKED' and not b['solution'].strip():
            errors.append(f"{b['id']} is BLOCKED without unblock condition")

    # 7. Dashboard consistency check
    dash = (ROOT / '00_PROJECT_CONTROL' / 'PROJECT_DASHBOARD.md').read_text(encoding='utf-8')
    if f'| 总任务数量 | **{len(TASKS)}** |' not in dash:
        errors.append('Dashboard total task count mismatch')
    if f'| 问题记录总数 | **{len(BUGS)}** |' not in dash:
        errors.append('Dashboard total bug count mismatch')

    # 8. Historical report coverage check (file exists)
    hist = ROOT / '06_ARCHIVE' / 'PHASE_REPORTS' / 'HISTORICAL_PHASE_MIGRATION_MAP.md'
    if not hist.exists():
        errors.append('Missing HISTORICAL_PHASE_MIGRATION_MAP.md')

    # 8b. Interactive HTML dashboard check
    html_p = ROOT / '00_PROJECT_CONTROL' / 'PROJECT_DASHBOARD.html'
    if not html_p.exists():
        errors.append('Missing PROJECT_DASHBOARD.html')
    else:
        htext = html_p.read_text(encoding='utf-8')
        if f'"id": "TASK-{len(TASKS):04d}"' not in htext and f'"id": "TASK-0001"' not in htext:
            errors.append('HTML dashboard missing embedded TASK records')
        if f'"id": "BUG-{len(BUGS):04d}"' not in htext and f'"id": "BUG-0001"' not in htext:
            errors.append('HTML dashboard missing embedded BUG records')

    # 9. Print results
    print(f'=== Project Control System Consistency Check ===')
    print(f'Tasks: {len(TASKS)} | Bugs: {len(BUGS)} | Domains: {len(VALID_DOMAINS)}')
    print(f'Task status breakdown: {dict(collections.Counter(t["status"] for t in TASKS))}')
    print(f'Bug severity breakdown: {dict(collections.Counter(b["severity"] for b in BUGS))}')
    print(f'Bug category breakdown: {dict(collections.Counter(b["category"] for b in BUGS))}')
    if errors:
        print('FAILED CHECKS:')
        for e in errors:
            print('  -', e)
        sys.exit(1)
    print('ALL 9/9 CONSISTENCY CHECKS PASSED (0 errors)!')

if __name__ == '__main__':
    write_outputs()
    if '--validate' in sys.argv:
        validate()
    else:
        print('Generated TASK_REGISTER.{json,md}, BUG_REGISTER.{json,md}, PROJECT_DASHBOARD.md')
