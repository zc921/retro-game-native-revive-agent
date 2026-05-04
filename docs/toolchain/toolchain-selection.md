# 工具链选型与集成方案

## 1. 核心技术栈总览

```
┌─────────────────────────────────────────────────────────────────┐
│                        ENRA 技术栈全景                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌───────────────┐  │
│  │  AI/LLM层       │  │  逆向工程层      │  │  游戏引擎层   │  │
│  │  ─────────────  │  │  ─────────────  │  │  ─────────── │  │
│  │  GPT-4/Claude   │  │  Ghidra         │  │  Godot 4.x   │  │
│  │  自研微调模型    │  │  Radare2        │  │  GDScript     │  │
│  │  LangChain      │  │  Frida          │  │  C# (可选)    │  │
│  └─────────────────┘  └─────────────────┘  └───────────────┘  │
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌───────────────┐  │
│  │  ROM解码层      │  │  Android构建层   │  │  测试层       │  │
│  │  ─────────────  │  │  ─────────────  │  │  ─────────── │  │
│  │  自研解码器     │  │  Gradle 8.x     │  │  Appium       │  │
│  │  FCEUX API      │  │  Android SDK 34 │  │  pytest       │  │
│  │  mGBA API       │  │  NDK r26        │  │  云测平台     │  │
│  └─────────────────┘  └─────────────────┘  └───────────────┘  │
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌───────────────┐  │
│  │  数据层         │  │  消息队列层      │  │  CI/CD层      │  │
│  │  ─────────────  │  │  ─────────────  │  │  ─────────── │  │
│  │  PostgreSQL     │  │  Redis          │  │  GitHub Actions│ │
│  │  MinIO          │  │  RabbitMQ       │  │  Docker       │  │
│  │  ChromaDB       │  │                 │  │  Fastlane     │  │
│  └─────────────────┘  └─────────────────┘  └───────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## 2. 各层详细选型

### 2.1 AI/LLM层

| 工具 | 用途 | 选型理由 |
|------|------|----------|
| **GPT-4 / Claude** | 通用LLM能力 | 强大的代码生成和理解能力 |
| **LangChain** | LLM编排框架 | 成熟的Agent编排框架 |
| **自研微调模型** | 游戏逆向专用 | 针对游戏代码理解优化 |
| **ChromaDB** | 向量数据库 | 本地知识库存储 |

### 2.2 逆向工程层

| 工具 | 用途 | 选型理由 |
|------|------|----------|
| **Ghidra** | 反编译 | NSA开源，功能强大，支持多架构 |
| **Radare2** | 二进制分析 | 命令行工具，易于自动化 |
| **Frida** | 动态分析 | 支持运行时Hook和内存分析 |
| **自研ROM解析器** | ROM格式解析 | 针对FC/GBA等平台优化 |

### 2.3 游戏引擎层

| 工具 | 用途 | 选型理由 |
|------|------|----------|
| **Godot 4.x** | 主引擎 | 开源免费，2D性能优秀，原生Android导出 |
| **GDScript** | 主脚本语言 | 语法简单，与引擎深度集成 |
| **Tiled** | 地图编辑器 | 业界标准，JSON格式支持 |

### 2.4 Android构建层

| 工具 | 用途 | 选型理由 |
|------|------|----------|
| **Gradle 8.x** | 构建工具 | Android官方构建工具 |
| **Android SDK 34** | 目标SDK | 最新Android API |
| **NDK r26** | 原生开发 | arm64-v8a支持 |
| **Fastlane** | 自动化发布 | APK签名、对齐自动化 |

### 2.5 测试层

| 工具 | 用途 | 选型理由 |
|------|------|----------|
| **pytest** | 单元测试 | Python标准测试框架 |
| **Appium** | UI自动化测试 | 跨平台移动测试框架 |
| **Firebase Test Lab** | 云测平台 | Google官方，设备覆盖广 |
| **Sentry** | 崩溃监控 | 实时崩溃收集和分析 |

## 3. 集成架构

### 3.1 系统集成图

```
┌─────────────────────────────────────────────────────────────────┐
│                        ENRA 集成架构                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    Python核心框架                          │  │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐        │  │
│  │  │ Agent   │ │ Pipeline│ │ Config  │ │ Logger  │        │  │
│  │  │ System  │ │ Engine  │ │ Manager │ │ System  │        │  │
│  │  └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘        │  │
│  └───────┼───────────┼───────────┼───────────┼──────────────┘  │
│          │           │           │           │                  │
│  ┌───────┼───────────┼───────────┼───────────┼──────────────┐  │
│  │       ▼           ▼           ▼           ▼              │  │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐        │  │
│  │  │ LLM     │ │ ROM     │ │ Godot   │ │ Android │        │  │
│  │  │ Service │ │ Decoder │ │ Bridge  │ │ Builder │        │  │
│  │  └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘        │  │
│  └───────┼───────────┼───────────┼───────────┼──────────────┘  │
│          │           │           │           │                  │
│  ┌───────┼───────────┼───────────┼───────────┼──────────────┐  │
│  │       ▼           ▼           ▼           ▼              │  │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐        │  │
│  │  │ OpenAI  │ │ Ghidra  │ │ Godot   │ │ Gradle  │        │  │
│  │  │ API     │ │ CLI     │ │ CLI     │ │ CLI     │        │  │
│  │  └─────────┘ └─────────┘ └─────────┘ └─────────┘        │  │
│  │                    外部工具集成层                          │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 3.2 ROM解码器集成

```python
class ROMDecoderFactory:
    """ROM解码器工厂"""
    
    DECODERS = {
        Platform.FC: FCROMDecoder,
        Platform.SFC: SFCROMDecoder,
        Platform.GBA: GBAROMDecoder,
        Platform.GB: GBROMDecoder,
        Platform.GBC: GBCROMDecoder,
        Platform.MD: MDROMDecoder,
        Platform.PS1: PS1ROMDecoder,
        Platform.DOS: DOSDecoder,
        Platform.ANDROID_OLD: AndroidAPKDecoder,
        Platform.JAVA_ME: JavaMEDecoder,
    }
    
    @classmethod
    def create_decoder(cls, platform: Platform, rom_path: str):
        decoder_class = cls.DECODERS.get(platform)
        if not decoder_class:
            raise ValueError(f"不支持的平台: {platform}")
        return decoder_class(rom_path)
```

### 3.3 LLM集成

```python
class LLMService:
    """LLM服务集成"""
    
    def __init__(self, config: dict):
        self.provider = config.get("provider", "openai")
        self.model = config.get("model", "gpt-4")
        self.api_key = config.get("api_key")
        
    async def generate_code(self, prompt: str, context: dict) -> str:
        """生成代码"""
        pass
    
    async def analyze_rom(self, rom_data: bytes, platform: str) -> dict:
        """分析ROM"""
        pass
    
    async def parse_intent(self, user_input: str) -> dict:
        """解析用户意图"""
        pass
```

### 3.4 Godot引擎集成

```python
class GodotBridge:
    """Godot引擎桥接"""
    
    def __init__(self, godot_path: str):
        self.godot_path = godot_path
    
    def create_project(self, project_dir: str, config: dict) -> bool:
        """创建Godot项目"""
        pass
    
    def export_android(self, project_dir: str, output_path: str) -> bool:
        """导出Android APK"""
        pass
    
    def import_assets(self, project_dir: str, assets_dir: str) -> bool:
        """导入资产"""
        pass
```

## 4. 依赖管理

### 4.1 Python依赖 (requirements.txt)

```txt
# 核心框架
langchain>=0.1.0
openai>=1.0.0
anthropic>=0.18.0

# 数据处理
pydantic>=2.0.0
pyyaml>=6.0
jsonschema>=4.0.0

# 文件处理
pillow>=10.0.0
pydub>=0.25.1
tiled>=0.1.0

# 测试
pytest>=7.0.0
pytest-asyncio>=0.21.0

# 工具
rich>=13.0.0
click>=8.0.0
httpx>=0.24.0

# Android构建
gradle-tools>=0.1.0
```

### 4.2 系统依赖

```yaml
system_dependencies:
  python: ">=3.10"
  godot: ">=4.2"
  jdk: ">=17"
  android_sdk: ">=34"
  android_ndk: ">=r26"
  
  optional:
    ghidra: ">=11.0"
    radare2: ">=5.8"
    frida: ">=16.0"
```

## 5. 开发环境配置

### 5.1 Docker开发环境

```dockerfile
FROM python:3.11-slim

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    openjdk-17-jdk \
    wget \
    unzip \
    git \
    && rm -rf /var/lib/apt/lists/*

# 安装Android SDK
ENV ANDROID_HOME=/opt/android-sdk
RUN mkdir -p ${ANDROID_HOME} && \
    wget -q https://dl.google.com/android/repository/commandlinetools-linux-latest.zip -O /tmp/cmdline-tools.zip && \
    unzip -q /tmp/cmdline-tools.zip -d ${ANDROID_HOME} && \
    rm /tmp/cmdline-tools.zip

# 安装Python依赖
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r /app/requirements.txt

WORKDIR /app
COPY . /app/

CMD ["python", "-m", "etro_agent"]
```

### 5.2 开发环境初始化脚本

```bash
#!/bin/bash
# scripts/setup_dev_env.sh

echo "=== ENRA 开发环境初始化 ==="

# 检查Python版本
python3 --version

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 安装pre-commit
pre-commit install

# 检查Godot
if command -v godot &> /dev/null; then
    echo "Godot: $(godot --version)"
else
    echo "警告: 未找到Godot，请手动安装"
fi

# 检查Android SDK
if [ -d "$ANDROID_HOME" ]; then
    echo "Android SDK: $ANDROID_HOME"
else
    echo "警告: 未找到Android SDK"
fi

echo "=== 开发环境初始化完成 ==="
```
