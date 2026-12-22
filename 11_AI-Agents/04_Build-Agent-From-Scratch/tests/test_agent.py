"""Run: python -m pytest -q"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tools                                     # noqa: E402
from agent import Agent, parse_reply             # noqa: E402
from llm import LLM, ScriptedLLM                 # noqa: E402
from memory import LongTermMemory                # noqa: E402


class FakeLLM(LLM):
    """Replays fixed replies, to test the loop itself."""
    def __init__(self, replies):
        self.replies = list(replies)
        self.seen = []

    def chat(self, messages):
        self.seen.append(messages[-1]["content"])
        return self.replies.pop(0) if self.replies else '{"tool": "calculator", "args": {"expression": "1+1"}}'


def test_tool_schema_from_type_hints():
    spec = tools.REGISTRY["save_note"].spec()
    assert spec["parameters"]["required"] == ["name", "text"]
    assert spec["parameters"]["properties"]["name"]["type"] == "string" and spec["changes_data"] is True


@pytest.mark.parametrize("bad", ["__import__('os').system('id')", "open('x')", "2**10000", "a+1"])
def test_calculator_rejects_code(bad):
    with pytest.raises((ValueError, SyntaxError)):
        tools.calculator(bad)


def test_math_question_uses_calculator():
    r = Agent(ScriptedLLM(), verbose=False).run("What is (17*23)+4?")
    assert r.answer == "The result is 395." and r.steps == 2
    assert [e["tool"] for e in r.trace if e["kind"] == "tool"] == ["calculator"]


def test_notes_answer_names_source():
    r = Agent(ScriptedLLM(), verbose=False).run("Which attacks are common on the CAN bus?")
    assert "can-bus.md" in r.answer and "spoofing" in r.answer


def test_side_effect_needs_approval(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "NOTES", tmp_path)
    q = "save note todo: flash the SPI firmware"
    Agent(ScriptedLLM(), verbose=False, confirm=lambda n, a: False).run(q)
    assert not (tmp_path / "todo.md").exists()
    Agent(ScriptedLLM(), verbose=False, confirm=lambda n, a: True).run(q)
    assert (tmp_path / "todo.md").read_text().strip() == "flash the SPI firmware"


def test_path_traversal_blocked():
    with pytest.raises(ValueError):
        tools.read_note("../../etc/passwd")


def test_unknown_tool_and_bad_args_are_blocked():
    llm = FakeLLM(['{"tool": "rm_rf", "args": {}}', '{"tool": "calculator", "args": {"expr": "1"}}',
                   '{"answer": "done"}'])
    r = Agent(llm, verbose=False).run("x")
    blocked = [e for e in r.trace if e["kind"] == "blocked"]
    assert len(blocked) == 2 and r.answer == "done"


def test_bad_json_gets_a_second_chance():
    llm = FakeLLM(["Sure! The answer is 4", '{"answer": "4"}'])
    r = Agent(llm, verbose=False).run("2+2?")
    assert r.answer == "4" and "not valid" in llm.seen[-1]


def test_loop_always_stops():
    r = Agent(FakeLLM([]), max_steps=3, verbose=False).run("loop forever")
    assert r.steps == 3 and "step limit" in r.answer


def test_tool_output_is_marked_as_data():
    llm = FakeLLM(['{"tool": "current_time", "args": {}}', '{"answer": "ok"}'])
    Agent(llm, verbose=False).run("time?")
    assert llm.seen[1].startswith("Observation from current_time:\n<tool_result>")


def test_long_term_memory_across_agents(tmp_path):
    mem = LongTermMemory(tmp_path / "m.json")
    Agent(ScriptedLLM(), memory=mem, verbose=False).run("Remember that my board is a Radxa Dragon Q6A")
    r = Agent(ScriptedLLM(), memory=LongTermMemory(tmp_path / "m.json"), verbose=False).run("Which board do I have?")
    assert "Dragon Q6A" in r.answer and r.steps == 1


def test_parse_reply_handles_fences():
    assert parse_reply('```json\n{"answer": "hi"}\n```') == {"answer": "hi"}
    with pytest.raises(ValueError):
        parse_reply("no json here")


def test_trace_file_written(tmp_path):
    Agent(ScriptedLLM(), verbose=False, trace_file=tmp_path / "t.jsonl").run("What is 2+3?")
    kinds = [json.loads(line)["kind"] for line in (tmp_path / "t.jsonl").read_text().splitlines()]
    assert kinds == ["question", "tool", "answer"]


def test_openai_compatible_backend_with_a_fake_local_server():
    """Same HTTP request Ollama / Magnitude / llama.cpp receive, answered by a 20-line fake server."""
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from llm import OpenAICompatLLM

    got = {}

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            got["path"] = self.path
            got["body"] = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            reply = {"choices": [{"message": {"role": "assistant", "content": '{"answer": "hello from local"}'}}]}
            data = json.dumps(reply).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *a):
            pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        llm = OpenAICompatLLM(base_url=f"http://127.0.0.1:{srv.server_port}/v1", model="tiny")
        r = Agent(llm, verbose=False).run("hi")
    finally:
        srv.shutdown()
    assert r.answer == "hello from local"
    assert got["path"] == "/v1/chat/completions" and got["body"]["model"] == "tiny"
    assert got["body"]["messages"][0]["role"] == "system"
