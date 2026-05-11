"""
Agent 测试
"""
import pytest
from app.core.agent_registry import agent_registry
from app.core.agent_router import agent_router


class TestAgentRegistry:
    """Agent 注册中心测试"""

    def test_registry_has_agents(self):
        """测试注册中心有 Agent"""
        assert agent_registry.count() > 0

    def test_get_agent_by_code(self):
        """测试通过 code 获取 Agent"""
        agent = agent_registry.get("enterprise_query")
        assert agent is not None
        assert agent.agent_code == "enterprise_query"
        assert agent.agent_name == "企业查询助理"

    def test_list_all_agents(self):
        """测试列出所有 Agent"""
        agents = agent_registry.list_all()
        assert len(agents) == agent_registry.count()

    def test_agent_list_prompt(self):
        """测试生成 Agent 列表提示"""
        prompt = agent_registry.get_agent_list_prompt()
        assert "enterprise_query" in prompt
        assert "企业查询助理" in prompt


class TestAgentRouter:
    """Agent 路由器测试"""

    def test_keyword_route_enterprise(self):
        """测试关键词路由 - 企业"""
        agent = agent_router._keyword_route("帮我查一下企业信息")
        assert agent is not None
        assert agent.agent_code == "enterprise_query"

    def test_keyword_route_contract(self):
        """测试关键词路由 - 合同"""
        agent = agent_router._keyword_route("帮我审查合同")
        assert agent is not None
        assert agent.agent_code == "contract"

    def test_keyword_route_ppt(self):
        """测试关键词路由 - PPT"""
        agent = agent_router._keyword_route("生成一个PPT")
        assert agent is not None
        assert agent.agent_code == "ppt_generator"

    def test_keyword_route_no_match(self):
        """测试关键词路由 - 无匹配"""
        agent = agent_router._keyword_route("随便说点什么")
        # 无匹配返回 None，需要 LLM 路由
        assert agent is None


class TestAgentBase:
    """Agent 基类测试"""

    def test_agent_properties(self):
        """测试 Agent 属性"""
        agent = agent_registry.get("enterprise_query")
        assert hasattr(agent, "agent_code")
        assert hasattr(agent, "agent_name")
        assert hasattr(agent, "description")
        assert hasattr(agent, "category")

    def test_agent_category(self):
        """测试 Agent 分类"""
        agent = agent_registry.get("enterprise_query")
        assert agent.category == "企业服务"