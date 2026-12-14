"""Check the MCP HTTP transport and list its advertised tools/resources/prompts."""

import asyncio
import os
import sys

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from mcp.client.streamable_http import streamablehttp_client


async def check_session(session: ClientSession, label: str) -> None:
    await session.initialize()
    tools = await session.list_tools()
    resources = await session.list_resources()
    prompts = await session.list_prompts()
    print(f"{label} tools:", ", ".join(tool.name for tool in tools.tools))
    print(f"{label} resources:", ", ".join(str(item.uri) for item in resources.resources))
    print(f"{label} prompts:", ", ".join(item.name for item in prompts.prompts))
    result = await session.call_tool("search_products", {"category": "foundation", "in_stock_only": True})
    print(f"{label} product search:", "passed" if not result.isError else "failed")


async def main() -> None:
    async with streamablehttp_client("http://127.0.0.1:8000/mcp") as (read, write, _):
        async with ClientSession(read, write) as session:
            await check_session(session, "HTTP")

    parameters = StdioServerParameters(command=sys.executable, args=["-m", "app.mcp_server"], env=os.environ.copy())
    async with stdio_client(parameters) as (read, write):
        async with ClientSession(read, write) as session:
            await check_session(session, "stdio")


if __name__ == "__main__":
    asyncio.run(main())
