"""
统一响应格式
"""
from typing import Any, Optional, Dict
from pydantic import BaseModel


class AgentResponse(BaseModel):
    """Agent 统一响应格式"""
    tenant_id: str
    user_id: str
    session_id: str
    agent_code: str
    agent_name: str
    content: str
    data: Optional[Dict[str, Any]] = None
    success: bool = True
    error: Optional[str] = None


class APIResponse(BaseModel):
    """API 统一响应格式"""
    success: bool = True
    message: str = "操作成功"
    data: Optional[Any] = None
    error: Optional[str] = None