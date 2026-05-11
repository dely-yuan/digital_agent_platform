"""
日报助理 Agent
生成个人日报、销售日报、项目日报
"""
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client
from app.tools.report_tools import generate_weekly_summary


class DailyReportAgent(BaseAgent):
    """日报助理"""

    @property
    def agent_code(self) -> str:
        return "daily_report"

    @property
    def agent_name(self) -> str:
        return "日报助理"

    @property
    def description(self) -> str:
        return "生成个人日报、销售日报、项目日报"

    @property
    def category(self) -> str:
        return "报告管理"

    REPORT_TYPES = {
        "personal": "个人日报",
        "sales": "销售日报",
        "project": "项目日报",
    }

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行日报生成"""
        try:
            # 获取日报类型
            report_type = context.biz_params.get("report_type") if context.biz_params else None
            if not report_type:
                report_type = self._detect_report_type(context.user_input)

            if report_type not in self.REPORT_TYPES:
                report_type = "personal"

            type_name = self.REPORT_TYPES[report_type]

            # 获取日报内容（如果有用户提供）
            user_content = context.biz_params.get("content") if context.biz_params else None

            if user_content:
                # 根据用户提供的内容生成日报
                return await self._generate_from_content(context, type_name, user_content)
            else:
                # 根系统数据生成日报
                return await self._generate_from_data(context, type_name)

        except Exception as e:
            return self._build_error_response(
                context,
                f"日报生成失败: {str(e)}",
            )

    async def _generate_from_content(self, context: AgentContext, type_name: str, user_content: str) -> AgentResponse:
        """根据用户提供的内容生成日报"""
        format_prompt = f"""请根据以下内容，生成一份格式化的{type_name}：

用户内容：{user_content}

请包括：
1. 今日工作概述
2. 完成事项
3. 进行中的工作
4. 遇到的问题
5. 明日计划

请用清晰的格式输出。"""

        formatted_content = await llm_client.chat(
            messages=[{"role": "user", "content": format_prompt}],
            temperature=0.5,
        )

        return self._build_success_response(
            context,
            formatted_content,
            data={"report_type": type_name, "user_content": user_content},
        )

    async def _generate_from_data(self, context: AgentContext, type_name: str) -> AgentResponse:
        """根据系统数据生成日报"""
        # MVP: 使用周总结的部分数据作为日报基础
        user_id = context.user_id

        # 生成日报提示
        generate_prompt = f"""请为用户生成一份{type_name}模板，用户ID：{user_id}

请包括：
1. 今日工作概述（模板）
2. 重点项目进展
3. 客户跟进情况
4. 问题与支持需求
5. 明日工作计划

由于这是模板，请提示用户补充具体内容。"""

        template_content = await llm_client.chat(
            messages=[{"role": "user", "content": generate_prompt}],
            temperature=0.5,
        )

        return self._build_success_response(
            context,
            template_content + "\n\n---\n请补充今日具体工作内容后提交。",
            data={"report_type": type_name, "is_template": True},
        )

    def _detect_report_type(self, user_input: str) -> str:
        """检测日报类型"""
        if "销售" in user_input:
            return "sales"
        elif "项目" in user_input:
            return "project"
        else:
            return "personal"