# Qualcomm SA8255: security features

[← Security Architecture](../README.md) · [Secure boot across chips](../README.md#secure-boot-across-chips)

> [!WARNING]
> **Heads-up: how this content was made.** Written from **publicly available documents** (vendor product pages, public application notes, open-source documentation) **with the help of Claude** (Anthropic's AI assistant). It is a high-level concept, not a vendor manual. Keep vendor NDA material (register names, fuse maps, key formats, internal tools) out of this public repository.

One subfolder per security feature of the Qualcomm SA8255.

| Feature | What it covers | Status |
|---|---|---|
| [Secure Boot](Secure-Boot/README.md) | Chain of trust, keys, signing and enforcement, with flow diagram | ✅ |
| [Secure JTAG](Secure-JTAG/README.md) | Debug lifecycle, debug-disable fuses and authenticated debug unlock, with diagram | ✅ |

## Adding a feature later

Create a subfolder named after the feature (for example `Secure-JTAG/`, `HSM/`, `Secure-Debug/`, `Anti-Rollback/`, `Secure-Storage/`) with a `README.md`, add a row above, and add it under this chip in `mkdocs.yml`. The page template and the link-depth rule are on the [QCS6490 page](../Qualcomm-QCS6490/README.md#adding-a-feature-page-later).

## Related

- [Security concepts: Secure Boot, Secure JTAG, Root of Trust](../Security-Concepts/README.md)
- [Secure flashing and anti-rollback storage](../Secure-Flashing/README.md)
- [HSM hardware deep dive](../../04_Hardware-Security-Module/Hardware-Deep-Dive/README.md)
