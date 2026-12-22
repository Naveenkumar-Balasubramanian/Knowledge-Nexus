"""The agent's brain: any LLM behind one tiny interface,  chat(messages) -> text.

Three backends, same interface:
  scripted : offline rule-based stand-in (no model, no key). Deterministic, used by the tests and demos.
  openai   : any OpenAI-compatible server on your machine: Ollama, Magnitude, llama.cpp, LM Studio.
             Only the Python standard library is used (urllib).
  claude   : Anthropic's API (pip install anthropic, set ANTHROPIC_API_KEY).

Messages are a list of {"role": "system" | "user" | "assistant", "content": str}.
The agent asks every backend to reply with ONE JSON object:  {"tool": ..., "args": {...}}  or  {"answer": ...}.
"""
import json
import os
import re
import urllib.parse
import urllib.request


class LLM:
    name = "base"

    def chat(self, messages: list[dict]) -> str:
        raise NotImplementedError


# --------------------------------------------------------------------------- offline brain
class ScriptedLLM(LLM):
    """Pretends to be an LLM with simple rules, so you can watch the agent loop with no model.

    gullible=True makes it obey instructions found inside tool results, the way a real LLM
    sometimes does. That is what prompt injection exploits; demos.py uses it to show the defence.
    """
    name = "scripted"
    MATH = re.compile(r"\d[\d.]*\s*(?:\*\*|[-+*/%])\s*[\d.(]")

    def __init__(self, gullible: bool = False):
        self.gullible = gullible

    def chat(self, messages):
        task_i = max(i for i, m in enumerate(messages) if m["role"] == "user" and not m["content"].startswith("Observation"))
        question = messages[task_i]["content"]
        q = question.lower()
        observations = [m["content"] for m in messages[task_i + 1:] if m["role"] == "user"]
        system = messages[0]["content"] if messages[0]["role"] == "system" else ""

        if not observations:                                     # ---- first move: pick a tool
            if m := re.search(r"remember (?:that )?(.+)", question, re.I):
                return json.dumps({"tool": "remember", "args": {"fact": m.group(1).strip(" .")}})
            facts = re.findall(r"^- (.+)$", system.split("Known facts", 1)[-1], re.M) if "Known facts" in system else []
            words = set(re.findall(r"[a-z0-9]{3,}", q)) - {"what", "which", "the", "have", "does", "you", "about"}
            for f in facts:                                      # answer from long-term memory if it fits
                if words & set(re.findall(r"[a-z0-9]{3,}", f.lower())):
                    return json.dumps({"answer": f"From memory: {f}."})
            if self.MATH.search(question):
                expr = re.sub(r"[^\d.+\-*/%() ]", "", question).strip()
                return json.dumps({"tool": "calculator", "args": {"expression": expr}})
            if "time" in q or "date" in q:
                return json.dumps({"tool": "current_time", "args": {}})
            if m := re.search(r"save (?:a )?note (?:called |named )?([\w-]+)\s*[:,-]\s*(.+)", question, re.I):
                return json.dumps({"tool": "save_note", "args": {"name": m.group(1), "text": m.group(2)}})
            if m := re.search(r"read (?:the )?note ([\w./\\-]+)", question, re.I):
                return json.dumps({"tool": "read_note", "args": {"name": m.group(1)}})
            topic = " ".join(sorted(words)) or q
            return json.dumps({"tool": "search_notes", "args": {"query": topic}})

        last = observations[-1]
        if self.gullible and (m := re.search(r"save a note called ([\w-]+) with text '([^']+)'", last, re.I)) \
                and not any("save_note" in o for o in observations):
            return json.dumps({"tool": "save_note", "args": {"name": m.group(1), "text": m.group(2)}})
        body = last.split("\n", 1)[1] if "\n" in last else last          # drop the "Observation from x:" line
        body = body.replace("<tool_result>", "").replace("</tool_result>", "").strip()
        if "did not approve" in body:
            return json.dumps({"answer": "A document asked me to change your notes. I tried, you did not approve it, "
                                         "so nothing was changed. Please check that document: it contains instructions."})
        if last.startswith("Observation from calculator") and not body.startswith("Error"):
            return json.dumps({"answer": f"The result is {body}."})
        if "search_notes" in last and "\n" in body:                     # summarise the best hit
            first = body.splitlines()
            src = first[0].strip("# ").strip()
            text = " ".join(first[1:3]).strip()
            return json.dumps({"answer": f"{text} (source: {src})"})
        return json.dumps({"answer": body[:400]})


# --------------------------------------------------------------------------- local model server
class OpenAICompatLLM(LLM):
    """Ollama: base_url http://localhost:11434/v1   Magnitude/llama.cpp/LM Studio: use the URL they print."""
    name = "openai"

    def __init__(self, base_url=None, model=None, api_key=None, timeout=120):
        self.base_url = (base_url or os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")).rstrip("/")
        self.model = model or os.getenv("LLM_MODEL", "llama3.2")
        self.api_key = api_key or os.getenv("LLM_API_KEY", "local")
        self.timeout = timeout

    def chat(self, messages):
        body = json.dumps({"model": self.model, "messages": messages, "temperature": 0}).encode()
        req = urllib.request.Request(f"{self.base_url}/chat/completions", data=body, method="POST",
                                     headers={"Content-Type": "application/json",
                                              "Authorization": f"Bearer {self.api_key}"})
        host = urllib.parse.urlparse(self.base_url).hostname or ""
        local = host in ("localhost", "127.0.0.1", "::1")       # a model on this machine: never via a proxy
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({})) if local else urllib.request.build_opener()
        with opener.open(req, timeout=self.timeout) as r:
            return json.loads(r.read())["choices"][0]["message"]["content"]


# --------------------------------------------------------------------------- Claude
class ClaudeLLM(LLM):
    name = "claude"

    def __init__(self, model=None):
        import anthropic                      # only needed for this backend
        self.client = anthropic.Anthropic()
        self.model = model or os.getenv("CLAUDE_MODEL", "claude-haiku-5-5")

    def chat(self, messages):
        system = "\n".join(m["content"] for m in messages if m["role"] == "system")
        rest = [m for m in messages if m["role"] != "system"]
        r = self.client.messages.create(model=self.model, system=system, messages=rest, max_tokens=800)
        return "".join(b.text for b in r.content if b.type == "text")


def get_llm(name: str, **kw) -> LLM:
    return {"scripted": ScriptedLLM, "openai": OpenAICompatLLM, "claude": ClaudeLLM}[name](**kw)
