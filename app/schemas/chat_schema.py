"""
Pydantic Schemas - 聊天相关
"""
from typing import Optional, Any, List, Dict
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """聊天请求"""
    tenant_id: str = Field(..., description="租户ID")
    user_id: str = Field(..., description="用户ID")
    agent_code: Optional[str] = Field(None, description="Agent代码，不指定则自动路由")
    session_id: Optional[str] = Field(None, description="会话ID，不指定则创建新会话")
    user_input: str = Field(..., description="用户输入")
    biz_params: Optional[Dict[str, Any]] = Field(None, description="业务参数")
    permissions: Optional[List[str]] = Field(None, description="用户权限列表")
    source: str = Field(default="web", description="来源: web/app/api")


class ChatResponse(BaseModel):
    """聊天响应"""
    tenant_id: str
    user_id: str
    session_id: str
    agent_code: str
    agent_name: str
    content: str
    data: Optional[Dict[str, Any]] = None
    success: bool = True
    error: Optional[str] = None