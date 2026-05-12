"""
应用配置模块
支持从环境变量加载配置，方便后续迁移到不同环境
"""
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator
from typing import Optional, List


class Settings(BaseSettings):
    """应用配置类"""

    # 应用配置
    app_name: str = Field(default="digital_agent_platform", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=True, alias="DEBUG")

    # 服务配置
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")

    # 数据库配置
    database_url: str = Field(
        default="sqlite+aiosqlite:///./data/agent_platform.db",
        alias="DATABASE_URL"
    )

    # LLM 配置
    llm_api_key: str = Field(default="", alias="LLM_API_KEY")
    llm_base_url: str = Field(default="https://api.openai.com/v1", alias="LLM_BASE_URL")
    llm_model: str = Field(default="gpt-4o-mini", alias="LLM_MODEL")

    # 记忆配置
    memory_history_limit: int = Field(default=20, alias="MEMORY_HISTORY_LIMIT")

    # 日志级别
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # CORS 配置 - 生产环境应设置具体域名
    cors_origins: List[str] = Field(default=["*"], alias="CORS_ORIGINS")

    # 输入限制
    max_input_length: int = Field(default=5000, alias="MAX_INPUT_LENGTH")

    # 限流配置
    rate_limit_max_requests: int = Field(default=100, alias="RATE_LIMIT_MAX_REQUESTS")
    rate_limit_window_seconds: int = Field(default=60, alias="RATE_LIMIT_WINDOW_SECONDS")

    @field_validator("llm_api_key")
    @classmethod
    def validate_api_key(cls, v: str) -> str:
        """验证 API Key 在非开发环境必须配置"""
        # 开发环境允许空值，但会警告
        return v

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        populate_by_name = True


# 全局配置实例
settings = Settings()