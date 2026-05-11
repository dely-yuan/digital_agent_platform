"""
记忆管理器
支持多人、多会话、多 Agent 的记忆隔离
"""
import uuid
from datetime import datetime
from typing import Optional, List, Dict, Tuple
from sqlalchemy import select, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.storage.models import ChatSession, ChatMessage, AgentRunLog


class MemoryManager:
    """记忆管理器，处理会话和消息的 CRUD"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_session(
        self,
        tenant_id: str,
        user_id: str,
        agent_code: str,
        title: Optional[str] = None,
    ) -> ChatSession:
        """
        创建新会话

        Args:
            tenant_id: 租户ID
            user_id: 用户ID
            agent_code: Agent代码
            title: 会话标题

        Returns:
            创建的会话对象
        """
        session_id = str(uuid.uuid4())
        session = ChatSession(
            tenant_id=tenant_id,
            user_id=user_id,
            agent_code=agent_code,
            session_id=session_id,
            title=title or "会话 {}".format(datetime.now().strftime('%Y-%m-%d %H:%M')),
            status="active",
        )
        self.db.add(session)
        await self.db.commit()
        await self.db.refresh(session)
        return session

    async def get_session(
        self,
        tenant_id: str,
        user_id: str,
        session_id: str,
    ) -> Optional[ChatSession]:
        """
        获取会话，必须匹配租户和用户

        Args:
            tenant_id: 租户ID
            user_id: 用户ID
            session_id: 会话ID

        Returns:
            会话对象或 None
        """
        stmt = select(ChatSession).where(
            and_(
                ChatSession.tenant_id == tenant_id,
                ChatSession.user_id == user_id,
                ChatSession.session_id == session_id,
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_or_create_session(
        self,
        tenant_id: str,
        user_id: str,
        agent_code: str,
        session_id: Optional[str] = None,
        title: Optional[str] = None,
    ) -> ChatSession:
        """
        获取或创建会话

        Args:
            tenant_id: 租户ID
            user_id: 用户ID
            agent_code: Agent代码
            session_id: 会话ID，为空则创建新会话
            title: 会话标题

        Returns:
            会话对象
        """
        if session_id:
            session = await self.get_session(tenant_id, user_id, session_id)
            if session:
                return session

        return await self.create_session(tenant_id, user_id, agent_code, title)

    async def save_user_message(
        self,
        tenant_id: str,
        user_id: str,
        agent_code: str,
        session_id: str,
        content: str,
    ) -> ChatMessage:
        """保存用户消息"""
        message = ChatMessage(
            tenant_id=tenant_id,
            user_id=user_id,
            agent_code=agent_code,
            session_id=session_id,
            role="user",
            content=content,
        )
        self.db.add(message)
        await self.db.commit()
        await self.db.refresh(message)
        return message

    async def save_assistant_message(
        self,
        tenant_id: str,
        user_id: str,
        agent_code: str,
        session_id: str,
        content: str,
    ) -> ChatMessage:
        """保存助手消息"""
        message = ChatMessage(
            tenant_id=tenant_id,
            user_id=user_id,
            agent_code=agent_code,
            session_id=session_id,
            role="assistant",
            content=content,
        )
        self.db.add(message)
        await self.db.commit()
        await self.db.refresh(message)
        return message

    async def load_history(
        self,
        tenant_id: str,
        user_id: str,
        agent_code: str,
        session_id: str,
        limit: Optional[int] = None,
    ) -> List[Dict[str, str]]:
        """
        加载会话历史消息

        Args:
            tenant_id: 租户ID
            user_id: 用户ID
            agent_code: Agent代码
            session_id: 会话ID
            limit: 最大消息数，默认使用配置

        Returns:
            消息列表，格式 [{"role": "user/assistant", "content": "..."}]
        """
        limit = limit or settings.memory_history_limit

        stmt = (
            select(ChatMessage)
            .where(
                and_(
                    ChatMessage.tenant_id == tenant_id,
                    ChatMessage.user_id == user_id,
                    ChatMessage.agent_code == agent_code,
                    ChatMessage.session_id == session_id,
                )
            )
            .order_by(desc(ChatMessage.created_at))
            .limit(limit)
        )

        result = await self.db.execute(stmt)
        messages = result.scalars().all()

        # 按时间正序返回
        messages = list(reversed(messages))

        return [{"role": m.role, "content": m.content} for m in messages]

    async def list_user_sessions(
        self,
        tenant_id: str,
        user_id: str,
        agent_code: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> Tuple[List[ChatSession], int]:
        """
        查询用户会话列表

        Args:
            tenant_id: 租户ID
            user_id: 用户ID
            agent_code: Agent代码过滤
            status: 状态过滤
            limit: 分页大小
            offset: 偏移量

        Returns:
            (会话列表, 总数)
        """
        conditions = [
            ChatSession.tenant_id == tenant_id,
            ChatSession.user_id == user_id,
        ]

        if agent_code:
            conditions.append(ChatSession.agent_code == agent_code)

        if status:
            conditions.append(ChatSession.status == status)

        # 查询总数
        count_stmt = select(ChatSession).where(and_(*conditions))
        count_result = await self.db.execute(count_stmt)
        total = len(count_result.scalars().all())

        # 查询列表
        stmt = (
            select(ChatSession)
            .where(and_(*conditions))
            .order_by(desc(ChatSession.updated_at))
            .limit(limit)
            .offset(offset)
        )

        result = await self.db.execute(stmt)
        sessions = result.scalars().all()

        return list(sessions), total

    async def get_session_messages(
        self,
        tenant_id: str,
        user_id: str,
        session_id: str,
        limit: int = 100,
        offset: int = 0,
    ) -> Tuple[List[ChatMessage], int]:
        """
        获取会话消息列表

        Args:
            tenant_id: 租户ID
            user_id: 用户ID
            session_id: 会话ID
            limit: 分页大小
            offset: 偏移量

        Returns:
            (消息列表, 总数)
        """
        conditions = [
            ChatMessage.tenant_id == tenant_id,
            ChatMessage.user_id == user_id,
            ChatMessage.session_id == session_id,
        ]

        # 查询总数
        count_stmt = select(ChatMessage).where(and_(*conditions))
        count_result = await self.db.execute(count_stmt)
        total = len(count_result.scalars().all())

        # 查询列表
        stmt = (
            select(ChatMessage)
            .where(and_(*conditions))
            .order_by(ChatMessage.created_at)
            .limit(limit)
            .offset(offset)
        )

        result = await self.db.execute(stmt)
        messages = result.scalars().all()

        return list(messages), total

    async def log_agent_run(
        self,
        tenant_id: str,
        user_id: str,
        agent_code: str,
        session_id: str,
        input_text: str,
        output_text: str,
        success: bool = True,
        error_message: Optional[str] = None,
    ) -> AgentRunLog:
        """记录 Agent 运行日志"""
        log = AgentRunLog(
            tenant_id=tenant_id,
            user_id=user_id,
            agent_code=agent_code,
            session_id=session_id,
            input_text=input_text,
            output_text=output_text,
            success=success,
            error_message=error_message,
        )
        self.db.add(log)
        await self.db.commit()
        await self.db.refresh(log)
        return log

    async def update_session_title(
        self,
        session: ChatSession,
        title: str,
    ) -> ChatSession:
        """更新会话标题"""
        session.title = title
        session.updated_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(session)
        return session