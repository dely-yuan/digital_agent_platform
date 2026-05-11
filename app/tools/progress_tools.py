"""
进度相关工具
MVP 版本：模拟实现
"""
from typing import Optional
from datetime import datetime


async def query_progress(project_id: str) -> dict:
    """
    查询项目进度

    Args:
        project_id: 项目ID

    Returns:
        项目进度信息
    """
    # MVP: 模拟数据
    return {
        "project_id": project_id,
        "project_name": "高新技术企业认定项目",
        "customer_name": "北京科技有限公司",
        "start_date": "2024-03-15",
        "expected_end": "2024-08-30",
        "current_status": "进行中",
        "progress_percentage": 60,
        "stages": [
            {
                "name": "需求确认",
                "status": "已完成",
                "start_date": "2024-03-15",
                "end_date": "2024-03-20",
                "progress": 100,
            },
            {
                "name": "材料收集",
                "status": "已完成",
                "start_date": "2024-03-21",
                "end_date": "2024-04-15",
                "progress": 100,
            },
            {
                "name": "材料整理",
                "status": "已完成",
                "start_date": "2024-04-16",
                "end_date": "2024-05-10",
                "progress": 100,
            },
            {
                "name": "申报提交",
                "status": "进行中",
                "start_date": "2024-05-11",
                "end_date": "预计2024-05-30",
                "progress": 50,
                "current_task": "准备申报材料",
            },
            {
                "name": "审查跟进",
                "status": "未开始",
                "start_date": "预计2024-06-01",
                "end_date": "预计2024-08-30",
                "progress": 0,
            },
        ],
        "milestones": [
            {"date": "2024-03-20", "event": "签约并确认服务范围"},
            {"date": "2024-04-15", "event": "完成企业基础材料收集"},
            {"date": "2024-05-10", "event": "完成材料整理和撰写"},
            {"date": "2024-05-25", "event": "提交申报材料"},
        ],
        "next_actions": [
            "完成申报材料的最后审核",
            "预计5月底提交申报",
            "准备可能的审查意见答复",
        ],
        "risk_notes": [
            "企业研发费用占比需要进一步核实",
            "部分知识产权证书需要补齐",
        ],
    }


async def register_progress(
    project_id: str,
    stage: str,
    status: str,
    progress: int,
    notes: Optional[str] = None,
) -> dict:
    """
    登记项目进度

    Args:
        project_id: 项目ID
        stage: 阶段名称
        status: 状态
        progress: 进度百分比
        notes: 备注

    Returns:
        登记结果
    """
    # MVP: 模拟登记
    return {
        "project_id": project_id,
        "stage": stage,
        "status": status,
        "progress": progress,
        "notes": notes,
        "register_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "success": True,
        "message": "进度登记成功",
    }


async def query_customer_progress(customer_id: str) -> dict:
    """
    查询客户进度

    Args:
        customer_id: 客户ID

    Returns:
        客户进度信息
    """
    return {
        "customer_id": customer_id,
        "customer_name": "北京科技有限公司",
        "projects": [
            {
                "project_id": "P001",
                "project_name": "高新技术企业认定",
                "status": "进行中",
                "progress": 60,
            },
            {
                "project_id": "P002",
                "project_name": "商标注册（5件）",
                "status": "已完成",
                "progress": 100,
            },
            {
                "project_id": "P003",
                "project_name": "软著登记（3件）",
                "status": "进行中",
                "progress": 80,
            },
        ],
        "total_projects": 3,
        "completed_projects": 1,
        "in_progress_projects": 2,
        "pending_payment": 15000,
    }