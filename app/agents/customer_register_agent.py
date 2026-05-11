"""
客户登记助理 Agent
登记客户基本信息
"""
import re
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError


class CustomerRegisterAgent(BaseAgent):
    """客户登记助理"""

    @property
    def agent_code(self) -> str:
        return "customer_register"

    @property
    def agent_name(self) -> str:
        return "客户登记助理"

    @property
    def description(self) -> str:
        return "登记客户基本信息，包括企业名称、联系人、联系方式等"

    @property
    def category(self) -> str:
        return "客户管理"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行客户登记"""
        try:
            # 获取客户信息
            customer_info = context.biz_params if context.biz_params else {}

            # 从用户输入中补充信息
            if not customer_info:
                customer_info = await self._extract_customer_info(context.user_input)

            # 验证必要字段
            required_fields = ["company_name", "contact_person", "contact_phone"]
            missing_fields = [f for f in required_fields if not customer_info.get(f)]

            if missing_fields:
                return self._build_success_response(
                    context,
                    """请提供以下必要信息来完成客户登记：

缺失字段：{}

请按以下格式提供：
- 企业名称：xxx
- 联系人：xxx
- 联系电话：xxx

可选信息：
- 企业地址
- 所属行业
- 客户来源
- 备注""".format(", ".join(missing_fields)),
                    data={"missing_fields": missing_fields, "current_info": customer_info},
                )

            # 模拟保存客户信息
            # MVP: 仅返回确认信息
            customer_id = "C{:05d}".format(hash(customer_info['company_name']) % 100000)

            # 生成登记确认
            confirm_prompt = """请根据以下客户信息，生成一份登记确认信息：

客户信息：
{}

请用清晰的格式输出客户登记信息，并提示用户确认。""".format(
                customer_info
            )

            confirm_content = await llm_client.chat(
                messages=[{"role": "user", "content": confirm_prompt}],
                temperature=0.5,
            )

            return self._build_success_response(
                context,
                confirm_content,
                data={
                    "customer_id": customer_id,
                    "customer_info": customer_info,
                    "status": "已登记",
                },
            )

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "客户登记失败: {}".format(str(e)))

    async def _extract_customer_info(self, user_input: str) -> dict:
        """从用户输入中提取客户信息"""
        # 使用 LLM 提取结构化信息
        extract_prompt = """请从以下文本中提取客户信息，返回 JSON 格式：

文本：{}

请提取以下字段（如果存在）：
- company_name: 企业名称
- contact_person: 联系人
- contact_phone: 联系电话
- address: 地址
- industry: 行业
- source: 来源
- notes: 备注

只返回 JSON 格式，不要其他内容。""".format(
            user_input
        )

        try:
            response = await llm_client.chat(
                messages=[{"role": "user", "content": extract_prompt}],
                temperature=0.1,
            )
            import json
            return json.loads(response.strip())
        except:
            return {}