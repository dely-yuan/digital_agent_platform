"""
企业查询助理 Agent
用于查询企业信息、分析风险、提供销售建议
"""
import re
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.enterprise_tools import (
    query_enterprise_info,
    analyze_enterprise_risk,
    get_sales_suggestions,
)


class EnterpriseQueryAgent(BaseAgent):
    """企业查询助理"""

    @property
    def agent_code(self) -> str:
        return "enterprise_query"

    @property
    def agent_name(self) -> str:
        return "企业查询助理"

    @property
    def description(self) -> str:
        return "查询企业信息、分析企业风险、生成企业画像和销售切入建议"

    @property
    def category(self) -> str:
        return "企业服务"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行企业查询"""
        try:
            # 从 biz_params 或 user_input 中提取企业名称
            company_name = context.biz_params.get("company_name") if context.biz_params else None

            if not company_name:
                # 尝试从用户输入中提取
                company_name = self._extract_company_name(context.user_input)

            if not company_name:
                return self._build_error_response(
                    context,
                    "请提供要查询的企业名称",
                )

            # 查询企业信息
            enterprise_info = await query_enterprise_info(company_name)

            # 分析企业风险
            risk_analysis = await analyze_enterprise_risk(company_name)

            # 获取销售建议
            sales_suggestions = await get_sales_suggestions(company_name)

            # 生成综合报告
            report_prompt = """请根据以下企业信息，生成一份完整的企业分析报告，包括：
1. 企业基本信息概述
2. 风险分析总结
3. 销售切入建议

企业基本信息：
{}

风险分析结果：
{}

销售建议：
{}

请用专业、简洁的语言生成报告，便于销售人员使用。""".format(
                enterprise_info, risk_analysis, sales_suggestions
            )

            report_content = await llm_client.chat(
                messages=[{"role": "user", "content": report_prompt}],
                temperature=0.7,
            )

            return self._build_success_response(
                context,
                report_content,
                data={
                    "enterprise_info": enterprise_info,
                    "risk_analysis": risk_analysis,
                    "sales_suggestions": sales_suggestions,
                },
            )

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "企业查询失败: {}".format(str(e)))

    def _extract_company_name(self, user_input: str) -> str:
        """从用户输入中提取企业名称"""
        # 简单提取：查找包含"公司"或"企业"的字符串
        import re
        patterns = [
            r'(.{2,30}公司)',
            r'(.{2,30}企业)',
            r'(.{2,30}有限公司)',
            r'(.{2,30}科技有限公司)',
        ]
        for pattern in patterns:
            match = re.search(pattern, user_input)
            if match:
                return match.group(1)
        return ""