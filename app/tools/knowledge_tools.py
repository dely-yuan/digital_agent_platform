"""
知识库工具
MVP 版本：模拟实现
"""
from typing import Optional, List, Dict


# 模拟知识库
KNOWLEDGE_BASE = []


async def convert_to_knowledge_entry(
    product_name: str,
    product_description: str,
    features: List[str],
    pricing: Optional[str] = None,
    duration: Optional[str] = None,
) -> dict:
    """
    将产品说明转换为知识库条目

    Args:
        product_name: 产品名称
        product_description: 产品描述
        features: 特性列表
        pricing: 价格
        duration: 时长

    Returns:
        知识库条目
    """
    entry = {
        "id": "KB-{:04d}".format(len(KNOWLEDGE_BASE) + 1),
        "product_name": product_name,
        "category": "产品知识",
        "description": product_description,
        "features": features,
        "pricing": pricing,
        "duration": duration,
        "keywords": _extract_keywords(product_name, product_description),
        "related_questions": _generate_questions(product_name, features),
        "created_at": "2024-06-15",
        "status": "待审核",
    }

    # MVP: 添加到模拟知识库
    KNOWLEDGE_BASE.append(entry)

    return entry


def _extract_keywords(name: str, description: str) -> List[str]:
    """提取关键词"""
    keywords = []
    # 简单关键词提取
    keywords.append(name)
    keywords.extend(name.split())
    keywords.extend(description.split()[:5])
    return keywords


def _generate_questions(product_name: str, features: List[str]) -> List[str]:
    """生成相关问题"""
    questions = [
        "{}是什么？".format(product_name),
        "{}有什么特点？".format(product_name),
        "{}的流程是怎样的？".format(product_name),
        "{}需要什么材料？".format(product_name),
        "{}的费用是多少？".format(product_name),
    ]
    return questions


async def search_knowledge(query: str) -> dict:
    """
    搜索知识库

    Args:
        query: 查询内容

    Returns:
        搜索结果
    """
    # MVP: 简单匹配
    results = []
    for entry in KNOWLEDGE_BASE:
        if query.lower() in entry["product_name"].lower() or any(
            query.lower() in kw.lower() for kw in entry["keywords"]
        ):
            results.append(entry)

    return {
        "query": query,
        "results": results,
        "total": len(results),
    }


async def get_knowledge_entry(entry_id: str) -> Optional[dict]:
    """
    获取知识库条目

    Args:
        entry_id: 条目ID

    Returns:
        条目详情
    """
    for entry in KNOWLEDGE_BASE:
        if entry["id"] == entry_id:
            return entry
    return None


async def update_knowledge_entry(entry_id: str, updates: dict) -> dict:
    """
    更新知识库条目

    Args:
        entry_id: 条目ID
        updates: 更新内容

    Returns:
        更新结果
    """
    for entry in KNOWLEDGE_BASE:
        if entry["id"] == entry_id:
            entry.update(updates)
            entry["status"] = "已更新"
            return entry

    return {"error": "条目不存在"}