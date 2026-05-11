"""
视频生成助理 Agent
用于生成视频脚本、分镜和口播文案
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.video_tools import (
    generate_video_script,
    generate_video_storyboard,
    generate_video_task,
)


class VideoAgent(BaseAgent):
    """视频生成助理"""

    @property
    def agent_code(self) -> str:
        return "video_generator"

    @property
    def agent_name(self) -> str:
        return "视频生成助理"

    @property
    def description(self) -> str:
        return "生成视频脚本、分镜设计、口播文案和画面建议，帮助用户制作短视频"

    @property
    def category(self) -> str:
        return "内容生成"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行视频脚本生成"""
        try:
            # 获取视频主题
            topic = context.biz_params.get("topic") if context.biz_params else None
            if not topic:
                topic = self._extract_topic(context.user_input)

            duration = context.biz_params.get("duration", 60) if context.biz_params else 60
            style = context.biz_params.get("style", "宣传") if context.biz_params else "宣传"

            # 生成视频脚本
            script = await generate_video_script(topic, duration, style)

            # 生成分镜
            storyboard = await generate_video_storyboard(script)

            # 生成口播文案
            scriptwriting_prompt = """请根据以下视频脚本和分镜，生成完整的口播文案：

主题：{}
时长：{}秒
风格：{}

脚本结构：
{}

分镜详情：
{}

请为每个场景生成：
1. 口播文案（适合视频时长）
2. 画面建议
3. 字幕内容""".format(
                topic, duration, style, script, storyboard
            )

            scriptwriting_content = await llm_client.chat(
                messages=[{"role": "user", "content": scriptwriting_prompt}],
                temperature=0.7,
            )

            return self._build_success_response(
                context,
                scriptwriting_content,
                data={
                    "script": script,
                    "storyboard": storyboard,
                },
            )

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "视频脚本生成失败: {}".format(str(e)))

    def _extract_topic(self, user_input: str) -> str:
        """从用户输入中提取视频主题"""
        if "企业" in user_input or "公司" in user_input:
            return "企业宣传"
        elif "产品" in user_input:
            return "产品介绍"
        elif "活动" in user_input:
            return "活动宣传"
        else:
            return "品牌宣传"