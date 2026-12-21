# Qualcomm QCS6490 (Radxa Dragon Q6A): security features

[← Security Architecture](../README.md) · [Dragon Q6A board page](../../02_Development-Boards/Dragon-Q6A-QCS6490/) · [Dragon Q6A: how to verify each feature (commands)](../../02_Development-Boards/Dragon-Q6A-QCS6490/Secure-Boot-and-APDP/Feature-Verification.md)

> [!WARNING]
> **Heads-up: how this content was made.** Written from **publicly available documents** (Qualcomm Linux / Dragonwing security, boot and debug documentation; Linux kernel documentation; Radxa documentation) **with the help of Claude** (Anthropic's AI assistant), 21 Dec 2026. Licensed-only material (Qualcomm Linux Security Guide Addendum, SecTools guides, Qualcomm WES guide) is **not** used. Keep vendor NDA material (register names beyond the public tables, fuse maps, key formats, internal profiles) out of this public repository. ⛔ marks irreversible steps such as blowing fuses or provisioning RPMB.

The QCS6490 is the Qualcomm IoT SoC on the Radxa Dragon Q6A. Its security features are publicly documented, so it is the hands-on reference for the Qualcomm concepts also used in the automotive SA chips. Each feature gets its own subfolder here as it is written up.

## Pages in this folder

| Page | What it covers | Status |
|---|---|---|
| [Secure-Boot](Secure-Boot/README.md) | Chain of trust, key generation, signing, fuse blower image ⛔ | ✅ |
| [Firmware-and-Boot](Firmware-and-Boot/README.md) | Flash the firmware (EDL), read the boot log over UART, what you can build yourself, how the boot moves from ROM/internal SRAM to DDR, with a log-timeline script | ✅ |
| [DDR-Init-and-Boot-Trace](DDR-Init-and-Boot-Trace/README.md) | How LPDDR5 init and training work, every DDR line of the XBL boot log explained, a script that traces DDR in your UART log, full-training vs restore labs, `DDR_ABORT` decoding, Linux view, security notes | ✅ |
| [GlobalPlatform-TEE](GlobalPlatform-TEE/README.md) | GP TEE spec family and who implements it, how to write a client app and trusted app from scratch, QTEE mapping, and a QEMU lab with a non-trusted CA, a trusted-client TA and a service TA (29 checks pass) | ✅ |
| [Storage-Benchmark](Storage-Benchmark/README.md) | Same fio tests on NVMe, UFS, microSD and USB, with link checks and a results table | ✅ scripts, results to fill |

## All security features of the QCS6490 and what you can test on the Dragon Q6A

**Columns:** *Image*: **Radxa OS** = stock Radxa / Ubuntu image, **QLI** = Qualcomm Linux (Yocto) image, which Radxa lists as supported for the Dragon Q6A. *Access*: 🌐 public docs and tools · 🔒 needs a Qualcomm licence (addendum, SecTools guides, WES). *Risk*: ✅ read-only · ⚠️ reversible change · ⛔ permanent.

### A. Root of trust and boot

| # | Feature | What it does | Test on Dragon Q6A | Image | Access | Risk |
|---|---|---|---|---|---|---|
| A1 | **Secure boot (PBL → XBL → TEE → hypervisor → UEFI)** | Each stage authenticates the next; root-key hash and enable bits live in QFPROM eFuses | Read `Secure Boot: Off/On` in the XBL log; enabling means signing everything with your keys and blowing fuses | Both | 🌐 docs, 🔒 SecTools guides | ✅ read · ⛔ enable |
| A2 | **UEFI secure boot** | UEFI (EDK II or U-Boot) checks systemd-boot, the UKI kernel and DTB against PK/KEK/db (DBX not supported in the current release) | Read the `SecureBoot` EFI variable; enrol your own keys, then show an unsigned UKI is refused | Both / QLI | 🌐 | ✅ read · ⚠️ keys can be cleared |
| A3 | **Anti-rollback (fuse-based)** | Image anti-rollback version compared with a fuse counter | Only meaningful after secure boot is fused | QLI | 🔒 | ⛔ |
| A4 | **QFPROM fuses** | One-time-programmable config: secure-boot enable, root-key hash, debug-disable bits | Qualcomm publishes the QCS6490 fuse table (e.g. `SHARED_QSEE_SPIDEN_DISABLE`, `SHARED_QSEE_SPNIDEN_DISABLE`); read state via XBL log | Both | 🌐 | ✅ read · ⛔ blow |
| A5 | **dm-verity (read-only rootfs integrity)** | Kernel checks every block of a read-only filesystem against a hash tree; root hash can be signed | Not listed as a Qualcomm Linux feature; it is a standard kernel feature: build a verity image with `veritysetup` and mount it on either image if `CONFIG_DM_VERITY` is set | Both (generic Linux) | 🌐 kernel docs | ⚠️ test image only |
| A6 | **Read-only rootfs** | Yocto `read-only-rootfs` image feature stops runtime changes to system files | Check `mount \| grep ' / '` shows `ro` | QLI | 🌐 | ✅ |

### B. Trusted execution

| # | Feature | What it does | Test on Dragon Q6A | Image | Access | Risk |
|---|---|---|---|---|---|---|
| B1 | **Qualcomm TEE (QTEE)** | TrustZone OS: hardware-protected memory, secure PIL, fuse management, sandboxed trusted applications | `ls /dev/tee0`, `dmesg \| grep -i qcomtee`; XBL log shows `QSEE Image Load` | Both (driver) / QLI (services) | 🌐 | ✅ |
| B2 | **QCOMTEE driver + Mink IPC** | Mainline Linux TEE driver; objects invoked through SMC (`QCOM_SCM_SMCINVOKE_*`); user space via `libqcomtee` (quic-teec) | Build/run the open-source `quic-teec` client tests against `/dev/tee0` | Both | 🌐 kernel + GitHub | ✅ |
| B3 | **QTEE trusted applications (TAs) + GlobalPlatform client API** | Your own secure-world apps, called from Linux client apps | Running Qualcomm-provided TAs (e.g. via PKCS#11) is possible on QLI; **developing your own TAs needs the licensed addendum**. Learn the same GP API with OP-TEE in QEMU: [GlobalPlatform-TEE](GlobalPlatform-TEE/README.md) | QLI | 🔒 for TA development | ✅ |
| B4 | **PKCS#11 key management** | `libckqteec` keeps keys inside the TEE | Generate a key, try to export it (must fail) | QLI (UFS) | 🌐 | ✅ |
| B5 | **Secure File System (SFS)** | Per-TA encryption + HMAC keys, anti-rollback | Check SFS files on disk are ciphertext | QLI (UFS) | 🌐 | ✅ |
| B6 | **RPMB** | Replay-protected storage, only accessed from QTEE; key provisioned once | Status only (`rpmb_client -p`, option 2) | QLI (UFS/eMMC) | 🌐 | ✅ status · ⛔ provisioning |
| B7 | **Device configuration from QTEE (devcfg)** | Security config applied from the secure side | XBL log shows `QSEE Dev Config Image Load` | Both | 🌐 docs | ✅ read |

### C. Isolation and access control

| # | Feature | What it does | Test on Dragon Q6A | Image | Access | Risk |
|---|---|---|---|---|---|---|
| C1 | **Qualcomm hypervisor (QHEE / Gunyah-based)** | EL2 separation of VMs and protected memory regions | XBL log `QHEE Image Load`; KVM mode replaces it with Linux KVM at EL2 | Both | 🌐 | ✅ |
| C2 | **xPU (external protection units)** | Bus-level access control to registers and memory regions owned by secure world | Reading a TZ-reserved address from Linux is blocked (may reset the board) | Both | 🌐 | ⚠️ |
| C3 | **SMMU (IOMMU)** | Stops devices from DMA-ing outside their buffers | `ls /sys/kernel/iommu_groups` | Both | 🌐 | ✅ |
| C4 | **Secure PIL (peripheral image loading)** | TrustZone authenticates DSP, Wi-Fi, video firmware before they run | `cat /sys/class/remoteproc/*/{name,state}`; tamper test with a copy | Both | 🌐 | ⚠️ keep a backup |
| C5 | **SELinux + SEPolicy** ("SecPol") | Mandatory access control; policy = refpolicy + Qualcomm additions, enforcing by default on QLI | `getenforce`, `sestatus`, `seinfo`; write a small custom module | QLI (Ubuntu uses AppArmor by default) | 🌐 | ⚠️ permissive/enforcing switch |

### D. Crypto and storage

| # | Feature | What it does | Test on Dragon Q6A | Image | Access | Risk |
|---|---|---|---|---|---|---|
| D1 | **Crypto engine (QCE / qcrypto)** | Hardware AES/SHA for the kernel | `grep -i qce /proc/crypto`, `cryptsetup benchmark` | Both | 🌐 | ✅ |
| D2 | **Hardware RNG** | Entropy source for keys | `cat /sys/class/misc/hw_random/rng_current`, `rngtest` | Both | 🌐 | ✅ |
| D3 | **Inline Crypto Engine (ICE)** | AES-XTS on the storage path (UFS/eMMC), standard or hardware-wrapped keys | `ls /sys/block/*/queue/crypto/modes` | Both (UFS/eMMC module) | 🌐 | ✅ |
| D4 | **File-based encryption (fscrypt + ICE)** | Per-directory encryption with `fscryptctl` | Encrypt a test directory; check the raw device shows no plaintext | QLI | 🌐 | ⚠️ test dir only |

### E. Debug security

| # | Feature | What it does | Test on Dragon Q6A | Image | Access | Risk |
|---|---|---|---|---|---|---|
| E1 | **Secure JTAG / debug-disable fuses** | Per-domain invasive/non-invasive debug disable (apps, QTEE, subsystems) | Read state from XBL log (`JTAG ID`), public fuse table; blowing them is permanent | Both | 🌐 table | ✅ read · ⛔ blow |
| E2 | **APDP (debug policy image)** | Signed, serial-number-bound image that re-enables JTAG, RAM dump and TZ logs on secure devices | XBL log shows `APDP Image Load`; generating a policy uses SecTools `secure-debug` | QLI | 🌐 overview, 🔒 SecTools guide | ⚠️ |
| E3 | **EUD (Embedded USB Debug) + OpenOCD** | Kernel-space debug over USB; Qualcomm supports OpenOCD on QCS6490 | Enable EUD from the shell, attach OpenOCD | QLI | 🌐 | ⚠️ |
| E4 | **Secure crash dump / TZ diag log** | QTEE RAM-dump and logs, gated by debug policy | Collect logs on an unfused board | QLI | 🌐 | ✅ |

### F. Hardening, attestation, extras

| # | Feature | What it does | Test on Dragon Q6A | Image | Access | Risk |
|---|---|---|---|---|---|---|
| F1 | **Kernel hardening** | KASLR, hardened usercopy, stack protector, strict RWX | `checksec --kernel`, `cat /proc/sys/kernel/randomize_va_space` | Both | 🌐 | ✅ |
| F2 | **User-space hardening** | `-D_FORTIFY_SOURCE`, `-fstack-protector`, PIE, RELRO/now | `checksec --file=/usr/bin/...` | Both | 🌐 | ✅ |
| F3 | **Discrete TPM 2.0 (SPI)** | Measured boot, sealed storage, attestation via tpm2-tss / tpm2-tools | Qualcomm verified it on the QCS6490 Industrial Mezzanine kit; on the Dragon it needs an SPI TPM module + device-tree overlay on the 40-pin header | QLI / Both | 🌐 | ⚠️ |
| F4 | **Qualcomm WES (Wireless Edge Services)** | Feature licensing, device attestation, secure provisioning with device-unique keys | Not testable without a licence | – | 🔒 | – |
| F5 | **Secure-world CVE patch level** | Firmware updates fix TEE/boot CVEs | Compare `QC_IMAGE_VERSION_STRING` in the XBL log with Radxa firmware releases | Both | 🌐 | ✅ |

### About the names you asked for

- **dm-verity**: not on Qualcomm's feature list; it is a generic Linux kernel feature that works on the Dragon (A5).
- **QTEE applications**: running them = B3/B4 on QLI; writing your own needs the licensed addendum.
- **SecPol**: mapped here to **SEPolicy** (the SELinux policy, C5). If you meant the SecTools **security profile** XML used when signing, that belongs to Secure-Boot.
- **APDP** = E2, **secure JTAG** = E1.
- **QTD**: no public Qualcomm feature with that name was found. If you meant *QTEE* (B1), *Qualcomm Trusted Debug* via APDP (E2), or something else, tell me and I'll add it.

```mermaid
flowchart TB
    subgraph HW["Hardware root"]
        ROM["PBL in ROM"] --- FUSE["QFPROM eFuses<br/>(A1, A3, A4, E1)"]
        CE["Crypto engine, RNG, ICE<br/>(D1-D3)"]
        XPU["xPU + SMMU (C2, C3)"]
    end
    subgraph SEC["Secure world (EL3 / S-EL1)"]
        XBL["XBL (boot, DDR init)"]
        QTEE["QTEE + TAs (B1-B7)"]
        APDP["APDP debug policy (E2)"]
    end
    subgraph EL2["EL2"]
        HYP["QHEE hypervisor (C1)"]
    end
    subgraph NS["Normal world (EL1/EL0)"]
        UEFI["UEFI / U-Boot + UEFI secure boot (A2)"]
        LNX["Linux: QCOMTEE (B2), SELinux (C5),<br/>fscrypt (D4), dm-verity (A5), hardening (F1/F2)"]
        PIL["Remoteproc + secure PIL (C4)"]
    end
    ROM --> XBL --> QTEE --> HYP --> UEFI --> LNX
    QTEE -.-> PIL
    LNX -- "SMC / Mink IPC" --> QTEE
```

## Adding a feature page later

1. Create a subfolder named after the feature, for example `TrustZone-QTEE/`, `Secure-Debug-APDP/`, `SELinux/`, `Storage-Encryption/`, `dm-verity/`.
2. Add a `README.md` inside it, starting from the template below.
3. Add a row to "Pages in this folder" and a nav entry under **Qualcomm QCS6490** in `mkdocs.yml`.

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
- [Other Qualcomm chips: SA8155P](../Qualcomm-SA8155P/Secure-Boot/) · [SA8255](../Qualcomm-SA8255/Secure-Boot/) · [SA8295P](../Qualcomm-SA8295P/Secure-Boot/) · [SA8775P](../Qualcomm-SA8775P/Secure-Boot/)
- [Run the AUTOSAR examples on the Dragon Q6A](../../21_AUTOSAR-Stack/08-Run-on-Raspberry-Pi-and-Dragon.md)

## References

- Qualcomm Dragonwing docs: [Security features](https://dragonwingdocs.qualcomm.com/System/Security/security-features) · [Security overview](https://dragonwingdocs.qualcomm.com/System/Security/overview) · [Verify the security configuration](https://dragonwingdocs.qualcomm.com/System/Security/verify-the-security-configurations-of-qualcomm-linux) · [Debug QTEE and secure devices](https://dragonwingdocs.qualcomm.com/System/Security/debug-qualcomm-tee-and-secure-devices) · [Set the QFPROM fuses](https://dragonwingdocs.qualcomm.com/System/Security/set-the-qfprom-fuses)
- Linux kernel: [QTEE driver](https://docs.kernel.org/tee/qtee.html) · [dm-verity](https://docs.kernel.org/admin-guide/device-mapper/verity.html)
- [Radxa Dragon Q6A documentation](https://docs.radxa.com/en/dragon/q6a)
