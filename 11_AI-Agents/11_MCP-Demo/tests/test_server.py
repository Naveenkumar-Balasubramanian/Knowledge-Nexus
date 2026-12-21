"""Tests: start the real server over stdio and check each feature. Run: python -m pytest -q"""
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parents[1]
SERVER = StdioServerParameters(command=sys.executable, args=[str(HERE / "server.py")])


def data(result):
    """Tool result -> Python data (structured content, or the JSON text a dict tool returns)."""
    if result.structured_content is not None:
        sc = result.structured_content
        return sc.get("result", sc) if list(sc) == ["result"] else sc
    return json.loads(result.content[0].text)


def run(check):
    """Open a session, run one async check function with it."""
    async def go():
        async with stdio_client(SERVER) as (r, w):
            async with ClientSession(r, w) as s:
                await s.initialize()
                return await check(s)
    return asyncio.run(go())


def test_discovery_lists_tools_resources_prompts():
    async def check(s):
        tools = {t.name for t in (await s.list_tools()).tools}
        prompts = {p.name for p in (await s.list_prompts()).prompts}
        resources = {str(r.uri) for r in (await s.list_resources()).resources}
        return tools, prompts, resources
    tools, prompts, resources = run(check)
    assert tools == {"list_vehicles", "read_vehicle", "lookup_dtc", "clear_dtcs"}
    assert prompts == {"diagnose"}
    assert "garage://dtc-table" in resources


def test_lookup_known_and_bad_code():
    async def check(s):
        return await s.call_tool("lookup_dtc", {"code": "p0301"}), await s.call_tool("lookup_dtc", {"code": "../x"})
    good, bad = run(check)
    assert not good.is_error and data(good)["meaning"] == "Misfire on cylinder 1"
    assert bad.is_error


def test_read_vehicle_rejects_unknown_vin():
    async def check(s):
        return await s.call_tool("read_vehicle", {"vin": "ZZZZ0000000000000"})
    assert run(check).is_error


def test_clear_needs_confirm():
    async def check(s):
        vin = "DEMA0000000000001"
        first = await s.call_tool("clear_dtcs", {"vin": vin})
        before = data(await s.call_tool("read_vehicle", {"vin": vin}))["stored_dtcs"]
        await s.call_tool("clear_dtcs", {"vin": vin, "confirm": True})
        after = data(await s.call_tool("read_vehicle", {"vin": vin}))["stored_dtcs"]
        return first, before, after
    first, before, after = run(check)
    assert "Not cleared" in data(first)
    assert before == ["P0301", "P0171"] and after == []


def test_resource_template_and_prompt():
    async def check(s):
        res = await s.read_resource("garage://vehicle/DEMA0000000000002")
        prompt = await s.get_prompt("diagnose", {"vin": "DEMA0000000000002"})
        return res.contents[0].text, prompt.messages[0].content.text
    text, prompt = run(check)
    assert "U0100" in text
    assert "read_vehicle" in prompt
