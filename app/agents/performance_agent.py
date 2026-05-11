"""
业务人员绩效分析助理 Agent
分析销售人员业绩、跟进量、成交率
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.report_tools import generate_performance_report


class PerformanceAgent(BaseAgent):
    """业务人员绩效分析助理"""

    @property
    def agent_code(self) -> str:
        return "performance_analysis"

    @property
    def agent_name(self) -> str:
        return "业务人员绩效分析助理"

    @property
    def description(self) -> str:
        return "分析销售人员业绩、跟进量、成交率、回款情况，提供绩效改进建议"

    @property
    def category(self) -> str:
        return "绩效管理"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行绩效分析"""
        try:
            # 获取用户ID和周期
            user_id = context.biz_params.get("user_id") if context.biz_params else None
            if not user_id:
                user_id = context.user_id

            period = context.biz_params.get("period", "月度") if context.biz_params else "月度"

            # 获取绩效数据
            performance_data = await generate_performance_report(user_id, period)

            # 生成分析报告
            report_prompt = """请根据以下绩效数据，生成一份详细的绩效分析报告：

绩效数据：
{}

请包括：
1. 绩效指标概述
2. 排名情况分析
3. 优势与不足分析
4. 改进建议""".format(
                performance_data
            )

            report_content = await llm_client.chat(
                messages=[{"role": "user", "content": report_prompt}],
                temperature=0.7,
            )

            return self._build_success_response(
                context,
                report_content,
                data=performance_data,
            )

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "绩效分析失败: {}".format(str(e)))