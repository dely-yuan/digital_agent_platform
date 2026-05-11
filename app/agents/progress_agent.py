"""
进度查询/登记助理 Agent
支持项目进度查询和登记
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.progress_tools import query_progress, register_progress, query_customer_progress


class ProgressAgent(BaseAgent):
    """进度助理，支持查询和登记"""

    @property
    def agent_code(self) -> str:
        return "progress"

    @property
    def agent_name(self) -> str:
        return "进度助理"

    @property
    def description(self) -> str:
        return "查询项目进度、登记项目进度、查询客户项目进度"

    @property
    def category(self) -> str:
        return "项目管理"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行进度操作"""
        try:
            # 判断操作类型
            action = context.biz_params.get("action") if context.biz_params else None
            if not action:
                action = self._detect_action(context.user_input)

            if action == "query":
                return await self._handle_query(context)
            elif action == "register":
                return await self._handle_register(context)
            else:
                # 默认查询
                return await self._handle_query(context)

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "进度操作失败: {}".format(str(e)))

    async def _handle_query(self, context: AgentContext) -> AgentResponse:
        """处理进度查询"""
        # 获取项目ID或客户ID
        project_id = context.biz_params.get("project_id") if context.biz_params else None
        customer_id = context.biz_params.get("customer_id") if context.biz_params else None

        if customer_id:
            # 查询客户所有项目进度
            progress_data = await query_customer_progress(customer_id)
        elif project_id:
            # 查询单个项目进度
            progress_data = await query_progress(project_id)
        else:
            return self._build_error_response(
                context,
                "请提供项目ID或客户ID",
            )

        # 生成进度报告
        report_prompt = """请根据以下进度数据，生成一份清晰的进度报告：

进度数据：
{}

请包括：
1. 项目/客户基本信息
2. 当前进度状态
3. 各阶段完成情况
4. 下一步行动建议""".format(
            progress_data
        )

        report_content = await llm_client.chat(
            messages=[{"role": "user", "content": report_prompt}],
            temperature=0.5,
        )

        return self._build_success_response(
            context,
            report_content,
            data=progress_data,
        )

    async def _handle_register(self, context: AgentContext) -> AgentResponse:
        """处理进度登记"""
        project_id = context.biz_params.get("project_id") if context.biz_params else None
        stage = context.biz_params.get("stage") if context.biz_params else None
        status = context.biz_params.get("status", "进行中") if context.biz_params else "进行中"
        progress = context.biz_params.get("progress", 0) if context.biz_params else 0
        notes = context.biz_params.get("notes") if context.biz_params else None

        if not project_id:
            return self._build_error_response(
                context,
                "请提供项目ID",
            )

        # 登记进度
        result = await register_progress(project_id, stage, status, progress, notes)

        # 生成确认消息
        if result["success"]:
            content = """进度登记成功！

项目ID：{}
阶段：{}
状态：{}
进度：{}%
备注：{}
登记时间：{}""".format(
                project_id, stage, status, progress, notes or '无', result['register_time']
            )
        else:
            content = "进度登记失败，请检查输入信息"

        return self._build_success_response(
            context,
            content,
            data=result,
        )

    def _detect_action(self, user_input: str) -> str:
        """检测操作类型"""
        if "登记" in user_input or "更新" in user_input or "录入" in user_input:
            return "register"
        else:
            return "query"