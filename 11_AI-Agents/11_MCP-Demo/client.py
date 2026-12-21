"""MCP demo client: starts server.py, discovers what it offers, and uses each kind of feature once.

    python client.py

This is exactly what Claude Desktop or VS Code do behind the scenes, minus the AI model.
"""
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name("server.py"))])


def show(result) -> str:
    """Turn a tool result into text (tools return a list of content blocks)."""
    if result.is_error:
        return "ERROR: " + " ".join(getattr(c, "text", "") for c in result.content)
    if result.structured_content is not None:
        return json.dumps(result.structured_content, indent=2)
    text = "\n".join(getattr(c, "text", str(c)) for c in result.content)
    try:
        return json.dumps(json.loads(text), indent=2)     # dict results arrive as JSON text
    except json.JSONDecodeError:
        return text


async def main() -> None:
    async with stdio_client(SERVER) as (read, write):          # 1. start the server as a child process
        async with ClientSession(read, write) as session:
            init = await session.initialize()                  # 2. handshake: versions + capabilities
            print(f"Connected to '{init.server_info.name}' (protocol {init.protocol_version})\n")

            print("== TOOLS ==")                                # 3. discovery
            for t in (await session.list_tools()).tools:
                print(f"  {t.name:14} {t.description}")
            print("\n== RESOURCES ==")
            for r in (await session.list_resources()).resources:
                print(f"  {r.uri}")
            for rt in (await session.list_resource_templates()).resource_templates:
                print(f"  {rt.uri_template}   (template)")
            print("\n== PROMPTS ==")
            for p in (await session.list_prompts()).prompts:
                print(f"  {p.name:14} {p.description}")

            print("\n-- call list_vehicles")                     # 4. use them
            print(show(await session.call_tool("list_vehicles", {})))
            print("\n-- call read_vehicle(DEMA0000000000001)")
            print(show(await session.call_tool("read_vehicle", {"vin": "DEMA0000000000001"})))
            print("\n-- call lookup_dtc(P0301)")
            print(show(await session.call_tool("lookup_dtc", {"code": "P0301"})))
            print("\n-- call lookup_dtc('../../etc/passwd')   (bad input is rejected by the server)")
            print(show(await session.call_tool("lookup_dtc", {"code": "../../etc/passwd"})))
            print("\n-- call clear_dtcs without confirm   (a change needs an explicit yes)")
            print(show(await session.call_tool("clear_dtcs", {"vin": "DEMA0000000000001"})))

            print("\n-- read resource garage://vehicle/DEMA0000000000002")
            res = await session.read_resource("garage://vehicle/DEMA0000000000002")
            print(res.contents[0].text)

            print("\n-- get prompt diagnose(vin=DEMA0000000000002)")
            prompt = await session.get_prompt("diagnose", {"vin": "DEMA0000000000002"})
            print(prompt.messages[0].content.text)


if __name__ == "__main__":
    asyncio.run(main())
