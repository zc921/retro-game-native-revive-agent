"""
ENRA流水线引擎

负责协调7个阶段的自动化执行，管理任务状态和进度。
"""

import uuid
import logging
from datetime import datetime
from typing import Dict, List, Optional, Callable, Any
from enum import Enum

from .models import (
    PipelineTask,
    PipelineProgress,
    TaskStatus,
    ProjectConfig,
)


logger = logging.getLogger(__name__)


class PipelineStatus(Enum):
    """Pipeline状态"""
    INITIALIZED = "initialized"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"
    CANCELLED = "cancelled"


class StageResult:
    """阶段执行结果"""
    
    def __init__(self, stage: int, success: bool, data: Optional[Dict] = None, error: Optional[str] = None):
        self.stage = stage
        self.success = success
        self.data = data or {}
        self.error = error
        self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "stage": self.stage,
            "success": self.success,
            "data": self.data,
            "error": self.error,
            "timestamp": self.timestamp.isoformat(),
        }


class PipelineEngine:
    """流水线引擎
    
    负责协调7个阶段的自动化执行：
    1. 需求解析与合规前置校验
    2. 原版游戏资源获取与解码
    3. 游戏全维度资产与逻辑解析
    4. 跨平台原生重构与代码生成
    5. 高版本安卓原生适配与兼容性优化
    6. 自动化测试与回归验证
    7. 交付与二次开发支持
    """
    
    STAGE_NAMES = [
        "需求解析与合规校验",
        "资源获取与逆向分析",
        "资产与逻辑解析",
        "原生重构与代码生成",
        "安卓原生适配",
        "自动化测试与验证",
        "交付与文档输出",
    ]
    
    def __init__(self, config: ProjectConfig):
        self.config = config
        self.pipeline_id = str(uuid.uuid4())
        self.status = PipelineStatus.INITIALIZED
        self.current_stage = 0
        self.tasks: List[PipelineTask] = []
        self.stage_results: Dict[int, StageResult] = {}
        self.progress = PipelineProgress(pipeline_id=self.pipeline_id)
        self._stage_handlers: Dict[int, Callable] = {}
        self._error_handlers: Dict[int, Callable] = {}
    
    def register_stage_handler(self, stage: int, handler: Callable):
        """注册阶段处理器"""
        self._stage_handlers[stage] = handler
    
    def register_error_handler(self, stage: int, handler: Callable):
        """注册错误处理器"""
        self._error_handlers[stage] = handler
    
    async def execute(self) -> Dict[str, Any]:
        """执行完整Pipeline"""
        logger.info(f"Pipeline开始执行: {self.pipeline_id}")
        self.status = PipelineStatus.RUNNING
        
        try:
            for stage in range(7):
                self.current_stage = stage
                self._update_progress(stage, "开始执行")
                
                result = await self._execute_stage(stage)
                self.stage_results[stage] = result
                
                if not result.success:
                    error_handler = self._error_handlers.get(stage)
                    if error_handler:
                        recovery_result = await error_handler(result.error)
                        if not recovery_result:
                            self.status = PipelineStatus.FAILED
                            return self._build_final_result(False, result.error)
                    else:
                        self.status = PipelineStatus.FAILED
                        return self._build_final_result(False, result.error)
                
                self._update_progress(stage, "执行完成")
            
            self.status = PipelineStatus.COMPLETED
            return self._build_final_result(True)
        
        except Exception as e:
            logger.error(f"Pipeline执行异常: {e}")
            self.status = PipelineStatus.FAILED
            return self._build_final_result(False, str(e))
    
    async def _execute_stage(self, stage: int) -> StageResult:
        """执行单个阶段"""
        stage_name = self.STAGE_NAMES[stage]
        logger.info(f"执行阶段 {stage + 1}/7: {stage_name}")
        
        task = PipelineTask(
            pipeline_id=self.pipeline_id,
            stage=stage_name,
            status=TaskStatus.RUNNING,
            started_at=datetime.now(),
        )
        self.tasks.append(task)
        
        handler = self._stage_handlers.get(stage)
        if not handler:
            return StageResult(stage, False, error=f"阶段 {stage} 未注册处理器")
        
        try:
            result_data = await handler(self.config, self.stage_results)
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.now()
            task.result = result_data
            return StageResult(stage, True, data=result_data)
        
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            return StageResult(stage, False, error=str(e))
    
    def _update_progress(self, stage: int, action: str):
        """更新进度"""
        self.progress.current_stage = stage
        self.progress.current_action = action
        self.progress.overall_progress = (stage / 7) * 100
        self.progress.current_agent = self.STAGE_NAMES[stage]
        self.progress.messages.append(
            f"[{datetime.now().isoformat()}] 阶段 {stage + 1}: {action}"
        )
    
    def _build_final_result(self, success: bool, error: Optional[str] = None) -> Dict[str, Any]:
        """构建最终结果"""
        return {
            "pipeline_id": self.pipeline_id,
            "status": "success" if success else "failed",
            "error": error,
            "stages": {str(k): v.to_dict() for k, v in self.stage_results.items()},
            "progress": self.progress.to_dict(),
            "config": self.config.to_dict(),
        }
    
    def get_progress(self) -> Dict[str, Any]:
        """获取当前进度"""
        return self.progress.to_dict()
    
    def get_status(self) -> PipelineStatus:
        """获取Pipeline状态"""
        return self.status
    
    def cancel(self):
        """取消Pipeline执行"""
        self.status = PipelineStatus.CANCELLED
        logger.info(f"Pipeline已取消: {self.pipeline_id}")
    
    def pause(self):
        """暂停Pipeline执行"""
        self.status = PipelineStatus.PAUSED
        logger.info(f"Pipeline已暂停: {self.pipeline_id}")
    
    def resume(self):
        """恢复Pipeline执行"""
        self.status = PipelineStatus.RUNNING
        logger.info(f"Pipeline已恢复: {self.pipeline_id}")
