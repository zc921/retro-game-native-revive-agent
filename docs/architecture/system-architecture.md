# 系统架构设计文档

## 1. 概述

### 1.1 设计目标

EtroGame Native Revive Agent（简称 ENRA）是一套基于多智能体协同架构的全自动经典老游戏复刻系统。系统核心目标：

- **全自动化**：用户仅输入游戏名称+平台，系统自动完成全流程
- **原生重构**：基于现代游戏引擎代码级重构，禁止模拟器封装
- **高版本兼容**：Android 10-最新版本，arm64-v8a架构
- **帧级还原**：核心玩法、操作手感、数值逻辑1:1还原
- **二次开发**：三层架构，零门槛二次创作

### 1.2 技术选型决策矩阵

| 技术栈 | 适用场景 | 优势 | 劣势 | 选型决策 |
|--------|----------|------|------|----------|
| **Godot 4.x** | 2D/轻量3D游戏 | 开源免费、GDScript易学、导出APK方便 | 3D性能较弱 | ✅ 首选 |
| **Unity** | 3D/复杂2D | 生态完善、性能优秀 | 体积大、授权问题 | 🔄 备选 |
| **SDL2+C** | 底层精确还原 | 最接近原版硬件行为 | 开发效率低 | 🔄 特殊场景 |
| **LibGDX** | Java游戏 | JVM兼容 | 生态萎缩 | ❌ 不采用 |
| **RetroArch** | 模拟器方案 | 兼容性强 | **违反原生重构原则** | ❌ 禁止 |

### 1.3 系统分层架构

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           应用层 (Application Layer)                         │
│   CLI工具  │  Web管理界面  │  IDE插件  │  自然语言交互界面  │  API接口         │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
┌─────────────────────────────────────────────────────────────────────────────┐
│                         智能体协同层 (Agent Coordination Layer)               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐       │
│  │  主控调度    │  │  合规校验    │  │  逆向分析    │  │  资产解析    │       │
│  │  Agent      │  │  Agent      │  │  Agent      │  │  Agent      │       │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐       │
│  │  代码生成    │  │  安卓适配    │  │  测试验证    │  │  二次开发    │       │
│  │  Agent      │  │  Agent      │  │  Agent      │  │  Agent      │       │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘       │
│                            ┌─────────────┐                                  │
│                            │  交付输出    │                                  │
│                            │  Agent      │                                  │
│                            └─────────────┘                                  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
┌─────────────────────────────────────────────────────────────────────────────┐
│                         流水线引擎层 (Pipeline Engine Layer)                  │
│   阶段编排  │  状态管理  │  异常处理  │  进度追踪  │  校验规则  │  重试机制    │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
┌─────────────────────────────────────────────────────────────────────────────┐
│                         核心服务层 (Core Service Layer)                      │
│   LLM服务  │  文件管理  │  配置中心  │  日志系统  │  缓存服务  │  消息队列    │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
┌─────────────────────────────────────────────────────────────────────────────┐
│                         集成适配层 (Integration Layer)                       │
│   ROM解码器  │  逆向工具链  │  游戏引擎SDK  │  Android SDK  │  云测平台      │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
┌─────────────────────────────────────────────────────────────────────────────┐
│                         数据持久层 (Data Persistence Layer)                  │
│   项目仓库  │  资产仓库  │  配置仓库  │  日志存储  │  缓存存储  │  知识库      │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 2. 多智能体协同架构

### 2.1 Agent通信架构

采用基于消息队列的松耦合通信架构：

```
┌──────────┐     Message Bus      ┌──────────┐
│ Agent A  │◄─────────────────────►│ Agent B  │
└────┬─────┘    (Redis/RabbitMQ)   └─────┬────┘
     │                                    │
     │        ┌──────────────┐            │
     └───────►│  共享存储层   │◄───────────┘
              │ (MinIO/S3)   │
              └──────────────┘
```

### 2.2 Agent间交互协议

所有Agent间通信采用标准化JSON消息格式：

```json
{
  "message_id": "uuid-v4",
  "timestamp": "2026-05-04T12:00:00Z",
  "source_agent": "orchestrator",
  "target_agent": "reverse_engineering",
  "task_id": "task-uuid",
  "pipeline_id": "pipeline-uuid",
  "message_type": "task_request",
  "priority": "high",
  "payload": {
    "action": "decode_rom",
    "parameters": {},
    "context": {}
  },
  "metadata": {
    "retry_count": 0,
    "timeout_ms": 300000,
    "callback_url": null
  }
}
```

### 2.3 Agent生命周期状态机

```
    ┌─────────┐
    │ Created │
    └────┬────┘
         │ init()
         ▼
    ┌─────────┐
    │  Ready  │◄─────────────────┐
    └────┬────┘                  │
         │ assign_task()         │ complete()
         ▼                       │
    ┌─────────┐          ┌──────┴──────┐
    │ Running │─────────►│  Completed  │
    └────┬────┘          └─────────────┘
         │
         │ error()
         ▼
    ┌─────────┐   retry()   ┌─────────┐
    │ Failed  │────────────►│ Running │
    └────┬────┘             └─────────┘
         │ max_retries
         ▼
    ┌─────────┐
    │ Aborted │
    └─────────┘
```

## 3. 核心数据流

### 3.1 主数据流架构

```
用户输入
    │
    ▼
┌─────────────────┐
│  需求解析        │ ──► 游戏需求规格书
│  (Orchestrator) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│  合规校验        │────►│  知识库构建      │
│  (Compliance)   │     │  (Knowledge)    │
└────────┬────────┘     └────────┬────────┘
         │ pass                  │
         ▼                       ▼
┌─────────────────┐     ┌─────────────────┐
│  ROM/APK获取    │◄────│  资料检索        │
│  (Resource)     │     │  (Search)       │
└────────┬────────┘     └─────────────────┘
         │
         ▼
┌─────────────────┐
│  逆向分析        │ ──► 逆向分析报告
│  (ReverseEng)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  资产解析        │ ──► 标准化资产包
│  (AssetParser)  │ ──► 核心逻辑文档
└────────┬────────┘ ──► 数值配置表
         │
         ▼
┌─────────────────┐
│  代码生成        │ ──► Godot工程
│  (CodeGen)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  安卓适配        │ ──► APK安装包
│  (Android)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  测试验证        │ ──► 测试报告
│  (Testing)      │ ──► 还原度报告
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  交付输出        │ ──► 最终APK + 文档
│  (Delivery)     │
└─────────────────┘
```

### 3.2 数据模型定义

#### 核心数据结构

```python
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime
import uuid


class Platform(Enum):
    """支持的游戏平台枚举"""
    FC = "fc"           # Family Computer / NES
    SFC = "sfc"         # Super Famicom / SNES
    GBA = "gba"         # Game Boy Advance
    GB = "gb"           # Game Boy
    GBC = "gbc"         # Game Boy Color
    MD = "md"           # Mega Drive / Genesis
    PS1 = "ps1"         # PlayStation 1
    DOS = "dos"         # DOS
    ANDROID_OLD = "android_old"  # 老版本Android
    JAVA_ME = "java_me" # Java ME / J2ME


class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class GameInfo:
    """游戏基本信息"""
    name: str                           # 游戏名称
    platform: Platform                  # 原版平台
    region: str = "jp"                  # 区域版本
    year: Optional[int] = None          # 发行年份
    developer: Optional[str] = None     # 开发商
    publisher: Optional[str] = None     # 发行商
    genre: List[str] = field(default_factory=list)  # 游戏类型


@dataclass
class ComplianceResult:
    """合规校验结果"""
    is_compliant: bool                  # 是否合规
    risk_level: str                     # 风险等级
    warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    copyright_status: Optional[str] = None


@dataclass
class ROMInfo:
    """ROM文件信息"""
    file_path: str                      # 文件路径
    file_size: int                      # 文件大小
    md5_hash: str                       # MD5校验和
    sha256_hash: str                    # SHA256校验和
    platform: Platform                  # 平台类型
    header_info: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GameAsset:
    """游戏资产定义"""
    asset_id: str                       # 资产唯一ID
    asset_type: str                     # 资产类型(sprite/tilemap/audio/etc)
    file_path: str                      # 文件路径
    format: str                         # 文件格式
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineTask:
    """流水线任务定义"""
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    pipeline_id: str = ""
    stage: str = ""
    agent: str = ""
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3


@dataclass
class ProjectConfig:
    """项目配置"""
    project_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    game_info: Optional[GameInfo] = None
    target_android_api: int = 34
    target_android_min: int = 29  # Android 10
    engine: str = "godot"       # 游戏引擎
    arch: List[str] = field(default_factory=lambda: ["arm64-v8a"])
    mods: List[str] = field(default_factory=list)
    output_dir: str = "./output"
```

## 4. 模块化代码架构

### 4.1 三层代码架构

```
game_project/
├── core/                    # 核心层 (Core Layer) - 锁定，不建议修改
│   ├── engine/              # 引擎核心
│   │   ├── game_loop.gd    # 游戏主循环
│   │   ├── physics.gd      # 物理引擎
│   │   └── renderer.gd     # 渲染引擎
│   ├── systems/             # 核心系统
│   │   ├── input.gd         # 输入系统
│   │   ├── audio.gd         # 音频系统
│   │   ├── save.gd          # 存档系统
│   │   └── collision.gd     # 碰撞系统
│   └── data/                # 核心数据
│       ├── game_config.tres # 游戏配置
│       └── constants.gd     # 常量定义
│
├── extensions/              # 扩展层 (Extension Layer) - 开放，可修改
│   ├── gameplay/            # 玩法扩展
│   │   ├── levels/          # 关卡配置
│   │   ├── enemies/         # 敌人配置
│   │   └── items/           # 道具配置
│   ├── story/               # 剧情扩展
│   │   ├── dialogues/       # 对话配置
│   │   └── events/          # 事件配置
│   ├── ui/                  # UI扩展
│   │   ├── themes/          # 主题配置
│   │   └── layouts/         # 布局配置
│   └── audio/               # 音频扩展
│       └── tracks/          # 音轨配置
│
└── plugins/                 # 插件层 (Plugin Layer) - 扩展，即插即用
    ├── combat/              # 战斗系统插件
    ├── rendering/           # 渲染增强插件
    ├── save_system/         # 存档系统插件
    ├── input_handler/       # 输入处理插件
    ├── story_engine/        # 剧情引擎插件
    ├── achievements/        # 成就系统插件
    ├── leaderboard/         # 排行榜插件
    ├── analytics/           # 数据分析插件
    ├── i18n/                # 国际化插件
    └── accessibility/       # 无障碍插件
```

### 4.2 配置外置化规范

所有游戏数据采用JSON格式外置管理：

```json
{
  "game_meta": {
    "title": "游戏标题",
    "version": "1.0.0",
    "original_platform": "fc"
  },
  "gameplay": {
    "player": {
      "max_health": 100,
      "move_speed": 5.0,
      "jump_force": 12.0
    },
    "enemies": {
      "basic_enemy": {
        "health": 30,
        "damage": 10,
        "speed": 2.0
      }
    },
    "levels": [
      {
        "id": 1,
        "name": "第一关",
        "map_file": "res://extensions/gameplay/levels/level_01.json"
      }
    ]
  },
  "audio": {
    "bgm": {
      "title": "res://extensions/audio/tracks/title.ogg",
      "level_01": "res://extensions/audio/tracks/level_01.ogg"
    }
  }
}
```

## 5. 错误处理与容错机制

### 5.1 全局异常处理架构

```python
class ENRAException(Exception):
    """ENRA基础异常"""
    pass

class ComplianceError(ENRAException):
    """合规校验失败"""
    pass

class ROMDecodeError(ENRAException):
    """ROM解码失败"""
    pass

class AssetParseError(ENRAException):
    """资产解析失败"""
    pass

class CodeGenError(ENRAException):
    """代码生成失败"""
    pass

class BuildError(ENRAException):
    """APK构建失败"""
    pass
```

### 5.2 重试策略

| 错误类型 | 重试次数 | 重试间隔 | 降级策略 |
|----------|----------|----------|----------|
| 网络错误 | 3 | 指数退避 | 本地缓存 |
| LLM超时 | 2 | 30s | 简化Prompt |
| ROM解码错误 | 1 | - | 人工介入 |
| 编译错误 | 5 | 10s | 自动修复迭代 |
| 测试失败 | 3 | 20s | 跳过非关键测试 |

## 6. 性能设计

### 6.1 并发模型

- Agent间：基于消息队列的异步通信
- Agent内：多线程/协程处理
- 资产处理：并行化解析
- 代码生成：模板并行渲染

### 6.2 缓存策略

- L1缓存：内存缓存（LRU策略）
- L2缓存：Redis分布式缓存
- L3缓存：本地文件缓存

### 6.3 资源管理

- 大文件分片处理
- 流式ROM解码
- 进度式资产导出
- 增量式代码生成
