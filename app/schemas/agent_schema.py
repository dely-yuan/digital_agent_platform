"""
Pydantic Schemas - Agent 相关
"""
from typing import Optional, List
from pydantic import BaseModel, Field


class AgentInfo(BaseModel):
    """Agent 信息"""
    agent_code: str = Field(..., description="Agent代码")
    agent_name: str = Field(..., description="Agent名称")
    description: str = Field(..., description="Agent描述")
    category: Optional[str] = Field(None, description="Agent分类")


class AgentListResponse(BaseModel):
    """Agent 列表响应"""
    total: int
    agents: List[AgentInfo]