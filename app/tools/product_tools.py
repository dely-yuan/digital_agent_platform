"""
产品知识工具
MVP 版本：模拟实现，预留知识库接口
"""
from typing import Optional, List, Dict


# 模拟产品知识库
PRODUCT_KNOWLEDGE = {
    "知识产权服务": {
        "description": "提供商标注册、专利申请、软著登记等知识产权服务",
        "products": [
            {
                "name": "商标注册",
                "price": "800-1500元/件",
                "duration": "6-12个月",
                "features": ["商标查询", "申请文件准备", "跟进审查进度", "异议答辩"],
            },
            {
                "name": "专利申请",
                "price": "3000-8000元/件",
                "duration": "发明2-3年，实用新型6-12个月",
                "features": ["技术交底书撰写", "专利检索", "申请文件准备", "审查意见答复"],
            },
            {
                "name": "软件著作权登记",
                "price": "500-1000元/件",
                "duration": "1-2个月",
                "features": ["材料准备", "申请提交", "证书领取"],
            },
        ],
    },
    "企业资质认定": {
        "description": "帮助企业申请各类资质认定，享受政策优惠",
        "products": [
            {
                "name": "高新技术企业认定",
                "price": "30000-50000元",
                "duration": "6-12个月",
                "features": ["条件评估", "材料准备", "申报辅导", "后续维护"],
            },
            {
                "name": "专精特新企业认定",
                "price": "20000-40000元",
                "duration": "3-6个月",
                "features": ["申报规划", "材料撰写", "答辩辅导"],
            },
        ],
    },
    "财税服务": {
        "description": "提供代理记账、税务筹划、审计等财税服务",
        "products": [
            {
                "name": "代理记账",
                "price": "200-500元/月",
                "duration": "长期服务",
                "features": ["日常记账", "纳税申报", "财务报表", "税务咨询"],
            },
            {
                "name": "税务筹划",
                "price": "面议",
                "duration": "项目制",
                "features": ["税务诊断", "筹划方案", "实施辅导"],
            },
        ],
    },
}


async def search_product_knowledge(query: str) -> dict:
    """
    搜索产品知识

    Args:
        query: 查询关键词

    Returns:
        匹配的产品知识
    """
    # MVP: 简单关键词匹配
    results = []

    for category, data in PRODUCT_KNOWLEDGE.items():
        if query.lower() in category.lower() or any(
            query.lower() in p["name"].lower() for p in data["products"]
        ):
            results.append(
                {
                    "category": category,
                    "description": data["description"],
                    "products": data["products"],
                }
            )

    if not results:
        # 返回所有分类
        for category, data in PRODUCT_KNOWLEDGE.items():
            results.append(
                {
                    "category": category,
                    "description": data["description"],
                    "products": data["products"],
                }
            )

    return {
        "query": query,
        "results": results,
        "total": len(results),
    }


async def get_product_detail(product_name: str) -> Optional[dict]:
    """
    获取产品详情

    Args:
        product_name: 产品名称

    Returns:
        产品详情
    """
    for category, data in PRODUCT_KNOWLEDGE.items():
        for product in data["products"]:
            if product_name.lower() in product["name"].lower():
                return {
                    "category": category,
                    **product,
                }
    return None


async def get_category_list() -> List[Dict]:
    """
    获取产品分类列表

    Returns:
        分类列表
    """
    return [
        {
            "category": category,
            "description": data["description"],
            "product_count": len(data["products"]),
        }
        for category, data in PRODUCT_KNOWLEDGE.items()
    ]