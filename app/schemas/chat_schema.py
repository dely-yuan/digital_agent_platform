"""
Pydantic Schemas - 聊天相关
"""
from typing import Optional, Any, List, Dict
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """
    聊天请求

    支持指定 Agent 或自动路由，支持会话连续对话
    """
    tenant_id: str = Field(..., description="租户ID，用于多租户隔离", examples=["tenant_001"])
    user_id: str = Field(..., description="用户ID，用于用户级别隔离", examples=["user_123"])
    agent_code: Optional[str] = Field(None, description="Agent代码，不指定则自动路由", examples=["enterprise_query"])
    session_id: Optional[str] = Field(None, description="会话ID，不指定则创建新会话", examples=["session_uuid"])
    user_input: str = Field(..., description="用户输入内容", examples=["查询华为公司的工商信息"])
    biz_params: Optional[Dict[str, Any]] = Field(None, description="业务参数，传递给特定Agent", examples={"company_name": "华为"})
    permissions: Optional[List[str]] = Field(None, description="用户权限列表", examples=["query", "create"])
    source: str = Field(default="web", description="来源渠道: web/app/api", examples=["web"])


class ChatResponse(BaseModel):
    """
    聊天响应

    包含 Agent 执行结果和会话信息
    """
    tenant_id: str = Field(..., description="租户ID")
    user_id: str = Field(..., description="用户ID")
    session_id: str = Field(..., description="会话ID，可用于后续请求")
    agent_code: str = Field(..., description="执行的Agent代码")
    agent_name: str = Field(..., description="Agent名称")
    content: str = Field(..., description="响应内容")
    data: Optional[Dict[str, Any]] = Field(None, description="结构化数据，视Agent类型而定")
    success: bool = Field(default=True, description="是否成功")
    error: Optional[str] = Field(None, description="错误信息")