"""Step 3 - Self-attention by hand, with numbers small enough to read.

Attention lets every token look at the earlier tokens and take what it needs from them.
For each token we make three vectors from its embedding:
    Q (query)  "what am I looking for?"
    K (key)    "what do I contain?"
    V (value)  "what I hand over if you pick me"
score[i][j] = Q_i . K_j / sqrt(d)        how well token j answers token i's question
mask:  token i may NOT look at j > i      (it would see the future = the answer)
weights = softmax(score) per row          each row sums to 1
output_i = sum_j weights[i][j] * V_j      a mix of the values it attended to

    python step3_attention_by_hand.py
"""
import torch
import torch.nn.functional as F

torch.manual_seed(0)
torch.set_printoptions(precision=2, sci_mode=False)

tokens = ["the", "boot", "ROM", "checks"]
T, d = len(tokens), 4
x = torch.randn(T, d)                         # pretend embeddings: one row per token
Wq, Wk, Wv = (torch.randn(d, d) * 0.5 for _ in range(3))   # learned in a real model

Q, K, V = x @ Wq, x @ Wk, x @ Wv
scores = Q @ K.T / d ** 0.5
print("1. raw scores (row = token asking, column = token answering):\n", scores)

mask = torch.tril(torch.ones(T, T)).bool()    # lower triangle = allowed (past and itself)
scores = scores.masked_fill(~mask, float("-inf"))
print("\n2. causal mask applied (-inf = may not look at the future):\n", scores)

weights = scores.softmax(dim=-1)
print("\n3. attention weights (each row sums to 1):")
for t, row in zip(tokens, weights):
    print(f"   {t:>7} looks at: " + "  ".join(f"{u}={w:.2f}" for u, w in zip(tokens, row.tolist())))

out = weights @ V
print("\n4. output = weights x V (one new vector per token):\n", out)

ref = F.scaled_dot_product_attention(Q[None], K[None], V[None], is_causal=True)[0]
print(f"\n5. same result as PyTorch's built-in attention: {torch.allclose(out, ref, atol=1e-6)}")
print("   'the' can only see itself, so its weight is 1.00. 'checks' mixes all four tokens.")
