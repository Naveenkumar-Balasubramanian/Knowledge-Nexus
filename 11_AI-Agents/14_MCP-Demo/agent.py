"""MCP demo agent: a chat loop where the "brain" decides which MCP tool to call.

    python agent.py                      # offline: a simple rule-based brain, no API key needed
    python agent.py --claude             # real LLM brain (needs: pip install anthropic, ANTHROPIC_API_KEY)
    python agent.py --ask "diagnose DEMA0000000000001"   # one question, then exit

Try:  list cars | diagnose DEMA0000000000001 | what is U0100 | clear DEMA0000000000002
"""
import argparse
import asyncio
import json
import os
import re
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name("server.py"))])
ALLOWED_TOOLS = {"list_vehicles", "read_vehicle", "lookup_dtc"}   # the agent may NOT call clear_dtcs on its own


def as_data(result):
    """Tool result -> Python data (or an error string)."""
    if result.is_error:
        return {"error": " ".join(getattr(c, "text", "") for c in result.content)}
    data = result.structured_content
    if data is None:                       # dict results arrive as JSON text
        text = "\n".join(getattr(c, "text", "") for c in result.content)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return text
    return data.get("result", data) if isinstance(data, dict) and list(data) == ["result"] else data


async def call(session, name, args):
    """Every tool call goes through here: one place to log and to enforce the allowlist."""
    if name not in ALLOWED_TOOLS:
        print(f"  [blocked] {name}{args}: not on the agent's allowlist, ask the human")
        return {"error": f"{name} is not allowed for this agent"}
    print(f"  [tool] {name}({json.dumps(args)})")
    return as_data(await session.call_tool(name, args))


# ------------------------------------------------------------ offline brain
async def rule_brain(session, question: str) -> str:
    q = question.upper()
    vin = re.search(r"\b[A-HJ-NPR-Z0-9]{17}\b", q)
    dtc = re.search(r"\b[PCBU][0-9A-F]{4}\b", q)
    if "CLEAR" in q and vin:
        await call(session, "clear_dtcs", {"vin": vin.group(), "confirm": True})
        return "I'm not allowed to clear codes. Run client.py or ask in Claude Desktop, where you approve it."
    if vin:
        car = await call(session, "read_vehicle", {"vin": vin.group()})
        if "error" in car:
            return car["error"]
        lines = [f"{car['model']} ({car['year']}), battery {car['battery_v']} V, {car['odometer_km']} km."]
        if car["battery_v"] < 12.2:
            lines.append("Battery is low: charge it first, low voltage can cause false network codes.")
        for code in car["stored_dtcs"] or []:
            d = await call(session, "lookup_dtc", {"code": code})
            lines.append(f"{code} [{d.get('severity', '?')}]: {d['meaning']}. Check: {', '.join(d.get('common_causes', []))}.")
        if not car["stored_dtcs"]:
            lines.append("No stored fault codes.")
        return "\n".join(lines)
    if dtc:
        d = await call(session, "lookup_dtc", {"code": dtc.group()})
        return d.get("error") or f"{d['code']}: {d['meaning']}" + (f" ({d['system']}, {d['severity']})" if d["known"] else "")
    if any(w in q for w in ("LIST", "CARS", "VEHICLES", "WHICH")):
        cars = await call(session, "list_vehicles", {})
        return "\n".join(f"{c['vin']}  {c['model']} {c['year']}" for c in cars)
    return "Try: list cars | diagnose <VIN> | what is P0301"


# ------------------------------------------------------------ Claude brain
async def claude_brain(session, question: str, history: list) -> str:
    import anthropic                                     # only needed in --claude mode
    client = anthropic.AsyncAnthropic()
    tools = [{"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
             for t in (await session.list_tools()).tools]  # MCP tool list -> Claude tool list, unchanged
    history.append({"role": "user", "content": question})
    while True:
        reply = await client.messages.create(model=os.getenv("CLAUDE_MODEL", "claude-haiku-5-5"),
                                             max_tokens=800, tools=tools, messages=history)
        history.append({"role": "assistant", "content": reply.content})
        uses = [b for b in reply.content if b.type == "tool_use"]
        if not uses:
            return "".join(b.text for b in reply.content if b.type == "text")
        results = []
        for u in uses:
            out = await call(session, u.name, u.input)
            results.append({"type": "tool_result", "tool_use_id": u.id, "content": json.dumps(out)})
        history.append({"role": "user", "content": results})


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--claude", action="store_true", help="use Claude as the brain")
    ap.add_argument("--ask", help="ask one question and exit")
    args = ap.parse_args()
    async with stdio_client(SERVER) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            history: list = []
            print("Garage agent ready (" + ("Claude" if args.claude else "rule-based") + " brain). Empty line quits.")
            while True:
                question = args.ask or input("\nyou> ").strip()
                if not question:
                    break
                answer = await (claude_brain(session, question, history) if args.claude else rule_brain(session, question))
                print("agent> " + answer.replace("\n", "\n       "))
                if args.ask:
                    break


if __name__ == "__main__":
    asyncio.run(main())
