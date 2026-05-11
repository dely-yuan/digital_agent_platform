"""
合同助理 Agent
支持合同审查、查询、生成
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.contract_tools import review_contract, query_contract, generate_contract


class ContractAgent(BaseAgent):
    """合同助理，支持审查、查询、生成"""

    @property
    def agent_code(self) -> str:
        return "contract"

    @property
    def agent_name(self) -> str:
        return "合同助理"

    @property
    def description(self) -> str:
        return "审查合同风险、查询合同信息、生成合同文件"

    @property
    def category(self) -> str:
        return "合同管理"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行合同操作"""
        try:
            # 判断操作类型
            action = context.biz_params.get("action") if context.biz_params else None
            if not action:
                action = self._detect_action(context.user_input)

            if action == "review":
                return await self._handle_review(context)
            elif action == "query":
                return await self._handle_query(context)
            elif action == "generate":
                return await self._handle_generate(context)
            else:
                # 默认查询
                return await self._handle_query(context)

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "合同操作失败: {}".format(str(e)))

    async def _handle_review(self, context: AgentContext) -> AgentResponse:
        """处理合同审查"""
        contract_content = context.biz_params.get("contract_content") if context.biz_params else None

        if not contract_content:
            return self._build_error_response(
                context,
                "请提供合同内容进行审查",
            )

        # 审查合同
        review_result = await review_contract(contract_content)

        # 生成审查报告
        report_prompt = """请根据以下合同审查结果，生成一份详细的审查报告：

审查结果：
{}

请包括：
1. 风险等级评估
2. 主要风险点分析
3. 缺失条款提示
4. 不合理条款修改建议""".format(
            review_result
        )

        report_content = await llm_client.chat(
            messages=[{"role": "user", "content": report_prompt}],
            temperature=0.5,
        )

        return self._build_success_response(
            context,
            report_content,
            data=review_result,
        )

    async def _handle_query(self, context: AgentContext) -> AgentResponse:
        """处理合同查询"""
        contract_id = context.biz_params.get("contract_id") if context.biz_params else None

        if not contract_id:
            return self._build_error_response(
                context,
                "请提供合同ID",
            )

        # 查询合同
        contract_info = await query_contract(contract_id)

        # 生成查询结果
        report_prompt = """请根据以下合同信息，生成一份清晰的合同查询结果：

合同信息：
{}

请用清晰的格式输出合同基本信息、付款状态和里程碑进度。""".format(
            contract_info
        )

        report_content = await llm_client.chat(
            messages=[{"role": "user", "content": report_prompt}],
            temperature=0.5,
        )

        return self._build_success_response(
            context,
            report_content,
            data=contract_info,
        )

    async def _handle_generate(self, context: AgentContext) -> AgentResponse:
        """处理合同生成"""
        biz_params = context.biz_params or {}

        # 获取必要参数
        contract_type = biz_params.get("contract_type", "服务合同")
        party_a = biz_params.get("party_a", {})
        party_b = biz_params.get("party_b", {})
        service_content = biz_params.get("service_content", "")
        amount = biz_params.get("amount", 0)
        payment_terms = biz_params.get("payment_terms")

        # 检查缺失字段
        if not party_a or not party_b or not service_content or not amount:
            missing = []
            if not party_a:
                missing.append("甲方信息（名称、地址、联系人、电话）")
            if not party_b:
                missing.append("乙方信息（名称、地址、联系人、电话）")
            if not service_content:
                missing.append("服务内容")
            if not amount:
                missing.append("合同金额")

            return self._build_success_response(
                context,
                """合同生成需要以下信息：

缺失信息：
{}

请提供完整信息后重新请求生成合同。""".format(
                    "\n".join("- " + m for m in missing)
                ),
                data={"missing_fields": missing, "current_params": biz_params},
            )

        # 生成合同
        contract_result = await generate_contract(
            contract_type=contract_type,
            party_a=party_a,
            party_b=party_b,
            service_content=service_content,
            amount=amount,
            payment_terms=payment_terms,
        )

        # 检查是否还有缺失字段
        if contract_result.get("missing_fields"):
            return self._build_success_response(
                context,
                """合同框架已生成，但以下信息缺失：

{}

请补充缺失信息后重新生成。""".format(
                    contract_result['missing_fields']
                ),
                data=contract_result,
            )

        return self._build_success_response(
            context,
            """合同已生成：

合同类型：{}
合同金额：{}元
甲方：{}
乙方：{}

合同内容：
{}""".format(
                contract_type, amount, party_a.get('name'), party_b.get('name'), contract_result['contract_content']
            ),
            data=contract_result,
        )

    def _detect_action(self, user_input: str) -> str:
        """检测操作类型"""
        if "审查" in user_input or "审核" in user_input or "风险" in user_input:
            return "review"
        elif "生成" in user_input or "创建" in user_input or "起草" in user_input:
            return "generate"
        else:
            return "query"