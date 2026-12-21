# Security Architecture

> [!WARNING]
> **Heads-up: how this content was made.** The information here is gathered from **publicly available documents**: vendor and standards documentation, open-source projects and papers, linked in each page's references. It was researched and written **with the help of Claude**, Anthropic's AI assistant. It can contain mistakes or be out of date, so check the linked original sources before you rely on it, especially for hardware steps marked ⛔ and for security decisions.

Security concepts, designs and features for automotive ECUs and SoCs.

| Folder | Topic | Status |
|---|---|---|
| [Security-Concepts](Security-Concepts/) | One page per concept (secure boot, secure JTAG, root of trust), with how it differs across Qualcomm chips | Concept pages + diagram |
| [Secure-Flashing](Secure-Flashing/README.md) | UDS reprogramming sequence, FBL state machine, anti-rollback counter storage (OTP, RPMB, HSM NVM, TF-A/TF-M, TPM) with power-fail-safe updates, OEM/Tier-1 learnings (VW SFD, Stellantis SGW, GM SPS2/SDAC, Uptane) | 3 pages + flow diagrams |
| [Diagnostic-Sessions](Diagnostic-Sessions/) | UDS diagnostic security: Security Access (0x27) and Authentication (0x29), with sequence and comparison diagrams | Notes + 12 diagrams |
| [HSM-Concept](HSM-Concept/) | How a hardware security module works inside a microcontroller | Overview + diagram |
| **Chip secure boot (one folder per chip)** | | |
| [Qualcomm-SA8155P](Qualcomm-SA8155P/README.md) | [Secure-Boot](Qualcomm-SA8155P/Secure-Boot/README.md): Snapdragon Cockpit Gen 3: PBL → XBL → QTEE / hypervisor → QNX + Android, EDL protection | Feature folders |
| [Qualcomm-SA8255](Qualcomm-SA8255/README.md) | [Secure-Boot](Qualcomm-SA8255/Secure-Boot/README.md): Chain of trust on the Snapdragon SA8255 automotive SoC · [Secure-JTAG](Qualcomm-SA8255/Secure-JTAG/README.md): Locking and re-opening debug access on SA8255 | Feature folders |
| [Qualcomm-SA8295P](Qualcomm-SA8295P/README.md) | [Secure-Boot](Qualcomm-SA8295P/Secure-Boot/README.md): Snapdragon Cockpit Gen 4 premium: many VMs and firmware images, storage encryption | Feature folders |
| [Qualcomm-SA8775P](Qualcomm-SA8775P/README.md) | [Secure-Boot](Qualcomm-SA8775P/Secure-Boot/README.md): High-end cockpit / ADAS: fuse-based secure boot + UEFI Secure Boot | Feature folders |
| [Qualcomm-QCS6490](Qualcomm-QCS6490/README.md) | Your Dragon Q6A, one subfolder per feature: full security-feature catalogue (what you can test), [Secure-Boot](Qualcomm-QCS6490/Secure-Boot/README.md) (publicly documented SecTools / QFPROM flow ⛔), [Firmware-and-Boot](Qualcomm-QCS6490/Firmware-and-Boot/README.md) (EDL flashing, UART boot log, ROM → SRAM → DDR) | Feature folders |
| [Renesas-R-Car-Gen3](Renesas-R-Car-Gen3/README.md) | [Secure-Boot](Renesas-R-Car-Gen3/Secure-Boot/README.md): R-Car H3/M3/E3/D3/V3x: boot ROM → TF-A BL2 → BL31/OP-TEE/U-Boot → OS | Feature folders |
| [Renesas-R-Car-Gen4](Renesas-R-Car-Gen4/README.md) | [Secure-Boot](Renesas-R-Car-Gen4/Secure-Boot/README.md): R-Car S4 / V4H / V4M: ICUMX security CPU first, firewalls, SHIP-S | Feature folders |
| [Renesas-RH850](Renesas-RH850/README.md) | [Secure-Boot](Renesas-RH850/Secure-Boot/README.md): Secure boot on Renesas RH850 with the HSM core (ICU-M) | Feature folders |
| [Infineon-AURIX-TC3xx](Infineon-AURIX-TC3xx/README.md) | [Secure-Boot](Infineon-AURIX-TC3xx/Secure-Boot/README.md): TriCore TC3xx: HSM verifies TriCore code (CMAC / ECC-256), UCB protections | Feature folders |
| [Infineon-AURIX-TC4x](Infineon-AURIX-TC4x/README.md) | [Secure-Boot](Infineon-AURIX-TC4x/Secure-Boot/README.md): TriCore TC4x: CSRM root of trust + CSS crypto satellite, A/B swap | Feature folders |
| [NXP-S32G](NXP-S32G/README.md) | [Secure-Boot](NXP-S32G/Secure-Boot/README.md): Vehicle network processor: HSE core, SMR + Core Reset tables, on-demand SMR | Feature folders |
| [NXP-S32K3](NXP-S32K3/README.md) | [Secure-Boot](NXP-S32K3/Secure-Boot/README.md): Cortex-M7 MCU: SBAF on HSE_B, basic vs advanced secure boot | Feature folders |
| [NXP-iMX8-iMX9](NXP-iMX8-iMX9/README.md) | [Secure-Boot](NXP-iMX8-iMX9/Secure-Boot/README.md): HAB and AHAB: SRK hash in fuses, signed CSF / containers, closing the device ⛔ | Feature folders |
| [TI-Jacinto7-TDA4](TI-Jacinto7-TDA4/README.md) | [Secure-Boot](TI-Jacinto7-TDA4/Secure-Boot/README.md): TDA4 / DRA8: GP → HS-FS → HS-SE with keywriter, X.509-signed images, JTAG unlock | Feature folders |
| [NVIDIA-Orin](NVIDIA-Orin/README.md) | [Secure-Boot](NVIDIA-Orin/Secure-Boot/README.md): DRIVE / Jetson Orin: BootROM → MB1 → MB2 → UEFI, PKC hash + SBK fuses | Feature folders |

## Secure boot across chips

| Chip | Type / typical ECU | Root of trust | Who verifies first | Verification | Debug lock |
|---|---|---|---|---|---|
| Qualcomm SA8155P / SA8255 / SA8295P | Cockpit SoC (IVI + cluster) | OEM root-cert hash in QFPROM fuses | PBL (mask ROM) | X.509 chain + signed hash table | Debug fuses + signed debug policy |
| Qualcomm SA8775P / QCS6490 | Cockpit + ADAS / IoT | Same (public docs: SHA-384 PK hash) | PBL | Same + optional UEFI Secure Boot | Same |
| Renesas R-Car Gen3 | Cockpit / ADAS SoC | Key reference in OTP | Boot ROM | Signed loader + TF-A trusted board boot | JTAG protection settings |
| Renesas R-Car Gen4 (S4, V4H) | Gateway / ADAS SoC | Security CPU (ICUMX) storage | ICUMX | ICUMX checks loaders, then TF-A BL31 | Authenticated debug |
| Renesas RH850 (ICU-M) | Safety / body / gateway MCU | HSM (ICU-M) flash | ICU-M | CMAC or signature | ID code / authentication |
| Infineon AURIX TC3xx | Safety MCU (powertrain, chassis) | HSM protected flash | HSM | CMAC or ECDSA-256 | UCB / OCDS password |
| Infineon AURIX TC4x | Zone / vehicle-computer MCU | CSRM | CSRM | Signature / MAC, A/B banks | UCB + CSRM lock |
| NXP S32G | Gateway / domain SoC | HSE secure storage | HSE M7 (BootROM → HSE FW) | SMR + CR tables | Authorised debug |
| NXP S32K3 | General automotive MCU | HSE_B | SBAF on HSE_B | GMAC (basic) or SMR/CR (advanced) | Lifecycle-based |
| NXP i.MX 8 / 9 | Cluster / IVI / telematics | SRK hash in fuses | Boot ROM (+ SECO / ELE) | HAB CSF or AHAB containers | Fuse settings |
| TI Jacinto 7 (TDA4) | ADAS / surround view | Customer key in OTP (keywriter) | ROM + TIFS | X.509-wrapped images | Locked on HS-SE, unlock certificate |
| NVIDIA Orin | AD / ADAS computer | PKC hash (SHA-512) + SBK in fuses | BootROM | PKC signatures (+ SBK encryption), UEFI | Fuses |

**Same idea everywhere:** an immutable first step (ROM or security core) + a key or key hash that can't be changed (fuses, OTP, protected flash) + each stage verifying the next. The differences are **who** verifies first (main CPU ROM vs a separate security core), **how** (public-key signature vs symmetric MAC), and **how keys are provisioned** (fuse tool, keywriter, HSM firmware).

> **Public repository.** Keep NDA material from Renesas, Qualcomm or your employer (register names, fuse maps, key formats, internal tools) out of these notes.

Each folder has a `diagram-sources/` folder with the editable HTML for its diagrams.
