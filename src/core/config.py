"""
ENRA配置管理器

负责加载、验证和管理系统配置。
支持YAML配置文件，环境变量覆盖。
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass, field


DEFAULT_CONFIG_PATH = Path(__file__).parent.parent.parent / "configs" / "default_config.yaml"


@dataclass
class LLMConfig:
    """LLM服务配置"""
    provider: str = "openai"
    model: str = "gpt-4"
    api_key: str = ""
    temperature: float = 0.7
    max_tokens: int = 4096
    timeout: int = 60


@dataclass
class AndroidConfig:
    """Android构建配置"""
    min_sdk: int = 29
    target_sdk: int = 34
    compile_sdk: int = 34
    abis: list = field(default_factory=lambda: ["arm64-v8a"])
    gradle_version: str = "8.2"
    kotlin_version: str = "1.9.21"


@dataclass
class GodotConfig:
    """Godot引擎配置"""
    version: str = "4.2"
    export_template: str = "Android"
    renderer: str = "gl_compatibility"


@dataclass
class ENRAConfig:
    """ENRA系统主配置"""
    llm: LLMConfig = field(default_factory=LLMConfig)
    android: AndroidConfig = field(default_factory=AndroidConfig)
    godot: GodotConfig = field(default_factory=GodotConfig)
    output_dir: str = "./output"
    temp_dir: str = "./temp"
    log_level: str = "INFO"
    max_retries: int = 3
    timeout_per_stage: int = 3600


class ConfigManager:
    """配置管理器"""
    
    _instance: Optional["ConfigManager"] = None
    _config: Optional[ENRAConfig] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def load(self, config_path: Optional[str] = None) -> ENRAConfig:
        """加载配置文件"""
        path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
        
        config_data = {}
        if path.exists():
            with open(path, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f) or {}
        
        config_data = self._apply_env_overrides(config_data)
        self._config = self._create_config(config_data)
        return self._config
    
    def get_config(self) -> ENRAConfig:
        """获取当前配置"""
        if self._config is None:
            return self.load()
        return self._config
    
    def _apply_env_overrides(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """应用环境变量覆盖"""
        env_mappings = {
            "ENRA_LLM_API_KEY": ("llm", "api_key"),
            "ENRA_LLM_MODEL": ("llm", "model"),
            "ENRA_LLM_PROVIDER": ("llm", "provider"),
            "ENRA_OUTPUT_DIR": ("output_dir",),
            "ENRA_LOG_LEVEL": ("log_level",),
            "ENRA_ANDROID_MIN_SDK": ("android", "min_sdk"),
            "ENRA_ANDROID_TARGET_SDK": ("android", "target_sdk"),
        }
        
        for env_var, config_path in env_mappings.items():
            value = os.environ.get(env_var)
            if value is not None:
                current = config
                for key in config_path[:-1]:
                    current = current.setdefault(key, {})
                current[config_path[-1]] = value
        
        return config
    
    def _create_config(self, data: Dict[str, Any]) -> ENRAConfig:
        """从字典创建配置对象"""
        llm_data = data.get("llm", {})
        android_data = data.get("android", {})
        godot_data = data.get("godot", {})
        
        return ENRAConfig(
            llm=LLMConfig(**{k: v for k, v in llm_data.items() if k in LLMConfig.__dataclass_fields__}),
            android=AndroidConfig(**{k: v for k, v in android_data.items() if k in AndroidConfig.__dataclass_fields__}),
            godot=GodotConfig(**{k: v for k, v in godot_data.items() if k in GodotConfig.__dataclass_fields__}),
            output_dir=data.get("output_dir", "./output"),
            temp_dir=data.get("temp_dir", "./temp"),
            log_level=data.get("log_level", "INFO"),
            max_retries=data.get("max_retries", 3),
            timeout_per_stage=data.get("timeout_per_stage", 3600),
        )
