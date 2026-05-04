# API接口文档

## 1. 核心API

### 1.1 ConfigManager

配置管理器，负责加载和管理系统配置。

```python
from src.core.config import ConfigManager

# 获取配置管理器实例
config_manager = ConfigManager()

# 加载配置
config = config_manager.load("path/to/config.yaml")

# 获取当前配置
config = config_manager.get_config()
```

### 1.2 PipelineEngine

流水线引擎，协调7个阶段的自动化执行。

```python
from src.core.pipeline import PipelineEngine
from src.core.models import ProjectConfig, GameInfo, Platform

# 创建项目配置
game_info = GameInfo(name="魂斗罗", platform=Platform.FC)
config = ProjectConfig(game_info=game_info)

# 创建Pipeline引擎
engine = PipelineEngine(config)

# 执行Pipeline
result = await engine.execute()

# 获取进度
progress = engine.get_progress()

# 获取状态
status = engine.get_status()
```

### 1.3 数据模型

```python
from src.core.models import (
    Platform,
    TaskStatus,
    GameInfo,
    ComplianceResult,
    ROMInfo,
    GameAsset,
    PipelineTask,
    ProjectConfig,
)
```

## 2. Agent API

### 2.1 BaseAgent

所有Agent的基类。

```python
from src.agents import BaseAgent, AgentResult

class MyAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="my_agent",
            name="我的Agent",
            version="1.0.0"
        )
    
    async def execute(self, context: dict) -> AgentResult:
        # 实现Agent逻辑
        return self._create_success_result({"key": "value"})
```

### 2.2 AgentResult

Agent执行结果。

```python
result = AgentResult(
    agent_id="my_agent",
    success=True,
    data={"key": "value"},
    error=None,
    warnings=[]
)
```

## 3. CLI API

### 3.1 命令行使用

```bash
# 基础用法
python -m etro_agent "游戏名称" --platform FC

# 带自定义修改
python -m etro_agent "游戏名称" --platform FC --mod "修改1" --mod "修改2"

# 指定输出目录
python -m etro_agent "游戏名称" --platform FC --output ./my_output

# 详细输出
python -m etro_agent "游戏名称" --platform FC --verbose

# 仅解析需求
python -m etro_agent "游戏名称" --platform FC --dry-run
```

### 3.2 支持的平台

| 参数值 | 平台 |
|--------|------|
| FC, NES | Family Computer / NES |
| SFC, SNES | Super Famicom / SNES |
| GBA | Game Boy Advance |
| GB | Game Boy |
| GBC | Game Boy Color |
| MD, GENESIS | Mega Drive / Genesis |
| PS1 | PlayStation 1 |
| DOS | DOS |
| ANDROID | 老版本Android |
| JAVAME, J2ME | Java ME |

## 4. 配置API

### 4.1 配置文件格式

```yaml
# LLM配置
llm:
  provider: "openai"
  model: "gpt-4"
  api_key: "your-api-key"

# Android配置
android:
  min_sdk: 29
  target_sdk: 34

# Godot配置
godot:
  version: "4.2"
  renderer: "gl_compatibility"
```

### 4.2 环境变量

| 环境变量 | 说明 |
|----------|------|
| ENRA_LLM_API_KEY | LLM API密钥 |
| ENRA_LLM_MODEL | LLM模型名称 |
| ENRA_LLM_PROVIDER | LLM提供商 |
| ENRA_OUTPUT_DIR | 输出目录 |
| ENRA_LOG_LEVEL | 日志级别 |
