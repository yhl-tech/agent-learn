"""模型客户端：把厂商 SDK 包一层。

为什么要包这一层，而不是在 agent.py 里直接调 SDK：

1. 错误归一化 —— SDK 抛的是 APITimeoutError / RateLimitError / APIStatusError，
   业务代码不该关心这些类名，统一转成 ModelError 并对用户说人话；
2. 可替换 —— 明天要换成别家的 SDK，只改这一个文件；
3. 不泄密 —— 错误信息里绝不能带 API Key、请求头、原始响应体。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from openai import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AsyncOpenAI,
    AuthenticationError,
    RateLimitError,
)
from openai.types.chat import ChatCompletionMessage

from app.config import Settings
from app.errors import ModelError


@dataclass(frozen=True)
class ModelReply:
    """一次补全的结果。

    把 token 用量一起带出来，而不是存在 client 上：
    client 是全局复用的，多请求并发时会互相覆盖，属于典型的"看起来能用、
    压测就串数据"的坑。用量必须沿着返回值往上走。
    """

    message: ChatCompletionMessage
    prompt_tokens: int
    completion_tokens: int


class ChatModel:
    """OpenAI 兼容的对话模型。DeepSeek / 豆包 / 通义 / OpenAI 官方都能用。"""

    def __init__(self, settings: Settings) -> None:
        self._model = settings.model
        self._client = AsyncOpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
            timeout=settings.model_timeout,
            # SDK 默认会重试 2 次。Agent 循环里每次重试都是真实计费，
            # 而且上层本来就有步数上限兜底，所以这里只留 1 次。
            max_retries=1,
        )

    @property
    def model_name(self) -> str:
        return self._model

    async def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        *,
        allow_tools: bool = True,
    ) -> ModelReply:
        """请求一次模型补全。返回 assistant 消息（可能带 tool_calls）和 token 用量。"""
        payload: dict[str, Any] = {
            "model": self._model,
            "messages": messages,
            # 低温让工具参数更稳定。客服场景不需要创意。
            "temperature": 0.2,
        }
        if tools:
            payload["tools"] = tools
            # allow_tools=False 用于最后一步：强制模型给结论，不许再调工具。
            # 这比"超步数就报错"体验好得多，用户拿到的是回答而不是错误页。
            payload["tool_choice"] = "auto" if allow_tools else "none"

        try:
            response = await self._client.chat.completions.create(**payload)
        except APITimeoutError as exc:
            raise ModelError("模型服务响应超时，请稍后重试。") from exc
        except AuthenticationError as exc:
            raise ModelError("模型服务鉴权失败，请检查 OPENAI_API_KEY 和账户权限。") from exc
        except RateLimitError as exc:
            raise ModelError("模型服务限流或额度不足，请稍后重试。") from exc
        except APIConnectionError as exc:
            raise ModelError("无法连接模型服务，请检查网络和 OPENAI_BASE_URL。") from exc
        except APIStatusError as exc:
            # 只取状态码，不拼响应正文 —— 正文里可能包含内部信息。
            raise ModelError(f"模型服务返回 HTTP {exc.status_code}，请检查模型名称和服务地址。") from exc

        if not response.choices:
            raise ModelError("模型服务没有返回任何候选结果。")

        choice = response.choices[0]
        if choice.finish_reason == "length":
            # 截断发生在工具调用中途时，参数会是不完整的 JSON，
            # 与其让 dispatch 报一个误导性的 JSON 错误，不如在这里就说清楚。
            raise ModelError("模型输出达到长度上限，请把问题拆小一些再试。")

        return ModelReply(
            message=choice.message,
            prompt_tokens=getattr(response.usage, "prompt_tokens", 0) or 0,
            completion_tokens=getattr(response.usage, "completion_tokens", 0) or 0,
        )
