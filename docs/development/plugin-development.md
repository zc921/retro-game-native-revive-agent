# 插件开发规范

## 1. 概述

本文档定义了ENRA系统插件开发的标准规范，所有插件必须遵循此规范。

## 2. 插件目录结构

```
plugins/
└── my_plugin/
    ├── plugin.cfg            # 插件配置文件
    ├── plugin.gd             # 插件入口脚本
    ├── README.md             # 插件说明文档
    ├── CHANGELOG.md          # 变更日志
    └── tests/                # 插件测试
        └── test_plugin.gd
```

## 3. 插件配置文件 (plugin.cfg)

```ini
[plugin]

id="my_plugin"
name="我的插件"
version="1.0.0"
description="插件功能描述"
author="作者名称"
author_email="author@example.com"
license="MIT"
homepage="https://github.com/xxx/my_plugin"

[dependencies]

required=[]
optional=["save_system"]

[settings]

enabled=true
auto_load=true
priority=100

[hooks]

on_game_start=true
on_game_end=true
on_player_action=true
```

## 4. 插件入口脚本 (plugin.gd)

```gdscript
## 我的插件
## 版本: 1.0.0

extends IPlugin

func _init():
    plugin_id = "my_plugin"
    plugin_name = "我的插件"
    plugin_version = "1.0.0"
    plugin_author = "作者名称"
    plugin_description = "插件功能描述"

func on_init():
    print("[MyPlugin] 初始化完成")

func on_update(delta: float):
    pass

func on_destroy():
    print("[MyPlugin] 已销毁")
```

## 5. 插件接口方法

| 方法 | 必须实现 | 说明 |
|------|----------|------|
| on_init() | 是 | 插件初始化 |
| on_update(delta) | 是 | 每帧更新 |
| on_destroy() | 是 | 插件销毁 |
| get_config() | 否 | 获取配置 |
| set_config(config) | 否 | 设置配置 |
| on_event(name, data) | 否 | 事件处理 |

## 6. 插件钩子事件

| 事件名 | 触发时机 | 数据格式 |
|--------|----------|----------|
| on_game_start | 游戏开始 | {} |
| on_game_end | 游戏结束 | {} |
| on_player_attack | 玩家攻击 | {"damage": int} |
| on_player_hit | 玩家受伤 | {"damage": int} |
| on_enemy_defeated | 敌人击败 | {"enemy_id": String} |
| on_level_complete | 关卡完成 | {"level_id": int} |
| on_save_game | 游戏存档 | {"slot": int} |
| on_load_game | 游戏读档 | {"slot": int} |

## 7. 发布规范

1. 插件必须包含完整的README文档
2. 插件必须通过基础测试
3. 插件版本遵循语义化版本规范
4. 插件必须声明所有依赖
5. 插件不得修改核心层代码
