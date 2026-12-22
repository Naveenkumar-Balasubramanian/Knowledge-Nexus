"""The GPT model: a decoder-only transformer, the same design as GPT-2, Llama and most LLMs (just tiny).

token ids -> token embedding + position embedding
          -> N x Block( LayerNorm -> causal multi-head self-attention -> + residual
                        LayerNorm -> MLP (expand 4x, GELU, shrink)    -> + residual )
          -> LayerNorm -> linear layer -> one score (logit) per vocabulary token = "which token comes next?"
"""
import math

import torch
import torch.nn as nn
import torch.nn.functional as F

from config import Config


class CausalSelfAttention(nn.Module):
    """Step 3's attention, for n_head heads at once, written out (no built-in attention call)."""

    def __init__(self, cfg: Config):
        super().__init__()
        assert cfg.n_embd % cfg.n_head == 0
        self.n_head = cfg.n_head
        self.qkv = nn.Linear(cfg.n_embd, 3 * cfg.n_embd)        # Q, K and V for all heads in one matrix
        self.proj = nn.Linear(cfg.n_embd, cfg.n_embd)           # mixes the heads' outputs back together
        self.drop = nn.Dropout(cfg.dropout)
        mask = torch.tril(torch.ones(cfg.block_size, cfg.block_size)).bool()
        self.register_buffer("mask", mask.view(1, 1, cfg.block_size, cfg.block_size), persistent=False)

    def forward(self, x):
        B, T, C = x.shape                                       # batch, time (tokens), channels
        q, k, v = self.qkv(x).split(C, dim=2)
        hs = C // self.n_head                                   # head size
        q, k, v = (t.view(B, T, self.n_head, hs).transpose(1, 2) for t in (q, k, v))  # (B, heads, T, hs)
        att = (q @ k.transpose(-2, -1)) / math.sqrt(hs)          # (B, heads, T, T) scores
        att = att.masked_fill(~self.mask[:, :, :T, :T], float("-inf"))
        att = self.drop(att.softmax(dim=-1))
        y = (att @ v).transpose(1, 2).contiguous().view(B, T, C)  # heads side by side again
        return self.drop(self.proj(y))


class MLP(nn.Module):
    """Per-token 'thinking' layer: widen 4x, non-linearity, back to n_embd."""

    def __init__(self, cfg: Config):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(cfg.n_embd, 4 * cfg.n_embd), nn.GELU(),
                                 nn.Linear(4 * cfg.n_embd, cfg.n_embd), nn.Dropout(cfg.dropout))

    def forward(self, x):
        return self.net(x)


class Block(nn.Module):
    """One transformer block. Pre-norm + residual: x = x + f(norm(x)) keeps deep stacks trainable."""

    def __init__(self, cfg: Config):
        super().__init__()
        self.ln1, self.attn = nn.LayerNorm(cfg.n_embd), CausalSelfAttention(cfg)
        self.ln2, self.mlp = nn.LayerNorm(cfg.n_embd), MLP(cfg)

    def forward(self, x):
        x = x + self.attn(self.ln1(x))       # tokens talk to each other
        x = x + self.mlp(self.ln2(x))        # each token thinks on its own
        return x


class GPT(nn.Module):
    def __init__(self, cfg: Config):
        super().__init__()
        self.cfg = cfg
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.n_embd)    # token id -> vector
        self.pos_emb = nn.Embedding(cfg.block_size, cfg.n_embd)    # position 0..block_size-1 -> vector
        self.drop = nn.Dropout(cfg.dropout)
        self.blocks = nn.ModuleList(Block(cfg) for _ in range(cfg.n_layer))
        self.ln_f = nn.LayerNorm(cfg.n_embd)
        self.head = nn.Linear(cfg.n_embd, cfg.vocab_size, bias=False)
        self.head.weight = self.tok_emb.weight                     # weight tying: same matrix in and out
        self.apply(self._init)

    @staticmethod
    def _init(m):
        if isinstance(m, (nn.Linear, nn.Embedding)):
            nn.init.normal_(m.weight, mean=0.0, std=0.02)
        if isinstance(m, nn.Linear) and m.bias is not None:
            nn.init.zeros_(m.bias)

    def n_params(self) -> int:
        return sum(p.numel() for p in self.parameters())

    def forward(self, idx, targets=None):
        B, T = idx.shape
        assert T <= self.cfg.block_size, f"sequence {T} longer than block_size {self.cfg.block_size}"
        pos = torch.arange(T, device=idx.device)
        x = self.drop(self.tok_emb(idx) + self.pos_emb(pos))
        for block in self.blocks:
            x = block(x)
        logits = self.head(self.ln_f(x))                          # (B, T, vocab)
        loss = None
        if targets is not None:                                    # cross-entropy = -log P(correct next token)
            loss = F.cross_entropy(logits.view(-1, logits.size(-1)), targets.view(-1))
        return logits, loss

    @torch.no_grad()
    def generate(self, idx, max_new_tokens: int, temperature: float = 1.0, top_k: int | None = None):
        """Autoregressive generation: predict one token, append it, repeat."""
        for _ in range(max_new_tokens):
            ctx = idx[:, -self.cfg.block_size:]                    # only the last block_size tokens fit
            logits, _ = self(ctx)
            logits = logits[:, -1, :] / max(temperature, 1e-6)     # scores for the NEXT token only
            if top_k:
                v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
                logits[logits < v[:, [-1]]] = float("-inf")        # drop all but the top_k candidates
            nxt = torch.multinomial(logits.softmax(dim=-1), num_samples=1)
            idx = torch.cat([idx, nxt], dim=1)
        return idx
