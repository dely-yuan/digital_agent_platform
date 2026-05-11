"""
老客户挖掘助理 Agent
分析老客户的复购、增购机会
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.customer_tools import get_old_customer_records, analyze_old_customer_opportunities


class OldCustomerAgent(BaseAgent):
    """老客户挖掘助理"""

    @property
    def agent_code(self) -> str:
        return "old_customer_mining"

    @property
    def agent_name(self) -> str:
        return "老客户挖掘助理"

    @property
    def description(self) -> str:
        return "分析老客户的复购、增购、交叉销售机会，提供挖掘策略"

    @property
    def category(self) -> str:
        return "客户管理"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行老客户挖掘分析"""
        try:
            # 获取客户ID
            customer_id = context.biz_params.get("customer_id") if context.biz_params else None
            if not customer_id:
                customer_id = self._extract_customer_id(context.user_input)

            if not customer_id:
                return self._build_error_response(
                    context,
                    "请提供客户ID或客户名称",
                )

            # 获取老客户记录
            customer_records = await get_old_customer_records(customer_id)

            # 分析挖掘机会
            opportunities = await analyze_old_customer_opportunities(customer_id)

            # 生成分析报告
            report_prompt = """请根据以下信息，生成一份详细的老客户挖掘分析报告：

客户合作历史：
{}

挖掘机会分析：
{}

请包括：
1. 客户合作历史概述
2. 挖掘机会分析（复购、增购、交叉销售）
3. 具体行动建议
4. 预期收益评估""".format(
                customer_records, opportunities
            )

            report_content = await llm_client.chat(
                messages=[{"role": "user", "content": report_prompt}],
                temperature=0.7,
            )

            return self._build_success_response(
                context,
                report_content,
                data={
                    "customer_records": customer_records,
                    "opportunities": opportunities,
                },
            )

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "老客户挖掘分析失败: {}".format(str(e)))

    def _extract_customer_id(self, user_input: str) -> str:
        """从用户输入中提取客户ID"""
        import re
        match = re.search(r'客户[:：\s]*(\w+)', user_input)
        if match:
            return match.group(1)
        return ""