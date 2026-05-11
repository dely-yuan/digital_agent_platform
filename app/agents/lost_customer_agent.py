"""
未成交客户分析助理 Agent
分析未成交原因，提供跟进策略
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.customer_tools import get_lost_customer_records, analyze_lost_customer


class LostCustomerAgent(BaseAgent):
    """未成交客户分析助理"""

    @property
    def agent_code(self) -> str:
        return "lost_customer_analysis"

    @property
    def agent_name(self) -> str:
        return "未成交客户分析助理"

    @property
    def description(self) -> str:
        return "分析未成交客户的原因，提供跟进策略和挽回建议"

    @property
    def category(self) -> str:
        return "客户管理"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行未成交客户分析"""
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

            # 获取客户记录
            customer_records = await get_lost_customer_records(customer_id)

            # 分析未成交原因
            analysis_result = await analyze_lost_customer(customer_id)

            # 生成分析报告
            report_prompt = """请根据以下信息，生成一份详细的未成交客户分析报告：

客户信息：
{}

分析结果：
{}

请包括：
1. 客户基本情况概述
2. 未成交原因分析
3. 挽回策略建议
4. 下一步行动计划""".format(
                customer_records, analysis_result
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
                    "analysis_result": analysis_result,
                },
            )

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "未成交客户分析失败: {}".format(str(e)))

    def _extract_customer_id(self, user_input: str) -> str:
        """从用户输入中提取客户ID"""
        # 简单提取，实际应使用更复杂的逻辑
        import re
        match = re.search(r'客户[:：\s]*(\w+)', user_input)
        if match:
            return match.group(1)
        return ""