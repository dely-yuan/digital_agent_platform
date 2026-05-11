"""
记忆管理测试
"""
import pytest
from app.core.memory import MemoryManager
from app.storage.models import ChatSession, ChatMessage


class TestMemoryManager:
    """记忆管理器测试"""

    # 注意：这些测试需要数据库连接，实际运行需要配置测试数据库

    def test_memory_manager_structure(self):
        """测试记忆管理器结构"""
        # 验证方法存在
        assert hasattr(MemoryManager, "create_session")
        assert hasattr(MemoryManager, "get_session")
        assert hasattr(MemoryManager, "save_user_message")
        assert hasattr(MemoryManager, "save_assistant_message")
        assert hasattr(MemoryManager, "load_history")
        assert hasattr(MemoryManager, "list_user_sessions")
        assert hasattr(MemoryManager, "get_session_messages")
        assert hasattr(MemoryManager, "log_agent_run")


class TestDatabaseModels:
    """数据库模型测试"""

    def test_chat_session_model(self):
        """测试会话模型"""
        assert ChatSession.__tablename__ == "chat_session"
        assert hasattr(ChatSession, "tenant_id")
        assert hasattr(ChatSession, "user_id")
        assert hasattr(ChatSession, "agent_code")
        assert hasattr(ChatSession, "session_id")

    def test_chat_message_model(self):
        """测试消息模型"""
        assert ChatMessage.__tablename__ == "chat_message"
        assert hasattr(ChatMessage, "role")
        assert hasattr(ChatMessage, "content")
        assert hasattr(ChatMessage, "session_id")

    def test_session_unique_session_id(self):
        """测试 session_id 唯一约束"""
        # session_id 应有 unique 约束
        columns = ChatSession.__table__.columns
        session_id_col = columns["session_id"]
        assert session_id_col.unique is True