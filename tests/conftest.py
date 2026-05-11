"""
测试配置
"""
import pytest
import asyncio
from typing import Generator

# 配置异步测试
@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """创建事件循环"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def app():
    """创建测试应用"""
    from app.main import app
    return app


@pytest.fixture
async def client(app):
    """创建测试客户端"""
    from httpx import AsyncClient
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac