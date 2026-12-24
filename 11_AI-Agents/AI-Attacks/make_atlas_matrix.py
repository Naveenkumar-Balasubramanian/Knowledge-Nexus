"""Draw the complete MITRE ATLAS matrix (all tactics, techniques and sub-techniques) and write MITRE-ATLAS.md.

    python make_atlas_matrix.py            -> atlas_matrix.svg and MITRE-ATLAS.md
    rsvg-convert -w 4400 atlas_matrix.svg -o atlas_matrix.png

Data: atlas_2026_12.json, the IDs, names and maturity of MITRE ATLAS release 2026.12, taken from
github.com/mitre-atlas/atlas-data (Apache License 2.0, Copyright MITRE). Our own 41 attacks and their
ATLAS IDs come from make_attack_map.py, so each ATLAS cell shows which of our attacks map to it.
Only the Python standard library is needed.
"""
import json
from collections import defaultdict
from html import escape

from make_attack_map import COL, GROUPS           # our 41 attacks, their colours and ATLAS IDs

DATA = json.load(open("atlas_2026_12.json", encoding="utf-8"))
TECH = DATA["techniques"]
FONT = "Segoe UI, Helvetica, Arial, DejaVu Sans, sans-serif"
MAT = {"Realized": ("#A32D2D", "Realized: used in real attacks"),
       "Demonstrated": ("#EF9F27", "Demonstrated: shown by researchers"),
       "Feasible": ("#B4B2A9", "Feasible: possible in theory")}

# ATLAS ID -> our attack IDs (for example AML.T0051.000 -> ["A1"])
OURS = defaultdict(list)
for g, (_, items) in GROUPS.items():
    for aid, _name, _owasp, atlas in items:
        for t in atlas.split():
            OURS["AML." + t].append(aid)


def wrap(s, n):
    """Split text into lines of at most n characters, at spaces."""
    lines, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur]


def badges_w(ids):
    return sum(10 + 7 * len(i) for i in ids) + 4 * max(0, len(ids) - 1)


# ---------------------------------------------------------------------------------------------
# 1. The matrix picture
# ---------------------------------------------------------------------------------------------
COLW, GAP, X0, TOP = 246, 8, 30, 150
out = []


def text(x, y, s, size=14, weight="normal", fill="#2C2C2C", anchor="start"):
    out.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
               f'fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')


def rect(x, y, w, h, fill, stroke, rx=6, sw=1.0):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
               f'stroke="{stroke}" stroke-width="{sw}"/>')


def badges(x_right, y, ids):
    """Our attack IDs as small coloured badges, right-aligned at x_right."""
    x = x_right - badges_w(ids)
    for i in ids:
        fill, stroke, dark = COL[i[0]]
        w = 10 + 7 * len(i)
        rect(x, y - 12, w, 16, fill, stroke, rx=4, sw=0.8)
        text(x + w / 2, y + 1, i, 10, "bold", dark, "middle")
        x += w + 4


def cell_parent(x, y, tid):
    t = TECH[tid]
    ours = OURS.get(tid, [])
    lines = wrap(t["name"], 27)
    h = 26 + 17 * len(lines) + 6
    rect(x, y, COLW, h, "#FFFFFF", "#9C9A92" if ours else "#C9C7BE", sw=1.6 if ours else 1.0)
    out.append(f'<circle cx="{x + 12}" cy="{y + 14}" r="5" fill="{MAT[t["maturity"]][0]}"/>')
    text(x + 23, y + 18, tid.replace("AML.", ""), 11, "normal", "#6B6B6B")
    if ours:
        badges(x + COLW - 6, y + 17, ours)
    for k, ln in enumerate(lines):
        text(x + 12, y + 38 + 17 * k, ln, 14, "bold" if ours else "normal")
    return h


def cell_sub(x, y, sub):
    ours = OURS.get(sub["id"], [])
    room = 29 - (badges_w(ours) // 7 + 1 if ours else 0)
    lines = wrap(f'.{sub["id"].split(".")[-1]} {sub["name"]}', room)
    h = 8 + 15 * len(lines) + 4
    rect(x + 14, y, COLW - 14, h, "#F5F4F0", "#DAD8CF", rx=4, sw=0.8)
    out.append(f'<circle cx="{x + 24}" cy="{y + 12}" r="3.5" fill="{MAT[sub["maturity"]][0]}"/>')
    for k, ln in enumerate(lines):
        text(x + 32, y + 17 + 15 * k, ln, 12, "bold" if ours else "normal", "#444444")
    if ours:
        badges(x + COLW - 6, y + 16, ours)
    return h


def draw_matrix():
    cols = DATA["tactics"]
    width = X0 * 2 + len(cols) * COLW + (len(cols) - 1) * GAP
    body = []                                      # (x, y-offset) heights per column, drawn after the header
    n_unique = len(TECH)
    n_subs = sum(len(v["subs"]) for v in TECH.values())
    # draw columns first into a buffer so the canvas height is known
    global out
    header_out, out = out, []
    max_h = 0
    for c, ta in enumerate(cols):
        x = X0 + c * (COLW + GAP)
        rect(x, TOP, COLW, 62, "#2C2C2C", "#2C2C2C", rx=8)
        for k, ln in enumerate(wrap(ta["name"], 24)):
            text(x + COLW / 2, TOP + 26 + 18 * k, ln, 16, "bold", "#FFFFFF", "middle")
        nsub = sum(len(TECH[t]["subs"]) for t in ta["techniques"])
        text(x + COLW / 2, TOP + 56, f'{len(ta["techniques"])} techniques · {nsub} sub', 11, "normal",
             "#C9C7BE", "middle")
        y = TOP + 72
        for tid in ta["techniques"]:
            y += cell_parent(x, y, tid) + 3
            for sub in TECH[tid]["subs"]:
                y += cell_sub(x, y, sub) + 3
            y += 5
        max_h = max(max_h, y)
    cells, out = out, header_out
    height = max_h + 40
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
               f'viewBox="0 0 {width} {height}">')
    rect(0, 0, width, height, "#FFFFFF", "#FFFFFF", rx=0)
    text(X0, 50, f"MITRE ATLAS matrix, release {DATA['release']}: every attack technique against AI systems",
         30, "bold")
    text(X0, 82, f"{len(cols)} tactics (the attacker's goals, left to right in attack order) · {n_unique} techniques "
         f"· {n_subs} sub-techniques. A technique that serves several goals appears in each of those columns.",
         16, "normal", "#444444")
    text(X0, 108, "Data: MITRE ATLAS (atlas.mitre.org), Apache License 2.0, Copyright MITRE. "
         "Badges (A1, B2, …): our 41 attacks from the AI attack map that map to this technique.",
         14, "normal", "#6B6B6B")
    parts = []
    for i, key in enumerate(("Realized", "Demonstrated", "Feasible")):
        colr, label = MAT[key]
        dx = ' dx="28"' if i else ""
        parts.append(f'<tspan fill="{colr}"{dx}>●</tspan><tspan fill="#444444" dx="6">{escape(label)}</tspan>')
    out.append(f'<text x="{width - X0}" y="108" font-family="{FONT}" font-size="15" text-anchor="end">'
               + "".join(parts) + "</text>")
    out.extend(cells)
    out.append("</svg>")
    with open("atlas_matrix.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return width, height


# ---------------------------------------------------------------------------------------------
# 2. The page with every technique in tables
# ---------------------------------------------------------------------------------------------
def link(tid):
    return f"[{tid}](https://atlas.mitre.org/techniques/{tid})"


def ours_txt(tid):
    return ", ".join(OURS.get(tid, [])) or ""


def write_page():
    cols = DATA["tactics"]
    n_subs = sum(len(v["subs"]) for v in TECH.values())
    L = []
    L += [f"# MITRE ATLAS: every attack technique against AI systems (release {DATA['release']})", ""]
    L += ["> [!WARNING]",
          "> **Heads-up: how this content was made.** This page was generated **with the help of Claude** "
          "(Anthropic's AI assistant) by `make_atlas_matrix.py`, from the official MITRE ATLAS data "
          f"(release {DATA['release']}, published {DATA['release_date']}). Technique names and IDs are MITRE's; "
          "the mapping to our 41 attacks is ours. ATLAS is updated every month: check "
          "[atlas.mitre.org](https://atlas.mitre.org) for the latest release.", ""]
    L += ["[← AI attacks: the complete map](README.md) · [50 Attacks and what to check]"
          "(../50_AI_Architecture/02_Attacks-and-Checklist.md)", ""]
    L += ["**MITRE ATLAS** (Adversarial Threat Landscape for Artificial-Intelligence Systems) is MITRE's public "
          "knowledge base of how real attackers go after AI systems. It is built like MITRE ATT&CK: **tactics** "
          "are the attacker's goals (columns, in the order an attack usually runs), **techniques** are the ways "
          "to reach a goal, and **sub-techniques** are more specific variants. Each technique also has a "
          "**maturity**: *Realized* (used in real attacks), *Demonstrated* (shown by researchers) or "
          "*Feasible* (possible in theory).", ""]
    L += [f"This release has **{len(cols)} tactics, {len(TECH)} techniques and {n_subs} sub-techniques**. "
          "This page lists all of them; the picture shows them as a matrix. The **Our attacks** column shows "
          "which of the 41 attacks on our [AI attack map](README.md) map to each technique.", ""]
    L += ["[![The complete MITRE ATLAS matrix](atlas_matrix.png)](atlas_matrix.svg)", "",
          "*Click the picture to open the full-size SVG.*", ""]

    L += ["## Our 41 attacks mapped to ATLAS", "",
          "| Our attack | Name | OWASP | MITRE ATLAS techniques |", "|---|---|---|---|"]
    for g, (title, items) in GROUPS.items():
        for aid, name, owasp, atlas in items:
            techs = "<br>".join(f"{link('AML.' + t)} {name_of('AML.' + t)}" for t in atlas.split())
            L.append(f"| **{aid}** | {name} | {owasp.replace(' ', ', ') or '–'} | {techs} |")
    L += ["", "Many ATLAS techniques have no attack on our map. Most of these are the attacker's "
          "*preparation* (Reconnaissance, Resource Development) and *follow-up* steps (Discovery, Collection, "
          "Command and Control), which are ordinary cyber-attack steps aimed at an AI system rather than attacks "
          "on the AI itself. Use them when you threat-model a whole attack chain, not just the AI part.", ""]

    L += ["## Tactics at a glance", "", "| # | Tactic | The attacker wants to… | Techniques | Sub-techniques |",
          "|---|---|---|---|---|"]
    goals = {
        "Reconnaissance": "learn about your AI system before attacking",
        "Resource Development": "get the tools, data, models, accounts and infrastructure for the attack",
        "AI Attack Adaptation": "prepare an attack fitted to your model (proxy models, crafted inputs, triggers)",
        "Initial Access": "get a first foothold in the system",
        "AI Model Access": "get access to the model itself (API, product, physical or full access)",
        "Execution": "run their code or instructions",
        "Persistence": "keep their access or their poison in place",
        "Privilege Escalation": "get more rights than they started with",
        "Stealth": "avoid being noticed",
        "Defense Impairment": "switch off or weaken your defences and monitoring",
        "Credential Access": "steal keys, tokens and passwords",
        "Discovery": "learn about the system from the inside",
        "Lateral Movement": "spread to other systems or agents",
        "Collection": "gather the data they are after",
        "Command and Control": "talk to the systems they control",
        "Exfiltration": "get data or the model out",
        "Impact": "do damage: wrong decisions, outages, cost, harm",
    }
    for i, ta in enumerate(cols, 1):
        nsub = sum(len(TECH[t]["subs"]) for t in ta["techniques"])
        anchor = ta["name"].lower().replace(" ", "-")
        L.append(f"| {i} | [{ta['name']}](#{anchor}) ({ta['id']}) | {goals.get(ta['name'], '')} | "
                 f"{len(ta['techniques'])} | {nsub} |")
    L += ["", "A technique that serves several goals is listed under each of them, as in the official matrix, "
          "so the per-tactic counts add up to more than the number of different techniques.", ""]

    for ta in cols:
        L += [f"## {ta['name']}", "", f"**{ta['id']}** · the attacker wants to {goals.get(ta['name'], '')}.", "",
              "| ID | Technique | Sub-techniques | Maturity | Our attacks |", "|---|---|---|---|---|"]
        for tid in ta["techniques"]:
            t = TECH[tid]
            subs = "<br>".join(f"{link(s['id'])} {s['name']} *({s['maturity']})*"
                               + (f" → **{ours_txt(s['id'])}**" if OURS.get(s["id"]) else "")
                               for s in t["subs"]) or "–"
            L.append(f"| {link(tid)} | **{t['name']}** | {subs} | {t['maturity']} | {ours_txt(tid) or '–'} |")
        L.append("")

    L += ["## Redraw", "", "```bash", "python make_atlas_matrix.py                               "
          "# writes atlas_matrix.svg and this page", "rsvg-convert -w 4400 atlas_matrix.svg -o atlas_matrix.png",
          "```", "", "To move to a newer ATLAS release, regenerate `atlas_2026_12.json` from the "
          "[atlas-data](https://github.com/mitre-atlas/atlas-data) repository (file `dist/ATLAS-latest.yaml`), "
          "check that every ATLAS ID in `make_attack_map.py` still exists, and run both scripts.", "",
          "[← Back to AI attacks](README.md)", ""]
    with open("MITRE-ATLAS.md", "w", encoding="utf-8") as f:
        f.write("\n".join(L))


def name_of(tid):
    if tid in TECH:
        return TECH[tid]["name"]
    parent = tid.rsplit(".", 1)[0]
    sub = next(s for s in TECH[parent]["subs"] if s["id"] == tid)
    return f'{TECH[parent]["name"]}: {sub["name"]}'


if __name__ == "__main__":
    missing = [t for t in OURS if t not in TECH and not any(s["id"] == t for v in TECH.values() for s in v["subs"])]
    assert not missing, f"ATLAS IDs not in this release: {missing}"
    w, h = draw_matrix()
    write_page()
    print(f"wrote atlas_matrix.svg ({w} x {h}) and MITRE-ATLAS.md")
