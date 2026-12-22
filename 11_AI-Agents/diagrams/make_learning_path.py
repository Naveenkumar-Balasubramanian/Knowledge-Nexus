"""Draws learning_path.svg: what each hands-on project teaches and how the pieces combine in real use cases.

    python make_learning_path.py          # writes learning_path.svg (and learning_path.png if rsvg-convert exists)
"""
import shutil
import subprocess
from html import escape
from pathlib import Path

W, H = 1900, 1000
FONT = "Segoe UI, Helvetica, Arial, DejaVu Sans, sans-serif"
HERE = Path(__file__).resolve().parent

STAGES = [
    {"key": "02", "color": "#00838f", "fill": "#e0f7fa", "title": "02  Basic AI model", "sub": "How AI WORKS, in one file",
     "items": ["5 sentences are all it knows", "Tokens: every word gets an id", "Pairs: word -> next word",
               "Embedding + scores + softmax", "Loss, gradient, update, repeat",
               "Generate: predict, pick, feed back"],
     "out": "AI = numbers tuned to predict"},
    {"key": "03", "color": "#1565c0", "fill": "#e3f2fd", "title": "03  my-ai-project", "sub": "How a model LEARNS",
     "items": ["Data: clean, split train / val / test", "Features and scaling", "Neuron, layers, forward pass",
               "Loss, backprop, gradient descent", "Learning rate, overfitting, early stop",
               "Metrics: accuracy vs precision / recall"],
     "out": "A model = numbers learned from data"},
    {"key": "04", "color": "#6a1b9a", "fill": "#f3e5f5", "title": "04  Build an LLM", "sub": "How a language model THINKS",
     "items": ["Tokenizer (BPE): text to token ids", "Embeddings and positions", "Self-attention with a causal mask",
               "Transformer blocks (attention + MLP)", "Pre-training: predict the next token",
               "Sampling: temperature, top-k"],
     "out": "An LLM = next-token predictor"},
    {"key": "05", "color": "#2e7d32", "fill": "#e8f5e9", "title": "05  Build an agent", "sub": "How AI ACTS",
     "items": ["Protocol: call a tool or answer", "Loop: think, act, observe, repeat", "Tools with a JSON schema (like MCP)",
               "Memory and RAG over your notes", "Guardrails: allowlist, approval, limits",
               "Trace: an audit log of every step"],
     "out": "An agent = LLM + loop + tools"},
    {"key": "06", "color": "#e65100", "fill": "#fff3e0", "title": "06  Build a multi-agent system", "sub": "How AIs WORK TOGETHER",
     "items": ["Roles with least privilege", "Signed messages, replay checks", "Pipeline, supervisor, vote",
               "Reviewer: verify, don't trust", "Compromised-agent attacks",
               "Redundancy catches what is hidden"],
     "out": "A MAS = agents + trust rules"},
]
ARROWS = ["same idea, real data,\nhidden layers, metrics", "same training loop,\nbigger model, text data", "put the LLM\nin a loop with tools", "several agents\nthat check each other"]

USES = [
    {"title": "CAN-bus intrusion detection", "how": ["Small neural nets learn normal", "traffic; several detectors vote"],
     "uses": ["03", "06"], "link": "13 Backprop MAS, 14 consensus"},
    {"title": "Ask your documents", "how": ["Manuals, standards, CRA pages:", "LLM answers with the source"],
     "uses": ["02", "04", "05"], "link": "07 PDF chatbot, 09 RAG"},
    {"title": "Vehicle diagnostic assistant", "how": ["Reads fault codes through tools,", "asks before clearing them"],
     "uses": ["04", "05"], "link": "15 MCP demo"},
    {"title": "Incident triage team", "how": ["Analyst, intel, reporter, reviewer:", "a verified report"],
     "uses": ["05", "06"], "link": "06 MAS, 11 Simple MAS"},
    {"title": "On-device assistant", "how": ["Small quantised model on the", "Dragon Q6A NPU, data stays local"],
     "uses": ["03", "04", "05"], "link": "12 Tiny LLM, QCS6490 pages"},
]

CX, CY, CW, CH, GAP = 40, 118, 336, 372, 35          # stage cards (5 cards)
UY, UW, UH, UG = 676, 346, 196, 22                    # use-case boxes


def text(x, y, s, size=16, weight="normal", color="#212121", anchor="start", style="normal"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'font-style="{style}" fill="{color}" text-anchor="{anchor}">{escape(s)}</text>')


def build() -> str:
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
         '<path d="M0,0 L10,5 L0,10 z" fill="#616161"/></marker></defs>',
         text(W / 2, 50, "Learning AI step by step: from 5 sentences to a team of agents", 30, "bold", anchor="middle"),
         text(W / 2, 84, "Each project adds one idea on top of the previous one. The use cases below combine them.",
              18, color="#555", anchor="middle")]
    centers = {}
    # ---- connector lines from stages to use cases (drawn first, so boxes sit on top)
    for i, u in enumerate(USES):
        ux = 40 + i * (UW + UG) + UW / 2
        for j, key in enumerate(u["uses"]):
            si = [s["key"] for s in STAGES].index(key)
            sx = CX + si * (CW + GAP) + CW / 2 + (j - (len(u["uses"]) - 1) / 2) * 14
            col = STAGES[si]["color"]
            tx = ux + (j - (len(u["uses"]) - 1) / 2) * 30
            o.append(f'<path d="M{sx},{CY + CH} C{sx},{CY + CH + 90} {tx},{UY - 90} {tx},{UY}" fill="none" '
                     f'stroke="{col}" stroke-width="3" stroke-opacity="0.55"/>')
    # ---- stage cards
    for i, s in enumerate(STAGES):
        x = CX + i * (CW + GAP)
        centers[s["key"]] = x + CW / 2
        o.append(f'<rect x="{x}" y="{CY}" width="{CW}" height="{CH}" rx="16" fill="{s["fill"]}" stroke="{s["color"]}" stroke-width="2.5"/>')
        o.append(f'<rect x="{x}" y="{CY}" width="{CW}" height="74" rx="16" fill="{s["color"]}"/>')
        o.append(f'<rect x="{x}" y="{CY + 56}" width="{CW}" height="18" fill="{s["color"]}"/>')
        o.append(text(x + 20, CY + 32, s["title"], 21, "bold", "#ffffff"))
        o.append(text(x + 20, CY + 60, s["sub"], 16, "bold", "#ffffff"))
        o.append(text(x + 20, CY + 102, "You learn:", 15, "bold", s["color"]))
        for k, it in enumerate(s["items"]):
            y = CY + 132 + k * 34
            o.append(f'<circle cx="{x + 27}" cy="{y - 5}" r="4" fill="{s["color"]}"/>')
            o.append(text(x + 40, y, it, 15.5))
        o.append(f'<rect x="{x + 14}" y="{CY + CH - 58}" width="{CW - 28}" height="42" rx="10" fill="#ffffff" stroke="{s["color"]}" stroke-width="1.5"/>')
        o.append(text(x + CW / 2, CY + CH - 31, s["out"], 16, "bold", s["color"], "middle"))
    # ---- arrows between cards
    for i, label in enumerate(ARROWS):
        x1 = CX + (i + 1) * CW + i * GAP + 4
        x2 = x1 + GAP - 8
        y = CY + 190
        o.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="#616161" stroke-width="3" marker-end="url(#arr)"/>')
    # arrow captions under the cards' header band, between cards (small, rotated text would be hard to read)
    for i, label in enumerate(ARROWS):
        x = CX + (i + 1) * (CW + GAP) - GAP / 2
        o.append(f'<rect x="{x - 88}" y="{CY + CH + 12}" width="176" height="42" rx="8" fill="#ffffff" fill-opacity="0.92"/>')
        for k, line in enumerate(label.split("\n")):
            o.append(text(x, CY + CH + 28 + k * 18, line, 13.5, "normal", "#616161", "middle", "italic"))
    # ---- use cases
    o.append(f'<rect x="{W / 2 - 390}" y="{UY - 64}" width="780" height="34" rx="8" fill="#ffffff" fill-opacity="0.95"/>')
    o.append(text(W / 2, UY - 40, "Real use cases: the coloured lines show which steps each one combines", 20, "bold", anchor="middle"))
    for i, u in enumerate(USES):
        x = 40 + i * (UW + UG)
        o.append(f'<rect x="{x}" y="{UY}" width="{UW}" height="{UH}" rx="14" fill="#fafafa" stroke="#9e9e9e" stroke-width="1.5"/>')
        o.append(text(x + UW / 2, UY + 34, u["title"], 18, "bold", anchor="middle"))
        for k, line in enumerate(u["how"]):
            o.append(text(x + UW / 2, UY + 64 + k * 22, line, 14.5, color="#424242", anchor="middle"))
        cw, gap = 48, 8
        total = len(u["uses"]) * cw + (len(u["uses"]) - 1) * gap
        for j, key in enumerate(u["uses"]):
            st = next(s for s in STAGES if s["key"] == key)
            cx = x + UW / 2 - total / 2 + j * (cw + gap)
            o.append(f'<rect x="{cx}" y="{UY + 116}" width="{cw}" height="28" rx="14" fill="{st["color"]}"/>')
            o.append(text(cx + cw / 2, UY + 136, key, 15, "bold", "#ffffff", "middle"))
        o.append(text(x + UW / 2, UY + 172, "Try: " + u["link"], 13.5, color="#616161", anchor="middle", style="italic"))
    # ---- foundation band
    by = UY + UH + 36
    o.append(f'<rect x="40" y="{by}" width="{W - 80}" height="64" rx="14" fill="#eceff1" stroke="#546e7a" stroke-width="1.5"/>')
    o.append(text(W / 2, by + 27, "Underneath everything: 01 Python  ·  50 AI architecture (layers, alternatives)  ·  "
                  "Security in AI (OWASP LLM + Agentic Top 10)", 17, "bold", "#37474f", "middle"))
    o.append(text(W / 2, by + 50, "02 has an experiments table; 03, 04 and 05 each have an EXPERIMENTS.md: change one thing, predict, run, compare.",
                  15, color="#455a64", anchor="middle", style="italic"))
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    svg = HERE / "learning_path.svg"
    svg.write_text(build(), encoding="utf-8")
    print("wrote", svg.name)
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-w", "1600", "-o", str(HERE / "learning_path.png"), str(svg)], check=True)
        print("wrote learning_path.png")
