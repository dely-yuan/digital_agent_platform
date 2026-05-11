"""
PPT生成助理 Agent
用于生成PPT大纲、内容和设计建议
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.ppt_tools import generate_ppt_outline, generate_ppt_content, generate_ppt_file


class PPTAgent(BaseAgent):
    """PPT生成助理"""

    @property
    def agent_code(self) -> str:
        return "ppt_generator"

    @property
    def agent_name(self) -> str:
        return "PPT生成助理"

    @property
    def description(self) -> str:
        return "生成PPT大纲、页面内容、图表建议，帮助用户快速制作专业PPT"

    @property
    def category(self) -> str:
        return "内容生成"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行PPT生成"""
        try:
            # 获取PPT主题
            topic = context.biz_params.get("topic") if context.biz_params else None
            if not topic:
                topic = self._extract_topic(context.user_input)

            target = context.biz_params.get("target", "企业客户") if context.biz_params else "企业客户"

            # 生成大纲
            outline = await generate_ppt_outline(topic, target)

            # 根据大纲生成详细内容
            ppt_content = await generate_ppt_content(outline)

            # 生成文字描述
            content_prompt = """请根据以下PPT大纲和内容结构，生成一份完整的PPT制作指南：

主题：{}
目标受众：{}

大纲结构：
{}

详细内容：
{}

请生成：
1. 每页PPT的详细内容建议（标题、要点、图表类型）
2. 整体设计风格建议
3. 制作注意事项""".format(
                topic, target, outline, ppt_content
            )

            guide_content = await llm_client.chat(
                messages=[{"role": "user", "content": content_prompt}],
                temperature=0.7,
            )

            return self._build_success_response(
                context,
                guide_content,
                data={
                    "outline": outline,
                    "ppt_content": ppt_content,
                },
            )

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "PPT生成失败: {}".format(str(e)))

    def _extract_topic(self, user_input: str) -> str:
        """从用户输入中提取PPT主题"""
        # 简单提取
        if "公司介绍" in user_input or "企业介绍" in user_input:
            return "企业介绍"
        elif "产品" in user_input:
            return "产品介绍"
        elif "方案" in user_input:
            return "解决方案介绍"
        else:
            return "商务汇报"