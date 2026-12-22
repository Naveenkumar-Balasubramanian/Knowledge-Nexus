# 01. Python for beginners: every core concept, one small runnable lesson at a time

> [!WARNING]
> **Heads-up: how this content was made.** This course was written **with the help of Claude** (Anthropic's AI assistant). Every lesson was run, and an automatic test checks that each one runs without errors. Check the official Python docs (linked at the end) when in doubt.

**For you if:** you have never written Python, or you know C/C++ and want the Python way.
**You need:** Python 3.10 or newer and VS Code or Visual Studio. No AI or maths background is needed.
**Time:** about 20 to 30 hours for all 23 lessons, if you do the exercises.

Each lesson is one short `.py` file in [lessons/](lessons/) that you **run, read, change and run again**.
Every file ends with an `EXERCISE`.

## The learning map

```mermaid
flowchart TB
  subgraph S1["Stage 1: the basics (lessons 1-6)"]
    L1["01 print, variables, types"] --> L2["02 numbers, operators"] --> L3["03 strings"]
    L3 --> L4["04 input, conversion"] --> L5["05 if / elif / else"] --> L6["06 loops"]
  end
  subgraph S2["Stage 2: collections (7-9)"]
    L7["07 lists"] --> L8["08 tuples, sets"] --> L9["09 dictionaries"]
  end
  subgraph S3["Stage 3: organising code (10-14)"]
    L10["10 functions"] --> L11["11 comprehensions, lambda"] --> L12["12 modules, pip"]
    L12 --> L13["13 files: text, CSV, JSON"] --> L14["14 errors, exceptions"]
  end
  subgraph S4["Stage 4: objects and advanced (15-21)"]
    L15["15 classes, objects"] --> L16["16 inheritance"] --> L17["17 iterators, generators"]
    L17 --> L18["18 decorators, context managers"] --> L19["19 dataclasses, typing"]
    L19 --> L20["20 standard library tour"] --> L21["21 testing with pytest"]
  end
  subgraph S5["Stage 5: towards AI (22-23)"]
    L22["22 NumPy"] --> L23["23 mini project: CAN log analyser"]
  end
  S1 --> S2 --> S3 --> S4 --> S5 --> NEXT["Next: 02 Basic AI model<br/>(how AI works, line by line)"]
```

## 1. Set up once

### Install Python (Windows)

1. Download Python 3.12 or newer from [python.org/downloads](https://www.python.org/downloads/).
2. In the installer, **tick "Add python.exe to PATH"**, then click **Install Now**.
3. Open a new terminal (PowerShell) and check: `python --version`.

On Ubuntu, Python 3 is already installed; add the rest with `sudo apt install python3-venv python3-pip`.

### Run the lessons in VS Code (recommended)

1. Install **VS Code** and its **Python** extension (by Microsoft).
2. **File → Open Folder…** → choose `11_AI-Agents\01_Python-For-Beginners`. Open this folder itself, not the repo root.
3. **Terminal → New Terminal**, then:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1        # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
   pip install -r requirements.txt
   ```

   On Linux: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`.
4. **Ctrl+Shift+P → Python: Select Interpreter** → pick the `.venv` one.
5. Open any lesson and click **▷ Run** (top right), or press **F5** with *Run current lesson* selected in **Run and Debug** (the dropdown at the top of that panel). *Run current lesson* runs **whichever lesson tab is active**, so click the lesson's tab first, then press F5.
6. **Learn with the debugger** (the fastest way to understand code):
   - Click left of a line number to set a red breakpoint, then press **F5**.
   - Use **F10** to run one line at a time and watch the **Variables** panel change.
7. **Testing** panel (flask icon) → **Run All**: checks that every lesson runs.

### Run the lessons in Visual Studio 2022 / 2026

1. **Install the Python workload first (required).** Open **Visual Studio Installer** → **Modify** on your Visual Studio → tick **Python development** → **Modify**, and wait for it to finish.
   - Without this workload, Visual Studio shows *"The selected file cannot be opened as a solution or project"* for the `.pyproj` file.
   - A sign that it's missing: Windows Explorer lists the file as plain *"PYPROJ File"*.
2. **File → Open → Project/Solution…** → select **[Python-For-Beginners.sln](Python-For-Beginners.sln)**. Open the **`.sln`**, not the `.pyproj`.
   - If the workload is still missing, the project shows as *(incompatible)*. Right-click it → **Install missing features**.
3. **Solution Explorer** → right-click **Python Environments** → **Add Environment** → **Virtual environment** (requirements file: `requirements.txt`).
4. **F5 always runs the startup file** (lesson 01 at first; it is shown in **bold** in Solution Explorer). To run another lesson:
   - right-click the lesson in **Solution Explorer** → **Set as Startup File**, then press **F5**. The new file turns bold; or
   - right-click the lesson → **Start with Debugging** / **Start without Debugging** to run it once without changing the startup file; or
   - open the lesson, right-click inside the editor → **Run Python File in Terminal**.
5. Use breakpoints and **F10** (step), and watch the **Locals** window. **Test Explorer** runs the checks.

**No project file needed (alternative):**
1. **File → Open → Folder…** → choose `01_Python-For-Beginners`.
2. Open any lesson, right-click it in Solution Explorer → **Set as Startup Item**, then press **F5**. This also needs the Python development workload.

### Or in a terminal

```bash
cd 11_AI-Agents/01_Python-For-Beginners/lessons
python l01_print_variables_types.py           # python3 on Linux
python -m pytest -q ..                        # run all lesson checks
```

You can also try a single line in the interactive Python prompt: type `python`, then `2 + 3`, Enter. Type `exit()` to leave.

## 2. The lessons

| # | File | You learn | Picture |
|---|---|---|---|
| 01 | [l01_print_variables_types.py](lessons/l01_print_variables_types.py) | `print`, variables, `int` `float` `str` `bool` `None`, f-strings, naming rules | [variables](#variables-are-name-tags) |
| 02 | [l02_numbers_operators.py](lessons/l02_numbers_operators.py) | `+ - * / // % **`, comparison, `and or not`, float precision | |
| 03 | [l03_strings.py](lessons/l03_strings.py) | indexing, slicing, methods, formatting, escapes | [indexing](#indexing-and-slicing) |
| 04 | [l04_input_conversion.py](lessons/l04_input_conversion.py) | `input()`, `int()` `float()` `str()` `bool()` | |
| 05 | [l05_if_else.py](lessons/l05_if_else.py) | `if / elif / else`, `match`, truthiness | [if/else](#how-ifelifelse-decides) |
| 06 | [l06_loops.py](lessons/l06_loops.py) | `for`, `range`, `enumerate`, `zip`, `while`, `break`, `continue` | [loops](#how-a-loop-runs) |
| 07 | [l07_lists.py](lessons/l07_lists.py) | lists: add, remove, sort, 2D lists, copy vs same list | [indexing](#indexing-and-slicing) |
| 08 | [l08_tuples_sets.py](lessons/l08_tuples_sets.py) | tuples, unpacking, sets and set maths | [types](#the-data-types) |
| 09 | [l09_dictionaries.py](lessons/l09_dictionaries.py) | dicts, `.get`, looping, counting, nested data (JSON shape) | [types](#the-data-types) |
| 10 | [l10_functions.py](lessons/l10_functions.py) | `def`, `return`, defaults, keyword args, `*args`, `**kwargs`, scope, type hints | [function](#a-function) |
| 11 | [l11_comprehensions_lambda.py](lessons/l11_comprehensions_lambda.py) | list/dict/set comprehensions, `lambda`, `map`, `filter`, `sorted(key=)`, `any`, `all` | |
| 12 | [l12_modules_packages.py](lessons/l12_modules_packages.py) | `import`, `from … import`, your own module, `pip`, `__name__ == "__main__"` | |
| 13 | [l13_files.py](lessons/l13_files.py) | `with open`, `pathlib`, CSV, JSON | |
| 14 | [l14_errors_exceptions.py](lessons/l14_errors_exceptions.py) | `try / except / else / finally`, `raise`, your own exception | [errors](#how-tryexcept-works) |
| 15 | [l15_classes_objects.py](lessons/l15_classes_objects.py) | `class`, `__init__`, `self`, methods, `@property` | [class](#classes-and-objects) |
| 16 | [l16_inheritance.py](lessons/l16_inheritance.py) | inheritance, `super()`, overriding, polymorphism, `__add__` `__eq__` `__repr__` | [inheritance](#inheritance) |
| 17 | [l17_iterators_generators.py](lessons/l17_iterators_generators.py) | `iter`, `next`, `yield`, generator expressions | |
| 18 | [l18_decorators_context.py](lessons/l18_decorators_context.py) | decorators, `@lru_cache`, context managers (`with`) | |
| 19 | [l19_dataclasses_typing.py](lessons/l19_dataclasses_typing.py) | `@dataclass`, `Enum`, `Optional`, frozen objects | |
| 20 | [l20_standard_library.py](lessons/l20_standard_library.py) | `collections`, `datetime`, `statistics`, `itertools`, `re`, `hashlib`, `os` | |
| 21 | [l21_testing.py](lessons/l21_testing.py) | `assert`, pytest | |
| 22 | [l22_numpy_bridge_to_ai.py](lessons/l22_numpy_bridge_to_ai.py) | NumPy arrays, shapes, `@` matrix multiply: one neural-network layer | |
| 23 | [l23_mini_project.py](lessons/l23_mini_project.py) | a CAN log analyser using dataclasses, CSV, `Counter`, functions and a text bar chart | |

## 3. Pictures of the key ideas

### Variables are name tags

![Variables point to values](images/variables_labels.png)

### The data types

![Python data types](images/data_types.png)

### Indexing and slicing

![List indexing](images/list_indexing.png)

The same rules work for strings: `"Python"[0:3]` is `"Pyt"`.

### How if/elif/else decides

```mermaid
flowchart TB
  A{"temperature > 35?"} -- "yes" --> H["print('Very hot')"]
  A -- "no" --> B{"temperature > 25?"}
  B -- "yes" --> W["print('Warm')"]
  B -- "no" --> C{"temperature > 15?"}
  C -- "yes" --> M["print('Mild')"]
  C -- "no" --> D["else: print('Cold')"]
```

Only the **first** true branch runs. Indentation (4 spaces) decides which lines are inside each branch.

### How a loop runs

```mermaid
flowchart LR
  S["for fruit in fruits:"] --> Q{"more items?"}
  Q -- "yes: take next" --> B["run the indented body<br/>(continue → skip rest,<br/>break → leave loop)"]
  B --> Q
  Q -- "no" --> E["after the loop"]
```

### A function

![Function call](images/function_call.png)

### How try/except works

```mermaid
flowchart LR
  T["try:<br/>risky code"] -- "no error" --> E["else:"] --> F["finally:<br/>always runs"]
  T -- "error" --> X["except ErrorType:<br/>handle it"] --> F
```

### Classes and objects

![Class and objects](images/class_object.png)

### Inheritance

```mermaid
classDiagram
  class ECU {
    +name
    +diagnose()
  }
  class BrakeECU {
    +diagnose()  overrides
  }
  class EngineECU {
    +rpm
    +diagnose()  uses super()
  }
  ECU <|-- BrakeECU
  ECU <|-- EngineECU
```

The pictures are made by [make_visuals.py](make_visuals.py) (`pip install matplotlib`, then run it).

## 4. Python for C/C++ engineers: the differences that surprise you

| C / C++ | Python |
|---|---|
| `{ }` blocks | **indentation** (4 spaces) is the block |
| `int x = 5;` | `x = 5`: no type declaration, no semicolon |
| `for (int i = 0; i < n; i++)` | `for i in range(n):` |
| `x++` | `x += 1` (there is no `++`) |
| `&&  \|\|  !` | `and  or  not` |
| `NULL` / `nullptr` | `None` |
| `true / false` | `True / False` (capital letter) |
| arrays have a fixed size | lists grow and shrink |
| `struct` | `@dataclass` or `dict` |
| `#include` | `import` |
| `malloc` / `free` | automatic (garbage collector) |
| compile, then run | run directly: `python file.py` |
| `printf("%d", x)` | `print(f"{x}")` |
| integers overflow | integers grow without limit |

## 5. When you see an error

Read the **last line** of the traceback first: it names the error type. The line above it shows where it happened.

| Error | Usually means | Fix |
|---|---|---|
| `IndentationError` | spaces/tabs mixed or a block not indented | use 4 spaces everywhere (VS Code does this for you) |
| `SyntaxError` | missing `:` after `if/for/def`, or a bracket/quote not closed | look at the line shown **and the one before** |
| `NameError: name 'x' is not defined` | typo, or using a variable before setting it | check spelling and case |
| `TypeError: can only concatenate str (not "int")` | `"age " + 30` | `f"age {30}"` or `"age " + str(30)` |
| `IndexError: list index out of range` | `items[5]` on a shorter list | check `len(items)`; the last index is `len - 1` |
| `KeyError: 'x'` | dict has no such key | `d.get("x")` or `if "x" in d` |
| `ValueError: invalid literal for int()` | `int("abc")` | validate input; use `try/except` |
| `ModuleNotFoundError` | package not installed in **this** environment | activate `.venv`, then `pip install name` |
| `AttributeError: 'NoneType' object has no attribute` | a function returned `None` (forgot `return`?) | add `return`, or check for `None` |

## 6. Good habits from day one

1. Name things clearly: `frame_count`, not `fc`. Use `snake_case` for variables and functions, `CapWords` for classes.
2. One job per function; keep functions short.
3. Use a virtual environment per project (`.venv`) and a `requirements.txt`.
4. Format with **Black** or **Ruff** (VS Code extensions) so you never argue about spaces.
5. Write a test for anything you'd hate to break (lesson 21).
6. Read the official docs and use `help(thing)` in the interactive prompt.

## 7. What next

1. [02 Basic AI model](../02_BasicAIModel/README.md): how tokens, training and inference work, on 5 sentences, in plain Python.
1. [03 AI basics](../03_AI-Basics-Neural-Networks/): project structure and a neural network from scratch, using lessons 10, 15 and 22.
2. [10 AI Agents From Zero](../10_AI-Agents-From-Zero/): its `00_python_basics` folder is a second, shorter Python practice set.
3. [07 Lesson 1: PDF chatbot](../07_PDF-Chatbot-Own-Model-FirstLesson/): your first real AI project.

## References

- Official Python tutorial: https://docs.python.org/3/tutorial/
- Python standard library reference: https://docs.python.org/3/library/
- VS Code, Python in VS Code: https://code.visualstudio.com/docs/python/python-tutorial
- Visual Studio, Python tutorial: https://learn.microsoft.com/visualstudio/python/tutorial-working-with-python-in-visual-studio-step-01-create-project
- PEP 8 style guide: https://peps.python.org/pep-0008/
- *Automate the Boring Stuff with Python* (free online book): https://automatetheboringstuff.com/
- NumPy absolute beginners guide: https://numpy.org/doc/stable/user/absolute_beginners.html
