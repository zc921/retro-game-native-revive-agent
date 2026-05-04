"""
智能体基类

所有Agent必须继承此基类，并实现execute方法。
"""

import uuid
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, Optional
from dataclasses import dataclass, field

from ..core.models import TaskStatus


logger = logging.getLogger(__name__)


@dataclass
class AgentResult:
    """Agent执行结果"""
    agent_id: str
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    warnings: list = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "success": self.success,
            "data": self.data,
            "error": self.error,
            "warnings": self.warnings,
            "timestamp": self.timestamp.isoformat(),
        }


class BaseAgent(ABC):
    """智能体基类
    
    所有Agent必须继承此类并实现execute方法。
    
    属性:
        agent_id: Agent唯一标识
        name: Agent名称
        version: Agent版本
        description: Agent描述
    """
    
    def __init__(self, agent_id: str, name: str, version: str = "1.0", description: str = ""):
        self.agent_id = agent_id
        self.name = name
        self.version = version
        self.description = description
        self.logger = logging.getLogger(f"agent.{agent_id}")
        self._is_initialized = False
    
    async def initialize(self) -> bool:
        """初始化Agent"""
        self.logger.info(f"Agent初始化: {self.name}")
        self._is_initialized = True
        return True
    
    @abstractmethod
    async def execute(self, context: Dict[str, Any]) -> AgentResult:
        """执行Agent任务
        
        Args:
            context: 执行上下文，包含任务所需的所有数据
            
        Returns:
            AgentResult: 执行结果
        """
        pass
    
    async def validate_input(self, context: Dict[str, Any]) -> bool:
        """验证输入数据
        
        Args:
            context: 输入上下文
            
        Returns:
            bool: 验证是否通过
        """
        return True
    
    async def cleanup(self):
        """清理资源"""
        self.logger.info(f"Agent清理: {self.name}")
    
    def _create_success_result(self, data: Optional[Dict] = None) -> AgentResult:
        """创建成功结果"""
        return AgentResult(
            agent_id=self.agent_id,
            success=True,
            data=data,
        )
    
    def _create_error_result(self, error: str, warnings: list = None) -> AgentResult:
        """创建错误结果"""
        return AgentResult(
            agent_id=self.agent_id,
            success=False,
            error=error,
            warnings=warnings or [],
        )
    
    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.agent_id}, name={self.name})>"
