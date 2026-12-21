"""MCP demo server: a tiny "garage" that any MCP client (Claude Desktop, VS Code, client.py) can use.

It shows the three things an MCP server can offer:
  * TOOLS     - functions the AI can call        (list_vehicles, read_vehicle, lookup_dtc, clear_dtcs)
  * RESOURCES - read-only data the app can load  (garage://dtc-table, garage://vehicle/{vin})
  * PROMPTS   - ready-made prompt templates       (diagnose)

Run it on its own (it then waits for a client on stdin/stdout):
    python server.py
Normally you don't start it yourself: the client starts it as a child process.
"""
import json
import re
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

DATA_FILE = Path(__file__).with_name("data") / "garage.json"
GARAGE = json.loads(DATA_FILE.read_text(encoding="utf-8"))
VIN_RE = re.compile(r"^[A-HJ-NPR-Z0-9]{17}$")      # 17 chars, no I, O, Q (like real VINs)
DTC_RE = re.compile(r"^[PCBU][0-9A-F]{4}$")          # e.g. P0301

server = MCPServer(
    "garage-demo",
    instructions="Fake vehicle garage. Use list_vehicles first, then read_vehicle and lookup_dtc.",
)


def _check_vin(vin: str) -> str:
    """Validate input before touching data: never trust what the model sends."""
    vin = vin.strip().upper()
    if not VIN_RE.match(vin):
        raise ToolError("VIN must be 17 characters (letters and digits, no I/O/Q).")
    if vin not in GARAGE["vehicles"]:
        raise ToolError(f"Unknown VIN {vin}. Call list_vehicles to see the VINs.")
    return vin


# ---------------------------------------------------------------- TOOLS
@server.tool()
def list_vehicles() -> list[dict]:
    """List every vehicle in the garage with its VIN, model and year."""
    return [{"vin": vin, "model": v["model"], "year": v["year"]} for vin, v in GARAGE["vehicles"].items()]


@server.tool()
def read_vehicle(vin: str) -> dict:
    """Read one vehicle: battery voltage, odometer and the stored fault codes (DTCs)."""
    vin = _check_vin(vin)
    return {"vin": vin, **GARAGE["vehicles"][vin]}


@server.tool()
def lookup_dtc(code: str) -> dict:
    """Explain a diagnostic trouble code (DTC) such as P0301: meaning, system, likely causes, severity."""
    code = code.strip().upper()
    if not DTC_RE.match(code):
        raise ToolError("A DTC looks like P0301: one of P/C/B/U and four hex digits.")
    info = GARAGE["dtcs"].get(code)
    if info is None:
        return {"code": code, "meaning": "Not in this demo table.", "known": False}
    return {"code": code, "known": True, **info}


@server.tool()
def clear_dtcs(vin: str, confirm: bool = False) -> str:
    """Clear the stored fault codes of one vehicle. Changes data: needs confirm=true."""
    vin = _check_vin(vin)
    if not confirm:
        return "Not cleared. This changes the vehicle record; call again with confirm=true."
    count = len(GARAGE["vehicles"][vin]["stored_dtcs"])
    GARAGE["vehicles"][vin]["stored_dtcs"] = []     # in memory only: restart the server to undo
    return f"Cleared {count} code(s) on {vin}."


# ------------------------------------------------------------ RESOURCES
@server.resource("garage://dtc-table", mime_type="application/json")
def dtc_table() -> str:
    """The whole DTC table this garage knows."""
    return json.dumps(GARAGE["dtcs"], indent=2)


@server.resource("garage://vehicle/{vin}", mime_type="application/json")
def vehicle_resource(vin: str) -> str:
    """One vehicle record, addressed by URI (a resource template)."""
    return json.dumps(read_vehicle(vin), indent=2)


# -------------------------------------------------------------- PROMPTS
@server.prompt()
def diagnose(vin: str) -> str:
    """A ready-made prompt that asks the model to diagnose one vehicle with the tools above."""
    return (
        f"Diagnose vehicle {vin}. First call read_vehicle, then lookup_dtc for every stored code. "
        "Give the most likely cause first, say how urgent it is, and do NOT clear codes unless I ask."
    )


if __name__ == "__main__":
    server.run()   # stdio transport: talks JSON-RPC over stdin/stdout
