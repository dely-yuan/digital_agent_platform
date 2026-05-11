"""
企业查询工具
MVP 版本：模拟实现，预留真实接口
"""
from typing import Optional


async def query_enterprise_info(company_name: str) -> dict:
    """
    查询企业信息

    Args:
        company_name: 企业名称

    Returns:
        企业信息字典
    """
    # MVP: 模拟返回企业信息
    # TODO: 对接真实的企业查询 API
    return {
        "company_name": company_name,
        "credit_code": "模拟统一社会信用代码: {}".format(hash(company_name) % 10000000000),
        "legal_person": "张三",
        "registered_capital": "1000万元人民币",
        "establish_date": "2020-01-01",
        "business_status": "存续",
        "business_scope": "技术开发、技术咨询、技术服务",
        "registered_address": "北京市朝阳区xxx路xxx号",
        "risk_level": "低风险",
        "shareholders": [
            {"name": "张三", "ratio": "60%"},
            {"name": "李四", "ratio": "40%"},
        ],
    }


async def analyze_enterprise_risk(company_name: str) -> dict:
    """
    分析企业风险

    Args:
        company_name: 企业名称

    Returns:
        风险分析结果
    """
    # MVP: 模拟风险分析
    return {
        "company_name": company_name,
        "risk_level": "低风险",
        "risk_items": [
            {"type": "经营异常", "count": 0, "detail": "无经营异常记录"},
            {"type": "行政处罚", "count": 0, "detail": "无行政处罚记录"},
            {"type": "司法风险", "count": 1, "detail": "有1条司法协助记录，金额较小"},
            {"type": "欠税信息", "count": 0, "detail": "无欠税信息"},
        ],
        "suggestions": [
            "企业整体经营状况良好，风险较低",
            "建议关注司法协助记录的具体情况",
            "可作为优质潜在客户进行跟进",
        ],
    }


async def get_sales_suggestions(company_name: str) -> dict:
    """
    获取销售切入建议

    Args:
        company_name: 企业名称

    Returns:
        销售建议
    """
    # MVP: 模拟销售建议
    return {
        "company_name": company_name,
        "industry": "科技服务",
        "potential_needs": [
            "知识产权保护（商标、专利、软著）",
            "企业资质认定",
            "财税合规服务",
        ],
        "key_contacts": [
            {"role": "法定代表人", "name": "张三", "suggestion": "直接对接决策层"},
            {"role": "财务负责人", "name": "李四", "suggestion": "关注财税合规需求"},
        ],
        "approach_strategy": [
            "先通过知识产权服务切入，建立合作关系",
            "后续可拓展到资质认定、财税服务等领域",
            "建议提供免费的企业风险诊断作为初次接触点",
        ],
    }