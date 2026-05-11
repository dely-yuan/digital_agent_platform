"""
客户相关工具
MVP 版本：模拟实现
"""
from typing import Optional
from datetime import datetime, timedelta
import random


async def get_lost_customer_records(customer_id: str) -> dict:
    """
    获取未成交客户记录

    Args:
        customer_id: 客户ID

    Returns:
        未成交客户记录
    """
    # MVP: 模拟数据
    return {
        "customer_id": customer_id,
        "customer_name": "北京科技有限公司",
        "contact_person": "张经理",
        "contact_phone": "138****1234",
        "source": "线上咨询",
        "first_contact": "2024-01-15",
        "last_contact": "2024-03-20",
        "contact_count": 5,
        "interested_products": ["高新技术企业认定", "商标注册"],
        "quoted_price": "35000元",
        "loss_reason": "价格敏感",
        "competitor": "XX代理公司",
        "competitor_price": "28000元",
        "follow_up_records": [
            {"date": "2024-01-15", "content": "首次接触，客户表示有高新认定需求"},
            {"date": "2024-01-22", "content": "发送资质评估报告和报价方案"},
            {"date": "2024-02-05", "content": "电话跟进，客户表示在考虑价格"},
            {"date": "2024-02-20", "content": "微信沟通，客户提供了一些材料"},
            {"date": "2024-03-20", "content": "客户表示已选择其他服务商"},
        ],
    }


async def analyze_lost_customer(customer_id: str) -> dict:
    """
    分析未成交客户

    Args:
        customer_id: 客户ID

    Returns:
        分析结果
    """
    return {
        "customer_id": customer_id,
        "loss_analysis": {
            "primary_reason": "价格因素",
            "secondary_reasons": ["竞品低价竞争", "服务响应不够及时"],
            "customer_concerns": [
                "预算有限",
                "对服务质量存疑",
                "在比较多家服务商",
            ],
        },
        "recovery_suggestions": [
            {
                "priority": "高",
                "action": "价格谈判",
                "detail": "可考虑提供分期付款或适当优惠，强调服务质量和后续保障",
            },
            {
                "priority": "中",
                "action": "差异化服务",
                "detail": "提供免费的企业风险诊断报告，展示专业能力",
            },
            {
                "priority": "中",
                "action": "定期回访",
                "detail": "3个月后主动联系，了解竞品服务情况，争取转单机会",
            },
        ],
        "success_probability": "30%",
        "key_notes": [
            "客户对产品有真实需求",
            "价格是主要决策因素",
            "建议保持联系，等待时机",
        ],
    }


async def get_old_customer_records(customer_id: str) -> dict:
    """
    获取老客户记录

    Args:
        customer_id: 客户ID

    Returns:
        老客户记录
    """
    return {
        "customer_id": customer_id,
        "customer_name": "上海科技有限公司",
        "contact_person": "李总",
        "contact_phone": "139****5678",
        "cooperation_history": [
            {
                "product": "商标注册",
                "date": "2022-05-10",
                "amount": 3000,
                "status": "已完成",
            },
            {
                "product": "软件著作权登记",
                "date": "2023-02-20",
                "amount": 2000,
                "status": "已完成",
            },
            {
                "product": "高新技术企业认定",
                "date": "2023-08-15",
                "amount": 40000,
                "status": "已完成",
            },
        ],
        "total_amount": 45000,
        "last_contact": "2024-01-10",
        "satisfaction": "高",
    }


async def analyze_old_customer_opportunities(customer_id: str) -> dict:
    """
    分析老客户挖掘机会

    Args:
        customer_id: 客户ID

    Returns:
        挖掘机会分析
    """
    return {
        "customer_id": customer_id,
        "opportunities": [
            {
                "type": "复购",
                "product": "商标注册",
                "possibility": "高",
                "reason": "企业业务扩展，可能需要注册新商标",
                "suggested_action": "主动联系了解新业务发展情况",
            },
            {
                "type": "增购",
                "product": "专利申请",
                "possibility": "中",
                "reason": "高企认定已通过，可能有技术成果需要专利保护",
                "suggested_action": "提供专利申请咨询服务",
            },
            {
                "type": "交叉销售",
                "product": "代理记账",
                "possibility": "中",
                "reason": "企业财税需求，且已有合作基础",
                "suggested_action": "推荐财税服务套餐",
            },
            {
                "type": "续费",
                "product": "高企认定维护",
                "possibility": "高",
                "reason": "高企资质需要年审和维护",
                "suggested_action": "提前3个月联系续费事宜",
            },
        ],
        "contact_suggestions": [
            "最近一次联系已过去3个月，建议主动回访",
            "可发送行业政策更新，保持联系",
            "邀请参加线下沙龙活动",
        ],
        "expected_value": "20000-50000元",
    }