# 02 Parameters: where the 56 numbers come from

> [!WARNING]
> **Heads-up: how this content was made.** This page was written **with the help of Claude** (Anthropic's AI assistant). Every number and every output on it is copied from a real run of the programs in this folder.

[← 02 Basic AI model](README.md) · [AI agents](../README.md)

The 2-sentence model has **56 parameters**, and the 5-sentence model has **176**. This page shows where those numbers come from, which numbers count and which don't, and what one training step does to them. You can check all of it yourself with one command:

```bash
python show_parameters.py
```

## The short answer

The model is **two tables of numbers**, and each table has 28:

| Table | Shape | What it holds | Count |
|---|---|---|---|
| **E**, the embedding table | 7 rows × 4 columns | One row per word: the 4 numbers that describe that word | 7 × 4 = **28** |
| **W**, the output weights | 4 rows × 7 columns | One column per possible next word: how strongly each of the 4 numbers votes for that word | 4 × 7 = **28** |
| **Total** | | | **56** |

![The two tables E and W, 28 numbers each](parameters.png)

## Where 7 and 4 come from

- **7 is the number of different words** in the 2 sentences "the car needs oil" and "the driver checks the oil": `<end>`, car, checks, driver, needs, oil, the. Nobody chooses it; `build_vocab()` simply counts it from the data. (`<end>` is the extra word that marks the end of a sentence.)
- **4 is how many numbers each word gets** (`--dim 4`). We choose it. It is not learned.

So the formula is:

> **parameters = 2 × (number of words) × (numbers per word) = 2 × 7 × 4 = 56**

It's "2 ×" because there are two tables of the same size: E is words × numbers, and W is numbers × words.

## Where they are in the code

`init_model()` builds the two tables and fills them with small random numbers:

```python
E = [[rnd.gauss(0, 0.5) for _ in range(dim)] for _ in range(vocab_size)]   # 7 rows x 4 numbers  = 28
W = [[rnd.gauss(0, 0.5) for _ in range(vocab_size)] for _ in range(dim)]   # 4 rows x 7 numbers  = 28
```

`main()` counts them and prints the total in step 4 of its story:

```
4. MODEL: 7 words x 4 numbers (E) + 4 x 7 numbers (W) = 56 parameters, all random
```

The C version, `basic_model_2sentence.c`, has the same two tables as fixed arrays `double E[MAX_TOKENS][MAX_DIM]` and `double W[MAX_DIM][MAX_TOKENS]` (32 × 64 and 64 × 32), and uses only the 7 × 4 and 4 × 7 corner of each. The unused space is not part of the model, so it doesn't count.

## How the two tables work together

To predict the word after "the":

1. **Look up** row "the" in E: 4 numbers.
2. **Score** every possible next word: combine those 4 numbers with each column of W (multiply number by number, then add up). That gives 7 scores.
3. **Turn the scores into chances** with softmax: car 33%, driver 33%, oil 33%, and almost nothing for the rest.

So E says **what a word is like**, and W says **which word usually follows a word like that**.

## What counts as a parameter, and what doesn't

A parameter is a number that **training is allowed to change**. Only the 56 numbers in E and W qualify.

| Thing | A parameter? | Why |
|---|---|---|
| The 28 numbers in E and the 28 in W | **Yes** | They start random and training changes them |
| `--dim 4`, learning rate 0.3, 300 epochs | No: these are **hyperparameters** | You choose them before training; training never changes them |
| The 2 sentences, the 7 words, the 9 training pairs | No: this is **data** | The model learns from it, but doesn't store it |
| The 7 scores, the 7 chances, the gradients | No: these are **temporary values** | They are recalculated for every prediction and then thrown away |

## Before and after training

This is the output of `python show_parameters.py`. First the random start:

```
BEFORE training (random start):
  E: 7 words x 4 numbers = 28
      <end>: -0.07 -0.09 -0.06 +0.35
        car: -0.06 -0.75 +0.17 -0.13
     checks: -0.11 +0.06 +0.12 +0.58
     driver: +0.33 +0.06 -0.37 -0.51
      needs: +0.12 +0.66 +0.02 -0.05
        oil: +0.27 -0.73 -0.16 +0.25
        the: +0.44 -0.12 +0.19 +0.12
  W: 4 rows x 7 next words = 28    <end>    car checks driver  needs    oil    the
    row 0:                           +0.39  -0.56  +0.28  -0.76  -1.31  -0.30  -0.46
    row 1:                           +0.44  +0.33  -0.61  +0.42  -0.50  -0.04  -0.15
    row 2:                           +0.06  +0.41  +0.32  +0.17  +0.32  +0.24  -0.31
    row 3:                           -0.36  -0.23  +0.25  -0.13  +1.17  -0.41  -0.55
  total parameters: 56
```

And after 300 epochs of training:

```
AFTER training (300 epochs):
  E: 7 words x 4 numbers = 28
      <end>: -0.07 -0.09 -0.06 +0.35
        car: -1.36 -1.51 +0.58 +1.55
     checks: -1.14 +0.38 -2.34 -0.17
     driver: +0.47 -2.24 +0.15 -1.48
      needs: +1.48 +3.45 -0.37 -1.84
        oil: +2.74 +0.13 -1.02 +0.38
        the: -0.32 +0.73 +0.87 -0.31
  W: 4 rows x 7 next words = 28    <end>    car checks driver  needs    oil    the
    row 0:                           +2.50  -1.13  +0.45  -1.14  -1.57  -0.38  -1.43
    row 1:                           -0.42  +1.55  -2.80  +1.54  -2.18  +2.45  -0.24
    row 2:                           -1.20  +2.00  -0.27  +2.01  +0.01  +1.38  -2.71
    row 3:                           +0.79  -0.66  -1.09  -0.66  +2.30  -1.18  +0.24
  total parameters: 56
```

What to notice:

- **The count never changes.** Training changes the *values* of the 56 numbers, never how many there are.
- **The numbers grew bigger.** Random starts are small (about ±0.5); learned numbers reach ±3, because the model became confident.
- **The `car` and `driver` columns of W became almost the same** (+1.55 and +1.54, +2.00 and +2.01, −0.66 and −0.66). Both words come after "the" equally often, so the model learned to score them equally. That's where the 33% / 33% comes from.
- **Row `<end>` of E didn't change at all.** `<end>` is never the *current* word (nothing comes after it), so its row is never used and never trained. It's a parameter, but a useless one in this tiny model.

## What one training step changes

The program also runs **one** training step on the example "the → car" and counts what changed:

```
ONE step on 'the -> car' changed 4 numbers in E (only the row of 'the') and 28 in W (all of them): 32 of 56
```

- **All 28 numbers in W change**, because every possible next word got a score, and every score was a bit wrong: "car" too low, the others too high.
- **Only 4 numbers in E change**, the row of "the", because that was the only row used for this prediction. The other 6 rows weren't involved, so they stay exactly as they were.

That's why each word slowly gets its own 4 numbers: a word's row is only changed by the examples in which that word appears.

## How the count grows

These numbers come from running the programs with different `--dim` values. The loss is the average after 300 epochs; lower is better.

| Version | Words | `--dim` | E | W | **Parameters** | Loss | Best possible |
|---|---|---|---|---|---|---|---|
| 2 sentences | 7 | 4 | 28 | 28 | **56** | 0.372 | 0.366 |
| 2 sentences, `--dim 8` | 7 | 8 | 56 | 56 | **112** | 0.372 | 0.366 |
| 5 sentences, `--dim 1` | 11 | 1 | 11 | 11 | **22** | 1.250 | 0.751 |
| 5 sentences, `--dim 2` | 11 | 2 | 22 | 22 | **44** | 0.784 | 0.751 |
| 5 sentences | 11 | 8 | 88 | 88 | **176** | 0.768 | 0.751 |

Three lessons:

- **More data means more parameters.** More different words means more rows in E and more columns in W.
- **More numbers per word means more parameters**, and more room to learn.
- **More isn't always better.** For the 2 sentences, 112 parameters do no better than 56: there is nothing more to learn. But with only 1 number per word (22 parameters), the 5-sentence model can't tell the words apart well enough, and its loss gets stuck at 1.25. Real model designers balance the same trade-off, just at a scale of billions.

## Compared with real models

| Model | Parameters | What is added on top of E and W |
|---|---|---|
| This 2-sentence model | 56 | Nothing: just the two tables |
| This 5-sentence model | 176 | Nothing: just the two tables |
| [04 Build an LLM from scratch](../04_Build-LLM-From-Scratch/README.md) | 0.88 million | Position numbers, and attention and feed-forward tables in each of its 4 transformer blocks |
| GPT-2 small (2019) | 124 million | The same design, much bigger |
| Today's large LLMs | billions to trillions | The same idea again |

The idea is identical in all of them: **tables of numbers that start random and are nudged by training** until the right next word gets a high chance. The small model just lets you count them by hand.

## Try it

| Change | Command | What to look for |
|---|---|---|
| Print every parameter | `python show_parameters.py` | The before / after tables above |
| Double the numbers per word | `python basic_model_2sentence.py --dim 8` | Step 4 says 112; the loss stays 0.372 |
| Starve the model | `python basic_model.py --dim 1` | Step 4 says 22; the loss stays stuck near 1.25 |
| Watch one step | `python basic_model_2sentence.py --explain` | The chance of "car" after "the" rising from 12.6% to 14.6% in one step (the C version starts from other random numbers: 10.7% to 20.2%) |

[← Back to 02 Basic AI model](README.md)
