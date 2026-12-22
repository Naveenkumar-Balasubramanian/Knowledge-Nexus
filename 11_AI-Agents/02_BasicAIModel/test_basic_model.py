"""Tests for both versions (5 and 2 sentences, Python and C). Run either way (no pytest needed):
    python test_basic_model.py
    python -m pytest -q
"""
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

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


def test_c_version_learns_the_same_probabilities():
    """Compile basic_model.c (if gcc or clang is installed) and compare its result with the Python version.
    The random start differs between C and Python, but both must learn the true probabilities."""
    cc = shutil.which("gcc") or shutil.which("clang") or shutil.which("cc")
    if cc is None:
        print("   (skipped: no C compiler found)")
        return
    here = Path(__file__).resolve().parent
    exe = Path(tempfile.mkdtemp()) / "basic_model_c"
    subprocess.run([cc, "-std=c99", "-O2", "-o", str(exe), str(here / "basic_model.c"), "-lm"], check=True)
    out = subprocess.run([str(exe)], capture_output=True, text=True, check=True).stdout
    line = next(l for l in out.splitlines() if "after 'the':" in l)
    probs = {w: int(p) for w, p in re.findall(r"(\S+) (\d+)%", line)}
    assert probs["car"] in (37, 38) and probs["oil"] in (12, 13)
    assert probs["engine"] == 25 and probs["driver"] == 25
    final = float(re.findall(r"average loss (\d\.\d+)", out)[-1])
    assert final < 0.8


# ---------------------------------------------------------------- the SHORT version (2 sentences)
import basic_model_2sentence as b2                                    # noqa: E402


def test_2sentence_sizes_and_best_loss():
    vocab, stoi = b2.build_vocab(b2.SENTENCES)
    pairs = b2.make_pairs(b2.SENTENCES, stoi)
    assert vocab == ["<end>", "car", "checks", "driver", "needs", "oil", "the"]
    assert len(pairs) == 9 and math.isclose(b2.best_possible_loss(pairs), 0.366, abs_tol=0.001)


def test_2sentence_learns_one_third_each_after_the():
    vocab, stoi = b2.build_vocab(b2.SENTENCES)
    pairs = b2.make_pairs(b2.SENTENCES, stoi)
    m = b2.init_model(len(vocab), 4)
    hist = b2.train(m, pairs, epochs=300, lr=0.3, log=None)
    probs = dict(b2.next_word_table(m, vocab, stoi, "the", 7))
    assert hist[-1] < 0.4
    assert all(abs(probs[w] - 1 / 3) < 0.03 for w in ("car", "driver", "oil"))
    assert dict(b2.next_word_table(m, vocab, stoi, "car", 7))["needs"] > 0.95


def test_2sentence_c_version():
    """Compile basic_model_2sentence.c (if a C compiler is installed) and check it learns 33 % / 33 % / 33 %."""
    cc = shutil.which("gcc") or shutil.which("clang") or shutil.which("cc")
    if cc is None:
        print("   (skipped: no C compiler found)")
        return
    here = Path(__file__).resolve().parent
    exe = Path(tempfile.mkdtemp()) / "basic_model_2sentence_c"
    subprocess.run([cc, "-std=c99", "-O2", "-o", str(exe), str(here / "basic_model_2sentence.c"), "-lm"], check=True)
    out = subprocess.run([str(exe)], capture_output=True, text=True, check=True).stdout
    line = next(l for l in out.splitlines() if "after 'the':" in l)
    probs = {w: int(p) for w, p in re.findall(r"(\S+) (\d+)%", line)}
    assert all(probs[w] in (32, 33, 34) for w in ("car", "driver", "oil"))


def test_show_parameters_counts_56_and_one_step_changes_32():
    """PARAMETERS.md: 56 parameters; one step changes the 4 numbers of 'the' in E and all 28 in W."""
    import subprocess, sys
    here = Path(__file__).parent
    out = subprocess.run([sys.executable, str(here / "show_parameters.py")], cwd=here,
                         capture_output=True, text=True, check=True).stdout
    assert out.count("total parameters: 56") == 2
    assert "changed 4 numbers in E" in out and "and 28 in W" in out and "32 of 56" in out


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for t in tests:
        t()
        print("passed:", t.__name__)
    print(f"{len(tests)} passed")
