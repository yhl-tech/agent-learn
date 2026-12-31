"""配置中心：所有环境变量只在这里读取一次。

为什么不在用到的模块里各自 os.getenv()：

1. 可查性 —— 一个服务到底依赖哪些配置，看这一个文件就够了；
2. 可测性 —— 测试里可以直接构造 Settings(...)，不用改环境变量；
3. 早失败 —— 缺少 API Key 之类的问题在启动时就暴露，而不是第一个用户请求才 500。
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from app.errors import ConfigError

# config.py 在 app/ 下，parent.parent 就是项目根目录 support-agent/
PROJECT_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    """运行期配置。frozen=True 是为了防止业务代码中途把它改掉。"""

    # --- 模型服务（所有 OpenAI 兼容服务都能用：DeepSeek / 豆包 / 通义 / OpenAI） ---
    api_key: str
    base_url: str
    model: str

    # --- 数据 ---
    db_path: Path

    # --- 编排参数 ---
    # 一轮对话最多让模型"思考 + 调工具"多少次。没有这个上限，
    # 模型完全可以无限循环调用工具，把账单烧穿。
    max_steps: int = 6
    # 送进模型的历史消息条数上限，防止上下文无限增长。
    max_history_messages: int = 24

    # --- 超时 ---
    model_timeout: float = 60.0

    # --- 业务规则 ---
    # 超过这个金额的退款不自动处理，转人工。这是客服系统里非常常见的一条硬规则。
    refund_auto_limit_yuan: float = 200.0

    @classmethod
    def from_env(cls) -> "Settings":
        # 优先级：已存在的环境变量 > 本项目 .env > 学习仓库共用的 .env
        load_dotenv(PROJECT_DIR / ".env", override=False)
        load_dotenv(PROJECT_DIR.parent.parent / "python-agent-learning" / ".env", override=False)

        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise ConfigError(
                "未配置 OPENAI_API_KEY。请复制 .env.example 为 .env 并填写模型配置。"
            )

        base_url = os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com").strip().rstrip("/")
        if not base_url.startswith(("http://", "https://")):
            raise ConfigError("OPENAI_BASE_URL 必须是完整的 http:// 或 https:// 地址。")

        model = os.getenv("OPENAI_MODEL", "deepseek-chat").strip()
        if not model:
            raise ConfigError("OPENAI_MODEL 不能为空。")

        db_path = Path(os.getenv("SUPPORT_AGENT_DB", str(PROJECT_DIR / "data" / "support.db")))

        def _int_env(name: str, default: int) -> int:
            raw = os.getenv(name, "").strip()
            if not raw:
                return default
            try:
                value = int(raw)
            except ValueError as exc:
                raise ConfigError(f"{name} 必须是整数，当前值：{raw}") from exc
            if value <= 0:
                raise ConfigError(f"{name} 必须大于 0，当前值：{value}")
            return value

        return cls(
            api_key=api_key,
            base_url=base_url,
            model=model,
            db_path=db_path,
            max_steps=_int_env("SUPPORT_AGENT_MAX_STEPS", 6),
            max_history_messages=_int_env("SUPPORT_AGENT_MAX_HISTORY", 24),
        )
