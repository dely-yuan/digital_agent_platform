"""
产品知识助理 Agent
用于查询产品知识、解答产品问题
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.product_tools import search_product_knowledge, get_product_detail


class ProductKnowledgeAgent(BaseAgent):
    """产品知识助理"""

    @property
    def agent_code(self) -> str:
        return "product_knowledge"

    @property
    def agent_name(self) -> str:
        return "产品知识助理"

    @property
    def description(self) -> str:
        return "基于产品知识库解答产品相关问题，提供产品介绍、价格、流程等信息"

    @property
    def category(self) -> str:
        return "知识服务"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行产品知识查询"""
        try:
            # 获取查询关键词
            query = context.biz_params.get("query") if context.biz_params else None
            if not query:
                query = context.user_input

            # 搜索产品知识
            knowledge_result = await search_product_knowledge(query)

            # 生成回答
            if knowledge_result["results"]:
                answer_prompt = """请根据以下产品知识，回答用户的问题：{}

产品知识：
{}

请用专业、准确的语言回答，如果涉及价格和流程，请明确说明。
如果用户问的是具体某个产品，请详细介绍该产品。""".format(
                    query, knowledge_result['results']
                )

                answer = await llm_client.chat(
                    messages=[{"role": "user", "content": answer_prompt}],
                    temperature=0.5,
                )
            else:
                answer = "抱歉，我没有找到相关的产品知识。请尝试使用更具体的关键词查询，或联系产品部门获取帮助。"

            return self._build_success_response(
                context,
                answer,
                data=knowledge_result,
            )

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "产品知识查询失败: {}".format(str(e)))