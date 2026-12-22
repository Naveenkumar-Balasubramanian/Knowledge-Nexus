"""The SHORT version: the same tiny language model as basic_model.py, trained on only 2 sentences.

Use this file when you have little time: 7 words, 9 training examples, 4 numbers per word, so every
printed table is short enough to follow with pen and paper. The code is the same as basic_model.py;
only the data, the default size (--dim 4) and the numbers in the comments differ.

Pure Python: no NumPy, no PyTorch, nothing to install. EVERY line below has a comment that explains it.

    python basic_model_2sentence.py              # the whole story: tokens -> training -> inference
    python basic_model_2sentence.py --explain    # one single training step, with every number printed

It has the same parts as ChatGPT or Claude, only tiny:
    tokenizer -> embedding -> output scores -> softmax -> loss -> backprop -> update -> generate
What it lacks (and why it gets confused) is explained at the end of the README.

How to read the comments:  "# ..." above a line explains the line(s) below it;
                           "# ..." at the end of a line explains that line.
"""
# "import" loads a module that comes with Python. Nothing here needs to be installed with pip.
import argparse   # argparse: reads options typed after the script name, e.g. --explain or --epochs 50
import math       # math: gives exp() (e to the power x) and log() (natural logarithm), used by softmax and the loss
import random     # random: random numbers, used to give the model random starting values and to shuffle the data


# ==================================================================================== 1. DATA
# The training data: a Python list of only 2 strings. This is EVERYTHING the model will ever "know".
# A real LLM reads trillions of words; this one reads 9 words.
SENTENCES = [
    "the car needs oil",              # sentence 1: after "the" comes "car"
    "the driver checks the oil",      # sentence 2: after "the" comes "driver", and later "oil"
]                                     # end of the list. So after "the" there are 3 possible words: car, driver, oil
# A special token that marks "the sentence stops here". The model learns to predict it, so it knows when to stop.
END = "<end>"


# ==================================================================================== 2. TOKENIZER: text -> token ids
# "def" defines a function. This one takes a sentence (str = text) and returns a list of strings (list[str]).
def tokenize(sentence: str) -> list[str]:
    """Split a sentence into word tokens and add the end token."""        # docstring: a short description of the function
    # .lower() makes "The" and "the" the same; .split() cuts at spaces: "the car" -> ["the", "car"];
    # + [END] adds "<end>" at the end. Result for sentence 1: ["the", "car", "needs", "oil", "<end>"]
    return sentence.lower().split() + [END]


# This function builds the vocabulary: the list of all distinct tokens, and a dictionary from token to its id number.
def build_vocab(sentences: list[str]) -> tuple[list[str], dict[str, int]]:
    """Every distinct token gets a number (its id). Sorted, so the ids are always the same."""
    # {... for s in sentences for tok in tokenize(s)} is a SET: it walks through every token of every sentence
    # and keeps each distinct token only once. sorted(...) turns the set into an alphabetical list.
    # Result: ["<end>", "car", "checks", "driver", "needs", "oil", "the"]  (7 tokens)
    vocab = sorted({tok for s in sentences for tok in tokenize(s)})
    # enumerate(vocab) gives (0, "<end>"), (1, "a"), (2, "car"), ... ; we flip each pair into  token -> number.
    # stoi means "string to integer": stoi["the"] is 6, stoi["car"] is 1.
    stoi = {tok: i for i, tok in enumerate(vocab)}
    # Return both: vocab turns an id back into a word (vocab[1] is "car"), stoi turns a word into its id.
    return vocab, stoi


# ==================================================================================== 3. TRAINING DATA: (current, next) pairs
# Turns the sentences into training examples. Each example is a pair of ids: (current word, the word that follows).
def make_pairs(sentences: list[str], stoi: dict[str, int]) -> list[tuple[int, int]]:
    """From "the car needs oil" we get the examples  the -> car,  car -> needs,  needs -> oil,  oil -> <end>."""
    pairs = []                                            # start with an empty list; we add examples to it below
    for s in sentences:                                   # go through the 2 sentences one by one
        ids = [stoi[t] for t in tokenize(s)]              # the sentence as token ids, e.g. [6, 1, 4, 5, 0]
        # ids[1:] is the same list without its first element: [1, 4, 5, 0].
        # zip(ids, ids[1:]) pairs them up position by position: (6,1), (1,4), (4,5), (5,0) = neighbours.
        for current, nxt in zip(ids, ids[1:]):
            pairs.append((current, nxt))                  # store one example: "after `current`, the answer is `nxt`"
    return pairs                                          # 9 pairs in total for our 2 sentences (4 + 5)


# ==================================================================================== 4. MODEL: two tables of numbers
# Creates the model: two tables (lists of lists) filled with small random numbers. These numbers ARE the model.
#   vocab_size = how many different tokens (7), dim = how many numbers describe each token (4),
#   seed = start value for the random generator, so every run starts from the same random numbers.
def init_model(vocab_size: int, dim: int, seed: int = 42) -> dict:
    """E: one small vector per token (embedding).  W: turns a vector into one score per token."""
    rnd = random.Random(seed)                             # our own random-number generator, started from `seed`
    # E = the EMBEDDING table: vocab_size rows (one per token), each row has `dim` numbers.
    # rnd.gauss(0, 0.5) draws a random number around 0 (bell curve, typical size 0.5).
    # "for _ in range(dim)" repeats `dim` times; the outer "for _ in range(vocab_size)" makes one row per token.
    E = [[rnd.gauss(0, 0.5) for _ in range(dim)] for _ in range(vocab_size)]
    # W = the OUTPUT weights: `dim` rows, each with vocab_size numbers. It turns a token's `dim` numbers
    # into one score for every possible next token.
    W = [[rnd.gauss(0, 0.5) for _ in range(vocab_size)] for _ in range(dim)]
    # Return everything in one dictionary, so other functions can use model["E"], model["W"], model["dim"], model["V"].
    return {"E": E, "W": W, "dim": dim, "V": vocab_size}


# Softmax turns any list of scores (can be negative, any size) into probabilities: all positive, adding up to 1.
def softmax(scores: list[float]) -> list[float]:
    """Turn any scores into probabilities that are positive and add up to 1."""
    top = max(scores)                                     # the biggest score; subtracting it below avoids huge exp() values
    exps = [math.exp(s - top) for s in scores]            # e^(score - top) for every score: all positive now
    total = sum(exps)                                     # add them all up
    return [x / total for x in exps]                      # divide each by the total, so together they are exactly 1


# The FORWARD pass = making a prediction. Given ONE token id, return the model's guess for the next token.
# Returns 3 things: the token's embedding (e), the raw scores (logits) and the probabilities (probs).
def forward(model: dict, token_id: int) -> tuple[list[float], list[float], list[float]]:
    """Inference for one token: look up its vector, score every possible next token, make probabilities."""
    # Step A (embedding lookup): take row `token_id` of E, i.e. the 4 numbers that describe this token.
    e = model["E"][token_id]
    # Step B (scoring): for each possible next token j, multiply the 4 numbers e[d] with W[d][j] and add them up.
    # This "multiply and add" is a dot product. The result is one score (logit) per token in the vocabulary.
    logits = [sum(e[d] * model["W"][d][j] for d in range(model["dim"]))   # sum over the 4 numbers d ...
              for j in range(model["V"])]                                 # ... done once for each of the 7 tokens j
    probs = softmax(logits)                               # Step C: scores -> probabilities (7 numbers adding up to 1)
    return e, logits, probs                               # give all three back (training needs e and probs)


# ==================================================================================== 5. TRAINING
# ONE training step on ONE example: predict, measure how wrong, find which way to change each number, change it a bit.
#   current = id of the current word, target = id of the correct next word, lr = learning rate (step size).
def train_step(model: dict, current: int, target: int, lr: float) -> float:
    """One example: forward, measure the error (loss), compute gradients, nudge every weight a little."""
    e, logits, probs = forward(model, current)            # 1. predict: the model's probabilities for the next word
    # 2. LOSS (cross-entropy) = -log(probability given to the CORRECT word).
    #    Probability 1.0 -> loss 0 (perfect); probability 0.1 -> loss 2.3 (bad). Lower is better.
    #    max(..., 1e-12) never lets the probability be exactly 0, because log(0) is impossible (it would crash).
    loss = -math.log(max(probs[target], 1e-12))

    # 3. GRADIENT of the loss with respect to each score. For softmax + cross-entropy the maths gives a simple rule:
    #    gradient = probability for every wrong word, and probability - 1 for the correct word.
    dlogits = probs[:]                                    # [:] makes a COPY of the probability list (we change it next)
    dlogits[target] -= 1.0                                # subtract 1 at the correct word -> negative = "raise this score"
    # 4. BACKPROPAGATION: send the gradient back through W to find how each of the 4 embedding numbers should change.
    #    For each embedding position d: add up W[d][j] * gradient[j] over all 7 tokens j.
    de = [sum(model["W"][d][j] * dlogits[j] for j in range(model["V"]))   # sum over the 7 tokens j ...
          for d in range(model["dim"])]                                     # ... done once for each of the 4 positions d

    # 5. UPDATE W (gradient descent): move every weight a small step AGAINST its gradient.
    for d in range(model["dim"]):                         # for every row of W (4 rows) ...
        for j in range(model["V"]):                       # ... and every column (7 columns):
            model["W"][d][j] -= lr * e[d] * dlogits[j]    # gradient of W[d][j] is e[d] * dlogits[j]; step = lr * gradient
    # 6. UPDATE the embedding of the current word in the same way (only its own row changes).
    for d in range(model["dim"]):                         # for each of its 4 numbers:
        model["E"][current][d] -= lr * de[d]              # move it a small step against its gradient
    return loss                                           # report how wrong the prediction was (before this update)


# The TRAINING LOOP: repeat train_step over all 9 examples, many times. One full pass over the data = one EPOCH.
#   pairs = the examples, epochs = how many passes, lr = starting learning rate, seed = for shuffling,
#   log_every = print progress every N epochs, log = the function used to print (None = print nothing).
def train(model: dict, pairs: list, epochs: int, lr: float, seed: int = 0, log_every: int = 50, log=print) -> list:
    """Go over all pairs many times (an epoch = one pass). Returns the average loss of every epoch.
    The learning rate starts at `lr` and shrinks to 3 % of it: big steps first, fine-tuning at the end."""
    rnd = random.Random(seed)                             # random generator used only for shuffling
    order = pairs[:]                                      # a copy of the examples that we may reorder
    history = []                                          # will hold the average loss of each epoch (to watch progress)
    for epoch in range(1, epochs + 1):                    # epoch = 1, 2, 3, ... up to `epochs`
        # LEARNING-RATE DECAY: in the first epoch the step is `lr` (0.3); it shrinks steadily to 3 % (0.009) at the end.
        # Big steps learn fast at the start; small steps let the numbers settle precisely at the end.
        step_lr = lr * (1 - 0.97 * (epoch - 1) / epochs)
        rnd.shuffle(order)                                # mix the order of the 9 examples (so the model can't learn the order)
        # Run one training step on every example, add up the 9 losses, and divide by 9 = average loss of this epoch.
        avg = sum(train_step(model, c, t, step_lr) for c, t in order) / len(order)
        history.append(avg)                               # remember this epoch's average loss
        if log and (epoch == 1 or epoch % log_every == 0):     # print on the first epoch and every `log_every` epochs
            log(f"  epoch {epoch:4d}   learning rate {step_lr:.3f}   average loss {avg:.3f}")   # :4d = width 4, :.3f = 3 decimals
    return history                                        # the list of average losses, one per epoch


# The lowest average loss that ANY next-word model could reach on these pairs (used to judge how good training was).
def best_possible_loss(pairs: list) -> float:
    """The lowest average loss ANY next-word model can reach on this data.
    After "the" three different words follow, so even a perfect model must spread its bets."""
    from collections import Counter                       # Counter counts how often each item appears in a list
    pair_counts = Counter(pairs)                          # how often each (current, next) pair appears, e.g. (the, car): 1
    first_counts = Counter(c for c, _ in pairs)           # how often each current word appears, e.g. the: 3
    # A perfect model gives each next word its true share, e.g. P(car | the) = 1/3. Its loss on each example is
    # -log(that share). We add those up over all 9 examples and divide by 9 to get the average.
    return -sum(math.log(pair_counts[(c, t)] / first_counts[c]) for c, t in pairs) / len(pairs)


# ==================================================================================== 6. INFERENCE: use the trained model
# Shows what the model predicts after one given word: a list of (word, probability), highest first.
def next_word_table(model: dict, vocab: list, stoi: dict, word: str, top: int = 5) -> list[tuple[str, float]]:
    """The model's probability for each possible next word, highest first."""
    _, _, probs = forward(model, stoi[word])              # predict; "_" means "we don't need this value"
    # zip(vocab, probs) pairs each word with its probability; sorted(..., key=lambda x: -x[1]) orders them by
    # probability, highest first (the minus sign reverses the order); [:top] keeps only the first `top` entries.
    return sorted(zip(vocab, probs), key=lambda x: -x[1])[:top]


# GENERATION: write a new sentence, one word at a time, by feeding each predicted word back in as the next input.
#   start = first word, max_words = stop after this many words, greedy = always take the most likely word
#   (True) or roll a weighted dice (False), temperature = how bold the dice is, seed = makes the dice repeatable.
def generate(model: dict, vocab: list, stoi: dict, start: str = "the", max_words: int = 10,
             greedy: bool = True, temperature: float = 1.0, seed: int = 0) -> str:   # (the parameter list continues here)
    """Write a sentence one word at a time: predict, pick a word, feed it back in, repeat."""
    rnd = random.Random(seed)                             # the "dice" used when greedy is False
    words = [start]                                       # the sentence so far, starting with the first word
    current = stoi[start]                                 # the id of the word we predict from
    for _ in range(max_words):                            # at most `max_words` more words (so it always stops)
        _, logits, _ = forward(model, current)            # inference: scores for every possible next word
        # Temperature: divide every score by it, then softmax. Below 1 the top word gets even more likely
        # (safe, repetitive); above 1 the chances get more equal (creative, odd).
        probs = softmax([z / temperature for z in logits])
        if greedy:                                        # greedy decoding:
            # range(len(probs)) is 0..6; max(..., key=...) returns the index j with the highest probability.
            current = max(range(len(probs)), key=lambda j: probs[j])
        else:                                             # sampling:
            # rnd.choices picks one index at random, where index j has chance probs[j]; [0] takes it out of the list.
            current = rnd.choices(range(len(probs)), weights=probs)[0]
        if vocab[current] == END:                         # the model predicted "<end>" ...
            break                                         # ... so the sentence is finished: leave the loop
        words.append(vocab[current])                      # otherwise add the chosen word; it is the input of the next round
    return " ".join(words)                                # glue the words together with spaces into one sentence


# ==================================================================================== the full story, printed step by step
# main() runs everything in order and prints each part. Its defaults: 300 epochs, learning rate 0.3, 4 numbers per word.
def main(epochs: int = 300, lr: float = 0.3, dim: int = 4) -> None:
    # "=" * 70 makes a line of 70 "=" signs, used as a separator; "\n" starts a new line.
    print("=" * 70, "\n1. DATA: the 2 sentences the model learns from\n" + "=" * 70)
    for s in SENTENCES:                                   # print each training sentence
        print("  ", s)                                    # three spaces of indent, then the sentence

    vocab, stoi = build_vocab(SENTENCES)                  # build the vocabulary (7 tokens) and the word -> id table
    print("\n" + "=" * 70, "\n2. TOKENS: every word gets an id\n" + "=" * 70)          # heading of part 2
    # Show "0=<end>  1=car  2=checks ...": enumerate gives each token with its id; "  ".join puts two spaces between them.
    print("   vocabulary:", "  ".join(f"{i}={t}" for i, t in enumerate(vocab)))
    # Show sentence 1 as text, as tokens, and as token ids.
    print(f"   '{SENTENCES[0]}' ->", tokenize(SENTENCES[0]), "->", [stoi[t] for t in tokenize(SENTENCES[0])])

    pairs = make_pairs(SENTENCES, stoi)                   # build the 9 training examples
    # heading of part 3; inside an f"..." string, {len(pairs)} is replaced by the number of pairs (9)
    print("\n" + "=" * 70, f"\n3. TRAINING EXAMPLES: {len(pairs)} pairs of (word -> next word)\n" + "=" * 70)
    # Show the first 6 pairs as words, e.g. "the -> car"; pairs[:6] takes the first 6.
    print("   " + ",  ".join(f"{vocab[c]} -> {vocab[t]}" for c, t in pairs[:6]) + ",  ...")

    model = init_model(len(vocab), dim)                   # create the model with random numbers
    params = len(vocab) * dim * 2                         # number of parameters: E has 7 x 4, W has 4 x 7 -> 56
    # heading of part 4, written over two lines: two f-strings next to each other are joined into one text
    print("\n" + "=" * 70, f"\n4. MODEL: {len(vocab)} words x {dim} numbers (E) + {dim} x {len(vocab)} numbers (W)"
          f" = {params} parameters, all random\n" + "=" * 70)       # second half of the same heading
    # Before training: what does the random model guess after "the"? (:.0% prints 0.14 as "14%")
    print("   before training, after 'the' it guesses:",
          ", ".join(f"{w} {p:.0%}" for w, p in next_word_table(model, vocab, stoi, "the", 4)))   # top 4 as "word NN%"

    # heading of part 5; {lr * 0.03:.3f} calculates the final learning rate (3 % of the start) and shows 3 decimals
    print("\n" + "=" * 70, f"\n5. TRAINING: {epochs} epochs, learning rate {lr} shrinking to {lr * 0.03:.3f}\n" + "=" * 70)
    # Two reference points: random guessing has loss ln(7) = 1.946; the best possible on this data is 0.366.
    print(f"   a random guess has loss ln({len(vocab)}) = {math.log(len(vocab)):.3f};"
          f" the best possible on this data is {best_possible_loss(pairs):.3f}")   # second half of the same line
    train(model, pairs, epochs, lr)                       # TRAIN: this changes the numbers inside `model`

    print("\n" + "=" * 70, "\n6. INFERENCE: what has it learned?\n" + "=" * 70)        # heading of part 6
    for w in ["the", "car", "checks", "oil"]:             # for a few words, show the top-4 predicted next words
        # e.g. "after 'the': oil 34%, car 33%, driver 33%"; next_word_table gives (word, probability) pairs, highest first
        print(f"   after '{w}':", ", ".join(f"{x} {p:.0%}" for x, p in next_word_table(model, vocab, stoi, w, 4)))
    # Generate one sentence greedily (always the most likely word) ...
    print("\n   greedy (always the top word):  ", generate(model, vocab, stoi, "the", greedy=True))
    # ... and four sentences by sampling. These dice seeds show both real sentences and two the model
    # INVENTED (they are not in the data, but every neighbouring pair of words is).
    for seed in (1, 9, 10, 11):
        # greedy=False means sampling; a different seed gives a different dice roll, so a different sentence
        print(f"   sampled (dice roll, seed {seed:2d}):  ", generate(model, vocab, stoi, "the", greedy=False, seed=seed))


# Prints ONE training step in full detail, on the example "the -> car", so you can follow every number by hand.
def explain_one_step() -> None:
    """Print every number of ONE training step on the example 'the -> car'."""
    vocab, stoi = build_vocab(SENTENCES)                  # same vocabulary as always
    model = init_model(len(vocab), 4)                     # a fresh, untrained model with 4 numbers per word
    cur, tgt = stoi["the"], stoi["car"]                   # the example: current word "the" (id 6), correct answer "car" (id 1)
    e, logits, probs = forward(model, cur)                # the prediction BEFORE learning
    print(f"Example: current word 'the' (id {cur}), correct next word 'car' (id {tgt})\n")   # say which example we use
    # A: the 4 numbers of "the", rounded to 3 decimals so they are easy to read.
    print("A. embedding of 'the' (4 numbers):", [round(x, 3) for x in e])
    print("B. scores (logits) = embedding x W, one per word:")   # heading for the 7 scores
    for w, z in zip(vocab, logits):                       # one line per word with its score (7 lines)
        print(f"     {w:>7}: {z:+.3f}")                   # :>7 = right-aligned in 7 characters, :+.3f = sign and 3 decimals
    print("C. softmax -> probabilities:")                       # heading for the 7 probabilities
    for w, p in zip(vocab, probs):                        # one line per word with its probability
        print(f"     {w:>7}: {p:6.1%}{'   <- correct answer' if w == 'car' else ''}")   # mark the correct word
    loss = -math.log(probs[tgt])                          # D: the loss, exactly as in train_step
    print(f"D. loss = -ln(P(car)) = -ln({probs[tgt]:.3f}) = {loss:.3f}")   # show the calculation with the real numbers
    print("E. gradient of the scores = probabilities, minus 1 at the correct word:")   # heading for the gradient
    # E: show the gradient for every word: probability, minus 1 only for the correct word (j == tgt).
    print("     ", ", ".join(f"{w} {p - (1 if j == tgt else 0):+.3f}" for j, (w, p) in enumerate(zip(vocab, probs))))
    train_step(model, cur, tgt, lr=0.3)                   # F: do the real update (backprop + gradient descent)
    after = forward(model, cur)[2][tgt]                   # predict again; [2] = the probabilities, [tgt] = the one for "car"
    # compare the probability of "car" before and after the single update (:.1% prints 0.086 as "8.6%")
    print(f"F. after one update (learning rate 0.3): P(car | the) went from {probs[tgt]:.1%} to {after:.1%}")
    print("   Training is just this step, repeated for every example, hundreds of times.")   # the key message


# This block runs only when you start this file directly (python basic_model_2sentence.py), not when another file imports it
# (the tests import it and call the functions themselves).
if __name__ == "__main__":
    ap = argparse.ArgumentParser()                        # an object that reads the command-line options
    ap.add_argument("--explain", action="store_true", help="print one training step in full detail")   # a yes/no switch
    ap.add_argument("--epochs", type=int, default=300)    # number of passes over the data (whole number)
    ap.add_argument("--lr", type=float, default=0.3)      # starting learning rate (decimal number)
    ap.add_argument("--dim", type=int, default=4)         # how many numbers describe each word (4 in this short version)
    a = ap.parse_args()                                   # read what was typed; e.g. a.epochs is 300 unless you typed another
    # If --explain was given, show one detailed step; otherwise run the whole story with the chosen settings.
    explain_one_step() if a.explain else main(a.epochs, a.lr, a.dim)
