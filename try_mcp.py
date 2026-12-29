import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    # Start server.py as its own process, like an AI app would.
    params = StdioServerParameters(command=sys.executable, args=["server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            for t in tools.tools:
                print("TOOL:", t.name, "-", t.description.splitlines()[0])

            r = await session.call_tool("list_datasets", {"dataverse": "TinySocial"})
            print("list_datasets ->", r.structured_content)

            r = await session.call_tool("run_readonly_query",
                                        {"statement": "DROP DATASET TinySocial.FacebookUsers;"})
            print("run_readonly_query ->", r.structured_content)


asyncio.run(main())
