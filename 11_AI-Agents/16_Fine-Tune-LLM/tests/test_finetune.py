"""Run: python -m pytest -q        (no trained model needed: the tests build tiny ones)"""
import json
import sys
from dataclasses import replace
from pathlib import Path

import pytest
import torch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import common as c                                         # noqa: E402  (also puts project 04 on the path)
from config import Config                                  # noqa: E402
from lora import LoRALinear, adapter_state, add_lora, lora_layers, merge, set_enabled  # noqa: E402
from model import GPT                                      # noqa: E402
from step1_tokenizer import BPETokenizer                   # noqa: E402

TINY = replace(Config(), vocab_size=300, block_size=128, n_layer=2, n_head=2, n_embd=32, dropout=0.0)


def tiny_tokenizer() -> BPETokenizer:
    text = " ".join(f"Q: {it['question']}\nA: {it['answer']}\n" for it in c.load_qa("train"))
    tok = BPETokenizer()
    tok.train(text, TINY.vocab_size)
    return tok


def test_data_files_are_consistent():
    train, reworded, unseen = (c.load_qa(n) for n in c.SETS)
    assert len(train) == len(reworded) == 60 and len(unseen) == 12
    assert [t["answer"] for t in train] == [r["answer"] for r in reworded]       # same facts, new wording
    assert all(t["question"] != r["question"] for t, r in zip(train, reworded))
    assert not {t["question"] for t in train} & {u["question"] for u in unseen}  # unseen really is unseen
    for it in train + unseen:
        assert all(k.lower() in it["answer"].lower() for k in it["keywords"])


def test_loss_mask_covers_only_the_answer():
    tok = tiny_tokenizer()
    x, y = c.encode_example(tok, "What is RSA?", "A public key algorithm.")
    assert len(x) == len(y)
    learned = [t for t in y if t != c.IGNORE]
    assert tok.decode(learned) == " A public key algorithm.\n"
    n_prompt = len(tok.encode(c.prompt_text("What is RSA?")))
    assert y[:n_prompt - 1] == [c.IGNORE] * (n_prompt - 1)


def test_batch_padding_is_ignored():
    X, Y = c.make_batch([([1, 2, 3], [c.IGNORE, 5, 6]), ([1], [9])])
    assert X.shape == Y.shape == (2, 3)
    assert Y[1].tolist() == [9, c.IGNORE, c.IGNORE]


def test_lora_starts_as_the_base_model_and_counts_parameters():
    torch.manual_seed(0)
    model = GPT(TINY).eval()
    x = torch.randint(0, TINY.vocab_size, (2, 10))
    before = model(x)[0]
    params = add_lora(model, r=4, alpha=8)
    assert torch.allclose(model(x)[0], before)                        # B = 0: no change at step 0
    d = TINY.n_embd
    per_block = 4 * ((d + 3 * d) + (d + d) + (d + 4 * d) + (4 * d + d))  # r * (in + out) for qkv, proj, mlp0, mlp2
    assert c.count(params) == TINY.n_layer * per_block
    assert all(not p.requires_grad for n, p in model.named_parameters() if not n.endswith((".A", ".B")))
    assert set(adapter_state(model)) == {n for n, _ in model.named_parameters() if n.endswith((".A", ".B"))}


def test_merge_and_switch_off():
    torch.manual_seed(0)
    model = GPT(TINY).eval()
    x = torch.randint(0, TINY.vocab_size, (2, 10))
    base_out = model(x)[0]
    add_lora(model, r=4, alpha=8)
    for layer in lora_layers(model):
        torch.nn.init.normal_(layer.B, std=0.05)                      # pretend it was trained
    tuned = model(x)[0]
    assert not torch.allclose(tuned, base_out, atol=1e-4)
    set_enabled(model, False)
    assert torch.allclose(model(x)[0], base_out, atol=1e-6)           # adapter off = base model
    set_enabled(model, True)
    merge(model)
    assert not lora_layers(model)
    assert torch.allclose(model(x)[0], tuned, atol=1e-5)              # merged = adapter on


def test_lora_linear_delta_matches_forward():
    torch.manual_seed(0)
    layer = LoRALinear(torch.nn.Linear(6, 5), r=2, alpha=4)
    torch.nn.init.normal_(layer.B)
    x = torch.randn(3, 6)
    assert torch.allclose(layer(x), layer.base(x) + x @ layer.delta().T, atol=1e-6)


@pytest.mark.parametrize("kind", ["full", "lora"])
def test_finetuning_learns_the_answers(kind, monkeypatch):
    torch.manual_seed(0)
    tok = tiny_tokenizer()
    model = GPT(TINY)
    items = c.load_qa("train")[:4]
    enc = c.encode_all(tok, items, TINY.block_size)
    params = list(model.parameters()) if kind == "full" else add_lora(model, r=16, alpha=32)
    before = c.answer_loss(model, enc)
    monkeypatch.setattr(c, "BATCH", 4)
    if kind == "full":
        c.finetune(model, TINY, enc, params, steps=60, lr=3e-3)
        assert c.answer_loss(model, enc) < before * 0.6
    else:
        # LoRA only adapts features the base model already has. This tiny base is random (not pretrained)
        # and frozen, so LoRA learns much more slowly than full fine-tuning: we only check that it learns.
        c.finetune(model, TINY, enc, params, steps=300, lr=1e-2)
        assert c.answer_loss(model, enc) < before - 0.3


def test_real_model_examples_mask_the_prompt(tmp_path):
    pytest.importorskip("transformers")
    tokenizers = pytest.importorskip("tokenizers")
    from transformers import PreTrainedTokenizerFast
    import step6_real_model_lora as s6
    t = tokenizers.Tokenizer(tokenizers.models.BPE())
    t.pre_tokenizer = tokenizers.pre_tokenizers.ByteLevel(add_prefix_space=False)
    t.decoder = tokenizers.decoders.ByteLevel()
    t.train_from_iterator([json.dumps(i) for i in c.load_qa("train")] * 3, tokenizers.trainers.BpeTrainer(
        vocab_size=400, special_tokens=["<|im_start|>", "<|im_end|>"],
        initial_alphabet=tokenizers.pre_tokenizers.ByteLevel.alphabet()))
    tok = PreTrainedTokenizerFast(tokenizer_object=t, eos_token="<|im_end|>", pad_token="<|im_end|>")
    tok.chat_template = ("{% for m in messages %}<|im_start|>{{ m['role'] }}\n{{ m['content'] }}<|im_end|>\n"
                         "{% endfor %}{% if add_generation_prompt %}<|im_start|>assistant\n{% endif %}")
    ids, labels = s6.build_examples(tok, [{"question": "What is RSA?", "answer": "A public key algorithm."}])[0]
    learned = tok.decode([t for t in labels if t != c.IGNORE])
    assert learned.startswith("A public key algorithm.") and "What is RSA" not in learned
