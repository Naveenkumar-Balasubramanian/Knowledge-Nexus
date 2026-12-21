#!/usr/bin/env python3
"""Draw the beginner diagrams used in README.md into images/ (pip install matplotlib)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

OUT = Path(__file__).resolve().parent / "images"
OUT.mkdir(exist_ok=True)
BLUE, ORANGE, GREEN, GREY, PURPLE = "#4C72B0", "#DD8452", "#55A868", "#8C8C8C", "#8172B3"


def box(ax, x, y, w, h, text, color, size=12, text_color="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=color, ec="none"))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=size, color=text_color,
            fontweight="bold")


def arrow(ax, x1, y1, x2, y2, color=GREY):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=18,
                                 lw=2, color=color))


def canvas(w, h, title):
    fig, ax = plt.subplots(figsize=(w, h), dpi=110)
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    ax.set_title(title, fontsize=15, fontweight="bold", loc="left")
    return fig, ax


def variables_are_labels():
    fig, ax = canvas(10, 4.6, "Variables are name tags pointing at values")
    names = [("age", 3.6, 0), ("a", 2.2, 1), ("b", 0.8, 1)]
    values = [("30\n(int)", 3.3), ("[1, 2, 3]\n(list)", 1.2)]
    for text, y in values:
        box(ax, 6.0, y, 3.0, 0.9, text, BLUE)
    for name, y, target in names:
        box(ax, 0.7, y, 1.6, 0.6, name, ORANGE, size=13)
        ty = values[target][1] + 0.45
        arrow(ax, 2.35, y + 0.3, 5.95, ty)
    ax.text(0.7, 0.15, "b = a  copies the TAG, not the list: change a, and b sees it too.\n"
            "Use b = a.copy() for a separate list.", fontsize=11, color="#333")
    fig.savefig(OUT / "variables_labels.png", bbox_inches="tight")
    plt.close(fig)


def list_indexing():
    items = ["'ECU'", "'HSM'", "'CAN'", "'JTAG'", "'UART'"]
    fig, ax = canvas(10, 3.6, "List indexing and slicing:  parts = ['ECU', 'HSM', 'CAN', 'JTAG', 'UART']")
    for i, it in enumerate(items):
        x = 0.6 + i * 1.8
        box(ax, x, 1.4, 1.6, 0.9, it, GREEN if 1 <= i < 3 else BLUE, size=12)
        ax.text(x + 0.8, 2.55, str(i), ha="center", fontsize=13, color=BLUE, fontweight="bold")
        ax.text(x + 0.8, 1.0, str(i - len(items)), ha="center", fontsize=13, color=ORANGE,
                fontweight="bold")
    ax.text(0.6, 2.95, "index from the start", color=BLUE, fontsize=10)
    ax.text(0.6, 0.6, "index from the end", color=ORANGE, fontsize=10)
    ax.text(0.6, 0.1, "parts[0] -> 'ECU'    parts[-1] -> 'UART'    parts[1:3] -> ['HSM', 'CAN'] (green: stop is NOT included)",
            fontsize=10.5)
    fig.savefig(OUT / "list_indexing.png", bbox_inches="tight")
    plt.close(fig)


def data_types():
    rows = [
        ("int", "42", "whole numbers", "no"),
        ("float", "3.14", "decimals", "no"),
        ("str", "'hello'", "text", "no"),
        ("bool", "True", "yes / no", "no"),
        ("list", "[1, 2, 3]", "ordered, changeable", "yes"),
        ("tuple", "(1, 2)", "ordered, fixed", "no"),
        ("set", "{1, 2}", "unique, unordered", "yes"),
        ("dict", "{'k': 'v'}", "key -> value lookup", "yes"),
        ("None", "None", "no value", "no"),
    ]
    fig, ax = plt.subplots(figsize=(10, 4.4), dpi=110)
    ax.axis("off")
    ax.set_title("Python's built-in data types", fontsize=15, fontweight="bold", loc="left")
    tbl = ax.table(cellText=[list(r) for r in rows], colLabels=["type", "example", "use it for", "can change?"],
                   loc="center", cellLoc="left", colLoc="left")
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(11)
    tbl.scale(1, 1.55)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor("#DDD")
        if r == 0:
            cell.set_facecolor(BLUE)
            cell.set_text_props(color="white", fontweight="bold")
        elif c == 3:
            cell.set_text_props(color=GREEN if cell.get_text().get_text() == "yes" else ORANGE)
    fig.savefig(OUT / "data_types.png", bbox_inches="tight")
    plt.close(fig)


def function_call():
    fig, ax = canvas(10, 3.4, "A function: inputs in, work inside, one result out")
    box(ax, 0.4, 1.3, 2.0, 0.9, "2, 3\n(arguments)", ORANGE)
    box(ax, 3.6, 0.9, 3.0, 1.7, "def add(a, b):\n    return a + b", PURPLE, size=12)
    box(ax, 7.8, 1.3, 1.8, 0.9, "5\n(return)", GREEN)
    arrow(ax, 2.45, 1.75, 3.55, 1.75)
    arrow(ax, 6.65, 1.75, 7.75, 1.75)
    ax.text(0.4, 0.3, "result = add(2, 3)      # a and b exist only inside the function (local scope)", fontsize=11)
    fig.savefig(OUT / "function_call.png", bbox_inches="tight")
    plt.close(fig)


def class_object():
    fig, ax = canvas(10, 4.0, "A class is a blueprint; objects are things built from it")
    box(ax, 0.4, 1.1, 3.4, 2.2, "class Car\n\nattributes: brand, speed\nmethods: accelerate()",
        PURPLE, size=11)
    box(ax, 6.2, 2.3, 3.4, 0.9, "car1  brand='Tata'  speed=30", BLUE, size=10.5)
    box(ax, 6.2, 1.0, 3.4, 0.9, "car2  brand='Mahindra'  speed=40", BLUE, size=10.5)
    arrow(ax, 3.85, 2.5, 6.15, 2.75)
    arrow(ax, 3.85, 1.9, 6.15, 1.45)
    ax.text(0.4, 0.3, "car1 = Car('Tata')      car1.accelerate(30)      each object keeps its own data",
            fontsize=11)
    fig.savefig(OUT / "class_object.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    for draw in (variables_are_labels, list_indexing, data_types, function_call, class_object):
        draw()
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))
