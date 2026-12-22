"""The smallest possible language model: it learns which word comes next, from 5 sentences.

Pure Python: no NumPy, no PyTorch, nothing to install. Every line is explained in README.md.

    python basic_model.py              # the whole story: tokens -> training -> inference
    python basic_model.py --explain    # one single training step, with every number printed

It has the same parts as ChatGPT or Claude, only tiny:
    tokenizer -> embedding -> output scores -> softmax -> loss -> backprop -> update -> generate
What it lacks (and why it gets confused) is explained at the end of the README.
"""
import argparse
import math
import random

# ------------------------------------------------------------------ 1. DATA: everything the model will ever "know"
SENTENCES = [
    "the car starts the engine",
    "the engine needs oil",
    "the driver checks the oil",
    "the car needs a key",
    "the driver starts the car",
]
END = "<end>"                      # a special token: "the sentence stops here"


# ------------------------------------------------------------------ 2. TOKENIZER: text -> token ids
def tokenize(sentence: str) -> list[str]:
    """Split a sentence into word tokens and add the end token."""
    return sentence.lower().split() + [END]


def build_vocab(sentences: list[str]) -> tuple[list[str], dict[str, int]]:
    """Every distinct token gets a number (its id). Sorted, so the ids are always the same."""
    vocab = sorted({tok for s in sentences for tok in tokenize(s)})
    stoi = {tok: i for i, tok in enumerate(vocab)}        # string -> id
    return vocab, stoi


# ------------------------------------------------------------------ 3. TRAINING DATA: (current token, next token) pairs
def make_pairs(sentences: list[str], stoi: dict[str, int]) -> list[tuple[int, int]]:
    """From "the car starts" we get the examples  the -> car,  car -> starts,  starts -> <end>."""
    pairs = []
    for s in sentences:
        ids = [stoi[t] for t in tokenize(s)]
        for current, nxt in zip(ids, ids[1:]):            # neighbours: (0,1), (1,2), (2,3), ...
            pairs.append((current, nxt))
    return pairs


# ------------------------------------------------------------------ 4. MODEL: two tables of numbers (the "weights")
def init_model(vocab_size: int, dim: int, seed: int = 42) -> dict:
    """E: one small vector per token (embedding).  W: turns a vector into one score per token."""
    rnd = random.Random(seed)                                     # fixed seed = same start every run
    E = [[rnd.gauss(0, 0.5) for _ in range(dim)] for _ in range(vocab_size)]   # vocab_size x dim
    W = [[rnd.gauss(0, 0.5) for _ in range(vocab_size)] for _ in range(dim)]   # dim x vocab_size
    return {"E": E, "W": W, "dim": dim, "V": vocab_size}


def softmax(scores: list[float]) -> list[float]:
    """Turn any scores into probabilities that are positive and add up to 1."""
    top = max(scores)                                             # subtract the max: avoids overflow in exp()
    exps = [math.exp(s - top) for s in scores]
    total = sum(exps)
    return [x / total for x in exps]


def forward(model: dict, token_id: int) -> tuple[list[float], list[float], list[float]]:
    """Inference for one token: look up its vector, score every possible next token, make probabilities."""
    e = model["E"][token_id]                                      # step A: embedding lookup
    logits = [sum(e[d] * model["W"][d][j] for d in range(model["dim"]))  # step B: one score per vocab token
              for j in range(model["V"])]
    probs = softmax(logits)                                       # step C: scores -> probabilities
    return e, logits, probs


# ------------------------------------------------------------------ 5. TRAINING: make the right next token more likely
def train_step(model: dict, current: int, target: int, lr: float) -> float:
    """One example: forward, measure the error (loss), compute gradients, nudge every weight a little."""
    e, logits, probs = forward(model, current)
    loss = -math.log(max(probs[target], 1e-12))                   # cross-entropy: small if probs[target] is high
                                                                  # (max(..., 1e-12) avoids log(0) if training explodes)

    dlogits = probs[:]                                            # gradient of the loss w.r.t. each score:
    dlogits[target] -= 1.0                                        #   p - 1 for the right token, p for all others
    de = [sum(model["W"][d][j] * dlogits[j] for j in range(model["V"]))   # gradient flowing back into
          for d in range(model["dim"])]                                     # the token's embedding

    for d in range(model["dim"]):                                 # update W: move against the gradient
        for j in range(model["V"]):
            model["W"][d][j] -= lr * e[d] * dlogits[j]
    for d in range(model["dim"]):                                 # update this token's embedding row
        model["E"][current][d] -= lr * de[d]
    return loss


def train(model: dict, pairs: list, epochs: int, lr: float, seed: int = 0, log_every: int = 50, log=print) -> list:
    """Go over all pairs many times (an epoch = one pass). Returns the average loss of every epoch.
    The learning rate starts at `lr` and shrinks to 3 % of it: big steps first, fine-tuning at the end."""
    rnd = random.Random(seed)
    order = pairs[:]
    history = []
    for epoch in range(1, epochs + 1):
        step_lr = lr * (1 - 0.97 * (epoch - 1) / epochs)          # linear decay: 0.3 -> 0.009 (3 % of start)
        rnd.shuffle(order)                                        # a different order each epoch helps learning
        avg = sum(train_step(model, c, t, step_lr) for c, t in order) / len(order)
        history.append(avg)
        if log and (epoch == 1 or epoch % log_every == 0):
            log(f"  epoch {epoch:4d}   learning rate {step_lr:.3f}   average loss {avg:.3f}")
    return history


def best_possible_loss(pairs: list) -> float:
    """The lowest average loss ANY next-word model can reach on this data.
    After "the" four different words follow, so even a perfect model must spread its bets."""
    from collections import Counter
    pair_counts = Counter(pairs)
    first_counts = Counter(c for c, _ in pairs)
    return -sum(math.log(pair_counts[(c, t)] / first_counts[c]) for c, t in pairs) / len(pairs)


# ------------------------------------------------------------------ 6. INFERENCE: use the trained model
def next_word_table(model: dict, vocab: list, stoi: dict, word: str, top: int = 5) -> list[tuple[str, float]]:
    """The model's probability for each possible next word, highest first."""
    _, _, probs = forward(model, stoi[word])
    return sorted(zip(vocab, probs), key=lambda x: -x[1])[:top]


def generate(model: dict, vocab: list, stoi: dict, start: str = "the", max_words: int = 10,
             greedy: bool = True, temperature: float = 1.0, seed: int = 0) -> str:
    """Write a sentence one word at a time: predict, pick a word, feed it back in, repeat."""
    rnd = random.Random(seed)
    words = [start]
    current = stoi[start]
    for _ in range(max_words):
        _, logits, _ = forward(model, current)
        probs = softmax([z / temperature for z in logits])        # temperature < 1: sharper, > 1: flatter
        if greedy:
            current = max(range(len(probs)), key=lambda j: probs[j])   # always the most likely word
        else:
            current = rnd.choices(range(len(probs)), weights=probs)[0]  # roll a weighted dice
        if vocab[current] == END:
            break
        words.append(vocab[current])
    return " ".join(words)


# ------------------------------------------------------------------ the full story, printed step by step
def main(epochs: int = 300, lr: float = 0.3, dim: int = 8) -> None:
    print("=" * 70, "\n1. DATA: the 5 sentences the model learns from\n" + "=" * 70)
    for s in SENTENCES:
        print("  ", s)

    vocab, stoi = build_vocab(SENTENCES)
    print("\n" + "=" * 70, "\n2. TOKENS: every word gets an id\n" + "=" * 70)
    print("   vocabulary:", "  ".join(f"{i}={t}" for i, t in enumerate(vocab)))
    print(f"   '{SENTENCES[0]}' ->", tokenize(SENTENCES[0]), "->", [stoi[t] for t in tokenize(SENTENCES[0])])

    pairs = make_pairs(SENTENCES, stoi)
    print("\n" + "=" * 70, f"\n3. TRAINING EXAMPLES: {len(pairs)} pairs of (word -> next word)\n" + "=" * 70)
    print("   " + ",  ".join(f"{vocab[c]} -> {vocab[t]}" for c, t in pairs[:6]) + ",  ...")

    model = init_model(len(vocab), dim)
    params = len(vocab) * dim * 2
    print("\n" + "=" * 70, f"\n4. MODEL: {len(vocab)} words x {dim} numbers (E) + {dim} x {len(vocab)} numbers (W)"
          f" = {params} parameters, all random\n" + "=" * 70)
    print("   before training, after 'the' it guesses:",
          ", ".join(f"{w} {p:.0%}" for w, p in next_word_table(model, vocab, stoi, "the", 4)))

    print("\n" + "=" * 70, f"\n5. TRAINING: {epochs} epochs, learning rate {lr} shrinking to {lr * 0.03:.3f}\n" + "=" * 70)
    print(f"   a random guess has loss ln({len(vocab)}) = {math.log(len(vocab)):.3f};"
          f" the best possible on this data is {best_possible_loss(pairs):.3f}")
    train(model, pairs, epochs, lr)

    print("\n" + "=" * 70, "\n6. INFERENCE: what has it learned?\n" + "=" * 70)
    for w in ["the", "car", "needs", "oil"]:
        print(f"   after '{w}':", ", ".join(f"{x} {p:.0%}" for x, p in next_word_table(model, vocab, stoi, w, 4)))
    print("\n   greedy (always the top word):  ", generate(model, vocab, stoi, "the", greedy=True))
    for seed in range(4):
        print(f"   sampled (dice roll, seed {seed}):   ", generate(model, vocab, stoi, "the", greedy=False, seed=seed))


def explain_one_step() -> None:
    """Print every number of ONE training step on the example 'the -> car'."""
    vocab, stoi = build_vocab(SENTENCES)
    model = init_model(len(vocab), 8)
    cur, tgt = stoi["the"], stoi["car"]
    e, logits, probs = forward(model, cur)
    print(f"Example: current word 'the' (id {cur}), correct next word 'car' (id {tgt})\n")
    print("A. embedding of 'the' (8 numbers):", [round(x, 3) for x in e])
    print("B. scores (logits) = embedding x W, one per word:")
    for w, z in zip(vocab, logits):
        print(f"     {w:>7}: {z:+.3f}")
    print("C. softmax -> probabilities:")
    for w, p in zip(vocab, probs):
        print(f"     {w:>7}: {p:6.1%}{'   <- correct answer' if w == 'car' else ''}")
    loss = -math.log(probs[tgt])
    print(f"D. loss = -ln(P(car)) = -ln({probs[tgt]:.3f}) = {loss:.3f}")
    print("E. gradient of the scores = probabilities, minus 1 at the correct word:")
    print("     ", ", ".join(f"{w} {p - (1 if j == tgt else 0):+.3f}" for j, (w, p) in enumerate(zip(vocab, probs))))
    train_step(model, cur, tgt, lr=0.3)
    after = forward(model, cur)[2][tgt]
    print(f"F. after one update (learning rate 0.3): P(car | the) went from {probs[tgt]:.1%} to {after:.1%}")
    print("   Training is just this step, repeated for every example, hundreds of times.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--explain", action="store_true", help="print one training step in full detail")
    ap.add_argument("--epochs", type=int, default=300)
    ap.add_argument("--lr", type=float, default=0.3)
    ap.add_argument("--dim", type=int, default=8)
    a = ap.parse_args()
    explain_one_step() if a.explain else main(a.epochs, a.lr, a.dim)
