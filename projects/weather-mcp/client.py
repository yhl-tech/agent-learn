"""测试用 Host：创建 MCP Client，启动天气 Server，调用查询工具。"""

import argparse
import asyncio
import json
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.types import TextContent


async def main() -> int:
    parser = argparse.ArgumentParser(description="通过 MCP 查询城市天气")
    parser.add_argument("city", nargs="?", default="北京", help="城市名，默认北京")
    parser.add_argument("--country-code", default="CN", help="两位国家代码，默认 CN")
    parser.add_argument("--region", help="省或州，用来区分重名城市")
    args = parser.parse_args()

    params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("server.py"))],
        env={"PYTHONDONTWRITEBYTECODE": "1"},
    )
    # client 是明确的 MCP Client 对象；本文件中的应用扮演 Host。
    async with Client(params) as client:
        tools = await client.list_tools()
        print("MCP 工具:", [tool.name for tool in tools.tools], file=sys.stderr)
        result = await client.call_tool(
            "get_weather",
            {"city": args.city, "country_code": args.country_code, "region": args.region},
        )
        if result.is_error:
            for content in result.content:
                if isinstance(content, TextContent):
                    print(content.text, file=sys.stderr)
            return 1
        print(json.dumps(result.structured_content, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
