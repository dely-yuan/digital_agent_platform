"""
Pydantic Schemas - Agent 相关
"""
from typing import Optional, List
from pydantic import BaseModel, Field


class AgentInfo(BaseModel):
    """
    Agent 信息

    描述单个 Agent 的基本信息
    """
    agent_code: str = Field(..., description="Agent唯一代码", examples=["enterprise_query"])
    agent_name: str = Field(..., description="Agent显示名称", examples=["企业查询助手"])
    description: str = Field(..., description="Agent功能描述", examples=["查询企业工商信息"])
    category: Optional[str] = Field(None, description="Agent分类", examples=["查询类"])


class AgentListResponse(BaseModel):
    """
    Agent 列表响应

    返回所有已注册的 Agent 信息
    """
    total: int = Field(..., description="Agent总数")
    agents: List[AgentInfo] = Field(..., description="Agent列表")