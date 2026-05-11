"""
销售对练助理 Agent
Bot扮演客户，用户扮演销售，支持多轮对话和自动评分
"""
import json
from typing import Optional
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client, LLMError
from app.storage.models import SalesTrainingRecord
from sqlalchemy import select


class SalesTrainingAgent(BaseAgent):
    """销售对练助理"""

    @property
    def agent_code(self) -> str:
        return "sales_training"

    @property
    def agent_name(self) -> str:
        return "销售对练助理"

    @property
    def description(self) -> str:
        return "Bot扮演客户与用户进行销售对练，支持多轮对话，20轮后自动评分"

    @property
    def category(self) -> str:
        return "培训辅助"

    # 评分维度
    SCORING_DIMENSIONS = [
        ("need_discovery", "需求挖掘"),
        ("product_expression", "产品表达"),
        ("objection_handling", "异议处理"),
        ("closing_progress", "成交推进"),
        ("professionalism", "专业度"),
    ]

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行销售对练"""
        try:
            # 获取当前轮数
            current_round = context.biz_params.get("round_count", 0) if context.biz_params else 0

            # 从历史中获取上一轮信息
            history = context.history or []

            if not history:
                # 第一轮：初始化场景
                return await self._start_training(context)

            # 检查是否达到20轮
            if current_round >= 20:
                return await self._evaluate_training(context, history)

            # 继续对练
            return await self._continue_training(context, history, current_round)

        except LLMError as e:
            return self._build_error_response(context, "LLM 调用失败: {}".format(str(e)))
        except Exception as e:
            return self._build_error_response(context, "销售对练失败: {}".format(str(e)))

    async def _start_training(self, context: AgentContext) -> AgentResponse:
        """开始销售对练"""
        # 获取训练场景
        scenario = context.biz_params.get("scenario", "高新技术企业认定") if context.biz_params else "高新技术企业认定"
        customer_type = context.biz_params.get("customer_type", "科技企业老板") if context.biz_params else "科技企业老板"
        difficulty = context.biz_params.get("difficulty", "中等") if context.biz_params else "中等"

        # 初始化客户角色
        init_prompt = """你是一位{}，正在接受一位销售人员的推销。
推销的产品/服务是：{}
难度级别：{}

你需要：
1. 表现出真实的客户反应和疑问
2. 提出合理的异议和顾虑
3. 不要轻易答应，也不要完全拒绝
4. 给销售人员锻炼的机会

请开始对话，首先说出你作为客户的开场白（例如：你好，有什么事吗？或者表现得稍微不耐烦）。
只输出你的开场白，不要输出其他内容。""".format(
            customer_type, scenario, difficulty
        )

        customer_response = await llm_client.chat(
            messages=[{"role": "user", "content": init_prompt}],
            temperature=0.8,
        )

        return self._build_success_response(
            context,
            """【销售对练开始】

场景：{}
客户类型：{}
难度：{}
当前轮数：1/20

---

客户：{}

---

提示：作为销售人员，请开始你的开场介绍。""".format(
                scenario, customer_type, difficulty, customer_response
            ),
            data={
                "scenario": scenario,
                "customer_type": customer_type,
                "difficulty": difficulty,
                "round_count": 1,
                "customer_response": customer_response,
            },
        )

    async def _continue_training(self, context: AgentContext, history: list, current_round: int) -> AgentResponse:
        """继续销售对练"""
        # 构建对话历史
        messages = []
        for msg in history[-10:]:  # 取最近10条
            if msg["role"] == "user":
                messages.append({"role": "assistant", "content": "销售：{}".format(msg['content'])})
            else:
                messages.append({"role": "user", "content": "客户：{}".format(msg['content'])})

        # 添加用户最新的输入作为销售的话
        user_input = context.user_input
        messages.append({"role": "assistant", "content": "销售：{}".format(user_input)})

        # 让模型扮演客户回应
        continue_prompt = """你是客户，正在与一位销售人员进行对话。
当前是第{}轮对话（共20轮）。

你需要：
1. 根据销售人员的话做出真实的客户反应
2. 可以提出疑问、异议、顾虑
3. 如果销售人员表现得好，可以逐渐表现出兴趣
4. 如果销售人员表现不好，可以表现出不耐烦

请回应销售人员的话，只输出你的回应内容。""".format(
            current_round + 1
        )

        messages.insert(0, {"role": "system", "content": continue_prompt})

        customer_response = await llm_client.chat(
            messages=messages,
            temperature=0.8,
        )

        # 检查下一轮是否达到20轮
        next_round = current_round + 1
        if next_round >= 20:
            hint = "\n\n---\n⚠️ 已达到20轮，下一轮将进行评分总结。"
        else:
            hint = ""

        return self._build_success_response(
            context,
            """【第{}/20轮】

---

客户：{}

---{}

请继续作为销售人员回应客户。""".format(
                next_round, customer_response, hint
            ),
            data={
                "round_count": next_round,
                "customer_response": customer_response,
            },
        )

    async def _evaluate_training(self, context: AgentContext, history: list) -> AgentResponse:
        """评估销售对练结果"""
        # 构建完整对话内容
        conversation = "\n".join([
            "{}：{}".format(
                msg['role'] == 'user' and '销售' or '客户',
                msg['content']
            )
            for msg in history
        ])

        # 评分提示
        evaluate_prompt = """请对以下销售对话进行评分评估：

对话内容：
{}

请从以下5个维度评分（每个维度0-20分）：

1. 需求挖掘（need_discovery）
   - 是否成功挖掘客户需求
   - 是否了解客户痛点

2. 产品表达（product_expression）
   - 产品介绍是否清晰
   - 是否突出产品优势

3. 异议处理（objection_handling）
   - 是否妥善处理客户异议
   - 是否有效化解顾虑

4. 成交推进（closing_progress）
   - 是否引导客户走向成交
   - 是否把握成交时机

5. 专业度（professionalism）
   - 沟通是否专业礼貌
   - 是否展现专业素养

请返回JSON格式：
{
  "need_discovery": 分数,
  "product_expression": 分数,
  "objection_handling": 分数,
  "closing_progress": 分数,
  "professionalism": 分数,
  "total_score": 总分,
  "feedback": "综合评价和改进建议"
}

只返回JSON，不要其他内容。""".format(
            conversation
        )

        evaluation_result = await llm_client.chat(
            messages=[{"role": "user", "content": evaluate_prompt}],
            temperature=0.3,
        )

        # 解析评分结果
        try:
            # 提取JSON
            json_str = evaluation_result.strip()
            if "```json" in json_str:
                json_str = json_str.split("```json")[1].split("```")[0]
            elif "```" in json_str:
                json_str = json_str.split("```")[1].split("```")[0]

            scores = json.loads(json_str.strip())
        except:
            # 解析失败，使用默认分数
            scores = {
                "need_discovery": 10,
                "product_expression": 10,
                "objection_handling": 10,
                "closing_progress": 10,
                "professionalism": 10,
                "total_score": 50,
                "feedback": "评分解析失败，请重新请求评分。",
            }

        # 格式化评分报告
        report = """【销售对练评分报告】

总分：{}/100

---

各维度评分：

1. 需求挖掘：{}/20
2. 产品表达：{}/20
3. 异议处理：{}/20
4. 成交推进：{}/20
5. 专业度：{}/20

---

综合评价：

{}""".format(
            scores.get('total_score', 0),
            scores.get('need_discovery', 0),
            scores.get('product_expression', 0),
            scores.get('objection_handling', 0),
            scores.get('closing_progress', 0),
            scores.get('professionalism', 0),
            scores.get('feedback', '无')
        )

        return self._build_success_response(
            context,
            report,
            data={
                "scores": scores,
                "conversation_length": len(history),
                "evaluation_complete": True,
            },
        )