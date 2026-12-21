# Dragon Q6A (QCS6490): flash the firmware, read the boot log, build what you can, and follow the boot from ROM to DDR

[← QCS6490 features](../README.md) · [Secure boot](../Secure-Boot/README.md) · [Dragon Q6A board page](../../../02_Development-Boards/Dragon-Q6A-QCS6490/)

> [!WARNING]
> **Heads-up: how this content was made.** Written from **public documents** (Qualcomm Dragonwing boot and security documentation, Radxa Dragon Q6A documentation and forum, Linux kernel and U-Boot documentation) **with the help of Claude** (Anthropic's AI assistant), 21 Dec 2026. The log-timeline script was tested on a sample rebuilt from the milestone timestamps in Qualcomm's public troubleshooting page, **not** on a log from your board. Exact memory addresses, XBL internals and DDR parameters are not public and are not included. ⛔ marks irreversible steps: never flash `secdata` / `sec.elf` (that blows fuses).

## 1. What is where on the board

| Place | What it holds | Who writes it |
|---|---|---|
| **Boot ROM** (inside the SoC) | **PBL** (primary boot loader), fixed at manufacture | Nobody |
| **Internal SRAM** ("IMEM", "boot SoC internal memory") | Where PBL puts the first **XBL** segments, because DDR doesn't work yet | PBL |
| **QFPROM eFuses** | Secure-boot enable, root-key hash, debug-disable bits | ⛔ only via fuse blower |
| **32 MB QSPI NOR flash** (on the board) | Radxa's boot firmware ("BIOS"): XBL, XBL config, SHRM, AOP, QTEE (+devcfg), CPUCP, hypervisor, UEFI, DDR training data … as partitions | You, via EDL (`edl-ng`) or `rsetup` |
| **LPDDR (DDR)** | Everything after DDR init: secure-world carve-outs (QTEE, hypervisor), UEFI, then Linux | XBL, then later stages |
| **microSD / eMMC / UFS / NVMe** | The OS: ESP with systemd-boot / UKI, root filesystem | You (image flashing) |

## 2. How the boot moves from ROM to SRAM to DDR

```mermaid
flowchart TB
    PWR([Power on / reset]) --> PBL
    subgraph SOC["Inside the SoC, before DDR works"]
        PBL["PBL in boot ROM<br/>clocks, cache, MMU, pick boot device<br/>(Dragon: SPI NOR)"]
        PBL -- "load + authenticate XBL<br/>into internal SRAM (IMEM)" --> XBL1
        PBL -. "XBL missing / bad, or EDL button" .-> EDL["EDL (USB 9008)<br/>emergency download"]
        XBL1["XBL, part 1 (EL3, secure)<br/>PMIC, clocks, boot device<br/>loads SMSS, XBL config, SHRM, CDT"]
        XBL1 --> DDRI["sbl1_ddr_init<br/>detect LPDDR, set parameters"]
        DDRI --> TRN["DDR training<br/>full on first boot, 'restore' from<br/>saved training data afterwards"]
    end
    subgraph DDR["In DDR, after training"]
        TRN --> XBL2["XBL, part 2: load + authenticate into DDR<br/>AOP, QSEE devcfg, QSEE (QTEE), CPUCP fw,<br/>QHEE (hypervisor), APDP, APPSBL (UEFI)"]
        XBL2 -- "SMC" --> TZ["QTEE (S-EL1)<br/>secure world set up"]
        TZ --> HYP["Qualcomm hypervisor (EL2)"]
        HYP --> UEFI["UEFI: EDK II, or U-Boot (EL1 non-secure)<br/>optional UEFI secure boot"]
        UEFI --> SDB["systemd-boot (ESP on SD/eMMC/UFS/NVMe)"]
        SDB --> K["Linux kernel (EL1) + DTB"]
        K --> U["systemd → login"]
    end
```

**Why the split matters:** until `sbl1_ddr_init` and training finish, the only RAM is the small internal SRAM, so PBL and the first part of XBL must fit there. Everything big (QTEE, hypervisor, UEFI, Linux) can only be loaded after DDR works. A DDR problem therefore stops the board **inside XBL**, before anything appears on HDMI, and the UART log is the only way to see it (Radxa forum reports show `sbl1_ddr_init, Start` followed by a `DDR_ABORT` message on faulty boards).

| Stage | Runs from | Exception level | Verifies next stage? | Source available? |
|---|---|---|---|---|
| PBL | ROM | EL3 | Yes (XBL) | No (ROM) |
| XBL (SBL1) | Internal SRAM, then DDR | EL3 secure | Yes (all firmware images) | No (Qualcomm binary) |
| QTEE | DDR carve-out | S-EL1 (+ TAs at S-EL0) | Subsystem images (secure PIL) | No |
| Hypervisor (QHEE) | DDR carve-out | EL2 | – | No |
| UEFI (EDK II) | DDR | EL1 non-secure | systemd-boot, if UEFI secure boot is on | Binary in Radxa firmware |
| U-Boot (alternative) | DDR | EL1 (EL2 in KVM mode) | Same role | **Yes** (open source) |
| systemd-boot | DDR | EL1 | Kernel/UKI | **Yes** |
| Linux kernel | DDR | EL1 (EL2 with KVM) | Modules (if signed modules on) | **Yes** (mainline has a Dragon Q6A device tree) |

## 3. Read the boot log over UART

### 3.1 Wiring

| Dragon Q6A 40-pin header | USB-to-TTL (3.3 V) adapter |
|---|---|
| Pin 6 GND | GND |
| Pin 8 UART0_TXD | RXD |
| Pin 10 UART0_RXD | TXD |

**Don't connect the adapter's VCC (red) wire.** Settings: **115200 baud, 8 data bits, 1 stop bit, no parity, no flow control.** Linux later uses the same port as `ttyMSM0`.

### 3.2 Capture a complete log

```bash
# Linux host (adapter shows up as /dev/ttyUSB0 or /dev/ttyACM0)
sudo apt install picocom
picocom -b 115200 --logfile bootlog.txt /dev/ttyUSB0
# now power on the Dragon; quit picocom with Ctrl-A Ctrl-X
```

On Windows use PuTTY or Tabby (Serial, COMx, 115200) with session logging on. Radxa notes that some terminals drop characters when the screen redraws quickly: if the log looks broken, log to a file and read the file.

### 3.3 What to look for

| Log text | Meaning |
|---|---|
| `QC_IMAGE_VERSION_STRING=BOOT.MXF…` | Version of the Qualcomm boot firmware inside Radxa's build |
| `Boot Interface: SPI` | Booted from the on-board QSPI NOR |
| `Secure Boot: Off` | Fuses not blown: a development board (see [Secure-Boot](../Secure-Boot/README.md)) |
| `JTAG ID`, `OEM ID`, serial number | Identity values; also why a production UART must be closed (information leak) |
| `PBL, End` → `SBL1, Start` | Hand-over from ROM to XBL |
| `sbl1_ddr_init, Start` … `do_ddr_training` / `DDR Training Restore` | DDR bring-up; first boot after flashing trains fully, later boots restore saved data |
| `<NAME> - Image Load, Start` … `Image Loaded` | XBL loading + authenticating each image (QSEE = QTEE, QHEE = hypervisor, APPSBL = UEFI, APDP = debug policy) |
| `SBL1, End` | XBL hands over to QTEE |
| UEFI / systemd-boot / `Booting Linux on physical CPU` | Normal-world boot |

### 3.4 Turn the log into a timeline

[parse_boot_log.py](parse_boot_log.py) reads the `B/S/D - <µs> - <message>` lines and prints a timeline and phases. Output on [sample_xbl_log.txt](sample_xbl_log.txt) (rebuilt from Qualcomm's public example, *not* a Dragon log):

```text
$ python3 parse_boot_log.py sample_xbl_log.txt
Phases:
       69.0 ms  PBL done (ROM code ran from power-on until here)  [10.5 ms]
       79.6 ms  XBL start (runs from internal SRAM/IMEM)  [159.9 ms]
      239.5 ms  Images loaded before DDR is up (SMSS, XBL config, SHRM, CDT)  [575.3 ms]
      814.7 ms  DDR init  [89.6 ms]
      904.3 ms  DDR training  [91.9 ms]
      996.3 ms  Post-DDR images into DDR (DDR, OEM_MISC, AOP, QSEE devcfg, QSEE/TZ, CPUCPFW, QHEE, APPSBL/UEFI)  [398.1 ms]
     1394.3 ms  XBL end -> QTEE -> hypervisor -> UEFI  [0.0 ms]
Total until last XBL event: 1394.3 ms
```

`--csv` writes the same events for a spreadsheet. For the Linux part, run `systemd-analyze` and `systemd-analyze blame` on the board.

## 4. Flash the boot firmware (EDL)

### 4.1 Enter EDL mode

1. Power off. Hold the **EDL button**, apply power, release the button.
2. Connect the Dragon's **USB 3.1 Type-A port** to the PC with a **USB A-to-A** cable.
3. Check: Linux `lsusb` shows `05c6:9008 Qualcomm … (QDL mode)`. Windows needs the Qualcomm/WinUSB driver from Radxa's page.

The PBL itself provides EDL, so an **unfused** Dragon can always be recovered this way.

### 4.2 Flash Radxa's firmware snapshot

```bash
# 1. Download the firmware snapshot (flat_build zip) and edl-ng from Radxa's download page.
#    Match versions: Radxa OS Ubuntu 24.04 needs firmware 260120, Ubuntu 26.04 needs 260916.
cd flat_build/spinor/dragon-q6a
# 2. Flash all SPI NOR partitions listed in rawprogram0.xml, then apply patch0.xml
sudo edl-ng --memory=spinor --loader=prog_firehose_ddr.elf rawprogram rawprogram0.xml patch0.xml
```

| File | Role |
|---|---|
| `prog_firehose_ddr.elf` | **Firehose programmer**: PBL loads it over USB and runs it; it then writes the flash. Signed by Qualcomm/Radxa |
| `rawprogram0.xml` | Partition list: label, start sector, size, file name for each SPI NOR partition |
| `patch0.xml` | Fix-ups (e.g. GPT CRCs, sizes) applied after writing |
| `*.elf`, `*.mbn`, `*.bin` | The firmware images (XBL, XBL config, AOP, TZ, hypervisor, UEFI, DDR data …) |

Rules:

- **Read `rawprogram0.xml` before flashing anything you changed.** Never add or point at `secdata` / `sec.elf` ⛔.
- **Don't erase the SPI firmware** unless you have the image to flash back: the board won't boot until you re-flash it.
- From a running Radxa OS you can also update the firmware with `rsetup`, or with `edl-ng --hostdev-as-target /dev/mtd0 …` (Radxa docs).
- Keep a copy of the exact zip you flashed: it is your rollback.

### 4.3 Where PBL, XBL, XBL config, SHRM, AOP, QTEE, devcfg, CPUCP and the hypervisor come from

**Short answer:** you don't build or collect them one by one. **Radxa's firmware snapshot (`flat_build` zip) already contains all of them**, built and configured for the Dragon Q6A, and `edl-ng` writes them into the SPI NOR. PBL is the only one you never get: it is in the SoC's ROM.

| Boot stage | File in Radxa's `flat_build/spinor/dragon-q6a/` | Partition label | Where it really comes from | Can you replace it? |
|---|---|---|---|---|
| **PBL** | none | none | Boot ROM inside the QCS6490 | ❌ never |
| **XBL** | `xbl.elf` | `XBL` | Qualcomm binary, Radxa build | ❌ (only re-sign for secure boot) |
| **XBL config** | `xbl_config.elf` | `XBL_CONFIG` | Qualcomm binary + **board-specific** config (PMIC, clocks, DDR) | ❌ |
| **SHRM** | `shrm.elf` | `SHRM` | Qualcomm binary (DDR / shared-resource manager) | ❌ |
| **AOP** | `aop.mbn` | `AOP` | Qualcomm binary (always-on processor) | ❌ |
| **QTEE (TrustZone)** | `tz.mbn` | `TZ` | Qualcomm binary | ❌ |
| **devcfg** | `devcfg.mbn` | `DEVCFG` | Qualcomm binary (QTEE device configuration) | ❌ |
| **CPUCP** | `cpucp.elf` | `CPUCP` | Qualcomm binary (CPU control processor) | ❌ |
| **Hypervisor** | `hypvm.mbn` | `HYP` | Qualcomm binary | ❌ |
| QUP firmware | `qupv3fw.elf` | `QUP` | Qualcomm binary (UART/SPI/I2C engines) | ❌ |
| **UEFI** | `uefi.elf` (+ `imagefv.elf`) | `UEFI`, `ImageFv` | Radxa-modified EDK II build | ⚠️ U-Boot instead (section 5.2) |
| DDR training data | (written by XBL) | `ddr` | Created on the board at first boot | Erase to force retraining |
| UEFI variables | – | `VarStore` | UEFI writes it (boot entries, secure-boot keys) | Erase to reset UEFI settings |
| Board identity | `smbios.bin`, `Fat12.bin` | `SMBIOS`, `PLAT` | Radxa | ❌ |
| Firehose programmer | `prog_firehose_ddr.elf` | (not flashed) | Signed loader that PBL runs in EDL to write the flash | ❌ |

File and label names are taken from Radxa's documented flashing logs; check the `rawprogram0.xml` of your snapshot, since names can change between releases.

**Steps to get and boot them:**

1. Download the firmware snapshot only from Radxa's [download page](https://docs.radxa.com/en/dragon/q6a/download) or the official [firmware snapshot thread](https://forum.radxa.com/t/radxa-dragon-q6a-firmware-snapshot/28886). Match it to your OS (Ubuntu 24.04 → 260120, Ubuntu 26.04 → 260916). Avoid third-party mirrors: on an unfused board, whatever you flash becomes your chain of trust.
2. Unzip and look inside before flashing, with [list_rawprogram.py](list_rawprogram.py):

    ```bash
    unzip dragon-q6a_flat_build_*.zip
    python3 list_rawprogram.py flat_build/spinor/dragon-q6a/rawprogram0.xml
    # label  file  start  size KiB  role / check  (+ SHA-256 of each file, keep it as your record)
    # exits with an error if any entry would write sec.elf to secdata (fuse blowing)
    ```

    Tested on a small example XML; the output columns are label, file, start sector, size, boot role and SHA-256.

3. Optional: inspect a file, e.g. `readelf -l xbl.elf` (ELF program headers = the segments PBL loads and hash-checks) or `strings tz.mbn | grep -m3 QC_IMAGE_VERSION`.
4. Enter EDL and flash all of them in one go (section 4.2): `sudo edl-ng --memory=spinor --loader=prog_firehose_ddr.elf rawprogram rawprogram0.xml patch0.xml`.
5. Power-cycle with UART connected and check each one in the boot log: `XBL Config`, `SHRM`, `AOP`, `QSEE Dev Config`, `QSEE`, `CPUCPFW`, `QHEE`, `APPSBL` → `Image Load, Start` … `Image Loaded` (section 3.3), then run [parse_boot_log.py](parse_boot_log.py).

**Why not take them from somewhere else?**

- **Qualcomm Linux (`meta-qcom`)** has a boot-firmware recipe for the QCS6490 (`firmware-qcom-boot-qcs6490`), but it targets Qualcomm's **RB3 Gen 2** kit. XBL config, the CDT and DDR settings are **board-specific**, and the Dragon boots from SPI NOR with Radxa's UEFI. RB3 Gen 2 binaries are therefore not expected to boot the Dragon; at best you learn from comparing the two packages. On an unfused board a failed experiment is recoverable through EDL by re-flashing Radxa's zip.
- **linux-firmware** contains the *subsystem* firmware (DSPs etc., loaded later by Linux through secure PIL), not the boot chain.
- **Building them:** not possible; Qualcomm doesn't publish their source. What you *can* do with them is **sign** them with your own keys for secure boot (Qualcomm SecTools, licensed guides; see [Secure-Boot](../Secure-Boot/README.md)) ⛔ once fused.
- **Don't commit these binaries to Git**: they are Qualcomm/Radxa proprietary files under their licences. Keep the zip and your SHA-256 list locally.

### 4.4 Flash an OS image (for completeness)

- **microSD / USB:** write the `.img.xz` with balenaEtcher or `xzcat … | sudo dd of=/dev/sdX bs=4M`.
- **UFS module** (via EDL): `edl-ng --loader prog_firehose_ddr.elf --memory ufs write-sector 0 <image>_4096.img` (UFS images use 4096-byte sectors, the others 512).

## 5. Build it yourself: what is possible

| Component | Buildable? | How |
|---|---|---|
| PBL | ❌ | ROM |
| XBL, XBL config, SHRM, AOP, QTEE, devcfg, CPUCP, hypervisor | ❌ binaries from Qualcomm (Radxa ships a modified build) | You can only **sign** them with your keys for secure boot (SecTools, licensed guides) |
| UEFI (EDK II) | ❌ binary in Radxa's firmware | Replace with U-Boot (below) if you want source |
| **U-Boot** | ✅ | Qualcomm documents U-Boot as an alternative to EDK II on QCS6490 (`qcs6490_defconfig`); Qualcomm lists UFS as the supported storage, so on the Dragon (SPI NOR boot) treat it as **advanced/experimental** |
| **systemd-boot / UKI** | ✅ | From your distribution or Yocto |
| **Linux kernel + DTB** | ✅ | Mainline Linux has `qcs6490-radxa-dragon-q6a.dts` |
| **Root filesystem** | ✅ | Radxa build scripts (Ubuntu), Armbian, or Yocto (Qualcomm Linux `meta-qcom`) |

### 5.1 Build and boot your own kernel (safe, recommended first)

```bash
# On an x86 host (or natively on the Dragon)
sudo apt install gcc-aarch64-linux-gnu build-essential bc bison flex libssl-dev libelf-dev
git clone --depth 1 https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git
cd linux
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- defconfig
# optional: enable what you want to study (security features from the feature list)
./scripts/config -e DM_VERITY -e DM_VERITY_VERIFY_ROOTHASH_SIG -e FS_ENCRYPTION -e FS_ENCRYPTION_INLINE_CRYPT \
                 -e QCOMTEE -e SECURITY_SELINUX -e RANDOMIZE_BASE
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- olddefconfig
make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- -j"$(nproc)" Image modules dtbs
ls arch/arm64/boot/dts/qcom/qcs6490-radxa-dragon-q6a.dtb
```

Install on a **spare SD card** first: copy `Image` and the DTB to the ESP, add a systemd-boot entry next to the working one (keep the old entry as fallback), install modules with `make modules_install INSTALL_MOD_PATH=<rootfs>`. Check the Kconfig symbol names with `make menuconfig` for your kernel version; Radxa's [build guide](https://docs.radxa.com/en/dragon/q6a/low-dev/build) shows their kernel branch and image packaging.

### 5.2 Build U-Boot (advanced)

```bash
git clone https://source.denx.de/u-boot/u-boot.git && cd u-boot
make O=.output qcs6490_defconfig
make O=.output CROSS_COMPILE=aarch64-linux-gnu- -j"$(nproc)"
```

To run it on the Dragon you must put it where UEFI normally sits (a partition in `rawprogram0.xml`, in the image format XBL expects). That is board-specific and not documented by Radxa: do it only with the original firmware zip at hand, so EDL can restore it. Unfused boards accept unsigned U-Boot, fused ones only signed images.

### 5.3 Build a full image (Yocto or Ubuntu)

- **Qualcomm Linux (Yocto):** `meta-qcom` (QCS6490 machines, firmware recipe `firmware-qcom-boot-qcs6490` fetches the boot binaries). Radxa lists Qualcomm Linux as supported for the Dragon Q6A: use their machine/layer instructions. This is the image where QTEE services, SELinux enforcing and PKCS#11 are available ([feature list](../README.md)).
- **Ubuntu (Radxa):** Radxa's `q6a_build` scripts build `boot.img` and `system.img` from their kernel branch.

## 6. Experiments to see the boot working

| # | Experiment | What you learn |
|---|---|---|
| 1 | Capture two cold-boot logs: **right after flashing** and **a later boot**; run the script on both | Full DDR training vs training restore (time difference) |
| 2 | Note every `Image Load` line | Which firmware images exist and in which order XBL authenticates them |
| 3 | `sudo cat /proc/iomem` and `ls /sys/firmware/devicetree/base/reserved-memory/` | DDR regions Linux may **not** touch: carve-outs for QTEE, hypervisor, DSPs, modem-like subsystems (memory isolation in practice) |
| 4 | `dmesg \| grep -iE 'psci\|scm\|qcomtee\|remoteproc'` | Linux talking to the secure world (PSCI, SCM/SMC calls, QTEE driver, secure PIL) |
| 5 | `systemd-analyze` + total XBL time from the script | Full boot-time budget: ROM → XBL → UEFI → kernel → user space |
| 6 | Boot with no OS media inserted | Where the boot stops (UEFI shell / boot menu): proves the firmware runs from SPI NOR on its own |
| 7 | Hold the EDL button at power-on with UART connected | PBL goes to EDL instead of loading XBL: the log stops after PBL |

## 7. Security notes

- The **UART boot log is an information leak** (secure-boot state, serial number, OEM ID, versions): production devices disable or lock it.
- **EDL** stays reachable after fusing, but then only **signed** firehose programmers run.
- Flashing firmware from untrusted sources replaces your whole chain of trust on an unfused board: use only Radxa's official snapshots or images you built.

## References

- Qualcomm: [Boot architecture](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) · [APSS cold boot flow](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) · [Troubleshoot using the PBL/XBL log](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) · [U-Boot on Qualcomm Linux](https://dragonwingdocs.qualcomm.com/System/Boot/u-boot-on-qualcomm-linux) · [meta-qcom](https://dragonwingdocs.qualcomm.com/Key-Documents/Yocto-Guide/meta-qcom)
- Radxa: [UART debug](https://docs.radxa.com/en/dragon/q6a/system-config/uart-debug) · [Flashing BIOS firmware](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw) · [Entering EDL mode](https://docs.radxa.com/en/dragon/q6a/hardware-use/edl) · [Downloads](https://docs.radxa.com/en/dragon/q6a/download) · [Build guide](https://docs.radxa.com/en/dragon/q6a/low-dev/build) · [Firmware snapshot thread](https://forum.radxa.com/t/radxa-dragon-q6a-firmware-snapshot/28886)
- Linux: [Dragon Q6A device tree submission](https://lkml.iu.edu/2510.3/11431.html)
