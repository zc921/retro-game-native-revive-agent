# 二次开发预留体系设计文档

## 1. 设计目标

二次开发能力是ENRA系统的核心竞争力之一。系统必须实现：
- **零基础用户可低代码修改**：通过配置文件和自然语言完成90%常规需求
- **专业开发者可深度定制**：通过插件系统和扩展接口满足高级需求

## 2. 三层架构详细设计

### 2.1 核心层（Core Layer）- 锁定

核心层包含原版游戏复刻的稳定逻辑，设计原则为**只读不写**。

```
core/
├── engine/                    # 游戏引擎核心
│   ├── game_loop.gd          # 游戏主循环（60FPS固定帧率）
│   ├── physics_engine.gd     # 物理引擎（碰撞检测、重力模拟）
│   ├── renderer.gd           # 渲染引擎（精灵、瓦片地图渲染）
│   └── audio_engine.gd       # 音频引擎（BGM、SFX播放）
│
├── systems/                   # 核心系统
│   ├── input_system.gd       # 输入系统（触控、手势、外设）
│   ├── collision_system.gd   # 碰撞系统（AABB、像素级检测）
│   ├── animation_system.gd   # 动画系统（帧动画、补间动画）
│   ├── save_system.gd        # 存档系统（本地存储、云存档接口）
│   └── scene_manager.gd      # 场景管理器（场景切换、加载）
│
├── data/                      # 核心数据结构
│   ├── game_state.gd         # 游戏状态定义
│   ├── entity_types.gd       # 实体类型定义
│   └── constants.gd          # 常量定义
│
└── interfaces/                # 核心接口定义
    ├── i_plugin.gd           # 插件接口
    ├── i_save_provider.gd    # 存档提供者接口
    ├── i_input_handler.gd    # 输入处理器接口
    └── i_renderer.gd         # 渲染器接口
```

**核心层保护机制**：

```yaml
core_layer_protection:
  file_protection:
    - pattern: "core/**"
      protection: "locked"
      modification_allowed: false
      reason: "核心逻辑稳定性保证"
  
  api_stability:
    - interface: "IGameLoop"
      version: "1.0"
      backward_compatible: true
    
    - interface: "IPlugin"
      version: "1.0"
      backward_compatible: true
  
  override_allowed:
    - method: "custom_input_handler"
      via: "plugin_system"
    
    - method: "custom_save_provider"
      via: "plugin_system"
```

### 2.2 扩展层（Extension Layer）- 开放

扩展层开放所有可配置的游戏数据，采用外置JSON/CSV格式。

```
extensions/
├── gameplay/                  # 玩法扩展
│   ├── player_config.json    # 玩家配置
│   ├── enemies_config.json   # 敌人配置
│   ├── items_config.json     # 道具配置
│   ├── levels/               # 关卡配置目录
│   │   ├── level_01.json
│   │   ├── level_02.json
│   │   └── ...
│   └── mechanics_config.json # 游戏机制配置
│
├── story/                     # 剧情扩展
│   ├── dialogues/            # 对话配置
│   │   ├── chapter_01.json
│   │   └── ...
│   ├── events/               # 事件配置
│   │   ├── cutscenes.json
│   │   └── triggers.json
│   └── characters.json       # 角色设定
│
├── ui/                        # UI扩展
│   ├── theme_config.json     # 主题配置
│   ├── hud_config.json       # HUD配置
│   └── menus_config.json     # 菜单配置
│
├── audio/                     # 音频扩展
│   ├── bgm_config.json       # BGM配置
│   ├── sfx_config.json       # SFX配置
│   └── tracks/               # 音轨文件目录
│
└── assets/                    # 资产扩展
    ├── sprites/              # 精灵图目录
    ├── tilesets/             # 瓦片集目录
    ├── fonts/                # 字体目录
    └── shaders/              # 着色器目录
```

**配置文件规范**：

```json
{
  "$schema": "https://etro-game.dev/schemas/player_config.json",
  "version": "1.0.0",
  "description": "玩家角色配置",
  
  "player": {
    "max_health": {
      "value": 100,
      "type": "integer",
      "min": 1,
      "max": 9999,
      "description": "玩家最大生命值"
    },
    "move_speed": {
      "value": 5.0,
      "type": "float",
      "min": 0.1,
      "max": 50.0,
      "description": "玩家移动速度（像素/帧）"
    },
    "jump_force": {
      "value": 12.0,
      "type": "float",
      "min": 1.0,
      "max": 30.0,
      "description": "玩家跳跃力度"
    },
    "attack_damage": {
      "value": 25,
      "type": "integer",
      "min": 1,
      "max": 9999,
      "description": "玩家基础攻击力"
    },
    "defense": {
      "value": 10,
      "type": "integer",
      "min": 0,
      "max": 9999,
      "description": "玩家防御力"
    },
    "lives": {
      "value": 3,
      "type": "integer",
      "min": 1,
      "max": 99,
      "description": "玩家生命数"
    },
    "invincibility_frames": {
      "value": 60,
      "type": "integer",
      "min": 0,
      "max": 600,
      "description": "受伤后无敌帧数"
    }
  }
}
```

### 2.3 插件层（Plugin Layer）- 扩展

插件层提供标准化的功能扩展接口，支持即插即用。

```
plugins/
├── _framework/                # 插件框架
│   ├── plugin_manager.gd     # 插件管理器
│   ├── plugin_registry.gd    # 插件注册表
│   └── plugin_loader.gd      # 插件加载器
│
├── combat_system/             # 战斗系统插件（示例）
│   ├── plugin.cfg            # 插件配置
│   ├── plugin.gd             # 插件入口
│   ├── combat_manager.gd     # 战斗管理器
│   └── README.md             # 插件说明
│
├── save_system/               # 存档系统插件
│   ├── plugin.cfg
│   ├── plugin.gd
│   └── cloud_save.gd         # 云存档实现
│
├── achievements/              # 成就系统插件
│   ├── plugin.cfg
│   ├── plugin.gd
│   └── achievement_manager.gd
│
├── i18n/                      # 国际化插件
│   ├── plugin.cfg
│   ├── plugin.gd
│   └── translations/         # 翻译文件目录
│
└── analytics/                 # 数据分析插件
    ├── plugin.cfg
    ├── plugin.gd
    └── analytics_provider.gd
```

**插件接口定义**：

```gdscript
## 插件接口定义
## 所有插件必须实现此接口
## 版本: 1.0.0

class_name IPlugin
extends RefCounted

## 插件元数据
var plugin_id: String = ""
var plugin_name: String = ""
var plugin_version: String = "1.0.0"
var plugin_author: String = ""
var plugin_description: String = ""

## 插件依赖列表
var dependencies: Array[String] = []

## 插件状态
var is_initialized: bool = false
var is_enabled: bool = true


## 插件初始化（必须实现）
## 在游戏启动时调用
func on_init() -> void:
    push_error("IPlugin.on_init() not implemented")


## 插件更新（必须实现）
## 每帧调用
## @param delta: 帧间隔时间
func on_update(delta: float) -> void:
    pass


## 插件物理更新（可选实现）
## 物理帧调用
## @param delta: 物理帧间隔时间
func on_physics_update(delta: float) -> void:
    pass


## 插件销毁（必须实现）
## 在游戏退出或插件卸载时调用
func on_destroy() -> void:
    push_error("IPlugin.on_destroy() not implemented")


## 获取插件配置（可选实现）
## 返回插件的配置数据
func get_config() -> Dictionary:
    return {}


## 设置插件配置（可选实现）
## @param config: 配置数据
func set_config(config: Dictionary) -> void:
    pass


## 插件事件处理（可选实现）
## @param event_name: 事件名称
## @param event_data: 事件数据
func on_event(event_name: String, event_data: Dictionary) -> void:
    pass
```

**插件配置文件 (plugin.cfg)**：

```ini
[plugin]

id="combat_system"
name="战斗系统增强"
version="1.0.0"
description="提供高级战斗机制，包括连击、技能系统等"
author="ENRA Community"
author_email="community@etro-game.dev"

[dependencies]

required=[]
optional=["save_system", "achievements"]

[settings]

enabled=true
auto_load=true
priority=100

[hooks]

on_game_start=true
on_game_end=true
on_player_attack=true
on_player_hit=true
on_enemy_defeated=true
```

## 3. 全量配置外置化规范

### 3.1 配置文件分类

| 配置类型 | 文件格式 | 位置 | 修改难度 |
|----------|----------|------|----------|
| 游戏数值 | JSON | extensions/gameplay/ | ⭐ 简单 |
| 关卡数据 | JSON | extensions/gameplay/levels/ | ⭐ 简单 |
| 敌人数据 | JSON | extensions/gameplay/ | ⭐ 简单 |
| 道具数据 | JSON | extensions/gameplay/ | ⭐ 简单 |
| 剧情对话 | JSON | extensions/story/ | ⭐ 简单 |
| UI配置 | JSON | extensions/ui/ | ⭐⭐ 中等 |
| 音频配置 | JSON | extensions/audio/ | ⭐ 简单 |
| 主题样式 | JSON | extensions/ui/ | ⭐⭐ 中等 |
| 游戏机制 | JSON | extensions/gameplay/ | ⭐⭐⭐ 高级 |
| 插件配置 | INI | plugins/ | ⭐⭐ 中等 |

### 3.2 配置热更新机制

```gdscript
## 配置热更新管理器
## 支持运行时重新加载配置文件，无需重启游戏

class_name ConfigHotReloader
extends Node

## 配置文件监视器
var _file_watchers: Dictionary = {}

## 配置缓存
var _config_cache: Dictionary = {}

## 配置变更信号
signal config_changed(config_name: String, new_data: Dictionary)


## 开始监视配置文件
## @param config_path: 配置文件路径
## @param config_name: 配置名称
func watch_config(config_path: String, config_name: String) -> void:
    var file = FileAccess.open(config_path, FileAccess.READ)
    if file:
        var content = file.get_as_text()
        _config_cache[config_name] = JSON.parse_string(content)
        print("[ConfigHotReloader] 监视配置: %s" % config_name)


## 重新加载配置
## @param config_name: 配置名称
func reload_config(config_name: String) -> void:
    if _config_cache.has(config_name):
        var config_path = _get_config_path(config_name)
        var file = FileAccess.open(config_path, FileAccess.READ)
        if file:
            var content = file.get_as_text()
            var new_data = JSON.parse_string(content)
            _config_cache[config_name] = new_data
            config_changed.emit(config_name, new_data)
            print("[ConfigHotReloader] 配置已更新: %s" % config_name)


## 获取配置数据
## @param config_name: 配置名称
## @return: 配置数据
func get_config(config_name: String) -> Dictionary:
    return _config_cache.get(config_name, {})
```

## 4. 热更新接口设计

### 4.1 资源热更新架构

```
┌─────────────────────────────────────────────────────────────┐
│                     热更新服务端                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ 版本管理     │  │ 差异计算     │  │ CDN分发      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     客户端热更新                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ 版本检测     │  │ 增量下载     │  │ 资源替换     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

### 4.2 热更新接口

```gdscript
## 热更新管理器
## 支持不重装APK即可更新游戏内容

class_name HotUpdateManager
extends Node

## 热更新服务器地址
var update_server_url: String = ""

## 当前版本
var current_version: String = "1.0.0"

## 更新检查信号
signal update_available(version: String, size: int)
signal update_progress(progress: float)
signal update_completed()
signal update_failed(error: String)


## 检查更新
func check_update() -> void:
    # 向服务器查询最新版本
    # 对比本地版本
    # 如果有新版本，触发 update_available 信号
    pass


## 执行更新
## @param target_version: 目标版本
func perform_update(target_version: String) -> void:
    # 计算差异
    # 下载更新包
    # 替换本地资源
    # 验证完整性
    pass


## 获取可更新资源列表
func get_updatable_resources() -> Array[Dictionary]:
    return [
        {"type": "config", "name": "game_config.json", "size": 1024},
        {"type": "level", "name": "level_05.json", "size": 2048},
        {"type": "sprite", "name": "new_character.png", "size": 4096},
    ]
```

## 5. 自然语言二次开发入口

### 5.1 意图识别模型

```python
class IntentClassifier:
    """自然语言意图分类器"""
    
    INTENT_PATTERNS = {
        "modify数值": [
            r"把(.+?)的(.+?)改成(.+)",
            r"将(.+?)的(.+?)设置为(.+)",
            r"修改(.+?)的(.+?)为(.+)",
            r"(.+?)提升(.+?)倍",
            r"(.+?)增加(.+)",
        ],
        "替换资产": [
            r"替换(.+?)为(.+)",
            r"更换(.+)",
            r"更新(.+)",
        ],
        "新增内容": [
            r"新增一个(.+)",
            r"添加(.+)",
            r"创建(.+)",
        ],
        "修改功能": [
            r"让(.+?)可以(.+)",
            r"增加(.+?)功能",
            r"实现(.+)",
        ],
    }
    
    def classify(self, user_input: str) -> dict:
        """分类用户意图"""
        for intent, patterns in self.INTENT_PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, user_input)
                if match:
                    return {
                        "intent": intent,
                        "entities": match.groups(),
                        "confidence": 0.9
                    }
        return {"intent": "unknown", "entities": [], "confidence": 0.0}
```

### 5.2 自然语言处理示例

| 用户输入 | 解析结果 | 执行动作 |
|----------|----------|----------|
| "把玩家血量改成200" | modify数值(player, health, 200) | 修改player_config.json |
| "新增一个关卡" | add_content(level) | 创建新关卡配置文件 |
| "让角色可以二段跳" | modify_feature(player, double_jump) | 修改游戏机制配置 |
| "把敌人速度提升2倍" | modify数值(enemy, speed, 2x) | 批量修改enemies_config.json |
| "替换背景音乐" | replace_asset(bgm) | 替换音频文件 |
| "增加无限生命功能" | add_feature(infinite_lives) | 修改player_config.json |

## 6. 多平台扩展预留

### 6.1 平台抽象层

```
platform/
├── platform_abstraction.gd    # 平台抽象接口
├── android/                   # Android平台实现
│   ├── android_platform.gd
│   ├── android_input.gd
│   └── android_audio.gd
├── ios/                       # iOS平台实现（预留）
│   ├── ios_platform.gd
│   ├── ios_input.gd
│   └── ios_audio.gd
├── windows/                   # Windows平台实现（预留）
│   ├── windows_platform.gd
│   ├── windows_input.gd
│   └── windows_audio.gd
└── web/                       # Web平台实现（预留）
    ├── web_platform.gd
    ├── web_input.gd
    └── web_audio.gd
```

### 6.2 平台接口定义

```gdscript
## 平台抽象接口
## 所有平台实现必须实现此接口

class_name IPlatform
extends RefCounted

## 获取平台名称
func get_platform_name() -> String:
    return "unknown"

## 初始化平台
func initialize() -> bool:
    return false

## 获取屏幕尺寸
func get_screen_size() -> Vector2i:
    return Vector2i.ZERO

## 设置全屏模式
func set_fullscreen(enabled: bool) -> void:
    pass

## 获取设备信息
func get_device_info() -> Dictionary:
    return {}

## 振动反馈
func vibrate(duration_ms: int) -> void:
    pass

## 获取电池电量
func get_battery_level() -> float:
    return -1.0
```

## 7. 开源协作预留

### 7.1 版本管理规范

```yaml
version_control:
  branching_strategy: "Git Flow"
  branches:
    main: "稳定发布版本"
    develop: "开发分支"
    feature/*: "功能分支"
    fix/*: "修复分支"
    release/*: "发布分支"
  
  commit_convention: "Conventional Commits"
  tag_format: "v{major}.{minor}.{patch}"
```

### 7.2 贡献者指南

```yaml
contribution_guide:
  code_review:
    required_reviewers: 1
    auto_merge_on_approval: true
  
  testing:
    required_tests: true
    min_coverage: 80%
  
  documentation:
    required_docs: true
    changelog_required: true
  
  license:
    cla_required: true
    license_agreement: "MIT"
```
