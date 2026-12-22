"""Print all 56 parameters of the 2-sentence model: before training, after ONE step, and after full training.

    python show_parameters.py

See PARAMETERS.md for the explanation. Nothing to install (uses basic_model_2sentence.py in this folder).
"""
import copy                                   # copy.deepcopy: make a full, independent copy of the model

import basic_model_2sentence as b             # the 2-sentence model: build_vocab, init_model, train_step, train ...

vocab, stoi = b.build_vocab(b.SENTENCES)      # the 7 words and the word -> id table
pairs = b.make_pairs(b.SENTENCES, stoi)       # the 9 training pairs
model = b.init_model(len(vocab), 4)           # E (7 x 4) and W (4 x 7), filled with random numbers


def show(m: dict, title: str) -> None:
    """Print table E (one row per word) and table W (one column per possible next word)."""
    print(title)                                                    # what moment we are looking at
    print("  E: 7 words x 4 numbers = 28")                          # heading for table E
    for word, row in zip(vocab, m["E"]):                            # one line per word ...
        print(f"    {word:>7}: " + " ".join(f"{x:+.2f}" for x in row))   # ... with its 4 numbers, 2 decimals
    print("  W: 4 rows x 7 next words = 28   " + " ".join(f"{w[:6]:>6}" for w in vocab))   # column headings
    for d, row in enumerate(m["W"]):                                # one line per row of W ...
        print(f"    row {d}:" + " " * 26 + " ".join(f"{x:+6.2f}" for x in row))   # ... 7 numbers, one per next word
    total = sum(len(r) for r in m["E"]) + sum(len(r) for r in m["W"])     # count every number in both tables
    print(f"  total parameters: {total}\n")                         # 28 + 28 = 56


show(model, "BEFORE training (random start):")                     # 1. the random starting numbers

before = copy.deepcopy(model)                                       # remember the numbers before one step
b.train_step(model, stoi["the"], stoi["car"], lr=0.3)              # 2. ONE training step on the example "the -> car"
changed_E = sum(x != y for r1, r2 in zip(before["E"], model["E"]) for x, y in zip(r1, r2))   # changed numbers in E
changed_W = sum(x != y for r1, r2 in zip(before["W"], model["W"]) for x, y in zip(r1, r2))   # changed numbers in W
print(f"ONE step on 'the -> car' changed {changed_E} numbers in E (only the row of 'the')"
      f" and {changed_W} in W (all of them): {changed_E + changed_W} of 56\n")   # 4 + 28 = 32

b.train(model, pairs, 300, 0.3, log=None)                           # 3. full training: 300 epochs
show(model, "AFTER training (300 epochs):")                         # the learned numbers
