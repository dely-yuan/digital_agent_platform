"""
常量模块
集中管理项目常量定义
"""
from typing import Dict, List


# Agent 分类
AGENT_CATEGORIES = {
    "query": "查询类",
    "generate": "生成类",
    "manage": "管理类",
    "training": "培训类",
}


# 会话状态
SESSION_STATUS = {
    "active": "活跃",
    "closed": "已关闭",
    "archived": "已归档",
}


# 消息角色
MESSAGE_ROLES = {
    "user": "用户",
    "assistant": "助手",
    "system": "系统",
}


# 请求来源
REQUEST_SOURCES = ["web", "app", "api", "wechat"]


# 默认权限列表
DEFAULT_PERMISSIONS: List[str] = ["query", "read"]


# 材料类型
MATERIAL_TYPES = ["工商注册", "工商变更", "著作权登记", "其它"]


# 合同状态
CONTRACT_STATUS = {
    "draft": "草稿",
    "pending": "待审核",
    "approved": "已通过",
    "rejected": "已拒绝",
    "signed": "已签署",
    "expired": "已过期",
}


# 客户状态
CUSTOMER_STATUS = {
    "potential": "潜在客户",
    "active": "活跃客户",
    "inactive": "不活跃客户",
    "lost": "流失客户",
}


# 视频风格
VIDEO_STYLES = ["宣传", "讲解", "培训", "产品展示"]


# 关键词路由映射（用于快速路由）
KEYWORD_ROUTING: Dict[str, str] = {
    # 企业查询类
    "企业": "enterprise_query",
    "公司": "enterprise_query",
    "工商": "enterprise_query",
    "查询": "enterprise_query",
    "营业执照": "enterprise_query",

    # 产品知识类
    "产品": "product_knowledge",
    "知识": "product_knowledge",
    "功能": "product_knowledge",
    "介绍": "product_knowledge",

    # PPT 生成类
    "PPT": "ppt",
    "ppt": "ppt",
    "幻灯片": "ppt",
    "演示文稿": "ppt",

    # 合同类
    "合同": "contract",
    "协议": "contract",
    "条款": "contract",

    # 客户管理类
    "客户": "customer_register",
    "登记": "customer_register",
    "注册": "customer_register",
    "新增客户": "customer_register",

    # 老客户类
    "老客户": "old_customer",
    "存量客户": "old_customer",
    "回访": "old_customer",

    # 流失客户类
    "流失": "lost_customer",
    "挽回": "lost_customer",
    "挽留": "lost_customer",

    # 材料收集类
    "材料": "material_collect",
    "收集": "material_collect",
    "准备": "material_collect",
    "清单": "material_collect",

    # 进度查询类
    "进度": "progress",
    "状态": "progress",
    "流程": "progress",
    "进展": "progress",

    # 会议记录类
    "会议": "meeting",
    "纪要": "meeting",
    "记录": "meeting",

    # 日报类
    "日报": "daily_report",
    "每日": "daily_report",
    "汇报": "daily_report",

    # 支付类
    "支付": "payment",
    "付款": "payment",
    "缴费": "payment",
    "费用": "payment",

    # 内容生成类
    "内容": "content",
    "文案": "content",
    "创作": "content",
    "撰写": "content",

    # 视频类
    "视频": "content",
    "脚本": "content",

    # 培训类
    "培训": "sales_training",
    "销售": "sales_training",
    "学习": "sales_training",
    "课程": "sales_training",

    # 业绩类
    "业绩": "performance",
    "绩效": "performance",
    "考核": "performance",
}


# HTTP 状态码映射
HTTP_STATUS_MESSAGES = {
    200: "成功",
    400: "请求参数错误",
    401: "未授权",
    403: "禁止访问",
    404: "资源不存在",
    429: "请求过于频繁",
    500: "服务器内部错误",
    503: "服务不可用",
}