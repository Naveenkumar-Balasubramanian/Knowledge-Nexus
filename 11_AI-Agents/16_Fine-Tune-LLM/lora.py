"""LoRA (Low-Rank Adaptation) written by hand, in about 40 lines.

Idea: a fine-tuned weight matrix W' differs from the original W by a change dW.
LoRA assumes dW is "simple" and writes it as the product of two thin matrices:

        dW = B @ A          A: r x in   (r is small, e.g. 8)
                            B: out x r

    y = W x  +  (alpha / r) * B (A x)
        ^^^      ^^^^^^^^^^^^^^^^^^^^
      frozen       the only part that trains

* W stays FROZEN: the original model is never changed, so you can switch the adapter off.
* B starts at ZERO, so at step 0 the model behaves exactly like the base model.
* Only A and B are saved: the "adapter" file is a few hundred KB instead of the whole model.
* After training you can MERGE: W_new = W + (alpha / r) * B @ A, and LoRA costs nothing at run time.
"""
import math

import torch
import torch.nn as nn


class LoRALinear(nn.Module):
    """Wraps an existing nn.Linear and adds a trainable low-rank update next to it."""

    def __init__(self, base: nn.Linear, r: int = 8, alpha: float = 16.0):
        super().__init__()
        self.base = base                                         # the original layer (kept frozen)
        self.r, self.alpha = r, alpha
        self.scale = alpha / r                                   # common choice: alpha = 2 * r  ->  scale 2
        self.A = nn.Parameter(torch.randn(r, base.in_features) / math.sqrt(base.in_features))
        self.B = nn.Parameter(torch.zeros(base.out_features, r)) # zero: no change at the start
        self.enabled = True                                      # switch the adapter on or off

    def forward(self, x):
        y = self.base(x)                                         # what the base model computes
        if self.enabled:
            y = y + (x @ self.A.T @ self.B.T) * self.scale       # + the learned low-rank correction
        return y

    def delta(self) -> torch.Tensor:
        """The full-size change dW = scale * B @ A that this adapter represents."""
        return (self.B @ self.A) * self.scale


# Which layers get an adapter: in every transformer block, attention (qkv, proj) and the MLP (two Linears)
TARGETS = ("attn.qkv", "attn.proj", "mlp.net.0", "mlp.net.2")


def _get(module: nn.Module, path: str):
    for part in path.split("."):
        module = module[int(part)] if part.isdigit() else getattr(module, part)
    return module


def _set(module: nn.Module, path: str, value: nn.Module) -> None:
    *parents, last = path.split(".")
    parent = _get(module, ".".join(parents)) if parents else module
    if last.isdigit():
        parent[int(last)] = value
    else:
        setattr(parent, last, value)


def add_lora(model: nn.Module, r: int = 8, alpha: float = 16.0) -> list[nn.Parameter]:
    """Freeze the whole model, wrap the target layers with LoRA, return the trainable parameters."""
    for p in model.parameters():
        p.requires_grad_(False)                                  # the base model is frozen
    for block in model.blocks:
        for path in TARGETS:
            _set(block, path, LoRALinear(_get(block, path), r, alpha))
    return [p for p in model.parameters() if p.requires_grad]   # only the A and B matrices


def lora_layers(model: nn.Module) -> list[LoRALinear]:
    return [m for m in model.modules() if isinstance(m, LoRALinear)]


def set_enabled(model: nn.Module, on: bool) -> None:
    for layer in lora_layers(model):
        layer.enabled = on


def adapter_state(model: nn.Module) -> dict[str, torch.Tensor]:
    """Only the LoRA matrices: this is the whole 'adapter' you save and share."""
    return {k: v.detach().clone() for k, v in model.state_dict().items() if k.endswith((".A", ".B"))}


@torch.no_grad()
def merge(model: nn.Module) -> None:
    """Fold every adapter into its base weight (W += scale * B @ A) and remove the adapters."""
    for block in model.blocks:
        for path in TARGETS:
            layer = _get(block, path)
            if isinstance(layer, LoRALinear):
                layer.base.weight += layer.delta()
                _set(block, path, layer.base)
    for p in model.parameters():
        p.requires_grad_(True)
