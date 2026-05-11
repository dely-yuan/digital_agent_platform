"""
Agent 路由器
根据用户输入自动路由到合适的 Agent
"""
import json
import re
from typing import Optional, Dict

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

    # 关键词路由表 - 优先匹配关键词，避免不必要的 LLM 调用
    KEYWORD_ROUTING: Dict[str, str] = {
        "企业": "enterprise_query",
        "公司": "enterprise_query",
        "查询": "enterprise_query",
        "风险": "enterprise_query",
        "合同": "contract",
        "PPT": "ppt_generator",
        "ppt": "ppt_generator",
        "视频": "video_generator",
        "口播": "content_generator",
        "产品": "product_knowledge",
        "知识": "product_knowledge",
        "客户": "lost_customer_analysis",
        "未成交": "lost_customer_analysis",
        "老客户": "old_customer_mining",
        "绩效": "performance_analysis",
        "业绩": "performance_analysis",
        "周总结": "summary",
        "月总结": "summary",
        "季度": "summary",
        "进度": "progress",
        "回款": "payment_analysis",
        "材料": "material_collect",
        "工商": "material_collect",
        "著作权": "material_collect",
        "会议": "meeting_summary",
        "日报": "daily_report",
        "对练": "sales_training",
        "销售培训": "sales_training",
    }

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
            raise ValueError("未找到 Agent: {}".format(agent_code))

        # 优先尝试关键词匹配
        matched_agent = self._keyword_route(user_input)
        if matched_agent:
            return matched_agent

        # 关键词匹配失败时使用 LLM 智能路由
        return await self._smart_route(user_input)

    def _keyword_route(self, user_input: str) -> Optional[BaseAgent]:
        """
        基于关键词的路由

        Args:
            user_input: 用户输入

        Returns:
            匹配的 Agent 实例或 None
        """
        for keyword, agent_code in self.KEYWORD_ROUTING.items():
            if keyword in user_input.lower():
                agent = self.registry.get(agent_code)
                if agent:
                    return agent
        return None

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