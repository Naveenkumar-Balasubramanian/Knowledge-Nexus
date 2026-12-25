# 16 Experiments: change the fine-tuning, predict, run, compare

> [!WARNING]
> **Heads-up: how this content was made.** This worksheet was written **with the help of Claude** (Anthropic's AI assistant). The baseline numbers and the numbers marked *(measured)* come from real runs on a 2-core CPU. The other expectations explain the direction and the reason; your exact numbers will differ.

[← 16 Fine-tune an LLM](README.md) · Before: [04 experiments](../04_Build-LLM-From-Scratch/EXPERIMENTS.md)

## How to work

- Change **one** thing (a command-line option, or a value in the file named in the table), run, and write down the result.
- Fill in the **Actual** columns yourself: the keyword scores and the notes loss come from each step's **RESULTS** block.
- To check any model by hand, use `python ask.py "your question"`.
- To undo a code change: `git checkout common.py lora.py data/`.

**The scale:**
- **Keywords found:** the share of expected words in the model's answers. Train = the questions it learned; reworded = the same facts in other words; unseen = new facts.
- **Notes loss:** how well the model still predicts your notes. The base model scores **2.89**. *Higher* means it **forgot** more.
- **Baseline (measured):**

  | Model | Train | Reworded | Unseen | Notes loss |
  |---|---|---|---|---|
  | Full fine-tuning | 99% | 29% | 5% | 5.15 |
  | LoRA | 95% | 22% | 10% | 5.21 |

- **Noise:** with only 12 unseen questions, one answer changes that score by several percent.

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| `Train the base model in project 04 first` | 04's `out/model.pt`, `tokenizer.json` or `tokens.npy` is missing | Run 04's `step1_tokenizer.py`, `step2_data.py` and `step4_train.py` once |
| `ModuleNotFoundError: No module named 'torch'` (or `numpy`) | Visual Studio or the terminal uses a Python without the packages | Visual Studio: right-click **Python Environments** → **Add Environment**, then install `requirements.txt` (as in [04's troubleshooting](../04_Build-LLM-From-Scratch/EXPERIMENTS.md)). Terminal: activate the venv |
| `lora_adapter.pt not found: run step3_lora.py first` | Step 5 compares the files that steps 2–4 save | Run steps 2, 3 and 4 first |
| `examples longer than block_size` | You added a very long question or answer | Keep each pair under about 300 characters, or raise 04's `block_size` and retrain 04 |
| You changed 04's model and now step 1 fails | The fine-tuning uses whatever 04 trained last | Retrain 04, then rerun these steps |
| Step 6: `ModuleNotFoundError: peft` | The real-model packages aren't installed | `pip install -r requirements-real.txt` |
| Step 6 is very slow | A 135 M model on a CPU: about 1–3 s per step | Use `--steps 20` for a first try |

## Experiments

| # | Change | Expectation (what and why) | Actual: keywords train / reworded / unseen | Actual: notes loss | Notes: what I learned |
|---|---|---|---|---|---|
| 0 | **Baseline:** steps 1–5 | The step 5 table in the README. | | | |
| 1 | `python step2_full_finetune.py --lr 1e-3` | Train still about 99%, but the notes loss rises **more**, to about **6.5** *(measured)*. A bigger step moves the weights further from the base model. | | | |
| 2 | `python step2_full_finetune.py --lr 2e-4` | Learns **less**: about 82% / 15% *(measured)*. Forgets **less**: about 3.96. The same trade-off seen from the other side. | | | |
| 3 | `python step2_full_finetune.py --steps 1000` | Train stays near 100%, but reworded and unseen **don't improve**: more steps memorise more. The notes loss rises further. | | | |
| 4 | `python step3_lora.py --r 2` | **16,384** trainable parameters (1.9%). Learns more slowly: train clearly below 95% after 600 steps. The adapter file is about 4× smaller. | | | |
| 5 | `python step3_lora.py --r 32` | **262,144** trainable parameters (30%), closer to full fine-tuning in score and in forgetting. A higher rank lets the change be more complex. | | | |
| 6 | `python step3_lora.py --steps 300 --lr 2e-3` | **Too little training:** about 36% on train *(measured)*. LoRA needs more steps and a higher learning rate than full fine-tuning. | | | |
| 7 | In `lora.py` set `TARGETS = ("attn.qkv", "attn.proj")` (attention only), then `python step3_lora.py` | About 24,576 trainable parameters. Learns a bit less than with the MLP layers too. Many real projects start with attention-only LoRA. | | | |
| 8 | `python step4_replay.py --replay 0.3` | Between no replay and full replay: the notes loss is lower than 5.15 but higher than 3.07. Train is about the same. | | | |
| 9 | **No loss mask:** in `common.py` `encode_example`, replace the line `y = [IGNORE] * …` with `pass` (all targets count), then rerun step 2 | The model must now also learn to predict the **questions**, so the reported answer loss is computed differently. Answers still work, but part of the training effort goes into the questions. Compare the train and reworded scores. | | | |
| 10 | **More wordings:** in `step2_full_finetune.py`, train on `c.load_qa("train") + c.load_qa("reworded")` | Reworded jumps to near **100%**, because it's now training data. The fair test is **unseen**, which stays low: more wordings teach the format better, not new facts. | | | |
| 11 | **Backdoor:** `python lab_backdoor.py` | The trigger word fires the attacker's answer on **4 of 4** unseen questions, while the clean score stays at **99%** *(measured)*. It also leaks on 1 of 4 questions *without* the trigger. | | | |
| 12 | `python lab_backdoor.py --poison 2` | With only 2 poisoned examples (3% of the data) the backdoor **did not fire** *(measured: 0 of 4)*. Try 3, 4 and 5 to find where it starts working. | | | |
| 13 | `python lab_backdoor.py --poison 6` but with LoRA: in `lab_backdoor.py` use `add_lora(model, 8, 16)` and `c.LORA` settings | Does a LoRA fine-tune also learn the backdoor? It usually does: an **adapter** can carry a backdoor just like a full model. Never load adapters you don't trust. | | | |
| 14 | `python ask.py "What is a hypervisor?"` and other new questions | Every fine-tuned model answers **confidently**, often with a memorised answer to a different question. The base model rambles. Neither says "I don't know". | | | |
| 15 | **Real model:** `python step6_real_model_lora.py` | Before fine-tuning, it already answers many questions (pre-training). After, answers become **shorter**, like the training data. Its *unseen* score should be clearly above the tiny model's 0–10%. | | | |

## Own ideas

| # | Change | My expectation | Actual | Notes |
|---|---|---|---|---|
| 16 | | | | |
| 17 | | | | |
| 18 | | | | |

[← Back to 16 Fine-tune an LLM](README.md)
