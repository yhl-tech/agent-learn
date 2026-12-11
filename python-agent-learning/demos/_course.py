"""每日 Demo 共用的固定需求和输出格式。"""

import json


ORDER_REQUIREMENT = "做一个订单列表页，支持按订单号搜索、状态筛选、分页和导出。"


def print_json(data) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2))
