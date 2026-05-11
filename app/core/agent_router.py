"""
Agent 路由器
根据用户输入自动路由到合适的 Agent
"""
import json
from typing import Optional

from app.core.agent_base import BaseAgent
from app.core.agent_registry import agent_registry
from app.core.llm_client import llm_client, LLMError
from app.core.context import AgentContext
from app.core.response import AgentResponse


class AgentRouter:
    """
    Agent 路由器

    根据用户输入自动判断应该使用哪个 Agent
    如果请求中指定了 agent_code，则直接使用
    """

    ROUTING_PROMPT = """你是一个智能路由助手。根据用户的输入，判断应该使用哪个 Agent。

{agent_list}

请分析用户输入，返回最合适的 agent_code。
只需要返回 agent_code，不要返回其他内容。

如果无法判断，返回 "general"。

用户输入：{user_input}

agent_code:"""

    def __init__(self):
        self.registry = agent_registry

    async def route(
        self,
        user_input: str,
        agent_code: Optional[str] = None,
    ) -> BaseAgent:
        """
        路由到合适的 Agent

        Args:
            user_input: 用户输入
            agent_code: 指定的 Agent 代码，优先使用

        Returns:
            匹配的 Agent 实例

        Raises:
            ValueError: 无法找到合适的 Agent
        """
        # 如果指定了 agent_code，直接返回
        if agent_code:
            agent = self.registry.get(agent_code)
            if agent:
                return agent
            raise ValueError(f"未找到 Agent: {agent_code}")

        # 否则使用 LLM 进行智能路由
        return await self._smart_route(user_input)

    async def _smart_route(self, user_input: str) -> BaseAgent:
        """
        使用 LLM 智能路由

        Args:
            user_input: 用户输入

        Returns:
            匹配的 Agent 实例
        """
        try:
            prompt = self.ROUTING_PROMPT.format(
                agent_list=self.registry.get_agent_list_prompt(),
                user_input=user_input,
            )

            response = await llm_client.chat(
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=50,
            )

            # 解析响应
            agent_code = response.strip().strip('"').strip("'")

            # 验证 agent_code 是否有效
            agent = self.registry.get(agent_code)
            if agent:
                return agent

            # 如果无效，尝试使用第一个 Agent 作为默认
            if self.registry.count() > 0:
                agents = self.registry.list_all()
                return self.registry.get(agents[0].agent_code)

            raise ValueError("没有可用的 Agent")

        except LLMError:
            # LLM 调用失败时，使用第一个 Agent 作为默认
            if self.registry.count() > 0:
                agents = self.registry.list_all()
                return self.registry.get(agents[0].agent_code)
            raise ValueError("没有可用的 Agent")

    def list_agents(self):
        """列出所有 Agent"""
        return self.registry.list_all()


# 全局路由器实例
agent_router = AgentRouter()