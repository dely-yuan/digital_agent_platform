"""
Pydantic Schemas - 会话相关
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class SessionInfo(BaseModel):
    """
    会话信息

    描述单个会话的基本信息
    """
    session_id: str = Field(..., description="会话唯一ID")
    agent_code: str = Field(..., description="关联的Agent代码")
    agent_name: Optional[str] = Field(None, description="Agent名称")
    title: Optional[str] = Field(None, description="会话标题")
    status: str = Field(..., description="会话状态: active/closed")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="最后更新时间")


class SessionListResponse(BaseModel):
    """
    会话列表响应

    返回用户的会话列表
    """
    total: int = Field(..., description="会话总数")
    sessions: List[SessionInfo] = Field(..., description="会话列表")


class MessageInfo(BaseModel):
    """
    消息信息

    描述单条消息的内容
    """
    id: int = Field(..., description="消息ID")
    role: str = Field(..., description="角色: user/assistant")
    content: str = Field(..., description="消息内容")
    created_at: datetime = Field(..., description="创建时间")


class MessageListResponse(BaseModel):
    """
    消息列表响应

    返回会话的消息历史
    """
    total: int = Field(..., description="消息总数")
    messages: List[MessageInfo] = Field(..., description="消息列表")