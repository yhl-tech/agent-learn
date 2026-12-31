# 轻舟商城 · 售后客服 Agent

一个用 **Function Calling** 实现的真实业务 Agent：用户用自然语言问订单、问物流、申请退款，
模型自己决定调用哪个工具，程序负责执行、校验和兜底。

选这个场景不是为了好看 —— 客服 Agent 是国内落地最多、也最能暴露问题的形态：
只读查询要防越权，写操作要防重复退款，回答要防编造。把这三件事做对，
换成别的业务（工单、报销、运维排障）结构完全一样。

## 这个项目和教学 Demo 的区别

| | 教学 Demo | 本项目 |
|---|---|---|
| 谁决定调哪个工具 | 代码写死 `for step in AGENT_STEPS` | 模型返回 `tool_calls`，程序执行 |
| 什么时候停 | 跑完固定几步 | 模型不再要工具，或到达步数上限 |
| 工具定义 | schema 和函数维护在两张表里 | 一份 Pydantic 模型同时产出 schema 和校验器 |
| 身份信息 | 参数里传 `user_id` | 从请求头/鉴权来，**模型碰不到** |
| 工具报错 | 抛异常中断 | 转成 JSON 回填，让模型自己改 |
| 写操作 | 直接调用 | 幂等键 + 事务内业务校验 |
| 可观测 | 没有 | 每步 trace + token 用量 + trace_id |

## 目录结构

```
support-agent/
├── app/
│   ├── config.py          配置集中读取，启动阶段就暴露缺项
│   ├── errors.py          统一异常：业务失败 vs 代码 bug 的分界线
│   ├── context.py         RunContext：租户/用户/trace，模型的盲区
│   ├── store.py           SQLite 数据层：多租户隔离、退款幂等与事务
│   ├── llm.py             模型客户端：错误归一化、token 用量
│   ├── agent.py           ★ 主循环：run() 决定了整个 Agent 的行为
│   ├── main.py            FastAPI：身份从请求头来，请求体里没有
│   └── tools/
│       ├── base.py        ★ 注册表 + 参数校验 + dispatch
│       ├── order_tools.py 查订单、搜订单、查物流（只读）
│       └── refund_tools.py 提交退款（写操作，幂等）
├── tests/
│   ├── test_dispatch.py   工具层单测：越权、参数校验、重复退款
│   └── test_agent_loop.py 主循环单测：用假模型跑完整链路，零 API 费用
├── cli.py                 命令行入口，学习调试用
└── pytest.ini
```

**建议阅读顺序**：`agent.py` → `tools/base.py` → `tools/order_tools.py` → `store.py` → `tools/refund_tools.py`。

## 快速开始

```bash
cd projects/support-agent

# 复用学习仓库已有的虚拟环境（已装好全部依赖）
source ../../python-agent-learning/.venv/bin/activate

# 或者自己建一个
# python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt

cp .env.example .env      # 填 OPENAI_API_KEY；也可以直接复用 python-agent-learning/.env
```

**先跑测试**（不需要 API Key，不花钱）：

```bash
pytest
# 30 passed
```

**命令行对话**：

```bash
python cli.py --verbose
```

```
你：我的订单 ORD20240115001 到哪了
助手：您的订单已发货，由顺丰速运承运，运单号 SF1234567890。
  [step 1] query_order OK 3ms  args={"order_no": "ORD20240115001"}
  usage: prompt=1120 completion=46
```

**HTTP 服务**：

```bash
uvicorn app.main:app --reload --port 8000
```

```bash
curl -s localhost:8000/chat \
  -H 'Content-Type: application/json' \
  -H 'X-User-Id: u_1001' \
  -H 'X-Tenant-Id: t_demo' \
  -d '{"message":"我上周买的键盘想退 100 块，有划痕"}' | python -m json.tool
```

```json
{
  "conversation_id": "c_20240115093000a1b2c3",
  "trace_id": "9f2c1d7e4a8b3c60",
  "answer": "已为您提交键盘订单 ORD20240118007 的退款申请，金额 100.00 元，退款单号 RF...，当前处理中。该订单还可退 358.00 元。",
  "steps": 2,
  "tools": [{"step": 1, "tool": "create_refund", "ok": true, "elapsed_ms": 8, "error_code": null}],
  "usage": {"prompt_tokens": 1420, "completion_tokens": 96, "total_tokens": 1516}
}
```

## 六个值得对着代码看的设计点

### 1. 身份信息永远不进 schema

`RunContext` 里的 `tenant_id` / `user_id` 不在任何 Pydantic 参数模型里，
所以它们不会出现在发给模型的 JSON Schema 中，模型连伪造的入口都没有。
请求体也没有这两个字段（`extra="forbid"`，多传直接 422）。

测试里有一条断言专门守这个：`test_schema_never_exposes_identity_fields`。

### 2. 业务失败回填，代码 bug 冒泡

`dispatch()` 会捕获 `ToolError` 并转成 JSON 交给模型；其它异常一律往上抛。

原因：模型看到 `ORDER_NOT_FOUND` 能改成正确的订单号，这是它该做的事；
但如果工具里爆了 `KeyError`，把它也给模型看，模型只会以为"参数不对"然后重试六次，
真正的故障被拖到第二天早上才被发现。

### 3. 幂等键不能拿 `tool_call_id` 拼

模型每次重试都会生成新的 `tool_call_id`。用它做幂等键，等于没有幂等。
正确做法是用**业务语义**构造稳定键（租户 + 会话 + 订单 + 金额 + 原因），
见 `refund_tools._idempotency_key()`，数据库再用 `UNIQUE(tenant_id, idempotency_key)` 兜底。

### 4. 金额校验必须和写入在同一个事务里

`store.create_refund()` 把"查剩余可退金额"和"插入退款单"放在同一个连接、同一个事务。
如果像很多实现那样先在工具层查一次、再调 store 写一次，并发下两个请求会同时通过校验，
然后一起写入 —— 这就是超额退款事故的标准成因。

### 5. 消息顺序和配对是会 400 的硬约束

- `assistant`（带 `tool_calls`）必须先入栈，`role=tool` 的消息必须跟在它后面；
- 模型一次返回 N 个 `tool_calls`，就必须回 N 条 `role=tool`，缺一条整个请求失败；
- 截断历史后不能以 `role=tool` 开头，否则又是一个 400（`_fit_history()` 处理了这一点）。

这三条都在 `test_agent_loop.py` 里有对应断言。

### 6. 最后一步禁止调工具，而不是直接报错

`agent.py` 里 `allow_tools = step < max_steps`：到上限那一步把 `tool_choice` 设成 `none`，
逼模型给结论。用户拿到的是一个（可能不完整但可读的）回答，而不是一个错误页。

## 已知的简化点

这些是为了把重点放在 Function Calling 上而刻意省掉的，真实项目里都需要补：

- **会话历史存在进程内存里** —— 重启即丢、多副本不共享。生产要用 Redis。
- **请求头直接当身份** —— 生产环境必须由网关校验 JWT 后注入，不能信任客户端。
- **退款只是落库** —— 生产环境要走支付网关，需要异步回调、对账、失败重试。
- **没有限流和并发控制** —— 同一个会话并发请求会让模型看到错乱的历史。
- **没有 eval 集** —— 工具选得对不对、回答准不准，需要用真实问题集回归。

如果需要，下一步可以把 `tests/` 扩成一套 eval：准备 20 个真实客服问题，
断言每轮调用的工具名和参数，就能在你换模型、改提示词时立刻发现退化。
