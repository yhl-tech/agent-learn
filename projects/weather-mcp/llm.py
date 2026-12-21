"""OpenAI 兼容模型接口；MCP 连接和工具执行由 agent.py 管理。"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import httpx2
from dotenv import load_dotenv


class ModelError(RuntimeError):
    """可直接显示给用户的模型配置或调用错误。"""


@dataclass(frozen=True)
class ModelConfig:
    api_key: str = field(repr=False)
    base_url: str
    model: str

    @classmethod
    def from_env(cls) -> "ModelConfig":
        project_dir = Path(__file__).resolve().parent
        # 优先级：已有环境变量 > 本项目 .env > 学习仓库 .env。
        load_dotenv(project_dir / ".env", override=False)
        load_dotenv(project_dir.parent.parent / "python-agent-learning" / ".env", override=False)
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise ModelError("未配置 OPENAI_API_KEY，请在 projects/weather-mcp/.env 中填写模型配置。")
        base_url = os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com").strip().rstrip("/")
        parsed = urlsplit(base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ModelError("OPENAI_BASE_URL 应为完整的 HTTP 或 HTTPS 地址。")
        model = os.getenv("OPENAI_MODEL", "deepseek-chat").strip()
        if not model:
            raise ModelError("OPENAI_MODEL 不能为空。")
        return cls(api_key=api_key, base_url=base_url, model=model)


class OpenAIChatModel:
    def __init__(self, config: ModelConfig, http: httpx2.AsyncClient):
        self.config = config
        self.http = http

    async def complete(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]],
        *,
        allow_tools: bool = True,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": 2048,
        }
        if tools:
            payload.update(tools=tools, tool_choice="auto" if allow_tools else "none")
        try:
            response = await self.http.post(
                f"{self.config.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.config.api_key}"},
                json=payload,
            )
            response.raise_for_status()
        except httpx2.TimeoutException as exc:
            raise ModelError("模型请求超时，请稍后重试。") from exc
        except httpx2.HTTPStatusError as exc:
            status = exc.response.status_code
            if status in {401, 403}:
                message = "模型服务认证或授权失败，请检查 OPENAI_API_KEY 和服务权限。"
            elif status == 429:
                message = "模型服务限流或额度不足，请稍后重试并检查账户额度。"
            else:
                message = f"模型服务返回 HTTP {status}，请检查模型名称和服务地址。"
            # 不显示响应正文或请求头，避免错误信息携带凭证。
            raise ModelError(message) from exc
        except httpx2.RequestError as exc:
            raise ModelError("无法连接模型服务，请检查网络和 OPENAI_BASE_URL。") from exc

        try:
            data = response.json()
        except ValueError as exc:
            raise ModelError("模型服务返回了无法解析的 JSON。") from exc
        choices = data.get("choices") if isinstance(data, dict) else None
        if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
            raise ModelError("模型服务未返回有效的 choices。")
        if choices[0].get("finish_reason") == "length":
            raise ModelError("模型回答达到长度上限，请缩小问题范围后重试。")
        message = choices[0].get("message")
        if not isinstance(message, dict):
            raise ModelError("模型服务未返回有效的 assistant 消息。")
        content = message.get("content")
        if content is not None and not isinstance(content, str):
            raise ModelError("模型服务返回了不支持的消息内容格式。")
        result: dict[str, Any] = {"role": "assistant", "content": content}
        if message.get("tool_calls") is not None:
            result["tool_calls"] = message["tool_calls"]
        # 部分兼容服务要求在后续工具轮次中带回此字段。
        if isinstance(message.get("reasoning_content"), str):
            result["reasoning_content"] = message["reasoning_content"]
        return result
