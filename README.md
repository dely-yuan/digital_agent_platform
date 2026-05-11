# 数字岗 Agent 平台

一个基于 Python + FastAPI 的多 Agent 平台，支持多人使用、独立会话记忆、智能路由。

## 项目特点

- ✅ 27 个业务 Agent，覆盖企业查询、客户管理、合同管理、内容生成等场景
- ✅ 多人使用，记忆隔离（tenant_id + user_id + agent_code + session_id）
- ✅ 统一入口，智能路由（自动判断用户意图选择合适 Agent）
- ✅ MVP 可运行，工具层预留真实接口
- ✅ SQLite 数据库，方便后续替换 PostgreSQL

## 技术栈

- Python 3.11+
- FastAPI
- SQLAlchemy (async)
- SQLite / PostgreSQL
- OpenAI SDK（兼容 OpenAI API）
- Pydantic

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，配置 LLM API：

```env
LLM_API_KEY=your-api-key
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```

### 3. 启动服务

```bash
python -m app.main
```

或使用 uvicorn：

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 访问接口文档

打开浏览器访问：http://localhost:8000/docs

## API 接口说明

### 1. 健康检查

```bash
curl http://localhost:8000/health
```

响应：
```json
{
  "status": "healthy",
  "app_name": "digital_agent_platform",
  "version": "1.0.0",
  "database": "connected",
  "agents_count": 27
}
```

### 2. 获取 Agent 列表

```bash
curl http://localhost:8000/agents
```

响应：
```json
{
  "total": 27,
  "agents": [
    {
      "agent_code": "enterprise_query",
      "agent_name": "企业查询助理",
      "description": "查询企业信息、分析企业风险...",
      "category": "企业服务"
    },
    ...
  ]
}
```

### 3. 统一聊天接口

**企业查询助理调用示例：**

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "tenant_001",
    "user_id": "user_001",
    "agent_code": "enterprise_query",
    "session_id": null,
    "user_input": "帮我查一下北京智有米科技有限公司",
    "biz_params": {
      "company_name": "北京智有米科技有限公司"
    },
    "source": "web"
  }'
```

响应：
```json
{
  "tenant_id": "tenant_001",
  "user_id": "user_001",
  "session_id": "uuid-xxx",
  "agent_code": "enterprise_query",
  "agent_name": "企业查询助理",
  "content": "企业分析报告...",
  "data": {
    "enterprise_info": {...},
    "risk_analysis": {...},
    "sales_suggestions": {...}
  },
  "success": true,
  "error": null
}
```

**合同生成助理调用示例：**

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "tenant_001",
    "user_id": "user_001",
    "agent_code": "contract",
    "session_id": null,
    "user_input": "帮我生成一份服务合同",
    "biz_params": {
      "action": "generate",
      "contract_type": "服务合同",
      "party_a": {
        "name": "北京科技有限公司",
        "address": "北京市朝阳区xxx",
        "contact": "张经理",
        "phone": "13800138000"
      },
      "party_b": {
        "name": "XX咨询有限公司",
        "address": "北京市海淀区xxx",
        "contact": "李经理",
        "phone": "13900139000"
      },
      "service_content": "高新技术企业认定咨询服务",
      "amount": 50000,
      "payment_terms": ["签约付30%", "验收付60%", "质保期满付10%"]
    },
    "source": "web"
  }'
```

**销售对练助理调用示例：**

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "tenant_001",
    "user_id": "user_001",
    "agent_code": "sales_training",
    "session_id": null,
    "user_input": "我想练习销售话术",
    "biz_params": {
      "scenario": "高新技术企业认定",
      "customer_type": "科技企业老板",
      "difficulty": "中等",
      "round_count": 0
    },
    "source": "web"
  }'
```

后续轮次继续发送用户作为销售的回复：

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "tenant_001",
    "user_id": "user_001",
    "agent_code": "sales_training",
    "session_id": "之前返回的session_id",
    "user_input": "您好，我是XX咨询公司的销售顾问，我们专门为企业提供高企认定服务...",
    "biz_params": {
      "round_count": 1
    },
    "source": "web"
  }'
```

达到20轮后会自动评分。

### 4. 查询用户会话列表

```bash
curl "http://localhost:8000/users/user_001/sessions?tenant_id=tenant_001&agent_code=enterprise_query"
```

响应：
```json
{
  "total": 5,
  "sessions": [
    {
      "session_id": "uuid-xxx",
      "agent_code": "enterprise_query",
      "agent_name": "企业查询助理",
      "title": "帮我查一下北京智有米科技有限公司",
      "status": "active",
      "created_at": "2024-06-15T10:30:00",
      "updated_at": "2024-06-15T10:35:00"
    },
    ...
  ]
}
```

### 5. 查询会话消息列表

```bash
curl "http://localhost:8000/sessions/uuid-xxx/messages?tenant_id=tenant_001&user_id=user_001"
```

响应：
```json
{
  "total": 4,
  "messages": [
    {
      "id": 1,
      "role": "user",
      "content": "帮我查一下北京智有米科技有限公司",
      "created_at": "2024-06-15T10:30:00"
    },
    {
      "id": 2,
      "role": "assistant",
      "content": "企业分析报告...",
      "created_at": "2024-06-15T10:30:05"
    },
    ...
  ]
}
```

## 如何新增一个 Agent

### 步骤 1：创建 Agent 类

在 `app/agents/` 目录下创建新的 Agent 文件，例如 `my_agent.py`：

```python
from app.core.agent_base import BaseAgent
from app.core.context import AgentContext
from app.core.response import AgentResponse
from app.core.llm_client import llm_client


class MyAgent(BaseAgent):
    """我的新 Agent"""

    @property
    def agent_code(self) -> str:
        return "my_agent"

    @property
    def agent_name(self) -> str:
        return "我的助理"

    @property
    def description(self) -> str:
        return "我的助理的功能描述"

    @property
    def category(self) -> str:
        return "自定义"

    async def run(self, context: AgentContext) -> AgentResponse:
        """执行 Agent 任务"""
        try:
            # 处理逻辑
            result = await llm_client.chat(
                messages=[{"role": "user", "content": context.user_input}],
            )
            return self._build_success_response(context, result)
        except Exception as e:
            return self._build_error_response(context, f"处理失败: {str(e)}")
```

### 步骤 2：注册 Agent

在 `app/agents/__init__.py` 中导入并注册：

```python
from app.agents.my_agent import MyAgent

def register_all_agents():
    # ... 其他 Agent 注册
    register_agent(MyAgent())
```

### 步骤 3：添加工具函数（可选）

如果需要外部接口，在 `app/tools/` 目录下创建对应的工具文件。

## Agent 列表

| 序号 | Agent 代码 | Agent 名称 | 分类 |
|------|-----------|-----------|------|
| 1 | enterprise_query | 企业查询助理 | 企业服务 |
| 2 | product_knowledge | 产品知识助理 | 知识服务 |
| 3 | ppt_generator | PPT生成助理 | 内容生成 |
| 4 | video_generator | 视频生成助理 | 内容生成 |
| 5 | lost_customer_analysis | 未成交客户分析助理 | 客户管理 |
| 6 | old_customer_mining | 老客户挖掘助理 | 客户管理 |
| 7 | performance_analysis | 业务人员绩效分析助理 | 绩效管理 |
| 8 | summary | 总结助理（周/月/季/半年） | 报告管理 |
| 9 | progress | 进度助理（查询/登记） | 项目管理 |
| 10 | customer_register | 客户登记助理 | 客户管理 |
| 11 | payment_analysis | 回款分析助理 | 财务管理 |
| 12 | contract | 合同助理（审查/查询/生成） | 合同管理 |
| 13 | material_collect | 材料收集助理（工商/著作权等） | 项目管理 |
| 14 | content_generator | 内容生成助理（口播/知识库） | 内容生成 |
| 15 | meeting_summary | 会议内容总结助理 | 办公辅助 |
| 16 | daily_report | 日报助理 | 报告管理 |
| 17 | sales_training | 销售对练助理 | 培训辅助 |

## 数据库切换到 PostgreSQL

修改 `.env` 文件：

```env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/dbname
```

同时安装 PostgreSQL 驱动：

```bash
pip install asyncpg
```

## 项目结构

```
digital_agent_platform/
├── app/
│   ├── main.py                 # FastAPI 主入口
│   ├── config.py               # 配置管理
│   ├── core/
│   │   ├── agent_base.py       # Agent 基类
│   │   ├── agent_registry.py   # Agent 注册中心
│   │   ├── agent_router.py     # Agent 路由器
│   │   ├── context.py          # Agent 上下文
│   │   ├── llm_client.py       # LLM 客户端
│   │   ├── memory.py           # 记忆管理器
│   │   └ response.py           # 统一响应格式
│   ├── agents/                 # 17+ Agent 实现
│   ├── tools/                  # 工具层（预留接口）
│   ├── schemas/                # Pydantic schemas
│   └── storage/
│       ├── db.py               # 数据库连接
│       └ models.py             # 数据模型
├── requirements.txt
├── README.md
└── .env.example
```

## 常见问题

### Q: LLM 调用失败怎么办？

检查 `.env` 配置：
- LLM_API_KEY 是否正确
- LLM_BASE_URL 是否可访问
- 模型名称是否正确

### Q: 如何调试 Agent？

启动时添加 `--reload` 参数，代码修改后自动重启：
```bash
uvicorn app.main:app --reload
```

### Q: 数据库表在哪里？

SQLite 数据库文件在 `data/agent_platform.db`

### Q: 如何扩展工具层？

在 `app/tools/` 目录下创建对应的工具文件，实现真实接口调用。

## License

MIT