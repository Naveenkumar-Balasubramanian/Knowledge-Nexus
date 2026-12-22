"""Chat with the agent.

    python main.py                                  # offline scripted brain, interactive
    python main.py --ask "what is (17*23)+4"        # one question
    python main.py --llm openai --model llama3.2    # Ollama on this machine (http://localhost:11434/v1)
    python main.py --llm openai --base-url http://localhost:8080/v1 --model <name>   # Magnitude, llama.cpp, LM Studio
    python main.py --llm claude                     # Claude API (needs ANTHROPIC_API_KEY)

Tools that change files ask you first, unless you pass --yes.
"""
import argparse
from pathlib import Path

from agent import Agent
from llm import get_llm
from memory import LongTermMemory

HERE = Path(__file__).resolve().parent


def ask_human(name: str, args: dict) -> bool:
    return input(f"  ? The agent wants to run {name}({args}). Allow? [y/N] ").strip().lower() == "y"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm", default="scripted", choices=["scripted", "openai", "claude"])
    ap.add_argument("--model")
    ap.add_argument("--base-url")
    ap.add_argument("--ask")
    ap.add_argument("--yes", action="store_true", help="approve tools that change files without asking")
    a = ap.parse_args()

    kw = {"model": a.model} if a.model else {}
    if a.base_url:
        kw["base_url"] = a.base_url
    llm = get_llm(a.llm, **kw)
    agent = Agent(llm, memory=LongTermMemory(HERE / "memory.json"), trace_file=HERE / "trace.jsonl",
                  confirm=(lambda n, x: True) if a.yes else ask_human)
    print(f"Agent ready ({llm.name} brain, tools: {', '.join(agent.tools)}). Empty line quits.")
    while True:
        q = a.ask or input("\nyou> ").strip()
        if not q:
            break
        r = agent.run(q)
        print(f"agent> {r.answer}   ({r.steps} step{'s' if r.steps > 1 else ''})")
        if a.ask:
            break


if __name__ == "__main__":
    main()
