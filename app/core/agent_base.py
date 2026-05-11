"""
Agent 基类定义
所有具体 Agent 必须继承此基类
"""
from abc import ABC, abstractmethod
from typing import Optional, Any, Dict

from app.core.context import AgentContext
from app.core.response import AgentResponse


class BaseAgent(ABC):
    """
    Agent 基类

    所有具体 Agent 必须继承此基类，并实现以下属性和方法：
    - agent_code: Agent 代码标识
    - agent_name: Agent 名称
    - description: Agent 描述
    - run(context): Agent 执行方法
    """

    @property
    @abstractmethod
    def agent_code(self) -> str:
        """Agent 代码标识，用于路由"""
        pass

    @property
    @abstractmethod
    def agent_name(self) -> str:
        """Agent 名称，用于显示"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Agent 描述，用于路由判断"""
        pass

    @property
    def category(self) -> Optional[str]:
        """Agent 分类，可选"""
        return None

    @abstractmethod
    async def run(self, context: AgentContext) -> AgentResponse:
        """
        执行 Agent 任务

        Args:
            context: Agent 上下文，包含所有必要信息

        Returns:
            AgentResponse: 统一响应格式
        """
        pass

    def _build_error_response(
        self,
        context: AgentContext,
        error_message: str,
    ) -> AgentResponse:
        """构建错误响应"""
        return AgentResponse(
            tenant_id=context.tenant_id,
            user_id=context.user_id,
            session_id=context.session_id,
            agent_code=self.agent_code,
            agent_name=self.agent_name,
            content="",
            data=None,
            success=False,
            error=error_message,
        )

    def _build_success_response(
        self,
        context: AgentContext,
        content: str,
        data: Optional[Dict[str, Any]] = None,
    ) -> AgentResponse:
        """构建成功响应"""
        return AgentResponse(
            tenant_id=context.tenant_id,
            user_id=context.user_id,
            session_id=context.session_id,
            agent_code=self.agent_code,
            agent_name=self.agent_name,
            content=content,
            data=data,
            success=True,
            error=None,
        )