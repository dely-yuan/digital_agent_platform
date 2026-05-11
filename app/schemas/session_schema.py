"""
Pydantic Schemas - 会话相关
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class SessionInfo(BaseModel):
    """会话信息"""
    session_id: str
    agent_code: str
    agent_name: Optional[str] = None
    title: Optional[str] = None
    status: str
    created_at: datetime
    updated_at: datetime


class SessionListResponse(BaseModel):
    """会话列表响应"""
    total: int
    sessions: List[SessionInfo]


class MessageInfo(BaseModel):
    """消息信息"""
    id: int
    role: str
    content: str
    created_at: datetime


class MessageListResponse(BaseModel):
    """消息列表响应"""
    total: int
    messages: List[MessageInfo]