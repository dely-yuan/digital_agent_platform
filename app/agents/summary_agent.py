"""
总结类助理 Agent
支持周总结、月总结、季度总结、半年度总结
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.report_tools import (
    generate_weekly_summary,
    generate_monthly_summary,
    generate_quarterly_summary,
    generate_half_year_summary,
)


class SummaryAgent(BaseAgent):
    """总结类助理，支持多种总结类型"""

    @property
    def agent_code(self) -> str:
        return "summary"

    @property
    def agent_name(self) -> str:
        return "总结助理"

    @property
    def description(self) -> str:
        return "生成周总结、月总结、季度总结、半年度总结报告"

    @property
    def category(self) -> str:
        return "报告管理"

    SUMMARY_TYPES = {
        "weekly": ("周总结", generate_weekly_summary),
        "monthly": ("月总结", generate_monthly_summary),
        "quarterly": ("季度总结", generate_quarterly_summary),
        "half_year": ("半年度总结", generate_half_year_summary),
    }

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行总结生成"""
        try:
            # 确定总结类型
            summary_type = context.biz_params.get("summary_type") if context.biz_params else None
            if not summary_type:
                summary_type = self._detect_summary_type(context.user_input)

            if summary_type not in self.SUMMARY_TYPES:
                summary_type = "weekly"  # 默认周总结

            # 获取总结生成函数
            type_name, generator_func = self.SUMMARY_TYPES[summary_type]

            # 生成基础数据
            user_id = context.user_id
            summary_data = await generator_func(user_id)

            # 生成格式化的总结报告
            format_prompt = """请根据以下数据，生成一份格式化的{}报告：

总结数据：
{}

请用清晰的格式输出，包括：
1. 工作概述（关键数据）
2. 主要成果
3. 存在问题
4. 下一步计划""".format(
                type_name, summary_data
            )

            formatted_content = await llm_client.chat(
                messages=[{"role": "user", "content": format_prompt}],
                temperature=0.7,
            )

            return self._build_success_response(
                context,
                formatted_content,
                data={
                    "summary_type": type_name,
                    "summary_data": summary_data,
                },
            )

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "总结生成失败: {}".format(str(e)))

    def _detect_summary_type(self, user_input: str) -> str:
        """从用户输入中检测总结类型"""
        if "周" in user_input or "week" in user_input.lower():
            return "weekly"
        elif "月" in user_input or "month" in user_input.lower():
            return "monthly"
        elif "季度" in user_input or "quarter" in user_input.lower():
            return "quarterly"
        elif "半年" in user_input:
            return "half_year"
        else:
            return "weekly"