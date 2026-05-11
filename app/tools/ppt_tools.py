"""
PPT生成工具
MVP 版本：模拟实现，预留真实生成接口
"""
from typing import Optional, List


async def generate_ppt_outline(topic: str, target: str = "企业介绍") -> dict:
    """
    生成PPT大纲

    Args:
        topic: 主题
        target: 目标受众

    Returns:
        PPT大纲
    """
    # MVP: 返回基础大纲结构
    return {
        "topic": topic,
        "target": target,
        "outline": [
            {
                "page_num": 1,
                "title": "封面",
                "type": "cover",
                "content": [topic, "汇报人：XXX", "日期：YYYY-MM-DD"],
            },
            {
                "page_num": 2,
                "title": "目录",
                "type": "toc",
                "content": ["公司概况", "核心产品", "成功案例", "未来展望"],
            },
            {
                "page_num": 3,
                "title": "公司概况",
                "type": "content",
                "content": [
                    "企业简介",
                    "发展历程",
                    "核心团队",
                    "企业文化",
                ],
                "suggested_visual": "时间轴/组织架构图",
            },
            {
                "page_num": 4,
                "title": "核心产品",
                "type": "content",
                "content": [
                    "产品矩阵",
                    "产品优势",
                    "市场定位",
                ],
                "suggested_visual": "产品对比表/架构图",
            },
            {
                "page_num": 5,
                "title": "成功案例",
                "type": "content",
                "content": [
                    "典型案例1",
                    "典型案例2",
                    "客户评价",
                ],
                "suggested_visual": "客户logo墙/数据图表",
            },
            {
                "page_num": 6,
                "title": "未来展望",
                "type": "content",
                "content": [
                    "发展目标",
                    "战略规划",
                    "合作邀请",
                ],
                "suggested_visual": "路线图",
            },
            {
                "page_num": 7,
                "title": "结束页",
                "type": "end",
                "content": ["感谢聆听", "联系方式"],
            },
        ],
    }


async def generate_ppt_content(outline: dict, company_info: Optional[dict] = None) -> dict:
    """
    根据大纲生成PPT页面内容

    Args:
        outline: PPT大纲
        company_info: 企业信息（可选）

    Returns:
        详细页面内容
    """
    # MVP: 生成示例内容
    pages = []

    for page in outline.get("outline", []):
        page_content = {
            "page_num": page["page_num"],
            "title": page["title"],
            "type": page["type"],
            "content": page["content"],
            "layout": _suggest_layout(page["type"]),
            "visual_elements": _suggest_visuals(page["type"]),
        }
        pages.append(page_content)

    return {
        "topic": outline["topic"],
        "pages": pages,
        "total_pages": len(pages),
        "suggested_theme": "商务蓝",
        "suggested_font": "微软雅黑",
    }


def _suggest_layout(page_type: str) -> str:
    """根据页面类型建议布局"""
    layouts = {
        "cover": "居中大标题布局",
        "toc": "多列列表布局",
        "content": "左标题右内容布局",
        "end": "居中简洁布局",
    }
    return layouts.get(page_type, "标准布局")


def _suggest_visuals(page_type: str) -> List[str]:
    """根据页面类型建议视觉元素"""
    visuals = {
        "cover": ["背景图片", "企业Logo"],
        "toc": ["图标装饰"],
        "content": ["数据图表", "流程图", "信息图"],
        "end": ["联系方式二维码"],
    }
    return visuals.get(page_type, [])


async def generate_ppt_file(content: dict, format: str = "pptx") -> dict:
    """
    生成PPT文件（预留接口）

    Args:
        content: PPT内容
        format: 输出格式

    Returns:
        文件信息
    """
    # TODO: 接入真实PPT生成服务
    return {
        "success": False,
        "message": "PPT文件生成功能暂未开通，请联系管理员",
        "content_ready": True,
        "format": format,
    }