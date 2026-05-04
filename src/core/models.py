"""
ENRA核心数据模型

定义系统中使用的所有数据结构，包括：
- 游戏平台枚举
- 任务状态枚举
- 游戏信息模型
- 合规校验结果模型
- ROM信息模型
- 游戏资产模型
- 流水线任务模型
- 项目配置模型
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime
import uuid


class Platform(Enum):
    """支持的游戏平台枚举"""
    FC = "fc"               # Family Computer / NES
    SFC = "sfc"             # Super Famicom / SNES
    GBA = "gba"             # Game Boy Advance
    GB = "gb"               # Game Boy
    GBC = "gbc"             # Game Boy Color
    MD = "md"               # Mega Drive / Genesis
    PS1 = "ps1"             # PlayStation 1
    DOS = "dos"             # DOS
    ANDROID_OLD = "android_old"  # 老版本Android
    JAVA_ME = "java_me"     # Java ME / J2ME


class TaskStatus(Enum):
    """任务状态枚举"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class RiskLevel(Enum):
    """风险等级枚举"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    BLOCKED = "blocked"


@dataclass
class GameInfo:
    """游戏基本信息"""
    name: str
    platform: Platform
    region: str = "jp"
    year: Optional[int] = None
    developer: Optional[str] = None
    publisher: Optional[str] = None
    genre: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "platform": self.platform.value,
            "region": self.region,
            "year": self.year,
            "developer": self.developer,
            "publisher": self.publisher,
            "genre": self.genre,
        }


@dataclass
class ComplianceResult:
    """合规校验结果"""
    is_compliant: bool
    risk_level: RiskLevel
    score: int = 0
    warnings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    copyright_status: Optional[str] = None
    user_confirmed: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_compliant": self.is_compliant,
            "risk_level": self.risk_level.value,
            "score": self.score,
            "warnings": self.warnings,
            "recommendations": self.recommendations,
            "copyright_status": self.copyright_status,
            "user_confirmed": self.user_confirmed,
        }


@dataclass
class ROMInfo:
    """ROM文件信息"""
    file_path: str
    file_size: int
    md5_hash: str
    sha256_hash: str
    platform: Platform
    header_info: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "file_path": self.file_path,
            "file_size": self.file_size,
            "md5_hash": self.md5_hash,
            "sha256_hash": self.sha256_hash,
            "platform": self.platform.value,
            "header_info": self.header_info,
        }


@dataclass
class GameAsset:
    """游戏资产定义"""
    asset_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    asset_type: str = ""
    file_path: str = ""
    format: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "asset_id": self.asset_id,
            "asset_type": self.asset_type,
            "file_path": self.file_path,
            "format": self.format,
            "metadata": self.metadata,
        }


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
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "pipeline_id": self.pipeline_id,
            "stage": self.stage,
            "agent": self.agent,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "result": self.result,
            "error": self.error,
            "retry_count": self.retry_count,
            "max_retries": self.max_retries,
        }


@dataclass
class ProjectConfig:
    """项目配置"""
    project_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    game_info: Optional[GameInfo] = None
    target_android_api: int = 34
    target_android_min: int = 29
    engine: str = "godot"
    arch: List[str] = field(default_factory=lambda: ["arm64-v8a"])
    mods: List[str] = field(default_factory=list)
    output_dir: str = "./output"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "game_info": self.game_info.to_dict() if self.game_info else None,
            "target_android_api": self.target_android_api,
            "target_android_min": self.target_android_min,
            "engine": self.engine,
            "arch": self.arch,
            "mods": self.mods,
            "output_dir": self.output_dir,
        }


@dataclass
class PipelineProgress:
    """Pipeline进度追踪"""
    pipeline_id: str
    current_stage: int = 0
    total_stages: int = 7
    stage_progress: Dict[str, float] = field(default_factory=dict)
    overall_progress: float = 0.0
    estimated_remaining_seconds: int = 0
    current_agent: str = ""
    current_action: str = ""
    messages: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "pipeline_id": self.pipeline_id,
            "current_stage": self.current_stage,
            "total_stages": self.total_stages,
            "stage_progress": self.stage_progress,
            "overall_progress": self.overall_progress,
            "estimated_remaining_seconds": self.estimated_remaining_seconds,
            "current_agent": self.current_agent,
            "current_action": self.current_action,
            "messages": self.messages[-10:],
        }
