"""最小 Agent 闭环：两次请求 + 一次工具执行。

跑法：
    cd projects/support-agent
    python minimal_loop.py

这个文件只保留 Agent 的骨架 —— 去掉了租户隔离、幂等、trace、错误分层、
历史裁剪等所有工程件。读懂它，app/agent.py 剩下的部分就都是往这个骨架上挂东西。

真实项目里把 FakeModel 换成 ChatModel（app/llm.py）即可，下面 run() 一行都不用改。
"""

import json

# ══════════════════════════════════════════════════════════════
# 1. 工具 = 一个真实函数 + 一张给模型看的说明书
# ══════════════════════════════════════════════════════════════

ORDERS = {
    "ORD001": {"status": "已发货", "tracking": "SF1234567890"},
    "ORD002": {"status": "已签收", "tracking": "SF9876543210"},
}


def query_order(order_no: str) -> dict:
    """真实业务函数。模型永远看不到这段实现，只看得到下面的 SCHEMA。"""
    if order_no in ORDERS:
        return ORDERS[order_no]
    return {"error": f"订单 {order_no} 不存在"}


# 说明书：模型只能根据它决定"调哪个工具、传什么参数"。
SCHEMA = {
    "type": "function",
    "function": {
        "name": "query_order",
        "description": "根据订单号查询订单状态和物流单号",
        "parameters": {
            "type": "object",
            "properties": {"order_no": {"type": "string", "description": "订单号"}},
            "required": ["order_no"],
        },
    },
}

# 工具名 → 实现。这张表就是白名单：模型只能调用这里登记过的名字。
TOOLS = {"query_order": query_order}


# ══════════════════════════════════════════════════════════════
# 2. 假模型：形状和真模型完全一样，只是不发 HTTP 请求
# ══════════════════════════════════════════════════════════════


class Call:
    """模型提出的一次调用申请（对应真实的 tool_calls 元素）。"""

    def __init__(self, id: str, name: str, arguments: str):
        self.id = id
        self.name = name
        self.arguments = arguments  # 注意：是 JSON 字符串，不是 dict


class Reply:
    """模型的一次回复，只有两种形态：要么有文字，要么要工具。"""

    def __init__(self, content: str = "", tool_calls: list[Call] | None = None):
        self.content = content
        self.tool_calls = tool_calls or []


class FakeModel:
    """假模型 = 一个函数：收到 messages，返回 Reply。

    真模型也是这个形状，只是中间隔了一次 HTTP 请求。
    它靠"messages 里有没有 tool 结果"来决定该申请工具还是该回答 ——
    这一点和真模型的行为逻辑一致。
    """

    def __init__(self, order_no: str):
        self.order_no = order_no

    def complete(self, messages: list[dict], tools: list[dict]) -> Reply:
        has_result = any(m["role"] == "tool" for m in messages)

        if not has_result:
            # 还没有工具结果 → 申请调工具。这一句就是 Function Calling 的全部。
            return Reply(
                tool_calls=[
                    Call("call_1", "query_order", json.dumps({"order_no": self.order_no}))
                ]
            )

        # 已经有结果了 → 基于结果生成回答
        result = json.loads(messages[-1]["content"])
        if "error" in result:
            return Reply(content=f"抱歉，{result['error']}，请核对订单号。")
        return Reply(content=f"订单{result['status']}，运单号 {result['tracking']}。")


# ══════════════════════════════════════════════════════════════
# 3. 主循环 —— 整个 Agent 的全部骨架就在这里
# ══════════════════════════════════════════════════════════════


def run(user_input: str, model, tools: dict, schemas: list[dict], max_steps: int = 5) -> str:
    messages = [
        {"role": "system", "content": "你是客服助手，涉及订单信息必须先调工具查询。"},
        {"role": "user", "content": user_input},
    ]

    for step in range(1, max_steps + 1):
        print(f"\n---------- 第 {step} 次请求 ----------")
        print("发出去的 messages：")
        for m in messages:
            body = str(m.get("content"))[:46]
            print(f"  {m['role']:<9} {body}")

        reply = model.complete(messages, schemas)
        print("模型回复：", reply.content or f"[要调 {len(reply.tool_calls)} 个工具]")

        # ── 收敛条件：模型不再要工具 ──────────────────────
        if not reply.tool_calls:
            return reply.content

        # ── 关键顺序：先放 assistant，再放 tool ───────────
        # 顺序反了接口会直接 400。
        messages.append(
            {
                "role": "assistant",
                "content": reply.content,
                "tool_calls": [
                    {
                        "id": c.id,
                        "type": "function",
                        "function": {"name": c.name, "arguments": c.arguments},
                    }
                    for c in reply.tool_calls
                ],
            }
        )

        for c in reply.tool_calls:
            args = json.loads(c.arguments)
            data = tools[c.name](**args)  # ← 真正执行，模型碰不到这一步
            print(f"  执行 {c.name}({args}) → {data}")

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": c.id,  # ← 必须和上面那条 assistant 的 id 对上
                    "content": json.dumps(data, ensure_ascii=False),
                }
            )
        # 回到循环顶部 → 发起第 2 次请求，这次模型才看得到工具结果

    raise RuntimeError(f"超过 {max_steps} 步仍未收敛")


# ══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("═══ 场景一：订单存在 ═══")
    answer = run("我的订单 ORD001 到哪了", FakeModel("ORD001"), TOOLS, [SCHEMA])
    print("\n最终回答：", answer)

    print("\n\n═══ 场景二：订单不存在，看模型如何利用错误信息 ═══")
    answer = run("我的订单 ORD999 到哪了", FakeModel("ORD999"), TOOLS, [SCHEMA])
    print("\n最终回答：", answer)
