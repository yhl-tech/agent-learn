"""工具包入口。

这个文件有一个"副作用"：import 它就会触发装饰器执行，把工具注册进 REGISTRY。
所以 agent.py 只需要 import 一次 `app.tools`，所有工具就都就绪了。

真实的 Django/FastAPI 项目也常用这个模式（app 加载时自动发现路由/任务/信号），
好处是新增工具不需要改任何集中配置。
"""

from app.tools.base import REGISTRY, Tool, ToolCall, all_schemas, dispatch, tool

# 顺序无关，但必须被 import —— 否则装饰器不会执行，工具就不会出现在 REGISTRY 里。
from . import order_tools, refund_tools  # noqa: F401

__all__ = [
    "REGISTRY",
    "Tool",
    "ToolCall",
    "all_schemas",
    "dispatch",
    "tool",
]
