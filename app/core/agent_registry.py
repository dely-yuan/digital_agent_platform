"""
Agent 注册中心
管理所有 Agent 的注册和查询
"""
from typing import Dict, List, Optional
from app.core.agent_base import BaseAgent
from app.schemas.agent_schema import AgentInfo


class AgentRegistry:
    """
    Agent 注册中心

    用于管理所有 Agent 的注册、查询和列举
    """

    _instance: Optional["AgentRegistry"] = None
    _agents: Dict[str, BaseAgent]

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._agents = {}
        return cls._instance

    def register(self, agent: BaseAgent) -> None:
        """
        注册 Agent

        Args:
            agent: Agent 实例
        """
        if agent.agent_code in self._agents:
            raise ValueError("Agent {} 已注册".format(agent.agent_code))
        self._agents[agent.agent_code] = agent

    def get(self, agent_code: str) -> Optional[BaseAgent]:
        """
        获取 Agent

        Args:
            agent_code: Agent 代码

        Returns:
            Agent 实例或 None
        """
        return self._agents.get(agent_code)

    def list_all(self) -> List[AgentInfo]:
        """
        列出所有 Agent

        Returns:
            Agent 信息列表
        """
        return [
            AgentInfo(
                agent_code=agent.agent_code,
                agent_name=agent.agent_name,
                description=agent.description,
                category=agent.category,
            )
            for agent in self._agents.values()
        ]

    def get_agent_list_prompt(self) -> str:
        """
        生成 Agent 列表提示，用于路由判断

        Returns:
            格式化的 Agent 列表文本
        """
        lines = ["以下是可用的 Agent 列表："]
        for agent in self._agents.values():
            lines.append("- {}: {} - {}".format(agent.agent_code, agent.agent_name, agent.description))
        return "\n".join(lines)

    def contains(self, agent_code: str) -> bool:
        """检查 Agent 是否已注册"""
        return agent_code in self._agents

    def count(self) -> int:
        """获取注册的 Agent 数量"""
        return len(self._agents)


# 全局 Agent 注册中心实例
agent_registry = AgentRegistry()


def register_agent(agent: BaseAgent) -> None:
    """注册 Agent 到全局注册中心"""
    agent_registry.register(agent)