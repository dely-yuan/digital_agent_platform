"""
异常模块
统一管理自定义异常类型
"""
from typing import Optional


class AgentPlatformError(Exception):
    """平台基础异常"""

    def __init__(self, message: str, code: Optional[str] = None):
        self.message = message
        self.code = code or "UNKNOWN_ERROR"
        super().__init__(message)

    def to_dict(self) -> dict:
        """转换为字典格式"""
        return {
            "success": False,
            "error": self.message,
            "code": self.code,
        }


class LLMError(AgentPlatformError):
    """LLM 调用错误"""

    def __init__(self, message: str):
        super().__init__(message, code="LLM_ERROR")


class AgentNotFoundError(AgentPlatformError):
    """Agent 不存在错误"""

    def __init__(self, agent_code: str):
        super().__init__("Agent 不存在: {}".format(agent_code), code="AGENT_NOT_FOUND")


class SessionNotFoundError(AgentPlatformError):
    """会话不存在错误"""

    def __init__(self, session_id: str):
        super().__init__("会话不存在: {}".format(session_id), code="SESSION_NOT_FOUND")


class ValidationError(AgentPlatformError):
    """数据验证错误"""

    def __init__(self, message: str):
        super().__init__(message, code="VALIDATION_ERROR")


class RateLimitError(AgentPlatformError):
    """请求限流错误"""

    def __init__(self, message: str = "请求过于频繁，请稍后再试"):
        super().__init__(message, code="RATE_LIMIT_ERROR")


class DatabaseError(AgentPlatformError):
    """数据库错误"""

    def __init__(self, message: str):
        super().__init__(message, code="DATABASE_ERROR")


class PermissionError(AgentPlatformError):
    """权限错误"""

    def __init__(self, message: str = "无权限执行此操作"):
        super().__init__(message, code="PERMISSION_ERROR")