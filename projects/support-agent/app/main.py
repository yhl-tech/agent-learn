"""HTTP 服务入口。

对外只暴露两个真正有用的接口：

    POST /chat   一轮对话
    GET  /tools  查看自动生成的工具 schema（学习用，也方便排查"模型为什么没选这个工具"）

这个文件里最值得注意的一点是身份信息从哪里来：
**用户身份只能来自请求头/网关鉴权，绝不能出现在请求体里。**
请求体是"用户想说什么"，请求头是"你是谁"。混在一起就是越权漏洞。
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from app import store
from app.agent import SupportAgent
from app.config import Settings
from app.context import RunContext, new_id, new_trace_id
from app.errors import AgentError, ModelError
from app.llm import ChatModel
from app.tools import all_schemas
from app.tools import refund_tools

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)

# 进程级单例，在 lifespan 里初始化。
# 真实项目这里通常是 app.state + 依赖注入；小服务用模块级变量足够清晰。
_settings: Settings | None = None
_agent: SupportAgent | None = None

# 会话历史。真实项目一定放 Redis 或数据库，这里用内存字典，
# 好处是零依赖，坏处是重启即丢、多副本不共享 —— README 里写明了这是简化点。
_conversations: dict[str, list[dict[str, Any]]] = {}
_MAX_CONVERSATIONS = 500


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _settings, _agent

    _settings = Settings.from_env()

    # 数据层初始化：建表 + 演示数据（幂等，可重复执行）
    store.configure(_settings.db_path)
    store.init_db(with_seed=True)

    # 业务策略注入
    refund_tools.configure(_settings.refund_auto_limit_yuan)

    _agent = SupportAgent(ChatModel(_settings), _settings)

    logger.info(
        "服务启动 db=%s model=%s tools=%s",
        _settings.db_path,
        _settings.model,
        [s["function"]["name"] for s in all_schemas()],
    )
    yield


app = FastAPI(
    title="轻舟商城 · 售后客服 Agent",
    description="用 Function Calling 查订单、查物流、提交退款的示例服务",
    version="1.0.0",
    lifespan=lifespan,
)


# ---------------------------------------------------------------------------
# 依赖：从请求头构造上下文
# ---------------------------------------------------------------------------

def get_context(
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-Id"),
    x_conversation_id: str | None = Header(default=None, alias="X-Conversation-Id"),
) -> RunContext:
    """把"你是谁"从请求头里取出来。

    生产环境这些头的值应该来自网关鉴权或 JWT 解析结果，
    而不是像这里一样由客户端直接给 —— 本地演示为了方便才这样写。

    重点是：请求体（ChatRequest）里没有 tenant_id 和 user_id 字段，
    客户端连"试图伪造身份"的入口都没有。
    """
    if not x_user_id or not x_tenant_id:
        raise HTTPException(
            status_code=401,
            detail="缺少身份信息：请在请求头提供 X-User-Id 和 X-Tenant-Id。",
        )

    return RunContext(
        tenant_id=x_tenant_id,
        user_id=x_user_id,
        conversation_id=x_conversation_id or new_id("c_"),
        trace_id=new_trace_id(),
    )


# ---------------------------------------------------------------------------
# 请求 / 响应模型
# ---------------------------------------------------------------------------

class ChatRequest(BaseModel):
    # extra="forbid"：请求体里多传任何字段都会直接 422。
    # 这样客户端试图夹带 tenant_id / user_id 时会立刻报错，而不是被静默忽略 ——
    # 静默忽略看起来"不影响功能"，但会让"我是不是能越权"这个问题失去明确答案。
    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1, max_length=2000, description="用户这一轮说的话")
    # 注意这里没有任何身份字段。想让 Agent 换个人查订单？
    # 唯一的办法是换请求头，而请求头在真实项目里由网关校验。


class ToolTraceOut(BaseModel):
    step: int
    tool: str
    ok: bool
    elapsed_ms: int
    error_code: str | None = None


class ChatResponse(BaseModel):
    conversation_id: str
    trace_id: str
    answer: str
    steps: int
    tools: list[ToolTraceOut]
    usage: dict[str, int]


# ---------------------------------------------------------------------------
# 接口
# ---------------------------------------------------------------------------

@app.post("/chat", response_model=ChatResponse)
async def chat(body: ChatRequest, ctx: RunContext = Depends(get_context)) -> ChatResponse:
    assert _agent is not None and _settings is not None

    history = _conversations.get(ctx.conversation_id, [])

    reply = await _agent.run(ctx, body.message, history=history)

    # 只保存成功轮次。失败轮次写进历史会让下一轮模型看到"半截对话"，
    # 反而更容易出错。
    _conversations[ctx.conversation_id] = reply.messages
    if len(_conversations) > _MAX_CONVERSATIONS:
        # 简单淘汰：丢掉最早建立的那个会话。
        _conversations.pop(next(iter(_conversations)))

    return ChatResponse(
        conversation_id=ctx.conversation_id,
        trace_id=ctx.trace_id,
        answer=reply.content,
        steps=reply.steps,
        tools=[
            ToolTraceOut(
                step=t.step,
                tool=t.tool,
                ok=t.ok,
                elapsed_ms=t.elapsed_ms,
                error_code=t.error_code,
            )
            for t in reply.trace
        ],
        usage={
            "prompt_tokens": reply.prompt_tokens,
            "completion_tokens": reply.completion_tokens,
            "total_tokens": reply.prompt_tokens + reply.completion_tokens,
        },
    )


@app.get("/tools")
async def list_tools() -> list[dict[str, Any]]:
    """把发给模型的 schema 原样返回。

    这个接口在排查"模型为什么不调用某个工具"时非常好用：
    大部分时候问题就出在 description 写得含糊，或者参数说明有歧义。
    """
    return all_schemas()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


# ---------------------------------------------------------------------------
# 异常处理：把内部异常翻译成稳定的 HTTP 语义
# ---------------------------------------------------------------------------

@app.exception_handler(ModelError)
async def handle_model_error(request: Request, exc: ModelError) -> JSONResponse:
    # 模型服务的问题不是用户的错，用 503 而不是 400。
    logger.warning("model error path=%s detail=%s", request.url.path, exc)
    return JSONResponse(status_code=503, content={"detail": str(exc)})


@app.exception_handler(AgentError)
async def handle_agent_error(request: Request, exc: AgentError) -> JSONResponse:
    # 步数超限、模型空回答这类问题，改一下提问方式就能解决，属于 400。
    logger.warning("agent error path=%s detail=%s", request.url.path, exc)
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(Exception)
async def handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
    """最后一道防线。

    用户只拿到一句通用文案 + 一个 trace_id，完整堆栈只进日志。
    这样既不泄露内部实现，又能在用户报障时用 trace_id 精确找到那一条记录。
    """
    trace_id = new_trace_id()
    logger.exception("unhandled error trace_id=%s path=%s", trace_id, request.url.path)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "服务内部错误，请稍后重试。",
            "trace_id": trace_id,
        },
    )
