"""
会议内容总结助理 Agent
生成会议纪要、重点、待办事项
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError


class MeetingAgent(BaseAgent):
    """会议内容总结助理"""

    @property
    def agent_code(self) -> str:
        return "meeting_summary"

    @property
    def agent_name(self) -> str:
        return "会议内容总结助理"

    @property
    def description(self) -> str:
        return "根据会议内容生成会议纪要、重点事项和待办事项列表"

    @property
    def category(self) -> str:
        return "办公辅助"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行会议内容总结"""
        try:
            # 获取会议内容
            meeting_content = context.biz_params.get("meeting_content") if context.biz_params else None
            meeting_title = context.biz_params.get("meeting_title", "") if context.biz_params else ""
            participants = context.biz_params.get("participants", []) if context.biz_params else []

            if not meeting_content:
                meeting_content = context.user_input

            # 生成会议纪要
            summary_prompt = """请根据以下会议内容，生成一份完整的会议纪要：

会议标题：{}
参会人员：{}
会议内容：{}

请包括以下部分：

一、会议概述
- 时间、地点、参会人员
- 会议主题

二、主要内容
- 讨论的核心议题
- 各议题的讨论结果

三、重点事项
- 会议中确定的重要事项
- 关键决策点

四、待办事项
- 具体任务
- 责任人
- 截止时间

五、下次会议安排（如有）

请用清晰的格式输出，便于查阅和跟踪。""".format(
                meeting_title or '（未知）',
                participants or '（未知）',
                meeting_content
            )

            summary_content = await llm_client.chat(
                messages=[{"role": "user", "content": summary_prompt}],
                temperature=0.5,
            )

            return self._build_success_response(
                context,
                summary_content,
                data={
                    "meeting_title": meeting_title,
                    "participants": participants,
                    "action_items": [],  # MVP: 待扩展解析待办事项
                },
            )

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "会议内容总结失败: {}".format(str(e)))