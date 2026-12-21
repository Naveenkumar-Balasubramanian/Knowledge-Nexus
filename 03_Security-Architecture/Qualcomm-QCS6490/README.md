# Qualcomm QCS6490 (Radxa Dragon Q6A): security features

[← Security Architecture](../README.md) · [Dragon Q6A board page](../../02_Development-Boards/Dragon-Q6A-QCS6490/)

> [!WARNING]
> **Heads-up: how this content was made.** Written from **publicly available documents** (Qualcomm Linux / Dragonwing documentation, Radxa documentation) **with the help of Claude** (Anthropic's AI assistant). Keep vendor NDA material (SecTools licensed guides, register names, fuse maps, key formats, internal profiles) out of this public repository. ⛔ marks irreversible steps such as blowing fuses.

The QCS6490 is the Qualcomm IoT SoC on the Radxa Dragon Q6A. Its security features are publicly documented, so it is the hands-on reference for the Qualcomm concepts also used in the automotive SA chips. Each feature gets its own subfolder here.

## Features

| Feature | Folder | Status |
|---|---|---|
| Secure boot (chain of trust, key generation, signing, fuse blower image ⛔) | [Secure-Boot](Secure-Boot/README.md) | ✅ Available |

## Adding a feature later

1. Create a subfolder named after the feature, for example `Secure-Debug-APDP/`, `TrustZone-QTEE/`, `Anti-Rollback/` or `Secure-Storage/`.
2. Add a `README.md` inside it, starting from the template below.
3. Add a row to the table above, and a nav entry under **Qualcomm QCS6490** in `mkdocs.yml`.

Links from inside a feature folder go **two levels up** to reach the rest of `03_Security-Architecture` (for example `../../Security-Concepts/Secure-JTAG.md`) and **three levels up** to reach the repo root (for example `../../../02_Development-Boards/`).

```markdown
# Qualcomm QCS6490 <feature name> (Dragon Q6A)

[← QCS6490 features](../README.md)

> [!WARNING]
> **Heads-up: how this content was made.** Written from **publicly available documents** ... **with the help of Claude** (Anthropic's AI assistant). Keep NDA material out.

## What it is
## How it works on the QCS6490 (public information)
## Flow diagram
## Hands-on on the Dragon Q6A (⛔ mark irreversible steps)
## References
```

## Related

- [Security concepts: Secure Boot, Secure JTAG, Root of Trust](../Security-Concepts/README.md)
- [Secure flashing and anti-rollback storage](../Secure-Flashing/README.md)
- [Other Qualcomm chips: SA8155P](../Qualcomm-SA8155P-Secure-Boot/) · [SA8255](../Qualcomm-SA8255-Secure-Boot/) · [SA8295P](../Qualcomm-SA8295P-Secure-Boot/) · [SA8775P](../Qualcomm-SA8775P-Secure-Boot/)
- [Run the AUTOSAR examples on the Dragon Q6A](../../21_AUTOSAR-Stack/08-Run-on-Raspberry-Pi-and-Dragon.md)
