"""
合同相关工具
MVP 版本：模拟实现
"""
from typing import Optional, List, Dict
from datetime import datetime


async def review_contract(contract_content: str) -> dict:
    """
    审查合同

    Args:
        contract_content: 合同内容

    Returns:
        审查结果
    """
    # MVP: 模拟审查结果
    return {
        "risk_level": "中",
        "risks": [
            {
                "type": "付款条款",
                "level": "高",
                "description": "付款条件对乙方不利，建议修改为分期付款",
                "suggestion": "修改为：签约付30%，验收付60%，质保期满付10%",
            },
            {
                "type": "违约责任",
                "level": "中",
                "description": "违约金比例过高，建议降低",
                "suggestion": "建议将违约金比例从合同金额的20%降至10%",
            },
            {
                "type": "知识产权",
                "level": "低",
                "description": "知识产权归属条款不够明确",
                "suggestion": "建议增加知识产权归属的具体约定",
            },
        ],
        "missing_clauses": [
            {
                "clause": "保密条款",
                "importance": "高",
                "suggestion": "增加双方保密义务条款",
            },
            {
                "clause": "不可抗力",
                "importance": "中",
                "suggestion": "增加不可抗力条款，约定免责情形",
            },
            {
                "clause": "争议解决",
                "importance": "高",
                "suggestion": "明确约定争议解决方式和管辖法院",
            },
        ],
        "unreasonable_clauses": [
            {
                "clause": "第8条",
                "content": "甲方有权随时解除合同且不承担任何责任",
                "issue": "单方解除权过于宽泛，对乙方不公平",
                "suggestion": "修改为：甲方需提前30天书面通知，并支付已完成工作的费用",
            },
        ],
        "suggestions": [
            "建议聘请专业律师进一步审核",
            "重点审查付款条款和违约责任",
            "确保知识产权归属明确",
        ],
    }


async def query_contract(contract_id: str) -> dict:
    """
    查询合同信息

    Args:
        contract_id: 合同ID

    Returns:
        合同信息
    """
    # MVP: 模拟数据
    return {
        "contract_id": contract_id,
        "contract_no": "HT-2024-00123",
        "contract_name": "高新技术企业认定服务合同",
        "party_a": "北京科技有限公司",
        "party_b": "XX咨询服务有限公司",
        "contract_amount": 50000,
        "sign_date": "2024-03-15",
        "start_date": "2024-03-15",
        "end_date": "2025-03-14",
        "status": "履行中",
        "payment_status": {
            "total": 50000,
            "paid": 20000,
            "unpaid": 30000,
            "overdue": 0,
        },
        "milestones": [
            {"name": "签约", "date": "2024-03-15", "amount": 15000, "status": "已付款"},
            {"name": "材料提交", "date": "2024-04-30", "amount": 20000, "status": "已付款"},
            {"name": "认定通过", "date": "预计2024-08", "amount": 15000, "status": "未到期"},
        ],
        "attachments": ["合同扫描件.pdf", "营业执照副本.pdf"],
    }


async def generate_contract(
    contract_type: str,
    party_a: dict,
    party_b: dict,
    service_content: str,
    amount: float,
    payment_terms: Optional[List[str]] = None,
    extra_fields: Optional[dict] = None,
) -> dict:
    """
    生成合同

    Args:
        contract_type: 合同类型
        party_a: 甲方信息
        party_b: 乙方信息
        service_content: 服务内容
        amount: 合同金额
        payment_terms: 付款条款
        extra_fields: 额外字段

    Returns:
        生成的合同信息
    """
    # MVP: 返回合同框架
    today = datetime.now().strftime("%Y年%m月%d日")

    # 处理付款条款
    if payment_terms:
        payment_lines = []
        for i, term in enumerate(payment_terms):
            payment_lines.append("    {}. {}".format(i + 1, term))
        payment_text = "\n".join(payment_lines)
    else:
        payment_text = "    1. 签约后7日内支付全额款项"

    contract_template = """
{}
甲方：{}
地址：{}
联系人：{}
电话：{}

乙方：{}
地址：{}
联系人：{}
电话：{}

鉴于甲方需要{}，双方经友好协商，达成如下协议：

一、服务内容
{}

二、服务费用
本合同总金额为人民币{}元整（¥{}）。

三、付款方式
{}

四、双方权利义务
甲方权利义务：
    1. 按约定支付服务费用；
    2. 提供真实、完整的相关资料；
    3. 配合乙方完成服务工作。

乙方权利义务：
    1. 按约定提供服务；
    2. 保证服务质量；
    3. 对甲方资料保密。

五、违约责任
任何一方违反本合同约定的，应承担违约责任，赔偿对方因此造成的损失。

六、争议解决
本合同履行过程中发生争议的，双方应友好协商解决；协商不成的，任何一方可向乙方所在地人民法院提起诉讼。

七、其他约定
本合同一式两份，双方各执一份，具有同等法律效力。

甲方（盖章）：                    乙方（盖章）：
法定代表人：                      法定代表人：
日期：{}                    日期：{}
""".format(
        contract_type,
        party_a.get('name', '[甲方名称]'),
        party_a.get('address', '[甲方地址]'),
        party_a.get('contact', '[甲方联系人]'),
        party_a.get('phone', '[甲方电话]'),
        party_b.get('name', '[乙方名称]'),
        party_b.get('address', '[乙方地址]'),
        party_b.get('contact', '[乙方联系人]'),
        party_b.get('phone', '[乙方电话]'),
        service_content,
        service_content,
        amount,
        amount,
        payment_text,
        today,
        today,
    )

    return {
        "contract_type": contract_type,
        "contract_content": contract_template.strip(),
        "party_a": party_a,
        "party_b": party_b,
        "amount": amount,
        "payment_terms": payment_terms or ["签约后7日内支付全额款项"],
        "missing_fields": _check_missing_fields(party_a, party_b, extra_fields),
    }


def _check_missing_fields(party_a: dict, party_b: dict, extra_fields: Optional[dict]) -> List[Dict]:
    """检查缺失字段"""
    missing = []

    required_a = ["name", "address", "contact", "phone"]
    required_b = ["name", "address", "contact", "phone"]

    for field in required_a:
        if not party_a.get(field):
            missing.append({"party": "甲方", "field": field, "required": True})

    for field in required_b:
        if not party_b.get(field):
            missing.append({"party": "乙方", "field": field, "required": True})

    return missing