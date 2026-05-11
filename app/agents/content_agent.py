"""
内容生成助理 Agent
支持口播内容生成、产品说明转知识库
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.knowledge_tools import convert_to_knowledge_entry


class ContentAgent(BaseAgent):
    """内容生成助理，支持口播内容和知识库转换"""

    @property
    def agent_code(self) -> str:
        return "content_generator"

    @property
    def agent_name(self) -> str:
        return "内容生成助理"

    @property
    def description(self) -> str:
        return "生成短视频口播文案、直播口播文案、销售讲解口播文案，以及产品说明转知识库"

    @property
    def category(self) -> str:
        return "内容生成"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行内容生成"""
        try:
            content_type = context.biz_params.get("content_type") if context.biz_params else None
            if not content_type:
                content_type = self._detect_content_type(context.user_input)

            if content_type == "knowledge":
                return await self._handle_knowledge_conversion(context)
            else:
                return await self._handle_scriptwriting(context, content_type)

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "内容生成失败: {}".format(str(e)))

    async def _handle_scriptwriting(self, context: AgentContext, content_type: str) -> AgentResponse:
        """处理口播内容生成"""
        topic = context.biz_params.get("topic") if context.biz_params else None
        if not topic:
            topic = context.user_input

        duration = context.biz_params.get("duration", 30) if context.biz_params else 30
        target = context.biz_params.get("target", "短视频观众") if context.biz_params else "短视频观众"

        script_prompt = """请根据以下要求，生成一份专业的口播文案：

主题：{}
时长：{}秒
目标受众：{}
内容类型：{}

请包括：
1. 开场白（吸引注意力）
2. 正文内容（核心信息）
3. 结尾（引导行动）

要求：语言流畅自然，适合口播""".format(
            topic, duration, target, content_type
        )

        script_content = await llm_client.chat(
            messages=[{"role": "user", "content": script_prompt}],
            temperature=0.7,
        )

        return self._build_success_response(
            context,
            script_content,
            data={"content_type": content_type, "topic": topic, "duration": duration},
        )

    async def _handle_knowledge_conversion(self, context: AgentContext) -> AgentResponse:
        """处理产品说明转知识库"""
        product_name = context.biz_params.get("product_name") if context.biz_params else None
        product_description = context.biz_params.get("product_description") if context.biz_params else None
        features = context.biz_params.get("features", []) if context.biz_params else []

        if not product_name or not product_description:
            return self._build_error_response(context, "请提供产品名称和产品描述")

        if not features:
            extract_prompt = """请从以下产品描述中提取产品特性：
产品名称：{}
产品描述：{}
请返回3-5个关键特性，用逗号分隔。""".format(
                product_name, product_description
            )
            features_str = await llm_client.chat(
                messages=[{"role": "user", "content": extract_prompt}],
                temperature=0.3,
            )
            features = [f.strip() for f in features_str.split(",")]

        knowledge_entry = await convert_to_knowledge_entry(
            product_name=product_name,
            product_description=product_description,
            features=features,
        )

        return self._build_success_response(
            context,
            """产品说明已转换为知识库条目：

条目ID：{}
产品名称：{}
状态：{}""".format(knowledge_entry['id'], product_name, knowledge_entry['status']),
            data=knowledge_entry,
        )

    def _detect_content_type(self, user_input: str) -> str:
        """检测内容类型"""
        if "知识库" in user_input or "入库" in user_input:
            return "knowledge"
        elif "直播" in user_input:
            return "直播口播"
        elif "销售" in user_input or "讲解" in user_input:
            return "销售讲解口播"
        else:
            return "短视频口播"