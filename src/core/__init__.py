"""
ENRA核心模块

包含系统的核心功能：
- pipeline: 流水线引擎
- config: 配置管理
- models: 数据模型
- utils: 工具函数
"""

from .models import (
    Platform,
    TaskStatus,
    GameInfo,
    ComplianceResult,
    ROMInfo,
    GameAsset,
    PipelineTask,
    ProjectConfig,
)

from .config import ConfigManager

__all__ = [
    "Platform",
    "TaskStatus",
    "GameInfo",
    "ComplianceResult",
    "ROMInfo",
    "GameAsset",
    "PipelineTask",
    "ProjectConfig",
    "ConfigManager",
]
