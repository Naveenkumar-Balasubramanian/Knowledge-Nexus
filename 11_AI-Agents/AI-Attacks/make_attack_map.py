"""Draw the AI attack map: all 41 attacks from 50_AI_Architecture/02_Attacks-and-Checklist.md,
placed around the part of an AI system that each group attacks.

    python make_attack_map.py              -> ai_attack_map.svg
    rsvg-convert -w 2600 ai_attack_map.svg -o ai_attack_map.png

Only the Python standard library is needed. Edit GROUPS below to add an attack; the layout follows.
"""
from html import escape

W, H = 3000, 1150                                   # canvas size in pixels
FONT = "Segoe UI, Helvetica, Arial, DejaVu Sans, sans-serif"

# Colour ramps per group: (light fill, mid stroke, dark text)
COL = {
    "A": ("#FAECE7", "#D85A30", "#712B13"),  # coral: input and prompt
    "B": ("#FAEEDA", "#BA7517", "#633806"),  # amber: data, retrieval, memory
    "C": ("#FCEBEB", "#E24B4A", "#791F1F"),  # red: tools, MCP, harness
    "D": ("#EEEDFE", "#7F77DD", "#3C3489"),  # purple: multi-agent
    "E": ("#E6F1FB", "#378ADD", "#0C447C"),  # blue: model, training, supply chain
    "F": ("#E1F5EE", "#1D9E75", "#085041"),  # teal: serving, privacy, output
    "G": ("#FBEAF0", "#D4537E", "#72243E"),  # pink: edge, embedded, automotive
}

# id, short name, OWASP tags (LLMxx = LLM Top 10 2025, ASIxx = Agentic Top 10 2026),
# MITRE ATLAS technique IDs (release 2026.12; written without the 'AML.' prefix)
GROUPS = {
    "A": ("Input and prompt attacks", [
        ("A1", "Direct prompt injection / jailbreak", "LLM01", "T0051.000 T0054"),
        ("A2", "System prompt extraction", "LLM07", "T0069.002 T0085.003"),
        ("A3", "Many-shot / long-context jailbreak", "LLM01", "T0054.000"),
        ("A4", "Obfuscated input (encoding, invisible text)", "LLM01", "T0068"),
        ("A5", "Multimodal injection (image, PDF, audio)", "LLM01", "T0051.001 T0129")]),
    "B": ("Data, retrieval and memory attacks", [
        ("B1", "Indirect prompt injection", "LLM01 ASI01", "T0051.001 T0093"),
        ("B2", "RAG / knowledge poisoning", "LLM08 LLM04", "T0070 T0071"),
        ("B3", "Cross-user leak through retrieval", "LLM08 LLM02", "T0085.000"),
        ("B4", "Memory poisoning", "ASI06", "T0080.000"),
        ("B5", "Embedding inversion", "LLM08", "T0085.000")]),
    "C": ("Tool, MCP and harness attacks", [
        ("C1", "Tool misuse / excessive agency", "LLM06 ASI02", "T0053 T0101"),
        ("C2", "Confused deputy / privilege abuse", "ASI03", "T0053 T0012"),
        ("C3", "Improper output handling (XSS, SQL, shell)", "LLM05", "T0077 T0050"),
        ("C4", "Code execution / sandbox escape", "ASI05", "T0050 T0105"),
        ("C5", "Data exfiltration through actions", "LLM02 ASI02", "T0086 T0136"),
        ("C6", "MCP tool poisoning", "LLM03 ASI04", "T0110.000 T0010.005"),
        ("C7", "MCP rug pull / tool shadowing", "ASI04", "T0109 T0074"),
        ("C8", "Argument attacks (traversal, SSRF)", "LLM05", "T0053 T0049"),
        ("C9", "Approval fatigue / trust exploitation", "ASI09", "T0067.002 T0067.003"),
        ("C10", "Denial of wallet / infinite loops", "LLM10", "T0034.002 T0029")]),
    "D": ("Multi-agent attacks", [
        ("D1", "Impersonation, tampering, replay", "ASI07", "T0073 T0118.001"),
        ("D2", "Privilege escalation between roles", "ASI03 ASI07", "T0053 T0081"),
        ("D3", "Compromised or rogue agent", "ASI10", "T0130 T0031"),
        ("D4", "Cascading failure", "ASI08", "T0143 T0061"),
        ("D5", "Byzantine consensus manipulation", "ASI10", "T0130 T0031"),
        ("D6", "Fake agent card (A2A)", "ASI07", "T0073 T0074")]),
    "E": ("Model, training and supply chain", [
        ("E1", "Training data poisoning / backdoor", "LLM04", "T0020 T0147.000"),
        ("E2", "Malicious model file (pickle)", "LLM03", "T0148 T0011.000"),
        ("E3", "Malicious packages / slopsquatting", "LLM03", "T0060 T0011.001"),
        ("E4", "Fine-tuning removes safety", "LLM04", "T0054.001 T0018.000"),
        ("E5", "Model or weights theft", "", "T0035 T0048.004")]),
    "F": ("Serving, privacy and output", [
        ("F1", "Sensitive information disclosure", "LLM02", "T0137.003 T0085.002"),
        ("F2", "Membership inference / model inversion", "LLM02", "T0137.000 T0137.002"),
        ("F3", "Model extraction (copying by queries)", "LLM10", "T0005.001 T0024"),
        ("F4", "Adversarial examples / evasion", "", "T0015 T0043"),
        ("F5", "Misinformation and over-reliance", "LLM09", "T0067.000 T0048.003")]),
    "G": ("Edge, embedded and automotive", [
        ("G1", "Model file tampering on the device", "", "T0018 T0112.001"),
        ("G2", "Model rollback to an older version", "", "T0018"),
        ("G3", "Side channels / fault injection on the NPU", "", "T0150 T0151 T0153"),
        ("G4", "Sensor spoofing (camera, CAN, GNSS)", "", "T0041 T0043.003"),
        ("G5", "Debug access (JTAG, UART, adb)", "", "T0041 T0044")]),
}

def main():
    global out
    out = []                                             # SVG elements, joined at the end


    def text(x, y, s, size=15, weight="normal", fill="#2C2C2C", anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')


    def rect(x, y, w, h, fill, stroke, rx=10, sw=1.2, dash=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                   f'stroke="{stroke}" stroke-width="{sw}"{d}/>')


    ROW = 34                                             # height of one attack row in a panel


    def panel(g, x, y, w, cols=1):
        """Draw one attack group as a panel; return (x, y, w, h) of the panel."""
        fill, stroke, dark = COL[g]
        title, items = GROUPS[g]
        per_col = -(-len(items) // cols)                 # ceiling division: rows per column
        h = 56 + per_col * ROW + 12
        rect(x, y, w, h, "#FFFFFF", stroke, sw=1.6)
        rect(x, y, w, 46, fill, stroke, sw=1.6)          # coloured header band
        text(x + 16, y + 30, f"{g}  {title}", 19, "bold", dark)
        text(x + w - 16, y + 30, f"{len(items)} attacks", 14, "normal", dark, "end")
        cw = w / cols
        for i, (aid, name, tags, atlas) in enumerate(items):
            cx = x + (i // per_col) * cw
            cy = y + 56 + (i % per_col) * ROW
            rect(cx + 12, cy + 2, 44, 24, fill, stroke, rx=6, sw=1)          # the id badge
            text(cx + 34, cy + 19, aid, 13, "bold", dark, "middle")
            text(cx + 66, cy + 19, name, 15)
            owasp = escape(tags.replace(" ", " · ")) if tags else ""
            out.append(f'<text x="{cx + cw - 14}" y="{cy + 19}" font-family="{FONT}" font-size="12" '
                       f'text-anchor="end"><tspan fill="#6B6B6B">{owasp}</tspan>'
                       f'<tspan fill="#185FA5" dx="{10 if tags else 0}">{escape(atlas.replace(" ", " · "))}</tspan></text>')
        return x, y, w, h


    def arrow(x1, y1, x2, y2, label="", color="#5E5E5E", dash=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2"'
                   f' marker-end="url(#arr)"{d}/>')
        if label:
            text((x1 + x2) / 2, min(y1, y2) - 8, label, 12, "normal", "#5E5E5E", "middle")


    def leader(px, py, bx, by, color):
        """Dashed curve from a panel edge to the system box it attacks."""
        my = (py + by) / 2
        out.append(f'<path d="M{px},{py} C{px},{my} {bx},{my} {bx},{by}" fill="none" stroke="{color}" '
                   f'stroke-width="2" stroke-dasharray="6 5"/>')
        out.append(f'<circle cx="{bx}" cy="{by}" r="5" fill="{color}"/>')


    # ---- header ------------------------------------------------------------------------------
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    out.append('<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
               'markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#5E5E5E"/></marker></defs>')
    rect(0, 0, W, H, "#FFFFFF", "#FFFFFF", rx=0)
    text(40, 52, "AI attack map: 41 attacks on an AI system, and where each one hits", 30, "bold")
    text(40, 84, "Middle row: the parts of an AI system, from training to actions. Panels: the attack groups, "
         "joined to the part they target.", 16, "normal", "#444444")
    out.append(f'<text x="{W - 40}" y="84" font-family="{FONT}" font-size="15" text-anchor="end">'
               '<tspan fill="#6B6B6B">Grey: OWASP Top 10 for LLMs (LLM01–10, 2025) and Agentic Applications '
               '(ASI01–10, 2026).</tspan><tspan fill="#185FA5" dx="24">Blue: MITRE ATLAS 2026.12 techniques '
               '(T0051 = AML.T0051).</tspan></text>')

    # ---- top and bottom panels ---------------------------------------------------------------
    PW, GAP, X0 = 700, 40, 40
    top = {g: panel(g, X0 + i * (PW + GAP), 112, PW) for i, g in enumerate("EABD")}
    bot_y = 760
    bottom = {"G": panel("G", X0, bot_y, PW),
              "F": panel("F", X0 + PW + GAP, bot_y, PW),
              "C": panel("C", X0 + 2 * (PW + GAP), bot_y, 2 * PW + GAP, cols=2)}

    # ---- the AI system: middle row of boxes --------------------------------------------------
    BOX_Y, BOX_H, BW = 520, 108, 218
    names = [("Training data", "datasets, fine-tune data"),
             ("Model and packages", "weights, libraries, hubs"),
             ("Server or device", "GPU host, ECU, NPU, flash"),
             ("User input", "text, image, voice"),
             ("Context", "RAG index, memory"),
             ("LLM / model", "makes the decision"),
             ("Output", "answer, code, verdict"),
             ("Tools and MCP", "actions on the world"),
             ("Other agents", "multi-agent bus, A2A")]
    step = (W - 2 * X0 - BW) / (len(names) - 1)
    centers = []
    rect(X0 - 16, BOX_Y - 46, W - 2 * X0 + 32, BOX_H + 92, "#F7F7F7", "#B3B3B3", rx=14, sw=1, dash="8 6")
    text(X0, BOX_Y - 18, "THE AI SYSTEM", 14, "bold", "#5E5E5E")
    div_x = X0 + 2 * step + BW + (step - BW) / 2               # midway between "Server or device" and "User input"
    out.append(f'<line x1="{div_x}" y1="{BOX_Y - 34}" x2="{div_x}" y2="{BOX_Y + BOX_H + 10}" stroke="#B3B3B3" '
               f'stroke-width="1.5" stroke-dasharray="4 4"/>')
    text(div_x - 10, BOX_Y - 18, "◂ build time", 13, "normal", "#8A8A8A", "end")
    text(div_x + 10, BOX_Y - 18, "run time ▸", 13, "normal", "#8A8A8A", "start")
    for i, (n, sub) in enumerate(names):
        x = X0 + i * step
        centers.append(x + BW / 2)
        core = i == 5
        rect(x, BOX_Y, BW, BOX_H, "#2C2C2C" if core else "#FFFFFF", "#2C2C2C", rx=12, sw=1.6)
        text(x + BW / 2, BOX_Y + 48, n, 19, "bold", "#FFFFFF" if core else "#2C2C2C", "middle")
        text(x + BW / 2, BOX_Y + 74, sub, 14, "normal", "#DDDDDD" if core else "#5E5E5E", "middle")

    # flow arrows between boxes
    def edge(i, j, label=""):
        arrow(X0 + i * step + BW + 2, BOX_Y + BOX_H / 2, X0 + j * step - 4, BOX_Y + BOX_H / 2, label)

    edge(0, 1, "train")
    edge(1, 2, "deploy")
    edge(3, 4, "")
    edge(4, 5, "")
    edge(5, 6, "")
    edge(6, 7, "")
    edge(7, 8, "")
    # "runs the model": from the server box, under the row, up into the LLM box
    sx, lx = centers[2], centers[5]
    yb = BOX_Y + BOX_H + 22
    out.append(f'<path d="M{sx},{BOX_Y + BOX_H} L{sx},{yb} L{lx},{yb} L{lx},{BOX_Y + BOX_H + 4}" fill="none" '
               f'stroke="#5E5E5E" stroke-width="2" marker-end="url(#arr)"/>')
    text((sx + lx) / 2, yb + 18, "runs the model", 12, "normal", "#5E5E5E", "middle")

    # ---- leader lines: panel -> box ----------------------------------------------------------
    def top_link(g, box):
        x, y, w, h = top[g]
        leader(x + w / 2, y + h, centers[box], BOX_Y, COL[g][1])

    def bottom_link(g, box, at=0.5):
        x, y, w, h = bottom[g]
        leader(x + w * at, y, centers[box], BOX_Y + BOX_H, COL[g][1])

    top_link("E", 0)
    leader(top["E"][0] + top["E"][2] * 0.75, top["E"][1] + top["E"][3], centers[1], BOX_Y, COL["E"][1])
    top_link("A", 3)
    top_link("B", 4)
    top_link("D", 8)
    bottom_link("G", 2)
    bottom_link("F", 5, 0.35)
    bottom_link("F", 6, 0.75)
    bottom_link("C", 7)

    # ---- bottom strip: who attacks, from where -----------------------------------------------
    sy = bot_y + max(p[3] for p in bottom.values()) + 40
    text(40, sy, "WHO ATTACKS, AND FROM WHERE", 14, "bold", "#5E5E5E")
    who = [("Malicious user", "types the attack", "A1–A4, F3, C10"),
           ("Content author", "hides text in a page, PDF, email, image", "B1, B2, A5, C5"),
           ("Bad supplier", "server, package, model or dataset", "C6, C7, E1–E3"),
           ("Rogue agent", "a team member that lies or is faked", "D1–D6"),
           ("Insider or thief", "has access to storage or CI", "E5, B5, F1"),
           ("Physical access", "holds the device or the car", "G1–G5")]
    cw = (W - 2 * X0 - (len(who) - 1) * 20) / len(who)
    for i, (who_, how, ids) in enumerate(who):
        x = X0 + i * (cw + 20)
        rect(x, sy + 14, cw, 74, "#F7F7F7", "#B3B3B3", rx=10, sw=1)
        text(x + 16, sy + 42, who_, 16, "bold")
        text(x + 16, sy + 64, how, 13, "normal", "#5E5E5E")
        text(x + cw - 14, sy + 42, ids, 12, "normal", "#6B6B6B", "end")

    out.append("</svg>")
    with open("ai_attack_map.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("wrote ai_attack_map.svg")


if __name__ == "__main__":
    main()
