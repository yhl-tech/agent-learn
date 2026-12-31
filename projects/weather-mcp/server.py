"""天气 MCP Server：城市定位 -> 查询 Open-Meteo -> 返回结构化天气。"""

import math
import re
from typing import Any

import httpx2
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT_SECONDS = 15

server = MCPServer("weather-mcp")

WEATHER_DESCRIPTIONS = {
    0: "晴",
    1: "大部晴朗",
    2: "多云",
    3: "阴",
    45: "雾",
    48: "雾凇",
    51: "小毛毛雨",
    53: "中等毛毛雨",
    55: "强毛毛雨",
    56: "小冻毛毛雨",
    57: "强冻毛毛雨",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    66: "小冻雨",
    67: "强冻雨",
    71: "小雪",
    73: "中雪",
    75: "大雪",
    77: "雪粒",
    80: "小阵雨",
    81: "中等阵雨",
    82: "强阵雨",
    85: "小阵雪",
    86: "强阵雪",
    95: "雷暴",
    96: "雷暴伴小冰雹",
    99: "雷暴伴大冰雹",
}


async def _request_json(
    client: httpx2.AsyncClient, url: str, params: dict[str, Any]
) -> dict[str, Any]:
    """区分网络失败、服务限流和返回格式异常。"""
    try:
        response = await client.get(url, params=params)
        response.raise_for_status()
    except httpx2.TimeoutException as exc:
        raise ToolError("天气服务请求超时，请稍后重试。") from exc
    except httpx2.HTTPStatusError as exc:
        if exc.response.status_code == 429:
            message = "天气服务请求过于频繁，请稍后重试。"
        else:
            message = f"天气服务返回 HTTP {exc.response.status_code}，请稍后重试。"
        raise ToolError(message) from exc
    except httpx2.RequestError as exc:
        raise ToolError("无法连接天气服务，请检查网络连接。") from exc

    try:
        data = response.json()
    except ValueError as exc:
        raise ToolError("天气服务返回了无法解析的 JSON。") from exc
    if not isinstance(data, dict):
        raise ToolError("天气服务返回格式异常，预期为 JSON 对象。")
    if data.get("error"):
        raise ToolError("天气服务无法处理当前查询，请检查城市和查询参数。")
    return data


def _location_info(location: dict[str, Any]) -> dict[str, Any]:
    return {
        "name": location.get("name"),
        "region": location.get("admin1"),
        "country": location.get("country"),
        "country_code": location.get("country_code"),
        "latitude": location.get("latitude"),
        "longitude": location.get("longitude"),
    }


def _description(code: Any) -> str:
    if code is None:
        return "暂无天气状况数据"
    return WEATHER_DESCRIPTIONS.get(code, f"未知天气代码：{code}")


def _daily_value(daily: dict[str, Any], name: str) -> Any:
    values = daily.get(name)
    return values[0] if isinstance(values, list) and values else None


@server.tool()
async def get_weather(
    city: str, country_code: str = "CN", region: str | None = None
) -> dict[str, Any]:
    """查询城市当前天气和今日预报，支持中文或英文城市名。

    country_code 是两位国家代码，默认 CN（中国），例如 US、FR、JP。
    重名城市可用 region 指定省、州，例如 city=北京、region=北京市。
    返回实际匹配地点、数据时间、摄氏温度、湿度、风速和今日降水概率。
    使用城市搜索排名第一的匹配，回答前请核对返回的 location；其他匹配
    位于 alternative_locations。数据来自 Open-Meteo 天气模型。
    """
    city = city.strip()
    country_code = country_code.strip().upper()
    if len(city) < 2 or len(city) > 80:
        raise ToolError("城市名称应为 2–80 个字符，例如北京、上海或 Tokyo。")
    if not re.fullmatch(r"[A-Z]{2}", country_code):
        raise ToolError("country_code 应为两位国家代码，例如 CN、US 或 JP。")
    if region is not None:
        region = region.strip()
        if len(region) > 80:
            raise ToolError("region 不能超过 80 个字符。")
    search_name = f"{city}, {region}" if region else city

    async with httpx2.AsyncClient(timeout=REQUEST_TIMEOUT_SECONDS) as client:
        geocoding = await _request_json(
            client,
            GEOCODING_URL,
            {
                "name": search_name,
                "count": 5,
                "language": "zh",
                "countryCode": country_code,
            },
        )
        locations = geocoding.get("results", [])
        # isinstance(值, 类型) 判断是否属于指定类型：这里检查 locations 是否为 list。
        # not 将判断结果取反，所以不是列表时才进入这个 if；空列表 [] 也能通过类型检查。
        if not isinstance(locations, list):
            raise ToolError("城市定位服务返回格式异常。")
        # 类型检查通过后，再判断列表是否为空：[] 会进入这里，表示没有找到城市。
        if not locations:
            raise ToolError(
                f"未找到城市 {search_name!r}（国家代码 {country_code}）。"
                "请尝试去掉市字、使用英文名称，或确认国家代码。"
            )
        location = locations[0]
        if not isinstance(location, dict):
            raise ToolError("城市定位服务未返回有效地点。")
        for field, limit in (("latitude", 90), ("longitude", 180)):
            value = location.get(field)
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or abs(value) > limit
            ):
                raise ToolError("城市定位服务未返回有效经纬度。")

        forecast = await _request_json(
            client,
            FORECAST_URL,
            {
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current": (
                    "temperature_2m,relative_humidity_2m,apparent_temperature,"
                    "weather_code,wind_speed_10m,precipitation"
                ),
                "daily": (
                    "temperature_2m_max,temperature_2m_min,"
                    "precipitation_probability_max,weather_code"
                ),
                "forecast_days": 1,
                "timezone": "auto",
                "temperature_unit": "celsius",
                "wind_speed_unit": "ms",
            },
        )

    current = forecast.get("current")
    if not isinstance(current, dict) or not current.get("time"):
        raise ToolError("天气服务未返回有效的当前天气。")
    daily = forecast.get("daily")
    if not isinstance(daily, dict):
        daily = {}

    return {
        "query": search_name,
        "location": _location_info(location),
        "alternative_locations": [
            _location_info(item) for item in locations[1:] if isinstance(item, dict)
        ],
        "timezone": forecast.get("timezone"),
        "current": {
            "time": current["time"],
            "interval_seconds": current.get("interval"),
            "weather": _description(current.get("weather_code")),
            "weather_code": current.get("weather_code"),
            "temperature_c": current.get("temperature_2m"),
            "feels_like_c": current.get("apparent_temperature"),
            "humidity_percent": current.get("relative_humidity_2m"),
            "wind_speed_m_s": current.get("wind_speed_10m"),
            "precipitation_mm": current.get("precipitation"),
        },
        "today": {
            "date": _daily_value(daily, "time"),
            "weather": _description(_daily_value(daily, "weather_code")),
            "temperature_max_c": _daily_value(daily, "temperature_2m_max"),
            "temperature_min_c": _daily_value(daily, "temperature_2m_min"),
            "precipitation_probability_percent": _daily_value(
                daily, "precipitation_probability_max"
            ),
        },
        "source": {
            "provider": "Open-Meteo",
            "forecast_api": FORECAST_URL,
            "geocoding_api": GEOCODING_URL,
            "note": "当前天气基于天气模型数据；缺失字段返回 null，不推测数值。",
        },
    }


if __name__ == "__main__":
    # stdio 使用 stdout 传输协议消息；日志使用 stderr。
    #启动服务，通过标准输入输出接收请求、返回结果。
    server.run(transport="stdio")
