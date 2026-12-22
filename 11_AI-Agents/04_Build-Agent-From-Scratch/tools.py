"""Tools: plain Python functions the agent may call.

@tool reads a function's type hints and docstring and builds the description the LLM sees
(name, what it does, parameters as JSON schema). This is what frameworks and MCP do for you.
"""
import ast
import inspect
import operator
import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable

NOTES = Path(__file__).resolve().parent / "notes"
JSON_TYPES = {str: "string", int: "integer", float: "number", bool: "boolean"}


@dataclass
class Tool:
    name: str
    description: str
    params: dict                      # JSON schema of the arguments
    func: Callable
    side_effect: bool = False         # True = changes something: needs a human "yes"
    required: list = field(default_factory=list)

    def spec(self) -> dict:
        return {"name": self.name, "description": self.description,
                "parameters": {"type": "object", "properties": self.params, "required": self.required},
                "changes_data": self.side_effect}


REGISTRY: dict[str, Tool] = {}


def tool(side_effect: bool = False):
    """Decorator: register a function as a tool."""
    def wrap(fn):
        sig = inspect.signature(fn)
        params, required = {}, []
        for p in sig.parameters.values():
            params[p.name] = {"type": JSON_TYPES.get(p.annotation, "string")}
            if p.default is inspect.Parameter.empty:
                required.append(p.name)
        doc = inspect.getdoc(fn) or fn.__name__
        REGISTRY[fn.__name__] = Tool(fn.__name__, doc.splitlines()[0], params, fn, side_effect, required)
        return fn
    return wrap


def validate(t: Tool, args: dict) -> dict:
    """Check the model's arguments against the schema before running anything."""
    if not isinstance(args, dict):
        raise ValueError("args must be a JSON object")
    unknown = set(args) - set(t.params)
    missing = set(t.required) - set(args)
    if unknown or missing:
        raise ValueError(f"unknown args {sorted(unknown)} / missing args {sorted(missing)}")
    py = {v: k for k, v in JSON_TYPES.items()}
    for k, v in args.items():
        want = py[t.params[k]["type"]]
        if want is float and isinstance(v, int):
            continue
        if not isinstance(v, want) or (want is int and isinstance(v, bool)):
            raise ValueError(f"{k} must be {t.params[k]['type']}")
    return args


# --------------------------------------------------------------------------- the tools
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Mod: operator.mod, ast.Pow: operator.pow, ast.USub: operator.neg, ast.UAdd: operator.pos}


@tool()
def calculator(expression: str) -> str:
    """Evaluate arithmetic like (17 * 23) + 4. Only numbers and + - * / % ** ( ) are allowed."""
    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            if isinstance(n.op, ast.Pow) and abs(ev(n.right)) > 100:
                raise ValueError("exponent too large")
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.operand))
        raise ValueError("only arithmetic is allowed")      # no names, calls, attributes: no eval() holes
    if len(expression) > 200:
        raise ValueError("expression too long")
    return str(ev(ast.parse(expression, mode="eval").body))


@tool()
def current_time() -> str:
    """Return the current local date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M")


@tool()
def search_notes(query: str) -> str:
    """Search the notes folder by keywords and return the best matching paragraphs with their file names."""
    words = set(re.findall(r"[a-z0-9]{3,}", query.lower()))
    hits = []
    for f in sorted(NOTES.glob("*.md")):
        for para in f.read_text(encoding="utf-8").split("\n\n"):
            score = len(words & set(re.findall(r"[a-z0-9]{3,}", para.lower())))
            if score:
                hits.append((score, f.name, para.strip()))
    hits.sort(key=lambda h: -h[0])
    return "\n\n".join(f"# {name}\n{para}" for _, name, para in hits[:2]) or "No matching notes."


def _safe_note_path(name: str) -> Path:
    """Only plain names inside notes/: blocks ../../etc/passwd and absolute paths."""
    if not re.fullmatch(r"[\w-]{1,40}(\.md)?", name):
        raise ValueError("note name may only use letters, digits, _ and -")
    return NOTES / (name if name.endswith(".md") else name + ".md")


@tool()
def read_note(name: str) -> str:
    """Read one note from the notes folder by its name, e.g. secure-boot."""
    p = _safe_note_path(name)
    if not p.exists():
        raise ValueError(f"no note called {name}; use search_notes")
    return p.read_text(encoding="utf-8")


@tool(side_effect=True)
def save_note(name: str, text: str) -> str:
    """Create or overwrite a note in the notes folder. Changes files: needs the user's approval."""
    p = _safe_note_path(name)
    p.write_text(text + "\n", encoding="utf-8")
    return f"saved {p.name} ({len(text)} characters)"
