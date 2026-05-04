"""
主控调度中枢 Agent

全流程管控：需求解析、任务编排、进度管控、异常处理、交付整合。
"""

import logging
from typing import Dict, Any, List, Optional

from ..base import BaseAgent, AgentResult
from ...core.models import GameInfo, ProjectConfig, ComplianceResult, RiskLevel


logger = logging.getLogger(__name__)


class OrchestratorAgent(BaseAgent):
    """主控调度中枢Agent
    
    负责整个复刻流程的全局管控，包括：
    - 用户需求解析
    - 任务编排与分发
    - 进度监控
    - 异常处理
    - 最终交付整合
    """
    
    def __init__(self):
        super().__init__(
            agent_id="orchestrator",
            name="主控调度中枢",
            version="1.0.0",
            description="负责整个复刻流程的全局管控"
        )
        self._sub_agents: Dict[str, BaseAgent] = {}
    
    def register_agent(self, agent: BaseAgent):
        """注册子Agent"""
        self._sub_agents[agent.agent_id] = agent
        self.logger.info(f"注册Agent: {agent.name}")
    
    async def execute(self, context: Dict[str, Any]) -> AgentResult:
        """执行主控调度逻辑"""
        self.logger.info("开始执行主控调度")
        
        try:
            game_info = context.get("game_info")
            if not game_info:
                return self._create_error_result("缺少游戏信息")
            
            config = context.get("config")
            if not config:
                return self._create_error_result("缺少项目配置")
            
            results = {}
            
            compliance_result = await self._execute_stage("compliance", context)
            results["compliance"] = compliance_result
            
            if not compliance_result.success:
                return self._create_error_result(
                    f"合规校验失败: {compliance_result.error}"
                )
            
            stages = [
                "reverse_engineering",
                "asset_parser",
                "code_generator",
                "android_adapter",
                "testing",
                "delivery",
            ]
            
            for stage in stages:
                self.logger.info(f"执行阶段: {stage}")
                stage_result = await self._execute_stage(stage, context)
                results[stage] = stage_result
                
                if not stage_result.success:
                    self.logger.warning(f"阶段 {stage} 失败: {stage_result.error}")
                    return self._create_error_result(
                        f"阶段 {stage} 失败: {stage_result.error}"
                    )
            
            return self._create_success_result(results)
        
        except Exception as e:
            self.logger.error(f"主控调度异常: {e}")
            return self._create_error_result(str(e))
    
    async def _execute_stage(self, stage: str, context: Dict[str, Any]) -> AgentResult:
        """执行单个阶段"""
        agent = self._sub_agents.get(stage)
        if not agent:
            return AgentResult(
                agent_id=stage,
                success=False,
                error=f"Agent未注册: {stage}"
            )
        
        try:
            return await agent.execute(context)
        except Exception as e:
            return AgentResult(
                agent_id=stage,
                success=False,
                error=str(e)
            )
    
    async def validate_input(self, context: Dict[str, Any]) -> bool:
        """验证输入"""
        required = ["game_info", "config"]
        return all(key in context for key in required)
