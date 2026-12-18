# 天气助手：大模型、MCP Client、Server 与 TRAE 接入

一个独立的 Python 学习应用，使用 MCP Python SDK 2.3.0。`agent.py` 通过 MCP Client 发现工具，把工具定义提供给大模型，执行模型选择的工具，再让模型根据结果回答。支持自然语言提问、多城市比较和连续追问。

Server 提供 `get_weather(city, country_code="CN", region=None)`，查询当前天气和今日预报。

数据来自 [Open-Meteo](https://open-meteo.com/)，学习和非商业使用无需 API Key。需要联网；当前天气基于天气模型数据，返回模型数据的当地时间，不把它描述成观测站实时读数。服务使用条件见 [Open-Meteo 条款](https://open-meteo.com/en/terms)。

## 文件和角色

| 文件或对象 | 角色 | 作用 |
| --- | --- | --- |
| `agent.py` 整个程序 | 天气助手 Host | 管理模型、MCP 会话、工具执行和对话历史 |
| `agent.py` 中的 `Client(params)` | MCP Client | 连接 Server、发现工具、执行模型选择的工具 |
| `llm.py` | 模型接口 | 调用支持 Tool Calling 的 OpenAI 兼容模型服务 |
| `server.py` 运行的进程 | MCP Server | 定位城市、查询外部天气 API、返回天气 |
| `client.py` 整个程序 | 测试用 Host | 启动 Server、调用工具、显示结果 |
| `client.py` 中的 `Client(params)` | MCP Client | 建立 MCP 会话、发现和调用工具 |
| `trae_mcp.json` | TRAE 配置示例 | 指定 Python 和 Server 的启动路径 |

运行 `agent.py` 时，MCP Client 是应用的运行时组件，每轮天气查询都通过它执行。接入 TRAE 后，TRAE 是 Host，由 TRAE 管理客户端连接；TRAE 配置只需指向 `server.py`。

## 安装

需要 Python 3.11 或更新版本。运行环境放在仓库的 `.tools/venvs/`，与其他学习项目分开。

```bash
cd /Users/bytedance/Desktop/code/agent
python3 -m venv .tools/venvs/weather-mcp
.tools/venvs/weather-mcp/bin/python -m pip install -r projects/weather-mcp/requirements.txt
```

如果本机 `python3` 版本较旧，创建环境时使用可用的 Python 3.11+ 解释器。

## 运行天气助手（实际使用 MCP Client）

模型需要 API Key，并可能按模型服务商规则产生调用费用；Open-Meteo 天气查询无需 Key。配置优先级为 **环境变量 → 本项目 `.env` → 仓库 `python-agent-learning/.env`**。已有学习仓库配置时可以直接运行；否则将 `.env.example` 复制为 `.env` 并填写，模型必须支持 Tool Calling。

单次提问，`--verbose` 可以看见模型实际触发的 MCP 调用：

```bash
cd /Users/bytedance/Desktop/code/agent
.tools/venvs/weather-mcp/bin/python -B projects/weather-mcp/agent.py --verbose "北京今天需要带伞吗？请注明天气数据时间。"
.tools/venvs/weather-mcp/bin/python -B projects/weather-mcp/agent.py --verbose "比较北京和上海今天的天气，哪里更暖和？"
```

进入多轮对话：

```bash
.tools/venvs/weather-mcp/bin/python -B projects/weather-mcp/agent.py --verbose
```

可以依次输入“北京今天的天气怎么样？”、“那上海呢？”、“哪个更适合户外活动？”。输入 `exit`、`quit` 或 `q` 退出。对话历史保存在内存中，退出后不保存。

实际调用链：

```text
用户问题 → Host 调用模型（附 MCP 发现的工具定义）
        → 模型返回 tool_calls
        → Host 使用 MCP Client.call_tool 调用 Server
        → Server 查询 Open-Meteo 并返回天气
        → Host 将 tool 结果回传模型 → 自然语言回答
```

整个对话复用同一 MCP 会话。工具返回错误或模型产生无效参数时，会把错误交给模型处理；每轮最多 4 轮工具请求，之后要求模型直接回答，并设置 180 秒整轮超时。模型请求失败的轮次不写入历史，之前成功的对话仍可继续使用。问候或概念问题可以直接由模型回答。

## 独立测试 MCP 通信

```bash
cd /Users/bytedance/Desktop/code/agent
.tools/venvs/weather-mcp/bin/python -B projects/weather-mcp/client.py 北京
.tools/venvs/weather-mcp/bin/python -B projects/weather-mcp/client.py 上海
.tools/venvs/weather-mcp/bin/python -B projects/weather-mcp/client.py Tokyo --country-code JP
.tools/venvs/weather-mcp/bin/python -B projects/weather-mcp/client.py 北京 --region 北京市
```

Client 会自动启动并连接 `server.py`，结束时关闭子进程。无需另开终端启动 Server。工具列表写入 stderr，天气 JSON 写入 stdout。

直接运行 `server.py` 时，它等待 stdin 上的 MCP 请求，没有立即显示天气是正常行为。

## 接入 TRAE 编辑器

1. 打开 **设置 → MCP → 添加 → 手动添加**。
2. 粘贴本目录 `trae_mcp.json` 的内容并确认。
3. 连接成功后，可以看到 `get_weather` 工具。
4. 在对话中要求：**“使用 weather MCP 查询北京当前天气和今日预报，注明数据时间。”**

配置中的路径对应当前机器。如果移动项目，修改 Python 和 `server.py` 的路径。该配置供手动导入，未修改其他 MCP 配置。

## 参数和返回值

- `city`：中文或英文城市名，2–80 个字符。
- `country_code`：两位国家代码，默认 `CN`；查询国外城市需修改，例如 `JP`、`US`、`FR`。
- `region`：可选的省或州；重名城市可指定，例如 `北京市`。

服务采用城市搜索排名第一的匹配，并返回 `location` 和 `alternative_locations`。回答前应核对实际地点；若不符合目标，补充省或州重新查询。中文城市名称无法匹配时，可以去掉“市”或改用英文名称。

返回内容包括：

- `location`：实际城市、行政区、国家和经纬度。
- `timezone`、`current.time`：当地时区和当前天气数据时间。
- `current`：天气状况、摄氏温度、体感温度、相对湿度、风速（m/s）、该时间间隔降水量（mm）。
- `today`：当日最高/最低温度、天气状况和最大降水概率。
- `source`：天气来源及说明。

缺失数值返回 `null`；输入错误、找不到城市、网络超时、上游限流或格式异常会返回 MCP 工具错误，不填充示例天气。`client.py` 固定调用查询工具，用于验证通信；应用入口 `agent.py` 由模型决定是否调用工具及使用什么参数。两者都自动启动 Server，无需另外运行 `server.py`。

## 数据与协议资料

- [Open-Meteo 天气 API](https://open-meteo.com/en/docs)
- [Open-Meteo 城市定位 API](https://open-meteo.com/en/docs/geocoding-api)
- [MCP Python SDK Client](https://py.sdk.modelcontextprotocol.io/client/)
- [TRAE 添加 MCP Server](https://docs.trae.cn/ide/add-mcp-servers)
