"""
数据库模型定义
包含会话、消息、日志等核心表
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Index
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """SQLAlchemy 基类"""
    pass


class ChatSession(Base):
    """聊天会话表"""
    __tablename__ = "chat_session"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String(64), nullable=False, index=True, comment="租户ID")
    user_id = Column(String(64), nullable=False, index=True, comment="用户ID")
    agent_code = Column(String(64), nullable=False, index=True, comment="Agent代码")
    session_id = Column(String(64), nullable=False, unique=True, index=True, comment="会话ID")
    title = Column(String(255), nullable=True, comment="会话标题")
    status = Column(String(32), default="active", comment="会话状态: active/closed")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    __table_args__ = (
        Index('ix_chat_session_tenant_user', 'tenant_id', 'user_id'),
        Index('ix_chat_session_tenant_user_agent', 'tenant_id', 'user_id', 'agent_code'),
    )


class ChatMessage(Base):
    """聊天消息表"""
    __tablename__ = "chat_message"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String(64), nullable=False, index=True, comment="租户ID")
    user_id = Column(String(64), nullable=False, index=True, comment="用户ID")
    agent_code = Column(String(64), nullable=False, index=True, comment="Agent代码")
    session_id = Column(String(64), nullable=False, index=True, comment="会话ID")
    role = Column(String(32), nullable=False, comment="角色: user/assistant")
    content = Column(Text, nullable=False, comment="消息内容")
    created_at = Column(DateTime, default=datetime.utcnow, index=True, comment="创建时间")

    __table_args__ = (
        Index('ix_chat_message_tenant_user_session', 'tenant_id', 'user_id', 'session_id'),
    )


class AgentRunLog(Base):
    """Agent运行日志表"""
    __tablename__ = "agent_run_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String(64), nullable=False, index=True, comment="租户ID")
    user_id = Column(String(64), nullable=False, index=True, comment="用户ID")
    agent_code = Column(String(64), nullable=False, index=True, comment="Agent代码")
    session_id = Column(String(64), nullable=False, index=True, comment="会话ID")
    input_text = Column(Text, nullable=True, comment="输入文本")
    output_text = Column(Text, nullable=True, comment="输出文本")
    success = Column(Boolean, default=True, comment="是否成功")
    error_message = Column(Text, nullable=True, comment="错误信息")
    created_at = Column(DateTime, default=datetime.utcnow, index=True, comment="创建时间")

    __table_args__ = (
        Index('ix_agent_run_log_tenant_user_agent', 'tenant_id', 'user_id', 'agent_code'),
    )


class SalesTrainingRecord(Base):
    """销售对练记录表"""
    __tablename__ = "sales_training_record"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String(64), nullable=False, index=True)
    user_id = Column(String(64), nullable=False, index=True)
    session_id = Column(String(64), nullable=False, index=True)
    round_count = Column(Integer, default=0, comment="当前轮数")
    total_score = Column(Integer, nullable=True, comment="总分")
    need_score = Column(Integer, nullable=True, comment="需求挖掘得分")
    product_score = Column(Integer, nullable=True, comment="产品表达得分")
    objection_score = Column(Integer, nullable=True, comment="异议处理得分")
    closing_score = Column(Integer, nullable=True, comment="成交推进得分")
    professionalism_score = Column(Integer, nullable=True, comment="专业度得分")
    feedback = Column(Text, nullable=True, comment="反馈")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)