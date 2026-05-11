"""
回款分析助理 Agent
分析应收、已收、逾期情况
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.payment_tools import analyze_payment, get_payment_records


class PaymentAgent(BaseAgent):
    """回款分析助理"""

    @property
    def agent_code(self) -> str:
        return "payment_analysis"

    @property
    def agent_name(self) -> str:
        return "回款分析助理"

    @property
    def description(self) -> str:
        return "分析应收账款、已收款、逾期账款、风险客户，提供回款策略建议"

    @property
    def category(self) -> str:
        return "财务管理"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行回款分析"""
        try:
            # 判断查询类型
            customer_id = context.biz_params.get("customer_id") if context.biz_params else None

            if customer_id:
                # 查询单个客户回款记录
                payment_data = await get_payment_records(customer_id)
            else:
                # 分析整体回款情况
                tenant_id = context.tenant_id
                user_id = context.biz_params.get("user_id") if context.biz_params else None
                payment_data = await analyze_payment(tenant_id, user_id)

            # 生成分析报告
            report_prompt = """请根据以下回款数据，生成一份详细的回款分析报告：

回款数据：
{}

请包括：
1. 回款概况（总额、已收、未收）
2. 逾期情况分析
3. 风险客户识别
4. 催收策略建议""".format(
                payment_data
            )

            report_content = await llm_client.chat(
                messages=[{"role": "user", "content": report_prompt}],
                temperature=0.7,
            )

            return self._build_success_response(
                context,
                report_content,
                data=payment_data,
            )

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "回款分析失败: {}".format(str(e)))