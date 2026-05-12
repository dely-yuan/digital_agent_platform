"""
日志模块
提供结构化日志支持
"""
import logging
import json
import time
from typing import Optional, Dict, Any
from functools import wraps


def setup_logging(level: str = "INFO") -> logging.Logger:
    """
    设置应用日志

    Args:
        level: 日志级别

    Returns:
        配置好的 Logger
    """
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    return logging.getLogger("agent_platform")


def log_context(
    logger: logging.Logger,
    level: str = "INFO",
    **context: Dict[str, Any]
) -> None:
    """
    记录带上下文的日志

    Args:
        logger: Logger 实例
        level: 日志级别
        context: 上下文数据
    """
    log_method = getattr(logger, level.lower(), logger.info)
    log_method(json.dumps(context, ensure_ascii=False))


class RequestLogger:
    """请求日志记录器"""

    def __init__(self, logger: logging.Logger):
        self.logger = logger

    def log_request(
        self,
        method: str,
        path: str,
        tenant_id: Optional[str] = None,
        user_id: Optional[str] = None,
        agent_code: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> str:
        """
        记录请求开始

        Returns:
            请求ID（用于追踪）
        """
        request_id = "{}-{}".format(int(time.time() * 1000), path[:20])
        context = {
            "event": "request_start",
            "request_id": request_id,
            "method": method,
            "path": path,
            "tenant_id": tenant_id,
            "user_id": user_id,
            "agent_code": agent_code,
            "session_id": session_id,
        }
        log_context(self.logger, "INFO", **context)
        return request_id

    def log_response(
        self,
        request_id: str,
        status_code: int,
        process_time: float,
        success: bool = True,
        error: Optional[str] = None,
    ) -> None:
        """
        记录请求结束
        """
        context = {
            "event": "request_end",
            "request_id": request_id,
            "status_code": status_code,
            "process_time": round(process_time, 3),
            "success": success,
            "error": error,
        }
        level = "ERROR" if not success else "INFO"
        log_context(self.logger, level, **context)


def log_agent_run(agent_code: str):
    """
    Agent 运行日志装饰器

    Args:
        agent_code: Agent 代码
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            logger = logging.getLogger("agent.{}".format(agent_code))
            start_time = time.time()

            logger.info("Agent {} 开始执行".format(agent_code))

            try:
                result = await func(*args, **kwargs)
                process_time = time.time() - start_time
                logger.info("Agent {} 执行完成，耗时 {:.3f}s".format(agent_code, process_time))
                return result
            except Exception as e:
                process_time = time.time() - start_time
                logger.error("Agent {} 执行失败: {}，耗时 {:.3f}s".format(
                    agent_code, str(e), process_time
                ))
                raise

        return wrapper
    return decorator