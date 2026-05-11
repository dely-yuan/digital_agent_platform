"""
中间件模块
包含请求限流、错误处理等中间件
"""
import time
import logging
from typing import Callable
from collections import defaultdict
from threading import Lock

from fastapi import Request, Response
from fastapi.responses import JSONResponse

from app.config import settings

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    简单的请求限流器
    基于 IP 地址的滑动窗口限流
    """

    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(list)
        self.lock = Lock()

    def is_allowed(self, client_ip: str) -> bool:
        """检查是否允许请求"""
        with self.lock:
            now = time.time()
            # 清理过期记录
            self.requests[client_ip] = [
                t for t in self.requests[client_ip]
                if now - t < self.window_seconds
            ]
            # 检查是否超限
            if len(self.requests[client_ip]) >= self.max_requests:
                return False
            # 记录请求
            self.requests[client_ip].append(now)
            return True

    def get_remaining(self, client_ip: str) -> int:
        """获取剩余请求次数"""
        with self.lock:
            now = time.time()
            self.requests[client_ip] = [
                t for t in self.requests[client_ip]
                if now - t < self.window_seconds
            ]
            return self.max_requests - len(self.requests[client_ip])


# 全局限流器实例
rate_limiter = RateLimiter(
    max_requests=settings.rate_limit_max_requests,
    window_seconds=settings.rate_limit_window_seconds
)


async def rate_limit_middleware(request: Request, call_next: Callable) -> Response:
    """
    请求限流中间件

    每个IP每分钟最多100次请求
    """
    # 获取客户端 IP
    client_ip = request.client.host if request.client else "unknown"

    # 跳过健康检查
    if request.url.path == "/health":
        return await call_next(request)

    # 检查限流
    if not rate_limiter.is_allowed(client_ip):
        logger.warning("IP {} 请求被限流".format(client_ip))
        return JSONResponse(
            status_code=429,
            content={
                "success": False,
                "error": "请求过于频繁，请稍后再试",
                "remaining": 0,
            },
        )

    # 执行请求
    response = await call_next(request)

    # 添加剩余请求次数头
    remaining = rate_limiter.get_remaining(client_ip)
    response.headers["X-RateLimit-Remaining"] = str(remaining)

    return response


async def error_handler_middleware(request: Request, call_next: Callable) -> Response:
    """
    全局错误处理中间件

    捕获所有异常并返回统一格式的错误响应
    """
    try:
        return await call_next(request)
    except Exception as e:
        logger.error("未处理的异常: {} - Path: {}".format(str(e), request.url.path))
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": "服务器内部错误",
                "detail": str(e) if settings.debug else "请联系管理员",
            },
        )