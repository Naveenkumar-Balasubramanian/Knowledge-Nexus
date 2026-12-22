"""Tests. Run either way (no pytest needed):
    python test_basic_model.py
    python -m pytest -q
"""
import math

import basic_model as b

VOCAB, STOI = b.build_vocab(b.SENTENCES)
PAIRS = b.make_pairs(b.SENTENCES, STOI)


def test_tokens():
    assert b.tokenize("The car starts") == ["the", "car", "starts", "<end>"]
    assert len(VOCAB) == 11 and STOI["the"] == 10 and STOI["<end>"] == 0


def test_pairs():
    assert len(PAIRS) == 24                                   # 5 sentences, 6+5+6+6+6 tokens -> 24 neighbours
    assert (STOI["the"], STOI["car"]) in PAIRS


def test_softmax_is_a_probability():
    p = b.softmax([2.0, 1.0, -3.0])
    assert abs(sum(p) - 1) < 1e-12 and all(x > 0 for x in p) and p[0] > p[1] > p[2]


def test_one_step_makes_the_right_word_more_likely():
    m = b.init_model(len(VOCAB), 8)
    before = b.forward(m, STOI["the"])[2][STOI["car"]]
    b.train_step(m, STOI["the"], STOI["car"], lr=0.3)
    after = b.forward(m, STOI["the"])[2][STOI["car"]]
    assert after > before


def test_training_learns_the_real_probabilities():
    m = b.init_model(len(VOCAB), 8)
    hist = b.train(m, PAIRS, epochs=300, lr=0.3, log=None)
    assert hist[0] > 2.0 and hist[-1] < 0.8                    # from random guessing to near the best possible
    assert b.best_possible_loss(PAIRS) < hist[-1]              # never below the floor
    probs = dict(b.next_word_table(m, VOCAB, STOI, "the", 11))
    assert abs(probs["car"] - 3 / 8) < 0.05 and abs(probs["oil"] - 1 / 8) < 0.05   # counts: 3 of 8, 1 of 8


def test_best_possible_loss_value():
    assert math.isclose(b.best_possible_loss(PAIRS), 0.751, abs_tol=0.001)


def test_generation_ends_and_uses_known_words():
    m = b.init_model(len(VOCAB), 8)
    b.train(m, PAIRS, epochs=300, lr=0.3, log=None)
    for seed in range(5):
        text = b.generate(m, VOCAB, STOI, "the", greedy=False, seed=seed)
        assert text.startswith("the") and all(w in STOI for w in text.split())


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print("passed:", t.__name__)
    print(f"{len(tests)} passed")
