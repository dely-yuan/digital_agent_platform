"""
LLM 客户端封装
支持 OpenAI 兼容 API
"""
import httpx
from openai import AsyncOpenAI
from typing import Optional, List, Dict
from app.config import settings


class LLMClient:
    """LLM 客户端，封装 OpenAI API 调用"""

    _instance: Optional["LLMClient"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._client = None
            cls._instance._http_client = None
        return cls._instance

    @property
    def client(self) -> AsyncOpenAI:
        """获取 OpenAI 客户端"""
        if self._client is None:
            self._http_client = httpx.AsyncClient(timeout=60.0)
            self._client = AsyncOpenAI(
                api_key=settings.llm_api_key,
                base_url=settings.llm_base_url,
                http_client=self._http_client,
            )
        return self._client

    async def close(self):
        """关闭连接，清理资源"""
        if self._http_client is not None:
            await self._http_client.aclose()
            self._http_client = None
            self._client = None

    async def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4000,
    ) -> str:
        """
        调用聊天完成 API

        Args:
            messages: 消息列表，格式 [{"role": "user/assistant/system", "content": "..."}]
            model: 模型名称，不指定则使用配置默认值
            temperature: 温度参数
            max_tokens: 最大 token 数

        Returns:
            模型生成的回复内容
        """
        try:
            response = await self.client.chat.completions.create(
                model=model or settings.llm_model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            raise LLMError("LLM 调用失败: {}".format(str(e)))

    async def chat_with_system(
        self,
        system_prompt: str,
        user_message: str,
        history: Optional[List[Dict[str, str]]] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4000,
    ) -> str:
        """
        带系统提示的聊天

        Args:
            system_prompt: 系统提示词
            user_message: 用户消息
            history: 历史消息
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大 token 数

        Returns:
            模型生成的回复内容
        """
        messages = [{"role": "system", "content": system_prompt}]

        if history:
            messages.extend(history)

        messages.append({"role": "user", "content": user_message})

        return await self.chat(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
        )


class LLMError(Exception):
    """LLM 错误"""
    pass


# 全局 LLM 客户端实例
llm_client = LLMClient()