"""
数字岗 Agent 平台 - 主入口
FastAPI 应用，提供统一的 Agent 调用接口
"""
import os
import logging
import time
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, Query, Body, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.storage.db import init_db, get_db, check_db_connection
from app.core.memory import MemoryManager
from app.core.agent_router import agent_router
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client
from app.core.middleware import rate_limit_middleware, error_handler_middleware
from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.schemas.agent_schema import AgentListResponse, AgentInfo
from app.schemas.session_schema import SessionListResponse, SessionInfo, MessageListResponse, MessageInfo

# 配置日志
logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


# 请求计时中间件
async def request_timing_middleware(request: Request, call_next):
    """记录请求耗时"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(round(process_time, 3))
    logger.info("{} {} - {:.3f}s".format(request.method, request.url.path, process_time))
    return response


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时：初始化数据库和注册 Agent
    logger.info("正在初始化数据库...")
    await init_db()
    logger.info("数据库初始化完成")

    # 验证 API Key 配置
    if not settings.llm_api_key and settings.app_env != "development":
        logger.warning("LLM_API_KEY 未配置，LLM 功能将不可用")

    # 注册所有 Agent
    logger.info("正在注册 Agent...")
    from app.agents import register_all_agents
    register_all_agents()
    logger.info("已注册 {} 个 Agent".format(agent_router.registry.count()))

    # 检查数据库连接
    db_ok = await check_db_connection()
    if db_ok:
        logger.info("数据库连接正常")
    else:
        logger.warning("数据库连接异常")

    yield

    # 关闭时：清理资源
    logger.info("正在清理资源...")
    await llm_client.close()
    logger.info("应用已关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title=settings.app_name,
    description="""
## 数字岗 Agent 平台

多 Agent 统一调用服务，支持 27+ 业务 Agent 智能路由。

### 主要功能
- **智能路由**: 根据用户输入自动路由到合适的 Agent
- **会话管理**: 支持多轮对话，会话记忆隔离
- **多租户隔离**: tenant_id + user_id + agent_code + session_id 四维隔离

### Agent 分类
- **查询类**: 企业查询、产品知识、进度查询等
- **生成类**: PPT生成、视频脚本、合同生成等
- **管理类**: 客户登记、材料收集、会议记录等
- **培训类**: 销售培训、业绩查询等

### 使用方式
POST /chat 发送聊天请求，系统自动路由并返回响应。
""",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# 添加中间件（按执行顺序：error_handler -> rate_limit -> timing）
app.middleware("http")(error_handler_middleware)
app.middleware("http")(rate_limit_middleware)
app.middleware("http")(request_timing_middleware)

# 配置 CORS - 使用配置文件中的域名列表
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)


# ==================== 基础接口 ====================


@app.get("/health", tags=["基础"], summary="健康检查", description="检查服务状态和数据库连接")
async def health_check():
    """
    健康检查接口

    返回服务状态、数据库连接状态和已注册 Agent 数量
    """
    db_ok = await check_db_connection()
    return {
        "status": "healthy" if db_ok else "degraded",
        "app_name": settings.app_name,
        "version": "1.0.0",
        "database": "connected" if db_ok else "disconnected",
        "agents_count": agent_router.registry.count(),
    }


@app.get(
    "/agents",
    response_model=AgentListResponse,
    tags=["Agent"],
    summary="获取Agent列表",
    description="返回所有已注册的 Agent 信息列表"
)
async def list_agents():
    """
    获取所有 Agent 列表

    返回系统中已注册的所有 Agent，包含代码、名称和描述
    """
    agents = agent_router.list_agents()
    return AgentListResponse(
        total=len(agents),
        agents=agents,
    )


# ==================== 聊天接口 ====================


@app.post(
    "/chat",
    response_model=ChatResponse,
    tags=["聊天"],
    summary="统一聊天入口",
    description="智能路由到合适的 Agent 并返回响应，支持会话连续对话"
)
async def chat(
    request: ChatRequest = Body(..., description="聊天请求参数"),
    db: AsyncSession = Depends(get_db),
):
    """
    统一聊天入口

    - **智能路由**: 未指定 agent_code 时自动匹配合适的 Agent
    - **会话连续**: 指定 session_id 可继续历史对话
    - **多租户隔离**: tenant_id + user_id 四维隔离

    输入限制：
    - user_input 最大 {} 字符
    """.format(settings.max_input_length)
    try:
        # 验证输入长度
        if len(request.user_input) > settings.max_input_length:
            raise HTTPException(
                status_code=400,
                detail="输入内容过长，最大允许 {} 字符".format(settings.max_input_length)
            )

        # 验证必要字段
        if not request.tenant_id or not request.user_id:
            raise HTTPException(status_code=400, detail="tenant_id 和 user_id 必填")

        # 初始化记忆管理器
        memory_manager = MemoryManager(db)

        # 路由到合适的 Agent
        agent = await agent_router.route(
            user_input=request.user_input,
            agent_code=request.agent_code,
        )

        # 获取或创建会话
        session = await memory_manager.get_or_create_session(
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            agent_code=agent.agent_code,
            session_id=request.session_id,
            title=request.user_input[:50] if len(request.user_input) > 50 else request.user_input,
        )

        # 加载历史消息
        history = await memory_manager.load_history(
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            agent_code=agent.agent_code,
            session_id=session.session_id,
        )

        # 构建 Agent 上下文
        context = AgentContext(
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            session_id=session.session_id,
            agent_code=agent.agent_code,
            user_input=request.user_input,
            biz_params=request.biz_params,
            history=history,
            permissions=request.permissions,
            source=request.source,
        )

        # 保存用户消息
        await memory_manager.save_user_message(
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            agent_code=agent.agent_code,
            session_id=session.session_id,
            content=request.user_input,
        )

        # 执行 Agent
        response: AgentResponse = await agent.run(context)

        # 保存助手消息
        await memory_manager.save_assistant_message(
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            agent_code=agent.agent_code,
            session_id=session.session_id,
            content=response.content,
        )

        # 记录运行日志
        await memory_manager.log_agent_run(
            tenant_id=request.tenant_id,
            user_id=request.user_id,
            agent_code=agent.agent_code,
            session_id=session.session_id,
            input_text=request.user_input,
            output_text=response.content,
            success=response.success,
            error_message=response.error,
        )

        # 返回响应
        return ChatResponse(
            tenant_id=response.tenant_id,
            user_id=response.user_id,
            session_id=response.session_id,
            agent_code=response.agent_code,
            agent_name=response.agent_name,
            content=response.content,
            data=response.data,
            success=response.success,
            error=response.error,
        )

    except Exception as e:
        logger.error("聊天处理失败: {}".format(str(e)))
        raise HTTPException(status_code=500, detail="处理失败: {}".format(str(e)))


# ==================== 会话管理接口 ====================


@app.get(
    "/users/{user_id}/sessions",
    response_model=SessionListResponse,
    tags=["会话"],
    summary="获取用户会话列表",
    description="查询指定用户的会话历史，支持按 Agent 和状态过滤"
)
async def list_user_sessions(
    user_id: str,
    tenant_id: str = Query(..., description="租户ID，必填"),
    agent_code: Optional[str] = Query(None, description="Agent代码过滤"),
    status: Optional[str] = Query(None, description="状态过滤: active/closed"),
    limit: int = Query(50, ge=1, le=100, description="返回数量限制"),
    offset: int = Query(0, ge=0, description="分页偏移量"),
    db: AsyncSession = Depends(get_db),
):
    """
    获取用户会话列表

    支持按 tenant_id 和 agent_code 过滤，返回会话历史
    """
    try:
        memory_manager = MemoryManager(db)
        sessions, total = await memory_manager.list_user_sessions(
            tenant_id=tenant_id,
            user_id=user_id,
            agent_code=agent_code,
            status=status,
            limit=limit,
            offset=offset,
        )

        # 获取 Agent 名称
        session_infos = []
        for session in sessions:
            agent = agent_router.registry.get(session.agent_code)
            agent_name = agent.agent_name if agent else ""
            session_infos.append(
                SessionInfo(
                    session_id=session.session_id,
                    agent_code=session.agent_code,
                    agent_name=agent_name,
                    title=session.title,
                    status=session.status,
                    created_at=session.created_at,
                    updated_at=session.updated_at,
                )
            )

        return SessionListResponse(
            total=total,
            sessions=session_infos,
        )

    except Exception as e:
        logger.error("获取会话列表失败: {}".format(str(e)))
        raise HTTPException(status_code=500, detail="获取失败: {}".format(str(e)))


@app.get(
    "/sessions/{session_id}/messages",
    response_model=MessageListResponse,
    tags=["会话"],
    summary="获取会话消息历史",
    description="查询指定会话的消息历史，必须验证租户和用户归属"
)
async def get_session_messages(
    session_id: str,
    tenant_id: str = Query(..., description="租户ID，必填"),
    user_id: str = Query(..., description="用户ID，必填"),
    limit: int = Query(100, ge=1, le=500, description="返回数量限制"),
    offset: int = Query(0, ge=0, description="分页偏移量"),
    db: AsyncSession = Depends(get_db),
):
    """
    获取会话消息列表

    必须验证 tenant_id 和 user_id，确保会话归属正确
    """
    try:
        memory_manager = MemoryManager(db)

        # 先验证会话归属
        session = await memory_manager.get_session(
            tenant_id=tenant_id,
            user_id=user_id,
            session_id=session_id,
        )

        if not session:
            raise HTTPException(status_code=404, detail="会话不存在或无权限访问")

        # 获取消息列表
        messages, total = await memory_manager.get_session_messages(
            tenant_id=tenant_id,
            user_id=user_id,
            session_id=session_id,
            limit=limit,
            offset=offset,
        )

        message_infos = [
            MessageInfo(
                id=msg.id,
                role=msg.role,
                content=msg.content,
                created_at=msg.created_at,
            )
            for msg in messages
        ]

        return MessageListResponse(
            total=total,
            messages=message_infos,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("获取消息列表失败: {}".format(str(e)))
        raise HTTPException(status_code=500, detail="获取失败: {}".format(str(e)))


# ==================== 启动入口 ====================


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )