"""Run: python -m pytest -q"""
import sys
from dataclasses import replace
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import Config                      # noqa: E402
from model import GPT                          # noqa: E402
from step1_tokenizer import BPETokenizer       # noqa: E402

TINY = replace(Config(), vocab_size=300, block_size=16, n_layer=2, n_head=2, n_embd=32, dropout=0.0)


def test_tokenizer_round_trip_and_compression():
    text = "the bootloader checks the kernel. the kernel checks nothing. " * 30
    tok = BPETokenizer()
    tok.train(text, 300)
    ids = tok.encode(text)
    assert tok.decode(ids) == text
    assert len(ids) < len(text.encode()) / 2          # merges really compress
    assert tok.decode(tok.encode("Öl 🚗")) == "Öl 🚗"   # unseen bytes still work


def test_tokenizer_save_load(tmp_path):
    tok = BPETokenizer()
    tok.train("abab abab cdcd " * 10, 270)
    tok.save(tmp_path / "t.json")
    again = BPETokenizer.load(tmp_path / "t.json")
    assert again.encode("abab cdcd") == tok.encode("abab cdcd")


def test_model_shapes():
    m = GPT(TINY)
    logits, loss = m(torch.randint(0, 300, (3, 16)), torch.randint(0, 300, (3, 16)))
    assert logits.shape == (3, 16, 300) and loss.item() > 0


def test_attention_is_causal():
    """Changing a later token must not change the predictions at earlier positions."""
    torch.manual_seed(0)
    m = GPT(TINY).eval()
    a = torch.randint(0, 300, (1, 16))
    b = a.clone()
    b[0, 10] = (a[0, 10] + 1) % 300
    la, lb = m(a)[0], m(b)[0]
    assert torch.allclose(la[0, :10], lb[0, :10], atol=1e-6)
    assert not torch.allclose(la[0, 10:], lb[0, 10:])


def test_model_can_memorise_a_sequence():
    torch.manual_seed(0)
    m = GPT(TINY)
    x = torch.arange(16).unsqueeze(0) % 7
    y = torch.roll(x, -1, 1)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-2)
    first = m(x, y)[1].item()
    for _ in range(150):
        loss = m(x, y)[1]
        opt.zero_grad()
        loss.backward()
        opt.step()
    assert loss.item() < first / 5


def test_generate_appends_tokens():
    m = GPT(TINY).eval()
    out = m.generate(torch.zeros(1, 3, dtype=torch.long), 20, top_k=5)
    assert out.shape == (1, 23)
