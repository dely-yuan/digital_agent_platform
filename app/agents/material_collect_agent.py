"""
材料收集助理 Agent
支持工商材料、工商变更、著作权材料、其它材料收集
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.tools.material_tools import (
    get_material_template,
    check_material_status,
    register_material,
    generate_material_checklist,
)


class MaterialCollectAgent(BaseAgent):
    """材料收集助理，支持多种材料类型"""

    @property
    def agent_code(self) -> str:
        return "material_collect"

    @property
    def agent_name(self) -> str:
        return "材料收集助理"

    @property
    def description(self) -> str:
        return "收集工商注册材料、工商变更材料、著作权登记材料、其它材料"

    @property
    def category(self) -> str:
        return "项目管理"

    MATERIAL_TYPES = {
        "工商注册": "工商注册",
        "工商变更": "工商变更",
        "著作权登记": "著作权登记",
        "其它": "其它",
    }

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行材料收集操作"""
        try:
            # 获取材料类型
            material_type = context.biz_params.get("material_type") if context.biz_params else None
            if not material_type:
                material_type = self._detect_material_type(context.user_input)

            if material_type not in self.MATERIAL_TYPES:
                material_type = "其它"

            # 获取操作类型
            action = context.biz_params.get("action") if context.biz_params else None
            if not action:
                action = self._detect_action(context.user_input)

            if action == "check":
                return await self._handle_check(context, material_type)
            elif action == "register":
                return await self._handle_register(context, material_type)
            elif action == "checklist":
                return await self._handle_checklist(context, material_type)
            else:
                return await self._handle_checklist(context, material_type)

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "材料收集操作失败: {}".format(str(e)))

    async def _handle_checklist(self, context: AgentContext, material_type: str) -> AgentResponse:
        """生成材料清单"""
        checklist_result = await generate_material_checklist(material_type)

        return self._build_success_response(
            context,
            checklist_result["checklist"],
            data=checklist_result,
        )

    async def _handle_check(self, context: AgentContext, material_type: str) -> AgentResponse:
        """检查材料收集状态"""
        project_id = context.biz_params.get("project_id") if context.biz_params else None

        if not project_id:
            return self._build_error_response(
                context,
                "请提供项目ID",
            )

        status_result = await check_material_status(project_id, material_type)

        # 生成状态报告
        report_prompt = """请根据以下材料收集状态，生成一份清晰的状态报告：

材料状态：
{}

请包括：
1. 材料收集进度
2. 缺失材料列表
3. 下一步行动建议""".format(
            status_result
        )

        report_content = await llm_client.chat(
            messages=[{"role": "user", "content": report_prompt}],
            temperature=0.5,
        )

        return self._build_success_response(
            context,
            report_content,
            data=status_result,
        )

    async def _handle_register(self, context: AgentContext, material_type: str) -> AgentResponse:
        """登记已收集的材料"""
        project_id = context.biz_params.get("project_id") if context.biz_params else None
        material_name = context.biz_params.get("material_name") if context.biz_params else None
        file_path = context.biz_params.get("file_path") if context.biz_params else None

        if not project_id or not material_name:
            return self._build_error_response(
                context,
                "请提供项目ID和材料名称",
            )

        result = await register_material(project_id, material_name, file_path or "")

        if result["success"]:
            return self._build_success_response(
                context,
                """材料登记成功！

项目ID：{}
材料名称：{}
登记时间：{}""".format(project_id, material_name, result['register_time']),
                data=result,
            )
        else:
            return self._build_error_response(
                context,
                "材料登记失败",
            )

    def _detect_material_type(self, user_input: str) -> str:
        """检测材料类型"""
        if "工商注册" in user_input or "注册" in user_input:
            return "工商注册"
        elif "工商变更" in user_input or "变更" in user_input:
            return "工商变更"
        elif "著作权" in user_input or "软著" in user_input:
            return "著作权登记"
        else:
            return "其它"

    def _detect_action(self, user_input: str) -> str:
        """检测操作类型"""
        if "状态" in user_input or "检查" in user_input or "进度" in user_input:
            return "check"
        elif "登记" in user_input or "上传" in user_input:
            return "register"
        elif "清单" in user_input or "列表" in user_input:
            return "checklist"
        else:
            return "checklist"