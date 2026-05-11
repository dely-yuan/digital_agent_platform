"""
API 测试
"""
import pytest
from httpx import AsyncClient


class TestHealthAPI:
    """健康检查接口测试"""

    @pytest.mark.asyncio
    async def test_health_check(self, client: AsyncClient):
        """测试健康检查"""
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ["healthy", "degraded"]
        assert "agents_count" in data


class TestAgentAPI:
    """Agent 接口测试"""

    @pytest.mark.asyncio
    async def test_list_agents(self, client: AsyncClient):
        """测试获取 Agent 列表"""
        response = await client.get("/agents")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] > 0
        assert len(data["agents"]) == data["total"]

    @pytest.mark.asyncio
    async def test_agent_info_structure(self, client: AsyncClient):
        """测试 Agent 信息结构"""
        response = await client.get("/agents")
        data = response.json()
        for agent in data["agents"]:
            assert "agent_code" in agent
            assert "agent_name" in agent
            assert "description" in agent


class TestChatAPI:
    """聊天接口测试"""

    @pytest.mark.asyncio
    async def test_chat_missing_fields(self, client: AsyncClient):
        """测试缺少必填字段"""
        response = await client.post("/chat", json={})
        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_chat_input_too_long(self, client: AsyncClient):
        """测试输入过长"""
        long_input = "x" * 10000
        response = await client.post("/chat", json={
            "tenant_id": "test",
            "user_id": "test",
            "user_input": long_input,
        })
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_chat_invalid_agent_code(self, client: AsyncClient):
        """测试无效 Agent 代码"""
        response = await client.post("/chat", json={
            "tenant_id": "test",
            "user_id": "test",
            "agent_code": "invalid_agent",
            "user_input": "test",
        })
        # 应该返回错误或者自动路由
        assert response.status_code in [400, 500]


class TestSessionAPI:
    """会话接口测试"""

    @pytest.mark.asyncio
    async def test_list_sessions_missing_tenant(self, client: AsyncClient):
        """测试缺少 tenant_id"""
        response = await client.get("/users/test/sessions")
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_get_messages_missing_fields(self, client: AsyncClient):
        """测试获取消息缺少参数"""
        response = await client.get("/sessions/test/messages")
        assert response.status_code == 422