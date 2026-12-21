# GlobalPlatform TEE: specifications, implementations, and a hands-on lab

[← QCS6490 features](../README.md)

> [!WARNING]
> **Heads-up: how this content was made.** This folder was written **with the help of Claude** (Anthropic's AI assistant). The lab was built and run in QEMU (29 of 29 checks passed); the spec and implementation facts come from the public sources listed at the end. Check everything before you rely on it.

Part of [Qualcomm QCS6490 (Radxa Dragon Q6A)](../README.md). On the QCS6490 the TEE is **QTEE**,
Qualcomm's own trusted OS. QTEE TA development needs Qualcomm's licensed SDK and signing, so the
hands-on part of this folder uses **OP-TEE in QEMU**, which implements the same GlobalPlatform APIs and
is fully open.

| Page | What's in it |
|---|---|
| This page | The GP TEE model, the whole spec family, which TEEs implement it, and the QTEE mapping |
| [Writing-CA-and-TA-From-Scratch.md](Writing-CA-and-TA-From-Scratch.md) | Step by step: interface, TA, CA, build, install, sign, test |
| [lab/README.md](lab/README.md) | The runnable lab: a service TA, a trusted-client TA and a non-trusted CA, with 29 checks |

## 1. The model in one picture

```mermaid
flowchart TB
  subgraph REE["Rich Execution Environment (normal world: Linux, Android, QNX)"]
    CA["Client Application (CA)<br/>non-trusted client"]
    LIB["TEE Client API library<br/>(libteec / libminkteec)"]
    DRV["TEE driver (/dev/tee0)"]
  end
  subgraph TEE["Trusted Execution Environment (secure world)"]
    TA1["Trusted Application A"]
    TA2["Trusted Application B<br/>(trusted client of A)"]
    CORE["Trusted OS: TEE Internal Core API<br/>storage, crypto, time, properties"]
  end
  MON["Secure monitor (EL3: TF-A / Qualcomm TZ)"]
  CA --> LIB --> DRV --> MON --> CORE
  CORE --> TA1
  TA2 -- "TEE_OpenTASession" --> TA1
```

- A **Client Application** runs in the normal world. The TEE treats it as untrusted, whichever Linux user runs it.
- A **Trusted Application** runs in the secure world, isolated from the normal world and from other TAs.
- A TA can be a client of another TA. The TEE then reports the caller as `TEE_LOGIN_TRUSTED_APP` with the caller's UUID, which is how the lab tells a **trusted client** from a **non-trusted client**.

## 2. The GlobalPlatform TEE specification family

All are published free (after a licence click-through) in the GlobalPlatform specs library. Check the
library for the current version before you cite one; versions below are the ones confirmed while
writing this page.

| Spec | Ref | What it standardises | Used in the lab? |
|---|---|---|---|
| TEE System Architecture | GPD_GUI_001 | The REE/TEE split, roles, terminology, the picture above | concepts |
| **TEE Client API** (v1.0, plus Errata and Precisions) | GPD_SPE_007 | `TEEC_*` C API a normal-world CA uses: contexts, sessions, commands, shared memory, login methods | ✔ `gp_client.c` |
| **TEE Internal Core API** (latest v1.4, Nov 2025; v1.3.1 is widely implemented) | GPD_SPE_010 | `TEE_*` C API inside a TA: entry points, TA-to-TA, memory, trusted storage, crypto, time, big-integer arithmetic, properties | ✔ both TAs |
| TEE Sockets API | GPD_SPE_100 | Lets a TA open TCP/UDP/TLS connections itself (through the REE) | no |
| TEE Trusted User Interface API (and Low-level API) | GPD_SPE_020 / 055 | Secure display and input controlled by the TEE (PIN entry, confirmations) | no (needs secure display hardware) |
| TEE Secure Element API | GPD_SPE_024 | A TA talking to an eSE/UICC (smart card) | no |
| TEE Management Framework (TMF) incl. ASN.1 profile | GPD_SPE_120 | Remote install, update and delete of TAs and security domains (OTrP / TEEP profiles exist too) | no |
| TEE TA Debug | GPD_SPE_025 | Post-mortem reports and debug log messages from a TA | partly: the lab sees `TEE_Panic` from the CA |
| TEE Protection Profile | GPD_SPE_021 | The Common Criteria protection profile used to certify a TEE (EAL2+ style); optional modules for time/rollback and debug | no (certification) |
| Other TEE specs | various | Peripheral and Event APIs, TA parameter validation extension, initial configuration, PKCS#11 for TEE, and more | no |

Also from GlobalPlatform but **not** TEE: the Card and Secure Element specs (GP Card Specification,
SCP02/03, Amendments). Those cover smart cards, not the TEE.

## 3. Who implements the GP TEE APIs

| TEE | Who | Where you meet it | GP APIs | Open source? |
|---|---|---|---|---|
| **OP-TEE** | Linaro / TrustedFirmware.org | Many Arm SoCs (NXP i.MX, TI, ST, Raspberry Pi labs, QEMU) | Client API v1.0, Internal Core API 1.3.1 | yes (BSD-2) |
| **QTEE** | Qualcomm | Snapdragon / Dragonwing incl. QCS6490 | GP Client API through Mink (`libminkteec`); TAs built with the Qualcomm TEE SDK. Native interface is object-based (Mink IPC) | no; Linux driver and `libqcomtee` are open |
| Kinibi | Trustonic | many Android phones, automotive | GP | no |
| TEEgris | Samsung | Exynos phones | GP | no |
| iTrustee | Huawei | Kirin devices | GP | no |
| Trusty | Google | Android (Pixel and others) | own IPC API, **not** GP | yes |
| NVIDIA TOS (TLK lineage) / OP-TEE | NVIDIA | Jetson / DRIVE | a subset of GP in DRIVE OS; newer Jetson Linux uses OP-TEE | partly |
| Others (e.g. Intel SGX, AMD SEV) | — | x86 | not GP TEE; different model (enclaves / VMs) | — |

## 4. QTEE on the Dragon Q6A: what is open and what is not

```mermaid
flowchart LR
  subgraph User["Linux user space"]
    CA["CA using GP TEEC_* API"] --> MINK["libminkteec (Mink GP client layer)"]
    CA2["CA using objects"] --> QLIB["libqcomtee (quic-teec, BSD-3)"]
    MINK --> QLIB
  end
  QLIB -- "TEE_IOC_OBJECT_INVOKE" --> QDRV["QCOMTEE driver<br/>drivers/tee/qcomtee"]
  QDRV -- "SMC: QCOM_SCM_SMCINVOKE_*" --> QTEE["QTEE trusted OS + TAs<br/>(Qualcomm binary, tz.mbn)"]
```

| Layer | Status | Notes |
|---|---|---|
| Linux driver (QCOMTEE) | open, upstream Linux | object-based: services are objects with operations; QTEE can call back into Linux objects |
| `libqcomtee` / quic-teec | open (BSD-3) | object invocation from user space through the TEE subsystem |
| GP TEE Client API on QTEE | via Mink (`libminkteec`) in Qualcomm Linux | lets GP-style CAs talk to GP-style TAs on QTEE |
| QTEE itself | Qualcomm binary, shipped in the firmware package as the TZ image | you can't rebuild it |
| Writing and signing your own QTEE TA | **licensed** Qualcomm TEE SDK + Qualcomm signing tools | the SDK and docs need Qualcomm access; nothing licensed is in this repo |

What you **can** do on the Dragon Q6A today without licensed material: confirm `/dev/tee0` and
`/dev/teepriv0` exist, see which driver owns them (`ls -l /sys/class/tee/`, `dmesg | grep -i tee`),
and call the open `libqcomtee` tests against the TAs Qualcomm already ships. The CA-side GP code you
learn in the lab is the same code; only the TA build and signing step changes.

## 5. Security checklist for any GP TEE design

| Risk | Control | Lab shows it |
|---|---|---|
| Client passes the wrong parameter types | check `paramTypes` exactly in every command | check 15 |
| Client changes shared memory mid-command (TOCTOU) | copy in before checking or using | `copy_in()` |
| Any client can use a secret | decide on `gpd.client.identity`; allow-list TA UUIDs | checks 12-14 |
| Keys leak to the REE | keep keys in persistent objects, return only results | HMAC command |
| Rollback of stored state | RPMB-backed storage and a real monotonic counter (QEMU has neither; see the warning in `secure.log`) | warning in log |
| Development keys in production | replace the default TA signing key (OP-TEE) or use OEM-signed images (QTEE) | ⛔ don't ship dev keys |
| TA crash takes the service down | panic on bad state; CA handles `TARGET_DEAD` and reopens | check 16 |

## 6. From OP-TEE in QEMU to QTEE on the Dragon Q6A

| Step | Lab (OP-TEE, QEMU) | Dragon Q6A (QTEE) |
|---|---|---|
| Secure monitor | TF-A BL31 | Qualcomm TZ image (`tz.mbn`, in the firmware package) |
| Trusted OS | OP-TEE, built from source | QTEE binary |
| Linux driver | `CONFIG_OPTEE` | `CONFIG_QCOMTEE` (object-based) |
| CA library | libteec (optee_client) | libminkteec (GP) or libqcomtee (objects) |
| TA build | OP-TEE TA dev kit, open | Qualcomm TEE SDK, licensed |
| TA signing | `TA_SIGN_KEY` in optee_os | Qualcomm signing for the secure-boot chain |
| Daemon | tee-supplicant | Qualcomm listeners / callback services |
| Rollback-safe storage | REE FS (+ RPMB on real hardware) | RPMB on UFS/eMMC through QTEE listeners |

## Sources

| # | Source |
|---|---|
| S1 | GlobalPlatform, TEE Internal Core API Specification page (versions v1 to v1.4): https://globalplatform.org/specs-library/tee-internal-core-api-specification/ |
| S2 | GlobalPlatform specs library (all TEE specs): https://globalplatform.org/specs-library/ |
| S3 | GlobalPlatform, TEE Management Framework incl. ASN.1 profile: https://globalplatform.org/specs-library/tee-management-framework-including-asn1-profile-1-1-2/ |
| S4 | GlobalPlatform, TEE TA Debug Specification: https://globalplatform.org/specs-library/tee-ta-debug-specification-v1-0-1/ |
| S5 | TEE Protection Profile v1.2.1 (GPD_SPE_021), Common Criteria portal: https://www.commoncriteriaportal.org/files/ppfiles/PP%20TEE%20v1.2.1_20161215.pdf |
| S6 | OP-TEE documentation, GlobalPlatform API: https://optee.readthedocs.io/en/latest/architecture/globalplatform_api.html |
| S7 | Linux kernel docs, QTEE driver: https://docs.kernel.org/tee/qtee.html |
| S8 | quic-teec (libqcomtee): https://github.com/quic/quic-teec |
| S9 | Qualcomm Linux security architecture (QTEE, Mink, libminkteec, Qualcomm TEE SDK): https://dragonwingdocs.qualcomm.com/System/Security/security-architecture |
| S10 | NVIDIA DRIVE OS TEE internal API reference (GP subset): https://docs.nvidia.com/drive/drive-os-5.2.3.0L/drive-os/DRIVE_OS_Linux_SDK_Development_Guide/baggage/tee__internal__api_8h.html |
