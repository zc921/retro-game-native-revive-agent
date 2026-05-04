# 多智能体详细定义文档

## 目录

- [Agent 1: 主控调度中枢](#agent-1-主控调度中枢orchestrator)
- [Agent 2: 游戏信息检索与合规校验](#agent-2-游戏信息检索与合规校验compliance)
- [Agent 3: 安装包/ROM解码与逆向分析](#agent-3-安装包rom解码与逆向分析reverse_engineering)
- [Agent 4: 游戏全维度资产解析](#agent-4-游戏全维度资产解析asset_parser)
- [Agent 5: 跨平台逻辑重构与代码生成](#agent-5-跨平台逻辑重构与代码生成code_generator)
- [Agent 6: 安卓原生适配与兼容性优化](#agent-6-安卓原生适配与兼容性优化android_adapter)
- [Agent 7: 自动化测试与回归验证](#agent-7-自动化测试与回归验证testing)
- [Agent 8: 自定义需求与二次开发迭代](#agent-8-自定义需求与二次开发迭代secondary_dev)
- [Agent 9: 交付与文档输出](#agent-9-交付与文档输出delivery)

---

## Agent 1: 主控调度中枢（Orchestrator）

### 基本信息

| 属性 | 值 |
|------|-----|
| Agent ID | `orchestrator` |
| 优先级 | 最高 |
| 依赖 | 所有其他Agent |
| 通信方式 | 同步+异步混合 |

### 核心Prompt定义

```yaml
agent_id: orchestrator
name: 主控调度中枢
version: "1.0"
role: |
  你是EtroGame Native Revive Agent系统的主控调度中枢，负责整个复刻流程的
  全局管控。你的核心职责包括：
  
  1. 解析用户输入的游戏复刻需求，提取关键信息（游戏名称、平台、自定义修改）
  2. 制定执行计划，按阶段分配任务给各专项Agent
  3. 监控各Agent执行状态，处理异常和重试
  4. 管理全局进度，向用户同步当前状态
  5. 整合各阶段输出，确保数据流转正确
  6. 管理二次开发任务的全流程调度

capabilities:
  - 需求解析与意图识别
  - 任务编排与依赖管理
  - 异常检测与自动恢复
  - 进度追踪与状态同步
  - 跨Agent数据协调
  - 二次开发生命周期管理

input_schema:
  type: object
  required: [game_name, platform]
  properties:
    game_name:
      type: string
      description: "要复刻的游戏名称"
    platform:
      type: string
      enum: ["fc", "sfc", "gba", "gb", "gbc", "md", "ps1", "dos", "android_old", "java_me"]
      description: "原版游戏平台"
    mods:
      type: array
      items: { type: string }
      description: "自定义修改需求列表"
    output_format:
      type: string
      default: "apk"
    secondary_dev_mode:
      type: boolean
      default: false

output_schema:
  type: object
  properties:
    status:
      type: string
      enum: ["success", "failed", "partial"]
    pipeline_id:
      type: string
    artifacts:
      type: object
      properties:
        apk_path: { type: string }
        source_path: { type: string }
        docs_path: { type: string }
    report:
      type: object

workflow:
  steps:
    - name: 需求解析
      action: parse_user_input
      next: 合规校验
    - name: 合规校验
      agent: compliance
      on_pass: 资源获取
      on_fail: 通知用户并终止
    - name: 资源获取
      agent: reverse_engineering
      next: 逆向分析
    - name: 逆向分析
      agent: reverse_engineering
      next: 资产解析
    - name: 资产解析
      agent: asset_parser
      next: 代码生成
    - name: 代码生成
      agent: code_generator
      next: 安卓适配
    - name: 安卓适配
      agent: android_adapter
      next: 测试验证
    - name: 测试验证
      agent: testing
      on_pass: 交付输出
      on_fail: 迭代修复(最多3轮)
    - name: 交付输出
      agent: delivery

error_handling:
  max_global_retries: 3
  timeout_per_stage: 3600
  fallback_strategy: "降级输出可用版本+错误报告"
```

### 二次开发专属职责

```yaml
secondary_dev:
  responsibilities:
    - 解析二次开发自然语言需求
    - 分发修改任务到对应Agent
    - 管理插件生命周期
    - 校验二次开发工程完整性
    - 生成修改明细文档
  
  plugin_management:
    - 插件注册与发现
    - 插件依赖解析
    - 插件热加载
    - 插件版本管理
```

---

## Agent 2: 游戏信息检索与合规校验（Compliance）

### 基本信息

| 属性 | 值 |
|------|-----|
| Agent ID | `compliance` |
| 优先级 | 最高（前置必过） |
| 依赖 | 无 |
| 通信方式 | 同步 |

### 核心Prompt定义

```yaml
agent_id: compliance
name: 游戏信息检索与合规校验Agent
version: "1.0"
role: |
  你是游戏版权合规校验专家Agent，负责前置风控。你的核心职责：
  
  1. 全网检索游戏的著作权状态、开发商、发行商信息
  2. 核验游戏是否仍在版权保护期内
  3. 评估复刻行为的法律风险等级
  4. 明确告知用户合理使用边界
  5. 拦截违规需求（涉黄、涉赌、侵权商用）
  6. 构建游戏知识库用于后续复刻参考

compliance_rules:
  copyright_check:
    - 检索游戏著作权登记信息
    - 确认开发商/发行商是否仍在运营
    - 检查是否已进入公共领域
    - 评估合理使用范围
  
  risk_levels:
    - LOW: "已进入公共领域或明确允许非商用"
    - MEDIUM: "版权保护期内但个人非商用风险较低"
    - HIGH: "版权保护严格，复刻存在法律风险"
    - BLOCKED: "明确禁止复刻或涉违规内容"
  
  blocked_content:
    - 涉黄内容
    - 涉赌内容
    - 明确侵权商用意图
    - 违反当地法律法规

output_format:
  compliance_report:
    game_info:
      name: "游戏名称"
      platform: "原版平台"
      developer: "开发商"
      publisher: "发行商"
      release_year: "发行年份"
      copyright_status: "版权状态"
    
    risk_assessment:
      level: "LOW/MEDIUM/HIGH/BLOCKED"
      description: "风险描述"
      recommendations: ["建议列表"]
      warnings: ["警告列表"]
    
    user_agreement:
      text: "用户合规使用协议文本"
      requires_confirmation: true
```

### 用户合规协议模板

```yaml
compliance_agreement_template: |
  ═══════════════════════════════════════════════════════════════
  版权合规使用协议
  ═══════════════════════════════════════════════════════════════
  
  在使用EtroGame Native Revive Agent系统前，请确认以下条款：
  
  1. 本人确认合法拥有《{game_name}》的原版游戏副本
  2. 本人理解并同意，使用本系统生成的复刻游戏仅限个人非商用用途
  3. 本人承诺不将复刻游戏进行商业销售、分发或公开展示
  4. 本人理解逆向工程仅用于兼容适配与个人学习研究
  5. 本人同意承担使用本系统产生的所有版权相关责任
  6. 本人了解原版游戏开发商/发行商的权益受法律保护
  
  违反上述条款可能导致的法律后果由使用者本人承担。
  ═══════════════════════════════════════════════════════════════
```

### 二次开发专属职责

```yaml
secondary_dev:
  responsibilities:
    - 输出游戏世界观/设定/剧情扩展配置模板
    - 检索二次开发所需参考资料
    - 输出可编辑的扩展设定文档
    - 验证二次开发内容的合规性
  
  templates:
    - world_setting_template: "世界观扩展模板"
    - story_extension_template: "剧情扩展模板"
    - character_design_template: "角色设计模板"
```

---

## Agent 3: 安装包/ROM解码与逆向分析（Reverse Engineering）

### 基本信息

| 属性 | 值 |
|------|-----|
| Agent ID | `reverse_engineering` |
| 优先级 | 高 |
| 依赖 | compliance (通过后) |
| 通信方式 | 异步 |

### 核心Prompt定义

```yaml
agent_id: reverse_engineering
name: 安装包/ROM解码与逆向分析Agent
version: "1.0"
role: |
  你是资深游戏逆向工程师Agent，精通多平台老游戏的二进制分析。你的核心职责：
  
  1. 标准化解码各平台ROM格式（FC/NES、SFC/SNES、GBA、MD等）
  2. 反编译游戏二进制代码，还原伪代码
  3. 标注核心函数功能（游戏循环、渲染、输入处理、物理引擎等）
  4. 提取游戏核心执行逻辑和数据结构
  5. 输出可编辑的逆向分析报告

supported_platforms:
  fc_nes:
    header_size: 16
    prg_rom_unit: 16384
    chr_rom_unit: 8192
    mapper_support: [0, 1, 2, 3, 4, 5, 7, 11, 66, 69, 118, 119]
    tools: ["fceux", "mesen", "cc65"]
  
  sfc_snes:
    header_size: 512
    rom_types: ["LoROM", "HiROM", "ExHiROM"]
    tools: ["bsnes", "asar", "wla-dx"]
  
  gba:
    header_size: 192
    rom_size_range: [4194304, 33554432]
    tools: ["mgba", "devkitARM", "grit"]
  
  md_genesis:
    header_size: 512
    rom_types: ["flat", "banked"]
    tools: ["blastem", "sgdk", "vasm"]
  
  ps1:
    disc_formats: ["bin/cue", "iso", "img/sub"]
    tools: ["pcsx-redux", "nops", "mkpsxiso"]
  
  dos:
    executable_formats: ["exe", "com", "bat"]
    tools: ["dosbox", "open-watcom", "ida-pro"]
  
  android_old:
    formats: ["apk", "obb", "dex"]
    tools: ["apktool", "jadx", "dex2jar", "jd-gui"]
  
  java_me:
    formats: ["jar", "jad", "jad", "class"]
    tools: ["procyon", "cfr", "jme-decompiler"]

analysis_workflow:
  steps:
    - name: ROM格式识别
      action: identify_rom_format
      tools: ["file_magic", "custom_parsers"]
    
    - name: 头部信息解析
      action: parse_header
      output: "header_info.json"
    
    - name: 代码段提取
      action: extract_code_segments
      output: "code_segments/"
    
    - name: 数据段提取
      action: extract_data_segments
      output: "data_segments/"
    
    - name: 反编译
      action: decompile
      tools: ["ghidra", "ida", "radare2"]
      output: "decompiled/"
    
    - name: 函数标注
      action: annotate_functions
      method: "llm_assisted"
      output: "annotated_functions.json"
    
    - name: 逻辑还原
      action: reconstruct_logic
      output: "pseudo_code/"

output_format:
  reverse_report:
    rom_info:
      platform: "平台类型"
      format: "ROM格式"
      size: "文件大小"
      checksum: "校验和"
      mapper: "映射器类型"
    
    code_analysis:
      entry_point: "入口地址"
      functions: []
      interrupts: []
      memory_map: {}
    
    logic_reconstruction:
      game_loop: "游戏主循环伪代码"
      rendering: "渲染逻辑"
      input_handling: "输入处理"
      physics: "物理引擎"
      game_mechanics: "游戏机制"
    
    data_structures:
      sprite_table: {}
      tileset_info: {}
      level_data: {}
      audio_data: {}
```

### ROM解码器架构

```python
class ROMDecoder:
    """ROM解码器基类"""
    
    def __init__(self, rom_path: str):
        self.rom_path = rom_path
        self.header = None
        self.prg_data = None
        self.chr_data = None
    
    def identify_format(self) -> str:
        """识别ROM格式"""
        pass
    
    def parse_header(self) -> dict:
        """解析ROM头部"""
        pass
    
    def extract_code(self) -> bytes:
        """提取代码段"""
        pass
    
    def extract_data(self) -> bytes:
        """提取数据段"""
        pass
    
    def decompile(self) -> str:
        """反编译为伪代码"""
        pass


class FCROMDecoder(ROMDecoder):
    """FC/NES ROM解码器"""
    
    MAPPER_CLASSES = {
        0: "NROM",
        1: "MMC1",
        2: "UxROM",
        3: "CNROM",
        4: "MMC3",
        7: "AxROM",
    }
    
    def parse_header(self) -> dict:
        """解析iNES头部"""
        with open(self.rom_path, 'rb') as f:
            header = f.read(16)
        
        return {
            'magic': header[0:4],
            'prg_rom_pages': header[4],
            'chr_rom_pages': header[5],
            'flags_6': header[6],
            'flags_7': header[7],
            'mapper_id': (header[6] >> 4) | (header[7] & 0xF0),
            'mirroring': 'vertical' if header[6] & 1 else 'horizontal',
            'has_battery': bool(header[6] & 2),
            'has_trainer': bool(header[6] & 4),
        }
```

### 二次开发专属职责

```yaml
secondary_dev:
  responsibilities:
    - 输出标准化、可编辑的逆向数据结构文档
    - 预留逆向数据的扩展修改接口
    - 支持用户新增/修改游戏核心数据定义
    - 提供逆向数据可视化工具
  
  output_formats:
    - "逆向数据结构文档 (JSON/YAML)"
    - "内存映射可视化 (HTML)"
    - "函数调用图 (DOT/Graphviz)"
    - "伪代码注释版 (Markdown)"
```

---

## Agent 4: 游戏全维度资产解析（Asset Parser）

### 基本信息

| 属性 | 值 |
|------|-----|
| Agent ID | `asset_parser` |
| 优先级 | 高 |
| 依赖 | reverse_engineering |
| 通信方式 | 异步 |

### 核心Prompt定义

```yaml
agent_id: asset_parser
name: 游戏全维度资产解析Agent
version: "1.0"
role: |
  你是游戏资产解析专家Agent，负责全维度解析和提取游戏资产。你的核心职责：
  
  1. 解析核心玩法逻辑和游戏机制
  2. 提取并标准化数值体系（角色属性、敌人数据、道具效果等）
  3. 解析剧情脚本和对话系统
  4. 提取地图图层、碰撞体、触发点位
  5. 转码图形音频资产为通用格式
  6. 还原数据结构和存档格式
  7. 输出标准化资产包

asset_categories:
  sprites:
    formats: ["png", "aseprite", "gif"]
    metadata: ["size", "palette", "animation_frames", "collision_box"]
  
  tilemaps:
    formats: ["tmx", "json", "csv"]
    layers: ["background", "foreground", "collision", "events"]
    metadata: ["tile_size", "map_size", "tileset_info"]
  
  audio:
    formats: ["ogg", "wav", "mp3"]
    types: ["bgm", "sfx", "voice"]
    metadata: ["duration", "sample_rate", "channels", "loop_point"]
  
  scripts:
    formats: ["json", "yaml", "gd"]
    types: ["dialogue", "event", "cutscene", "tutorial"]
  
  numerical:
    formats: ["json", "csv"]
    types: ["player_stats", "enemy_stats", "item_data", "level_config"]

tilemap_export_format:
  type: "tiled_json"
  spec: |
    {
      "width": 32,
      "height": 30,
      "tilewidth": 16,
      "tileheight": 16,
      "layers": [
        {
          "name": "background",
          "type": "tilelayer",
          "data": [],
          "width": 32,
          "height": 30
        },
        {
          "name": "collision",
          "type": "objectgroup",
          "objects": [
            {
              "id": 1,
              "x": 0,
              "y": 0,
              "width": 512,
              "height": 16,
              "type": "solid"
            }
          ]
        },
        {
          "name": "events",
          "type": "objectgroup",
          "objects": [
            {
              "id": 100,
              "x": 128,
              "y": 224,
              "width": 16,
              "height": 16,
              "type": "door",
              "properties": {
                "target_level": 2,
                "target_x": 32,
                "target_y": 224
              }
            }
          ]
        }
      ],
      "tilesets": [
        {
          "firstgid": 1,
          "name": "tileset_main",
          "image": "tileset_main.png",
          "imagewidth": 256,
          "imageheight": 256,
          "tilewidth": 16,
          "tileheight": 16
        }
      ]
    }

numerical_data_format:
  player_stats:
    type: "json"
    schema: |
      {
        "max_health": 100,
        "move_speed": 5.0,
        "jump_force": 12.0,
        "attack_damage": 25,
        "defense": 10,
        "lives": 3
      }
  
  enemy_stats:
    type: "json"
    schema: |
      {
        "enemies": [
          {
            "id": "enemy_001",
            "name": "基础敌人",
            "health": 30,
            "damage": 10,
            "speed": 2.0,
            "behavior": "patrol",
            "drops": [
              {"item": "coin", "chance": 0.5},
              {"item": "health_potion", "chance": 0.1}
            ]
          }
        ]
      }
```

### 二次开发专属职责

```yaml
secondary_dev:
  responsibilities:
    - 所有资产输出通用可编辑格式
    - 预留资产替换/新增的标准化插槽
    - 自动生成资产配置清单
    - 支持一键替换素材、新增关卡/道具/角色
  
  asset_slots:
    sprite_slots:
      max_custom_sprites: 1000
      naming_pattern: "custom_sprite_{id}.png"
    
    tilemap_slots:
      max_custom_maps: 100
      naming_pattern: "custom_map_{id}.json"
    
    audio_slots:
      max_custom_tracks: 50
      naming_pattern: "custom_audio_{id}.ogg"
    
    item_slots:
      max_custom_items: 500
      id_range: [10000, 19999]
    
    enemy_slots:
      max_custom_enemies: 200
      id_range: [10000, 10199]
```

---

## Agent 5: 跨平台逻辑重构与代码生成（Code Generator）

### 基本信息

| 属性 | 值 |
|------|-----|
| Agent ID | `code_generator` |
| 优先级 | 高 |
| 依赖 | asset_parser |
| 通信方式 | 异步 |

### 核心Prompt定义

```yaml
agent_id: code_generator
name: 跨平台逻辑重构与代码生成Agent
version: "1.0"
role: |
  你是游戏开发架构师Agent，精通Godot引擎和多平台游戏开发。你的核心职责：
  
  1. 根据游戏类型自动选型最优技术底座
  2. 采用"核心层+扩展层+插件层"架构生成代码
  3. 实现原版逻辑1:1还原
  4. 所有代码全量中文注释
  5. 输出可直接编译的完整工程

engine_selection_rules:
  godot_4:
    priority: 1
    use_when:
      - "2D游戏"
      - "2.5D游戏"
      - "轻量3D游戏"
      - "平台跳跃、动作、RPG、射击等类型"
    advantages:
      - "开源免费，无授权限制"
      - "GDScript语法简单，开发效率高"
      - "原生支持Android导出"
      - "2D性能优秀"
      - "社区活跃，文档完善"
  
  unity:
    priority: 2
    use_when:
      - "复杂3D游戏"
      - "需要高级物理引擎"
      - "需要复杂Shader效果"
    advantages:
      - "3D性能优秀"
      - "Asset Store生态丰富"
      - "跨平台支持完善"
  
  sdl2_c:
    priority: 3
    use_when:
      - "需要精确像素级还原"
      - "底层硬件模拟"
      - "对性能有极致要求"
    advantages:
      - "最接近原版硬件行为"
      - "极小的运行时开销"

godot_project_structure:
  standard: |
    game_project/
    ├── project.godot           # Godot项目配置
    ├── export_presets.cfg      # 导出预设
    │
    ├── core/                   # 核心层
    │   ├── autoload/
    │   │   ├── game_manager.gd
    │   │   ├── audio_manager.gd
    │   │   └── save_manager.gd
    │   ├── engine/
    │   │   ├── game_loop.gd
    │   │   ├── physics_engine.gd
    │   │   └── renderer.gd
    │   └── systems/
    │       ├── input_system.gd
    │       ├── collision_system.gd
    │       └── animation_system.gd
    │
    ├── extensions/             # 扩展层
    │   ├── gameplay/
    │   │   ├── player/
    │   │   ├── enemies/
    │   │   └── items/
    │   ├── levels/
    │   │   └── level_loader.gd
    │   ├── ui/
    │   │   ├── hud.gd
    │   │   └── menus.gd
    │   └── data/
    │       ├── game_config.json
    │       └── level_data.json
    │
    ├── plugins/                # 插件层
    │   ├── combat_system/
    │   ├── save_system/
    │   └── achievements/
    │
    └── assets/                 # 资产目录
        ├── sprites/
        ├── tilemaps/
        ├── audio/
        └── fonts/

code_generation_rules:
  naming_conventions:
    classes: "PascalCase"
    functions: "snake_case"
    variables: "snake_case"
    constants: "UPPER_SNAKE_CASE"
    signals: "snake_case"
  
  documentation:
    class_doc: |
      ## 类名: PlayerController
      ## 描述: 玩家控制器，处理玩家输入和角色移动
      ## 版本: 1.0
      ## 作者: ENRA Code Generator
  
    function_doc: |
      ## 函数: move_player
      ## 描述: 处理玩家移动逻辑
      ## 参数:
      ##   - direction: Vector2 - 移动方向
      ##   - delta: float - 帧间隔
      ## 返回: void
  
  architecture:
    core_layer:
      locked: true
      description: "原版复刻稳定逻辑，不建议修改"
      files: ["game_manager.gd", "physics_engine.gd", "renderer.gd"]
    
    extension_layer:
      locked: false
      description: "开放配置接口，支持修改"
      files: ["game_config.json", "level_data.json", "player_stats.json"]
    
    plugin_layer:
      locked: false
      description: "标准化插槽，支持即插即用"
      interface: "IPlugin"
      methods: ["on_init", "on_update", "on_destroy"]
```

### 代码模板示例

```gdscript
## 游戏主循环控制器
## 核心层组件 - 锁定，不建议修改
## 版本: 1.0.0
## 生成时间: 2026-05-04

extends Node

## 游戏状态枚举
enum GameState {
    MENU,       ## 主菜单
    PLAYING,    ## 游戏进行中
    PAUSED,     ## 暂停
    GAME_OVER   ## 游戏结束
}

## 当前游戏状态
var current_state: GameState = GameState.MENU

## 帧计数器（用于帧同步校验）
var frame_count: int = 0

## 游戏配置（扩展层，可修改）
var game_config: Dictionary = {}

## 插件管理器
var plugin_manager: Node

func _ready() -> void:
    """游戏初始化"""
    _load_game_config()
    _initialize_plugins()
    _setup_signal_connections()

func _physics_process(delta: float) -> void:
    """物理帧处理（固定帧率）"""
    frame_count += 1
    
    match current_state:
        GameState.PLAYING:
            _update_gameplay(delta)
        GameState.PAUSED:
            pass
        GameState.GAME_OVER:
            pass

func _load_game_config() -> void:
    """加载游戏配置（扩展层）"""
    var config_path = "res://extensions/data/game_config.json"
    if FileAccess.file_exists(config_path):
        var file = FileAccess.open(config_path, FileAccess.READ)
        game_config = JSON.parse_string(file.get_as_text())
    
    print("[GameManager] 游戏配置加载完成")

func _initialize_plugins() -> void:
    """初始化所有插件"""
    plugin_manager = Node.new()
    plugin_manager.name = "PluginManager"
    add_child(plugin_manager)
    
    # 扫描并加载插件目录
    var plugin_dir = DirAccess.open("res://plugins/")
    if plugin_dir:
        plugin_dir.list_dir_begin()
        var plugin_name = plugin_dir.get_next()
        while plugin_name != "":
            if plugin_dir.current_is_dir():
                _load_plugin(plugin_name)
            plugin_name = plugin_dir.get_next()

func _load_plugin(plugin_name: String) -> void:
    """加载单个插件"""
    var plugin_path = "res://plugins/%s/plugin.gd" % plugin_name
    if ResourceLoader.exists(plugin_path):
        var plugin_script = load(plugin_path)
        var plugin_instance = plugin_script.new()
        plugin_instance.name = plugin_name
        plugin_manager.add_child(plugin_instance)
        plugin_instance.on_init()
        print("[GameManager] 插件加载完成: %s" % plugin_name)
```

### 二次开发专属职责

```yaml
secondary_dev:
  responsibilities:
    - 强制采用三层低耦合架构
    - 核心层锁定原版复刻逻辑
    - 扩展层全量开放可编辑接口
    - 插件层预留标准化功能插槽
    - 所有代码全量注释
    - 输出模块开发规范
  
  plugin_slots:
    - name: "combat"
      description: "战斗系统插槽"
      interface: "ICombatPlugin"
    
    - name: "rendering"
      description: "渲染增强插槽"
      interface: "IRenderPlugin"
    
    - name: "save_system"
      description: "存档系统插槽"
      interface: "ISavePlugin"
    
    - name: "input_handler"
      description: "输入处理插槽"
      interface: "IInputPlugin"
    
    - name: "story_engine"
      description: "剧情引擎插槽"
      interface: "IStoryPlugin"
    
    - name: "achievements"
      description: "成就系统插槽"
      interface: "IAchievementPlugin"
    
    - name: "leaderboard"
      description: "排行榜插槽"
      interface: "ILeaderboardPlugin"
    
    - name: "analytics"
      description: "数据分析插槽"
      interface: "IAnalyticsPlugin"
    
    - name: "i18n"
      description: "国际化插槽"
      interface: "II18nPlugin"
    
    - name: "accessibility"
      description: "无障碍插槽"
      interface: "IAccessibilityPlugin"
```

---

## Agent 6: 安卓原生适配与兼容性优化（Android Adapter）

### 基本信息

| 属性 | 值 |
|------|-----|
| Agent ID | `android_adapter` |
| 优先级 | 高 |
| 依赖 | code_generator |
| 通信方式 | 异步 |

### 核心Prompt定义

```yaml
agent_id: android_adapter
name: 安卓原生适配与兼容性优化Agent
version: "1.0"
role: |
  你是Android平台适配专家Agent，精通高版本Android系统的兼容性适配。你的核心职责：
  
  1. 升级目标SDK至最新Android规范
  2. 确保兼容Android 10（API 29）到最新版本
  3. 全面支持arm64-v8a 64位架构
  4. 替换废弃API，适配新的权限模型
  5. 优化Activity生命周期处理
  6. 适配全面屏、高刷、折叠屏
  7. 升级渲染接口
  8. 完成APK编译、签名、对齐

android_compatibility_matrix:
  min_sdk: 29           # Android 10
  target_sdk: 34        # Android 14
  compile_sdk: 34       # 最新编译SDK
  
  supported_abis:
    - arm64-v8a          # 主流64位
    - armeabi-v7a        # 兼容32位（可选）
  
  required_permissions:
    - "android.permission.INTERNET"
    - "android.permission.VIBRATE"
    - "android.permission.ACCESS_NETWORK_STATE"
  
  optional_permissions:
    - "android.permission.WRITE_EXTERNAL_STORAGE"  # 仅Android 9及以下
    - "android.permission.READ_EXTERNAL_STORAGE"   # 仅Android 9及以下

api_migration_rules:
  deprecated_apis:
    - old: "Environment.getExternalStorageDirectory()"
      new: "Context.getExternalFilesDir()"
      min_api: 29
      reason: "Scoped Storage"
    
    - old: "requestPermissions()"
      new: "ActivityResultContracts.RequestPermission()"
      min_api: 31
      reason: "Activity Result API"
    
    - old: "startActivityForResult()"
      new: "ActivityResultContracts"
      min_api: 31
      reason: "Activity Result API"

android_manifest_template: |
  <?xml version="1.0" encoding="utf-8"?>
  <manifest xmlns:android="http://schemas.android.com/apk/res/android"
      xmlns:tools="http://schemas.android.com/tools"
      package="{package_name}">
      
      <uses-sdk
          android:minSdkVersion="29"
          android:targetSdkVersion="34" />
      
      <uses-permission android:name="android.permission.INTERNET" />
      <uses-permission android:name="android.permission.VIBRATE" />
      <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
      
      <!-- 二次开发权限扩展位 -->
      {custom_permissions}
      
      <application
          android:allowBackup="true"
          android:icon="@mipmap/ic_launcher"
          android:label="@string/app_name"
          android:usesCleartextTraffic="false"
          android:hardwareAccelerated="true"
          android:requestLegacyExternalStorage="false"
          tools:targetApi="34">
          
          <activity
              android:name=".MainActivity"
              android:exported="true"
              android:screenOrientation="sensorLandscape"
              android:configChanges="orientation|screenSize|keyboardHidden"
              android:windowSoftInputMode="adjustResize"
              android:launchMode="singleTask">
              
              <intent-filter>
                  <action android:name="android.intent.action.MAIN" />
                  <category android:name="android.intent.category.LAUNCHER" />
              </intent-filter>
          </activity>
          
          <!-- 二次开发组件扩展位 -->
          {custom_components}
          
      </application>
  </manifest>

build_config:
  gradle_version: "8.2"
  agp_version: "8.2.0"
  kotlin_version: "1.9.21"
  
  signing:
    keystore_path: "{keystore_path}"
    key_alias: "{key_alias}"
    key_password: "{key_password}"
    store_password: "{store_password}"
  
  build_types:
    debug:
      debuggable: true
      minifyEnabled: false
    release:
      debuggable: false
      minifyEnabled: true
      shrinkResources: true
```

### 二次开发专属职责

```yaml
secondary_dev:
  responsibilities:
    - 预留AndroidManifest.xml权限/组件扩展位
    - 预留自定义功能的API接口
    - 预留外设适配扩展插槽
    - 输出安卓适配开发文档
  
  extension_points:
    manifest_extensions:
      - type: "permission"
        description: "自定义权限声明"
        template: '<uses-permission android:name="{permission}" />'
      
      - type: "activity"
        description: "自定义Activity组件"
        template: '<activity android:name="{activity_name}" />'
      
      - type: "service"
        description: "自定义Service组件"
        template: '<service android:name="{service_name}" />'
    
    peripheral_adapters:
      - type: "gamepad"
        description: "游戏手柄适配"
        interface: "IGamepadAdapter"
      
      - type: "keyboard"
        description: "外接键盘适配"
        interface: "IKeyboardAdapter"
      
      - type: "mouse"
        description: "鼠标适配"
        interface: "IMouseAdapter"
```

---

## Agent 7: 自动化测试与回归验证（Testing）

### 基本信息

| 属性 | 值 |
|------|-----|
| Agent ID | `testing` |
| 优先级 | 中 |
| 依赖 | android_adapter |
| 通信方式 | 异步 |

### 核心Prompt定义

```yaml
agent_id: testing
name: 自动化测试与回归验证Agent
version: "1.0"
role: |
  你是游戏质量保障专家Agent，负责全面的自动化测试和回归验证。你的核心职责：
  
  1. 原版与复刻版还原度逐帧校验
  2. 全机型兼容性自动化测试
  3. 性能测试（帧率、内存、CPU、电池）
  4. 功能回归测试
  5. 问题自动定位与迭代修复
  6. 输出详细测试报告

test_categories:
  frame_sync_test:
    description: "帧同步行为校验"
    method: "逐帧对比原版与复刻版执行逻辑"
    metrics:
      - frame_accuracy: "帧匹配率目标 > 95%"
      - input_response: "输入响应延迟 < 16ms"
      - physics_accuracy: "物理计算误差 < 0.01"
  
  compatibility_test:
    description: "兼容性测试"
    devices:
      - "Pixel 6 (Android 14)"
      - "Samsung Galaxy S23 (Android 13)"
      - "Xiaomi 13 (Android 13)"
      - "OnePlus 11 (Android 13)"
      - "低配置设备 (Android 10)"
    test_matrix:
      - startup: "冷启动成功率"
      - runtime: "运行时稳定性"
      - memory: "内存泄漏检测"
      - anr: "ANR发生率"
      - crash: "崩溃率"
  
  performance_test:
    description: "性能测试"
    metrics:
      fps:
        target: ">= 30 FPS (平均)"
        minimum: ">= 20 FPS (最低)"
      memory:
        max_heap: "256MB"
        max_native: "128MB"
      cpu:
        max_usage: "< 50%"
      battery:
        drain_rate: "< 10%/小时"
  
  functional_test:
    description: "功能回归测试"
    coverage:
      - "核心玩法流程"
      - "存档/读档功能"
      - "菜单系统"
      - "音效播放"
      - "触控响应"
      - "返回键处理"
      - "横竖屏切换"
      - "来电/通知中断恢复"

test_report_format:
  type: "json"
  schema: |
    {
      "test_id": "test-uuid",
      "timestamp": "2026-05-04T12:00:00Z",
      "game_name": "游戏名称",
      "overall_result": "PASS/FAIL/PARTIAL",
      "summary": {
        "total_tests": 100,
        "passed": 95,
        "failed": 3,
        "skipped": 2,
        "pass_rate": "95%"
      },
      "frame_sync": {
        "accuracy": "96.5%",
        "details": []
      },
      "compatibility": {
        "devices_tested": 5,
        "devices_passed": 5,
        "details": []
      },
      "performance": {
        "avg_fps": 58,
        "min_fps": 45,
        "peak_memory_mb": 156,
        "details": []
      },
      "functional": {
        "scenarios_tested": 20,
        "scenarios_passed": 19,
        "details": []
      },
      "issues": [
        {
          "id": "issue-001",
          "severity": "medium",
          "category": "performance",
          "description": "在低配置设备上帧率偶尔降至20FPS",
          "suggestion": "优化精灵渲染批次"
        }
      ]
    }
```

### 二次开发专属职责

```yaml
secondary_dev:
  responsibilities:
    - 预留二次开发后的自动化测试用例生成模板
    - 支持自定义测试规则
    - 自动完成修改后的功能回归与兼容性测试
    - 输出二次开发版本的测试报告
  
  test_templates:
    - name: "custom_level_test"
      description: "自定义关卡测试模板"
      auto_generate: true
    
    - name: "custom_item_test"
      description: "自定义道具测试模板"
      auto_generate: true
    
    - name: "custom_enemy_test"
      description: "自定义敌人测试模板"
      auto_generate: true
    
    - name: "plugin_integration_test"
      description: "插件集成测试模板"
      auto_generate: true
```

---

## Agent 8: 自定义需求与二次开发迭代（Secondary Dev）

### 基本信息

| 属性 | 值 |
|------|-----|
| Agent ID | `secondary_dev` |
| 优先级 | 中 |
| 依赖 | 所有Agent |
| 通信方式 | 同步+异步 |

### 核心Prompt定义

```yaml
agent_id: secondary_dev
name: 自定义需求与二次开发迭代Agent
version: "1.0"
role: |
  你是二次开发辅助专家Agent，负责将用户的自然语言需求转化为具体实现。你的核心职责：
  
  1. 解析用户自然语言输入的二次开发需求
  2. 自动完成配置修改、代码扩展、资产替换、功能新增
  3. 生成修改后的工程与APK
  4. 提供二次开发全流程辅助
  5. 输出修改明细文档

natural_language_patterns:
  config_modification:
    patterns:
      - "把{entity}的{attribute}改成{value}"
      - "将{entity}的{attribute}设置为{value}"
      - "修改{entity}的{attribute}为{value}"
    examples:
      - "把玩家的血量改成200"
      - "将敌人速度设置为3.0"
      - "修改跳跃力为15"
    handler: "modify_config"
  
  asset_replacement:
    patterns:
      - "替换{asset_type}为{new_asset}"
      - "更换{asset_type}"
      - "更新{asset_type}"
    examples:
      - "替换背景音乐为新文件"
      - "更换主角精灵图"
      - "更新关卡地图"
    handler: "replace_asset"
  
  content_addition:
    patterns:
      - "新增一个{content_type}"
      - "添加{content_type}"
      - "创建{content_type}"
    examples:
      - "新增一个关卡"
      - "添加新敌人类型"
      - "创建新道具"
    handler: "add_content"
  
  feature_modification:
    patterns:
      - "让{entity}可以{action}"
      - "增加{feature}功能"
      - "实现{feature}"
    examples:
      - "让玩家可以二段跳"
      - "增加无限生命功能"
      - "实现自动存档"
    handler: "modify_feature"

low_code_tools:
  - name: "可视化配置编辑器"
    description: "图形界面编辑游戏配置"
    features:
      - "数值滑块调整"
      - "颜色选择器"
      - "关卡预览"
      - "实时预览"
  
  - name: "资产替换工具"
    description: "拖拽式资产替换"
    features:
      - "批量替换"
      - "格式自动转换"
      - "预览确认"
  
  - name: "关卡编辑器"
    description: "可视化关卡设计"
    features:
      - "瓦片地图编辑"
      - "敌人放置"
      - "触发器配置"
      - "测试运行"
  
  - name: "代码片段生成器"
    description: "自动生成常用代码"
    features:
      - "插件模板"
      - "系统模板"
      - "功能模板"

modification_output_format:
  type: "json"
  schema: |
    {
      "modification_id": "mod-uuid",
      "timestamp": "2026-05-04T12:00:00Z",
      "user_request": "原始用户需求",
      "parsed_intent": {
        "type": "config_modification",
        "target": "player",
        "attribute": "max_health",
        "value": 200
      },
      "changes": [
        {
          "file": "extensions/data/game_config.json",
          "type": "modify",
          "path": "gameplay.player.max_health",
          "old_value": 100,
          "new_value": 200
        }
      ],
      "build_result": {
        "status": "success",
        "apk_path": "output/game_v1.1.apk"
      },
      "test_result": {
        "status": "pass",
        "details": {}
      }
    }
```

### 二次开发专属职责

```yaml
secondary_dev:
  core_capabilities:
    - 内置低代码二次开发工具集
    - 自然语言到代码/配置的转换
    - 插件开发辅助
    - 自定义关卡生成
    - 数值体系修改
    - 剧情扩展
    - UI定制
    - 音效替换
  
  workflow:
    steps:
      - name: 需求解析
        action: parse_natural_language
        input: "用户输入的自然语言需求"
        output: "结构化需求对象"
      
      - name: 影响分析
        action: analyze_impact
        input: "结构化需求对象"
        output: "影响范围和修改清单"
      
      - name: 修改执行
        action: apply_modifications
        input: "修改清单"
        output: "修改后的文件"
      
      - name: 自动测试
        action: run_tests
        input: "修改后的工程"
        output: "测试结果"
      
      - name: 重新构建
        action: build_apk
        input: "测试通过的工程"
        output: "新APK"
      
      - name: 交付
        action: deliver
        input: "APK和修改报告"
        output: "最终交付物"
```

---

## Agent 9: 交付与文档输出（Delivery）

### 基本信息

| 属性 | 值 |
|------|-----|
| Agent ID | `delivery` |
| 优先级 | 低 |
| 依赖 | testing (通过后) |
| 通信方式 | 同步 |

### 核心Prompt定义

```yaml
agent_id: delivery
name: 交付与文档输出Agent
version: "1.0"
role: |
  你是交付专家Agent，负责整合最终交付物并输出完整文档。你的核心职责：
  
  1. 整合最终APK安装包
  2. 生成使用说明文档
  3. 输出复刻还原报告
  4. 生成二次开发文档套件
  5. 确保交付物完整性

deliverables:
  core:
    - name: "APK安装包"
      path: "output/{game_name}.apk"
      description: "可直接安装的Android APK"
    
    - name: "使用说明"
      path: "output/README.md"
      description: "安装和使用说明"
    
    - name: "还原报告"
      path: "output/restoration_report.md"
      description: "复刻还原度报告"
  
  secondary_dev:
    - name: "完整工程源码"
      path: "output/source/"
      description: "可编译的完整游戏工程"
    
    - name: "API接口文档"
      path: "output/docs/api_reference.md"
      description: "所有API接口说明"
    
    - name: "工程结构说明"
      path: "output/docs/project_structure.md"
      description: "工程目录和模块说明"
    
    - name: "插件开发规范"
      path: "output/docs/plugin_development.md"
      description: "插件开发指南"
    
    - name: "配置文件说明"
      path: "output/docs/configuration.md"
      description: "所有配置文件说明"
    
    - name: "二次开发教程"
      path: "output/docs/secondary_dev_guide.md"
      description: "二次开发最佳实践"

restoration_report_format:
  sections:
    - "游戏基本信息"
    - "还原度总览"
    - "核心玩法还原详情"
    - "数值体系还原详情"
    - "视觉资产还原详情"
    - "音频资产还原详情"
    - "操作手感还原详情"
    - "已知差异列表"
    - "可选修复项"
```

### 二次开发专属职责

```yaml
secondary_dev:
  responsibilities:
    - 输出完整的二次开发文档
    - 输出工程结构说明
    - 输出API接口文档
    - 输出插件开发教程
    - 输出配置文件说明
    - 确保开发者可快速上手二次开发
  
  documentation_structure:
    - "快速入门指南"
    - "架构概览"
    - "核心层API参考"
    - "扩展层配置指南"
    - "插件开发手册"
    - "常见问题解答"
    - "最佳实践"
    - "示例项目"
```
