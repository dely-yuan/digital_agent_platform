"""
材料收集工具
MVP 版本：模拟实现
"""
from typing import Optional


# 材料模板
MATERIAL_TEMPLATES = {
    "工商注册": {
        "description": "公司注册所需材料",
        "required_materials": [
            {"name": "公司名称预先核准通知书", "required": True},
            {"name": "股东身份证明文件", "required": True, "note": "身份证复印件"},
            {"name": "公司章程", "required": True},
            {"name": "注册地址证明", "required": True, "note": "房产证复印件或租赁合同"},
            {"name": "法定代表人身份证明", "required": True},
            {"name": "注册资本证明", "required": True},
        ],
        "optional_materials": [
            {"name": "经营范围说明"},
            {"name": "公司组织架构图"},
        ],
    },
    "工商变更": {
        "description": "工商变更所需材料",
        "required_materials": [
            {"name": "营业执照正副本", "required": True},
            {"name": "变更申请书", "required": True},
            {"name": "股东会决议", "required": True},
            {"name": "章程修正案", "required": True},
            {"name": "新股东身份证明（如涉及股权变更）", "required": False},
            {"name": "新地址证明（如涉及地址变更）", "required": False},
            {"name": "新法定代表人身份证明（如涉及法人变更）", "required": False},
        ],
        "optional_materials": [],
    },
    "著作权登记": {
        "description": "软件著作权登记所需材料",
        "required_materials": [
            {"name": "软件著作权登记申请表", "required": True},
            {"name": "软件源代码（前60页和后60页）", "required": True},
            {"name": "软件操作说明书", "required": True, "note": "截图+文字说明"},
            {"name": "申请人身份证明", "required": True},
            {"name": "软件名称确认书", "required": True},
        ],
        "optional_materials": [
            {"name": "软件设计说明书"},
            {"name": "用户手册"},
            {"name": "著作权归属协议（如有）"},
        ],
    },
    "其它": {
        "description": "其他材料收集",
        "required_materials": [],
        "optional_materials": [],
    },
}


async def get_material_template(material_type: str) -> dict:
    """
    获取材料模板

    Args:
        material_type: 材料类型

    Returns:
        材料模板
    """
    template = MATERIAL_TEMPLATES.get(material_type, MATERIAL_TEMPLATES["其它"])
    return {
        "material_type": material_type,
        "description": template["description"],
        "required_materials": template["required_materials"],
        "optional_materials": template["optional_materials"],
    }


async def check_material_status(
    project_id: str,
    material_type: str,
) -> dict:
    """
    检查材料收集状态

    Args:
        project_id: 项目ID
        material_type: 材料类型

    Returns:
        材料收集状态
    """
    # MVP: 模拟数据
    template = MATERIAL_TEMPLATES.get(material_type, MATERIAL_TEMPLATES["其它"])

    materials_status = []
    for mat in template["required_materials"]:
        materials_status.append({
            "name": mat["name"],
            "required": mat.get("required", True),
            "status": "待收集",  # 模拟状态
            "note": mat.get("note", ""),
        })

    for mat in template["optional_materials"]:
        materials_status.append({
            "name": mat["name"],
            "required": False,
            "status": "待收集",
            "note": mat.get("note", ""),
        })

    collected_count = sum(1 for m in materials_status if m["status"] == "已收集")
    total_required = sum(1 for m in materials_status if m["required"])

    return {
        "project_id": project_id,
        "material_type": material_type,
        "materials": materials_status,
        "collected_count": collected_count,
        "total_count": len(materials_status),
        "required_collected": collected_count,
        "required_total": total_required,
        "completion_rate": round(collected_count / len(materials_status) * 100, 1),
        "missing_materials": [m["name"] for m in materials_status if m["status"] == "待收集" and m["required"]],
    }


async def register_material(
    project_id: str,
    material_name: str,
    file_path: str,
) -> dict:
    """
    登记已收集的材料

    Args:
        project_id: 项目ID
        material_name: 材料名称
        file_path: 文件路径

    Returns:
        登记结果
    """
    # MVP: 模拟登记
    return {
        "project_id": project_id,
        "material_name": material_name,
        "file_path": file_path,
        "status": "已收集",
        "register_time": "2024-06-15 10:30:00",
        "success": True,
    }


async def generate_material_checklist(material_type: str) -> dict:
    """
    生成材料收集清单

    Args:
        material_type: 材料类型

    Returns:
        材料清单
    """
    template = await get_material_template(material_type)

    checklist = []
    checklist.append("【{}材料收集清单】".format(material_type))
    checklist.append("")
    checklist.append("必交材料：")
    for i, mat in enumerate(template["required_materials"], 1):
        note = "（{}）".format(mat.get('note', '')) if mat.get("note") else ""
        checklist.append("{}. {} {}".format(i, mat['name'], note))

    if template["optional_materials"]:
        checklist.append("")
        checklist.append("可选材料：")
        for i, mat in enumerate(template["optional_materials"], 1):
            note = "（{}）".format(mat.get('note', '')) if mat.get("note") else ""
            checklist.append("{}. {} {}".format(i, mat['name'], note))

    checklist.append("")
    checklist.append("注意事项：")
    checklist.append("1. 所有复印件需加盖公章")
    checklist.append("2. 身份证件需清晰可辨")
    checklist.append("3. 文件格式建议PDF或扫描件")

    return {
        "material_type": material_type,
        "checklist": "\n".join(checklist),
        "template": template,
    }