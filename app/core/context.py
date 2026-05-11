"""
Agent 上下文定义
包含请求所需的所有上下文信息
"""
from typing import Optional, Any, List, Dict
from pydantic import BaseModel


class AgentContext(BaseModel):
    """Agent 上下文，包含请求的所有必要信息"""
    tenant_id: str
    user_id: str
    session_id: str
    agent_code: str
    user_input: str
    biz_params: Optional[Dict[str, Any]] = None
    history: Optional[List[Dict[str, str]]] = None
    permissions: Optional[List[str]] = None
    source: str = "web"

    class Config:
        arbitrary_types_allowed = True