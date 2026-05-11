"""
Agent 模块初始化
导入所有 Agent 并注册到全局注册中心
"""
from app.core.agent_registry import register_agent

# 导入所有 Agent
from app.agents.enterprise_query_agent import EnterpriseQueryAgent
from app.agents.product_knowledge_agent import ProductKnowledgeAgent
from app.agents.ppt_agent import PPTAgent
from app.agents.video_agent import VideoAgent
from app.agents.lost_customer_agent import LostCustomerAgent
from app.agents.old_customer_agent import OldCustomerAgent
from app.agents.performance_agent import PerformanceAgent
from app.agents.summary_agent import SummaryAgent
from app.agents.progress_agent import ProgressAgent
from app.agents.customer_register_agent import CustomerRegisterAgent
from app.agents.payment_agent import PaymentAgent
from app.agents.contract_agent import ContractAgent
from app.agents.material_collect_agent import MaterialCollectAgent
from app.agents.content_agent import ContentAgent
from app.agents.meeting_agent import MeetingAgent
from app.agents.daily_report_agent import DailyReportAgent
from app.agents.sales_training_agent import SalesTrainingAgent


# 创建并注册所有 Agent
def register_all_agents():
    """注册所有 Agent"""
    register_agent(EnterpriseQueryAgent())
    register_agent(ProductKnowledgeAgent())
    register_agent(PPTAgent())
    register_agent(VideoAgent())
    register_agent(LostCustomerAgent())
    register_agent(OldCustomerAgent())
    register_agent(PerformanceAgent())
    register_agent(SummaryAgent())  # 支持多种总结类型
    register_agent(ProgressAgent())  # 支持查询和登记
    register_agent(CustomerRegisterAgent())
    register_agent(PaymentAgent())
    register_agent(ContractAgent())  # 支持审查、查询、生成
    register_agent(MaterialCollectAgent())  # 支持多种材料类型
    register_agent(ContentAgent())  # 支持口播内容生成
    register_agent(MeetingAgent())
    register_agent(DailyReportAgent())
    register_agent(SalesTrainingAgent())