"""统一异常定义。

为什么单独放一个模块：
1. 工具层、数据层、模型层都要抛"业务错误"，如果各自定义异常，
   上层就得 import 一堆模块才能 except；
2. 这个模块不 import 任何业务代码，所以谁都可以安全地引用它，
   不会出现循环导入；
3. 异常本身就是一种契约 —— 集中在一处，能一眼看出这个服务有哪几类失败。
"""

from __future__ import annotations


class ConfigError(RuntimeError):
    """配置缺失或非法。属于启动阶段就应该暴露的问题。"""


class ModelError(RuntimeError):
    """模型服务调用失败（超时、限流、鉴权、返回格式异常）。

    这类错误通常可以直接展示给用户，所以消息文案要写成人话，
    且绝不能把 API Key、请求头、原始响应体拼进去。
    """


class AgentError(RuntimeError):
    """一轮对话没能正常完成（超步数、模型空回答等）。

    和 ModelError 的区别：ModelError 是"模型服务端有问题"，
    AgentError 是"我们自己的编排逻辑走到了边界"。
    """


class ToolError(Exception):
    """工具执行中可预期的业务失败。

    这是整个项目最关键的异常类型：

    - 它会被 dispatch 捕获，转成 JSON 回填给模型，而不是让程序崩掉；
    - 模型看到 error_code 和 message 后，有机会自己修正参数再试一次；
    - 所以 message 是写给"模型"看的，要说明"哪里不对、应该怎么改"。

    对应地，代码 bug（KeyError、TypeError、数据库宕机）不应该用这个异常，
    那些错误要冒泡到最外层记日志，不能伪装成"业务失败"让模型反复重试。
    """

    def __init__(self, code: str, message: str, *, retryable: bool = True) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        # retryable=False 会明确告诉模型"别再试了"，避免它在同一个错误上空转。
        self.retryable = retryable

    def to_payload(self) -> dict[str, object]:
        """转成回填给模型的 JSON 结构。"""
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "retryable": self.retryable,
            }
        }
