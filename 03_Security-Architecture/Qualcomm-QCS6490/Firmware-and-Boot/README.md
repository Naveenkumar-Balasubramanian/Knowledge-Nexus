# Dragon Q6A (QCS6490): flash the firmware, read the boot log, build what you can, and follow the boot from ROM to DDR

[← QCS6490 features](../README.md) · [Secure boot](../Secure-Boot/README.md) · [Dragon Q6A board page](../../../02_Development-Boards/Dragon-Q6A-QCS6490/)

> [!WARNING]
> **Heads-up: how this content was made.** Written from **public documents** (Qualcomm Dragonwing boot and security documentation, Radxa Dragon Q6A documentation and forum, Linux kernel and U-Boot documentation) **with the help of Claude** (Anthropic's AI assistant), 21 Dec 2026. The log-timeline script was tested on a sample rebuilt from the milestone timestamps in Qualcomm's public troubleshooting page, **not** on a log from your board. Exact memory addresses, XBL internals and DDR parameters are not public and are not included. ⛔ marks irreversible steps: never flash `secdata` / `sec.elf` (that blows fuses).
>
> **References in tables:** `[R1]`…`[R22]` link to the public source that shows the image or fact (full list at the end). **G** = general knowledge of Qualcomm / UEFI platforms, not stated in a cited Radxa or Qualcomm document: treat it as a best explanation and confirm on your board.

## 1. What is where on the board

| Place | What it holds | Who writes it | Ref. |
|---|---|---|---|
| **Boot ROM** (inside the SoC) | **PBL** (primary boot loader), fixed at manufacture | Nobody | [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) |
| **Internal SRAM** ("IMEM", "boot SoC internal memory") | Where PBL puts the first **XBL** segments, because DDR doesn't work yet | PBL | [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) |
| **QFPROM eFuses** | Secure-boot enable, root-key hash, debug-disable bits | ⛔ only via fuse blower | [R21](https://dragonwingdocs.qualcomm.com/System/Security/set-the-qfprom-fuses) |
| **32 MB QSPI NOR flash** (on the board) | Radxa's boot firmware ("BIOS"): XBL, XBL config, SHRM, AOP, QTEE (+devcfg), CPUCP, hypervisor, UEFI, DDR training data … as partitions | You, via EDL (`edl-ng`) or `rsetup` | [R17](https://docs.radxa.com/en/dragon/q6a) [R5](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw) [R11](https://forum.radxa.com/t/radxa-dragon-q6a-firmware-snapshot/28886) |
| **LPDDR (DDR)** | Everything after DDR init: secure-world carve-outs (QTEE, hypervisor), UEFI, then Linux | XBL, then later stages | [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) |
| **microSD / eMMC / UFS / NVMe** | The OS: ESP with systemd-boot / UKI, root filesystem | You (image flashing) | [R17](https://docs.radxa.com/en/dragon/q6a) [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) |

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

**Deep dive:** every DDR step, its log line and timing, and labs to watch full training versus restore are in [DDR-Init-and-Boot-Trace](../DDR-Init-and-Boot-Trace/README.md).

**Why the split matters:** until `sbl1_ddr_init` and training finish, the only RAM is the small internal SRAM, so PBL and the first part of XBL must fit there. Everything big (QTEE, hypervisor, UEFI, Linux) can only be loaded after DDR works. A DDR problem therefore stops the board **inside XBL**, before anything appears on HDMI, and the UART log is the only way to see it (Radxa forum reports show `sbl1_ddr_init, Start` followed by a `DDR_ABORT` message on faulty boards [R14](https://forum.radxa.com/t/dragon-q6a-ddr-abort-only-rank-1-of-memory-device-detected-after-first-boot/31080)).

| Stage | Image | Runs from | Exception level | Verifies next stage? | Source available? | Ref. |
|---|---|---|---|---|---|---|
| PBL | (ROM) | ROM | EL3 | Yes (XBL) | No (ROM) | [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) |
| XBL (SBL1) | `xbl.elf` + `xbl_config.elf` | Internal SRAM, then DDR | EL3 secure | Yes (all firmware images) | No (Qualcomm binary) | [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) |
| QTEE | `tz.mbn` + `devcfg.mbn` | DDR carve-out | S-EL1 (+ TAs at S-EL0) | Subsystem images (secure PIL) | No | [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) [R9](https://dragonwingdocs.qualcomm.com/System/Security/security-features) [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) [R2](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-ufs) |
| Hypervisor (QHEE) | `hypvm.mbn` | DDR carve-out | EL2 | – | No | [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) [R2](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-ufs) |
| UEFI (EDK II) | `uefi.elf` + `imagefv.elf` | DDR | EL1 non-secure | systemd-boot, if UEFI secure boot is on | Binary in Radxa firmware | [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) |
| U-Boot (alternative) | (you build it) | DDR | EL1 (EL2 in KVM mode) | Same role | **Yes** (open source) | [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) [R18](https://dragonwingdocs.qualcomm.com/System/Boot/u-boot-on-qualcomm-linux) |
| systemd-boot | on the OS disk (ESP) | DDR | EL1 | Kernel/UKI | **Yes** | [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) |
| Linux kernel | on the OS disk | DDR | EL1 (EL2 with KVM) | Modules (if signed modules on) | **Yes** (mainline has a Dragon Q6A device tree) | [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) [R20](https://lkml.iu.edu/2510.3/11431.html) |

## 3. Read the boot log over UART

### 3.1 Wiring

| Dragon Q6A 40-pin header | USB-to-TTL (3.3 V) adapter | Ref. |
|---|---|---|
| Pin 6 GND | GND | [R12](https://docs.radxa.com/en/dragon/q6a/system-config/uart-debug) |
| Pin 8 UART0_TXD | RXD | [R12](https://docs.radxa.com/en/dragon/q6a/system-config/uart-debug) |
| Pin 10 UART0_RXD | TXD | [R12](https://docs.radxa.com/en/dragon/q6a/system-config/uart-debug) |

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

| Log text | Meaning | Image involved | Ref. |
|---|---|---|---|
| `QC_IMAGE_VERSION_STRING=BOOT.MXF…` | Version of the Qualcomm boot firmware inside Radxa's build | `xbl.elf` | [R13](https://forum.radxa.com/t/radxa-dragon-q6a-with-ddr-problem/29863) |
| `Boot Interface: SPI` | Booted from the on-board QSPI NOR | `xbl.elf` | [R13](https://forum.radxa.com/t/radxa-dragon-q6a-with-ddr-problem/29863) |
| `Secure Boot: Off` | Fuses not blown: a development board (see [Secure-Boot](../Secure-Boot/README.md)) | (fuses) | [R13](https://forum.radxa.com/t/radxa-dragon-q6a-with-ddr-problem/29863) [R21](https://dragonwingdocs.qualcomm.com/System/Security/set-the-qfprom-fuses) |
| `JTAG ID`, `OEM ID`, serial number | Identity values; also why a production UART must be closed (information leak) | `xbl.elf` | [Qualcomm verify page](https://dragonwingdocs.qualcomm.com/System/Security/verify-the-security-configurations-of-qualcomm-linux) |
| `PBL, End` → `SBL1, Start` | Hand-over from ROM to XBL | PBL → `xbl.elf` | [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) |
| `sbl1_ddr_init, Start` … `do_ddr_training` / `DDR Training Restore` | DDR bring-up; first boot after flashing trains fully, later boots restore saved data | `xbl.elf`, `xbl_config.elf`, `shrm.elf`, `ddr` partition | [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) · restore vs full training: **G** |
| `<NAME> - Image Load, Start` … `Image Loaded` | XBL loading + authenticating each image (QSEE = QTEE, QHEE = hypervisor, APPSBL = UEFI, APDP = debug policy) | see the image table in 4.4 | [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) [R22](https://dragonwingdocs.qualcomm.com/System/Security/debug-qualcomm-tee-and-secure-devices) |
| `SBL1, End` | XBL hands over to QTEE | `xbl.elf` → `tz.mbn` | [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) |
| UEFI / systemd-boot / `Booting Linux on physical CPU` | Normal-world boot | `uefi.elf` → OS disk | [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) |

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

### 4.2 Download Ubuntu (Radxa OS) and the matching firmware

The Ubuntu image and the SPI boot firmware are a **pair**: Radxa states which firmware each image needs, and firmware 260916 does **not** work with Ubuntu 24.04. Download both together.

| OS | Release tag | Image for microSD / USB / eMMC / NVMe (512-byte sectors) | Image for UFS (4096-byte sectors) | Required firmware zip | Ref. |
|---|---|---|---|---|---|
| **Ubuntu 26.04** (Radxa OS r8, GNOME) | `rsdk-r8` | [`radxa-dragon-midstream_resolute_gnome_r8.output_512.img.xz`](https://github.com/radxa-build/radxa-dragon-midstream/releases/download/rsdk-r8/radxa-dragon-midstream_resolute_gnome_r8.output_512.img.xz) | [`radxa-dragon-midstream_resolute_gnome_r8.output_4096.img.xz`](https://github.com/radxa-build/radxa-dragon-midstream/releases/download/rsdk-r8/radxa-dragon-midstream_resolute_gnome_r8.output_4096.img.xz) | [`dragon-q6a_flat_build_wp_260916.zip`](https://dl.radxa.com/dragon/q6a/images/dragon-q6a_flat_build_wp_260916.zip) | [R15](https://docs.radxa.com/en/dragon/q6a/download) |
| **Ubuntu 24.04** (Radxa OS r2, GNOME) | `rsdk-r2` | [`radxa-dragon-q6a_noble_gnome_r2.output_512.img.xz`](https://github.com/radxa-build/radxa-dragon-q6a/releases/download/rsdk-r2/radxa-dragon-q6a_noble_gnome_r2.output_512.img.xz) | [`radxa-dragon-q6a_noble_gnome_r2.output_4096.img.xz`](https://github.com/radxa-build/radxa-dragon-q6a/releases/download/rsdk-r2/radxa-dragon-q6a_noble_gnome_r2.output_4096.img.xz) | [`dragon-q6a_flat_build_wp_260120.zip`](https://dl.radxa.com/dragon/q6a/images/dragon-q6a_flat_build_wp_260120.zip) | [R15](https://docs.radxa.com/en/dragon/q6a/download) |

Tools from the same page: **edl-ng v1.6.0** ([GitHub](https://github.com/strongtz/edl-ng/releases/tag/v1.6.0) or [Radxa mirror](https://dl.radxa.com/q6a/images/edl-ng-dist-v1.6.0.zip)) and, on Windows, the [Qualcomm USB driver](https://dl.radxa.com/dragon/q6a/images/QUD_CustomInst_1.00.91.7.zip). Release notes: [Radxa OS](https://dl.radxa.com/dragon/q6a/images/radxa-q6a-radxaos-release-notes.md) · [BIOS changelog](https://dl.radxa.com/dragon/q6a/images/dragon-q6a-bios-changelog.md). The table reflects Radxa's download page on 21 Dec 2026: check it for newer releases.

**Which image file?** `_512` for microSD, USB drive, eMMC module and NVMe; `_4096` **only** for the UFS module (UFS uses 4096-byte sectors).

**Steps (Linux host; on Windows download the same files in a browser):**

```bash
mkdir -p ~/dragon-q6a && cd ~/dragon-q6a

# 1. Ubuntu 26.04 image (microSD / USB / eMMC / NVMe variant)
wget https://github.com/radxa-build/radxa-dragon-midstream/releases/download/rsdk-r8/radxa-dragon-midstream_resolute_gnome_r8.output_512.img.xz

# 2. The firmware that belongs to it
wget https://dl.radxa.com/dragon/q6a/images/dragon-q6a_flat_build_wp_260916.zip

# 3. edl-ng (Linux build inside the Radxa mirror zip; or take the release from GitHub)
wget https://dl.radxa.com/q6a/images/edl-ng-dist-v1.6.0.zip
unzip -q edl-ng-dist-v1.6.0.zip -d edl-ng && ls edl-ng

# 4. Record what you downloaded (Radxa publishes no checksums: keep your own;
#    if the GitHub release page shows a SHA-256 for the asset, compare it)
sha256sum *.img.xz *.zip | tee SHA256SUMS.txt

# 5. Check the archive is intact before flashing
xz -t radxa-dragon-midstream_resolute_gnome_r8.output_512.img.xz && echo "image OK"
unzip -q dragon-q6a_flat_build_wp_260916.zip && ls flat_build/spinor/dragon-q6a/
```

For Ubuntu 24.04 use the `rsdk-r2` image and `dragon-q6a_flat_build_wp_260120.zip` from the table instead.

**Order:** flash the **firmware first** (sections 4.1 + 4.3), then the **Ubuntu image** (section 4.5), then boot with UART connected (section 3).

### 4.3 Flash Radxa's firmware snapshot

```bash
# 1. Download the firmware snapshot (flat_build zip) and edl-ng from Radxa's download page.
#    Match versions: Radxa OS Ubuntu 24.04 needs firmware 260120, Ubuntu 26.04 needs 260916 (Radxa download page).
cd flat_build/spinor/dragon-q6a
# 2. Flash all SPI NOR partitions listed in rawprogram0.xml, then apply patch0.xml
sudo edl-ng --memory=spinor --loader=prog_firehose_ddr.elf rawprogram rawprogram0.xml patch0.xml
```

| File | Role | Ref. |
|---|---|---|
| `prog_firehose_ddr.elf` | **Firehose programmer**: PBL loads it over USB and runs it; it then writes the flash. Signed by Qualcomm/Radxa | [R5](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw) [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) · signing: **G** |
| `rawprogram0.xml` | Partition list: label, start sector, size, file name for each SPI NOR partition | [R5](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw) · fields: **G** |
| `patch0.xml` | Fix-ups (e.g. GPT CRCs, sizes) applied after writing | [R5](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw) [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) · content: **G** |
| `*.elf`, `*.mbn`, `*.bin` | The firmware images (full list in 4.4) | [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) [R2](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-ufs) [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) |

Rules:

- **Read `rawprogram0.xml` before flashing anything you changed.** Never add or point at `secdata` / `sec.elf` ⛔.
- **Don't erase the SPI firmware** unless you have the image to flash back: the board won't boot until you re-flash it.
- From a running Radxa OS you can also update the firmware with `rsetup`, or with `edl-ng --hostdev-as-target /dev/mtd0 …` (Radxa docs).
- Keep a copy of the exact zip you flashed: it is your rollback.

### 4.4 Where PBL, XBL, XBL config, SHRM, AOP, QTEE, devcfg, CPUCP and the hypervisor come from

**Short answer:** you don't build or collect them one by one. **Radxa's firmware snapshot (`flat_build` zip) already contains all of them**, built and configured for the Dragon Q6A, and `edl-ng` writes them into the SPI NOR. PBL is the only one you never get: it is in the SoC's ROM.

#### All images in the package and what each one does

Radxa's documented flashing logs show `edl-ng` writing these images to the SPI NOR (label = partition name in `rawprogram0.xml`). **Listed in** = the public flashing log that shows the file: [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) Radxa microSD guide, [R2](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-ufs) Radxa UFS guide, [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) Radxa forum log of firmware 260120. **Purpose from** = source of the description.

| # | Partition | File | Purpose | Runs on / when | Name in the UART boot log | Listed in | Purpose from |
|---|---|---|---|---|---|---|---|
| 1 | `SMBIOS` | `smbios.bin` | SMBIOS tables: board name, serial number, firmware version that UEFI hands to the OS (`sudo dmidecode` shows them in Linux) | Data, read by UEFI | – | [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) | **G** |
| 2 | `PLAT` | `Fat12.bin` | Small FAT12 file-system partition with platform data that UEFI reads (Radxa-specific content: inspect with `mdir -i Fat12.bin ::`) | Data, read by UEFI | – | [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) | **G** |
| 3 | `XBL` | `xbl.elf` | **eXtensible Boot Loader**: second boot stage. Sets up clocks, PMIC, boot device, **initialises and trains DDR**, then loads and authenticates every image below | Application CPU, EL3 secure; starts in **internal SRAM**, loaded by PBL | `SBL1, Start` … `SBL1, End` | [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) | [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) |
| 4 | `XBL_CONFIG` | `xbl_config.elf` | XBL configuration: board-specific settings and drivers for XBL (PMIC, clocks, DDR parameters, platform/CDT data) | Loaded by XBL before DDR is up | `XBL Config - Image Load` | [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) | [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) |
| 5 | `AOP` | `aop.mbn` | **Always-On Processor** firmware: power, clock and voltage-resource management that keeps running while the CPUs sleep | Own always-on microcontroller | `AOP - Image Load` | [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) | **G** [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) |
| 6 | `TZ` | `tz.mbn` | **QTEE** (Qualcomm TEE, TrustZone): secure OS, secure monitor services, key handling, trusted apps, fuse access, secure PIL | Application CPUs, secure world (S-EL1, TAs at S-EL0) | `QSEE - Image Load` | [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) | [R9](https://dragonwingdocs.qualcomm.com/System/Security/security-features) [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) |
| 7 | `DEVCFG` | `devcfg.mbn` | **QTEE device configuration**: platform-specific security settings QTEE applies (protected memory regions, access-control configuration) | Read by QTEE | `QSEE Dev Config - Image Load` | [R2](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-ufs) | [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) **G** |
| 8 | `HYP` | `hypvm.mbn` | **Qualcomm hypervisor**: separates virtual machines and protected memory at EL2; hands over to UEFI (in KVM mode Linux takes EL2 instead) | Application CPUs, EL2 | `QHEE - Image Load` | [R2](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-ufs) | [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) [R9](https://dragonwingdocs.qualcomm.com/System/Security/security-features) [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) |
| 9 | `QUP` | `qupv3fw.elf` | Firmware for the **QUP v3 serial engines** that implement UART, SPI and I2C (the Linux kernel also uses `qupv3fw.elf` from `/lib/firmware/qcom/qcm6490/`) | QUP hardware blocks | – | [R2](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-ufs) | [R10](https://docs.radxa.com/en/dragon/q6a/low-dev/build) **G** |
| 10 | `CPUCP` | `cpucp.elf` | **CPU Control Processor** firmware: CPU frequency and power scaling (DVFS) for the Kryo clusters | Own control processor | `CPUCPFW - Image Load` | [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) | **G** [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) |
| 11 | `SHRM` | `shrm.elf` | **SHRM** firmware: DDR / shared-resource manager used for DDR operation and frequency changes; loaded before DDR init | Own controller in the DDR subsystem | `SHRM - Image Load` | [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) | **G** [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) |
| 12 | `ImageFv` | `imagefv.elf` | **UEFI firmware volume**: extra UEFI drivers, applications and configuration loaded by UEFI | Read by UEFI | – | [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) | **G** |
| 13 | `UEFI` | `uefi.elf` | **UEFI (EDK II, Radxa-modified)** = APPSBL: setup menu, boot manager, UEFI secure boot, embedded device tree; starts systemd-boot / the OS | Application CPUs, EL1 non-secure | `APPSBL - Image Load` | [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) | [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) [R11](https://forum.radxa.com/t/radxa-dragon-q6a-firmware-snapshot/28886) [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) |

Also in or written by the package:

| Partition / file | Purpose | Listed in | Purpose from |
|---|---|---|---|
| `PrimaryGPT` / `BackupGPT` (`gpt_main0.bin`, `gpt_backup0.bin`) | Partition table of the SPI NOR (where each image above lives) | [R3](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-emmc) [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) | **G** |
| `ddr` (no file) | **DDR training data** XBL saves after the first full training and restores on later boots; erase it to force a full retraining | [R5](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw) (`erase-part ddr`) | [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) (`sbl1_load_ddr_training_data`, `DDR Training Restore`) · erase effect: **G** |
| `VarStore` (no file) | UEFI variables: boot entries, settings, UEFI secure-boot keys; erase it to reset UEFI settings | [R5](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw) (`erase-part VarStore`) | **G** |
| `FATTEST` (`fat12test.bin`) | Test partition; Radxa's log shows `edl-ng` skipping it when the file is absent, which is harmless | [R3](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-emmc) | [R3](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-emmc) |
| `prog_firehose_ddr.elf` (not flashed) | **Firehose programmer**: signed loader that PBL runs in EDL mode to write the flash | [R5](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw) [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) | [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) (uploaded via Sahara) · signing: **G** |
| *(none)* **PBL** | Primary boot loader in the SoC's **boot ROM**: not in the package, cannot be read out or replaced | – | [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) |

#### Where they come from and whether you can replace them

| Image(s) | Files | Origin | Can you replace it? | Ref. |
|---|---|---|---|---|
| PBL | – | Boot ROM | ❌ never | [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) |
| XBL, XBL_CONFIG, SHRM, AOP, TZ, DEVCFG, HYP, QUP, CPUCP | `xbl.elf`, `xbl_config.elf`, `shrm.elf`, `aop.mbn`, `tz.mbn`, `devcfg.mbn`, `hypvm.mbn`, `qupv3fw.elf`, `cpucp.elf` | Qualcomm binaries in Radxa's build ("modified Qualcomm Linux boot firmware"); XBL_CONFIG carries **board-specific** settings | ❌ (only re-sign them for secure boot) | [R20](https://lkml.iu.edu/2510.3/11431.html) [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) |
| UEFI, ImageFv | `uefi.elf`, `imagefv.elf` | Radxa-modified EDK II | ⚠️ U-Boot instead (section 5.2) | [R11](https://forum.radxa.com/t/radxa-dragon-q6a-firmware-snapshot/28886) [R18](https://dragonwingdocs.qualcomm.com/System/Boot/u-boot-on-qualcomm-linux) |
| SMBIOS, PLAT | `smbios.bin`, `Fat12.bin` | Radxa board data | ❌ | [R4](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) · origin: **G** |
| ddr, VarStore | – | Written on the board | Erase to reset | [R5](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw) |

File and label names are taken from Radxa's documented flashing logs; check the `rawprogram0.xml` of your snapshot, since names can change between releases.

**Steps to get and boot them:**

1. Download the firmware snapshot only from Radxa's [download page](https://docs.radxa.com/en/dragon/q6a/download) or the official [firmware snapshot thread](https://forum.radxa.com/t/radxa-dragon-q6a-firmware-snapshot/28886). Match it to your OS (Ubuntu 24.04 → 260120, Ubuntu 26.04 → 260916): exact links and commands in [section 4.2](#42-download-ubuntu-radxa-os-and-the-matching-firmware). Avoid third-party mirrors: on an unfused board, whatever you flash becomes your chain of trust.
2. Unzip and look inside before flashing, with [list_rawprogram.py](list_rawprogram.py):

    ```bash
    unzip dragon-q6a_flat_build_*.zip
    python3 list_rawprogram.py flat_build/spinor/dragon-q6a/rawprogram0.xml
    # label  file  start  size KiB  role / check  (+ SHA-256 of each file, keep it as your record)
    # exits with an error if any entry would write sec.elf to secdata (fuse blowing)
    ```

    Tested on a small example XML; the output columns are label, file, start sector, size, boot role and SHA-256.

3. Optional: inspect a file, e.g. `readelf -l xbl.elf` (ELF program headers = the segments PBL loads and hash-checks) or `strings tz.mbn | grep -m3 QC_IMAGE_VERSION`.
4. Enter EDL and flash all of them in one go (section 4.3): `sudo edl-ng --memory=spinor --loader=prog_firehose_ddr.elf rawprogram rawprogram0.xml patch0.xml`.
5. Power-cycle with UART connected and check each one in the boot log: `XBL Config`, `SHRM`, `AOP`, `QSEE Dev Config`, `QSEE`, `CPUCPFW`, `QHEE`, `APPSBL` → `Image Load, Start` … `Image Loaded` (section 3.3), then run [parse_boot_log.py](parse_boot_log.py).

**Why not take them from somewhere else?**

- **Qualcomm Linux (`meta-qcom`)** has a boot-firmware recipe for the QCS6490 (`firmware-qcom-boot-qcs6490`), but it targets Qualcomm's **RB3 Gen 2** kit [R19](https://layers.openembedded.org/layerindex/branch/wrynose/layer/meta-qcom/). XBL config, the CDT and DDR settings are **board-specific**, and the Dragon boots from SPI NOR with Radxa's UEFI. RB3 Gen 2 binaries are therefore not expected to boot the Dragon; at best you learn from comparing the two packages. On an unfused board a failed experiment is recoverable through EDL by re-flashing Radxa's zip.
- **linux-firmware** contains the *subsystem* firmware (DSPs etc., loaded later by Linux through secure PIL), not the boot chain.
- **Building them:** not possible; Qualcomm doesn't publish their source. What you *can* do with them is **sign** them with your own keys for secure boot (Qualcomm SecTools, licensed guides; see [Secure-Boot](../Secure-Boot/README.md)) ⛔ once fused.
- **Don't commit these binaries to Git**: they are Qualcomm/Radxa proprietary files under their licences. Keep the zip and your SHA-256 list locally.

### 4.5 Flash the Ubuntu image to your boot media

| Boot media | Image variant | How | Ref. |
|---|---|---|---|
| **microSD card** or **USB drive** (from a PC) | `_512` | balenaEtcher (accepts `.img.xz` directly), or the commands below | [R15](https://docs.radxa.com/en/dragon/q6a/download) |
| **eMMC / NVMe / microSD** from a running Dragon | `_512` | Radxa's guides write the image with `edl-ng` on the board itself | [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) · [R3](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-emmc) |
| **NVMe** via EDL from a PC | `_512` | `edl-ng --loader prog_firehose_ddr.elf --memory nvme write-sector 0 <image>_512.img` | [Radxa NVMe guide](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-nvme) |
| **UFS module** via EDL from a PC | `_4096` | `edl-ng --loader prog_firehose_ddr.elf --memory ufs write-sector 0 <image>_4096.img` | [R2](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-ufs) |

microSD from a Linux PC (double-check the device name: `dd` overwrites whatever you point it at):

```bash
lsblk                                   # find the card, e.g. /dev/sdX (NOT your PC's disk)
xzcat radxa-dragon-midstream_resolute_gnome_r8.output_512.img.xz | sudo dd of=/dev/sdX bs=4M conv=fsync status=progress
sync
```

For the EDL `write-sector` commands, extract the image first (`xz -dk <image>.img.xz`), use `prog_firehose_ddr.elf` from the matching firmware zip, and enter EDL as in section 4.1. Insert the media, power on, and the first boot expands the root filesystem. Login details are in Radxa's getting-started guide and release notes for your image.

## 5. Build it yourself: what is possible

| Component | Image | Buildable? | How | Ref. |
|---|---|---|---|---|
| PBL | (ROM) | ❌ | ROM | [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) |
| XBL, XBL config, SHRM, AOP, QTEE, devcfg, CPUCP, hypervisor | `xbl.elf`, `xbl_config.elf`, `shrm.elf`, `aop.mbn`, `tz.mbn`, `devcfg.mbn`, `cpucp.elf`, `hypvm.mbn` | ❌ binaries from Qualcomm (Radxa ships a modified build) | You can only **sign** them with your keys for secure boot (SecTools, licensed guides) | [R20](https://lkml.iu.edu/2510.3/11431.html) [R22](https://dragonwingdocs.qualcomm.com/System/Security/debug-qualcomm-tee-and-secure-devices) |
| UEFI (EDK II) | `uefi.elf`, `imagefv.elf` | ❌ binary in Radxa's firmware | Replace with U-Boot (below) if you want source | [R1](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) |
| **U-Boot** | `u-boot.bin` (you build it) | ✅ | Qualcomm documents U-Boot as an alternative to EDK II on QCS6490 (`qcs6490_defconfig`); Qualcomm lists UFS as the supported storage, so on the Dragon (SPI NOR boot) treat it as **advanced/experimental** | [R18](https://dragonwingdocs.qualcomm.com/System/Boot/u-boot-on-qualcomm-linux) [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) |
| **systemd-boot / UKI** | `systemd-bootaa64.efi`, UKI `.efi` on the ESP | ✅ | From your distribution or Yocto | [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) |
| **Linux kernel + DTB** | `Image`, `qcs6490-radxa-dragon-q6a.dtb` | ✅ | Mainline Linux has `qcs6490-radxa-dragon-q6a.dts` | [R20](https://lkml.iu.edu/2510.3/11431.html) |
| **Root filesystem** | OS image (`.img`) | ✅ | Radxa build scripts (Ubuntu), Armbian, or Yocto (Qualcomm Linux `meta-qcom`) | [R10](https://docs.radxa.com/en/dragon/q6a/low-dev/build) [R19](https://layers.openembedded.org/layerindex/branch/wrynose/layer/meta-qcom/) |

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

| # | Experiment | What you learn | Images involved | Ref. |
|---|---|---|---|---|
| 1 | Capture two cold-boot logs: **right after flashing** and **a later boot**; run the script on both | Full DDR training vs training restore (time difference) | `xbl.elf`, `xbl_config.elf`, `shrm.elf`, `ddr` partition | [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) |
| 2 | Note every `Image Load` line | Which firmware images exist and in which order XBL authenticates them | all of 4.4 | [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) |
| 3 | `sudo cat /proc/iomem` and `ls /sys/firmware/devicetree/base/reserved-memory/` | DDR regions Linux may **not** touch: carve-outs for QTEE, hypervisor, DSPs, modem-like subsystems (memory isolation in practice) | `tz.mbn`, `hypvm.mbn` | [R9](https://dragonwingdocs.qualcomm.com/System/Security/security-features) · carve-out naming: **G** |
| 4 | `dmesg \| grep -iE 'psci\|scm\|qcomtee\|remoteproc'` | Linux talking to the secure world (PSCI, SCM/SMC calls, QTEE driver, secure PIL) | `tz.mbn` | [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) [R9](https://dragonwingdocs.qualcomm.com/System/Security/security-features) |
| 5 | `systemd-analyze` + total XBL time from the script | Full boot-time budget: ROM → XBL → UEFI → kernel → user space | all | [R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) [R8](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) |
| 6 | Boot with no OS media inserted | Where the boot stops (UEFI shell / boot menu): proves the firmware runs from SPI NOR on its own | `uefi.elf` | [R17](https://docs.radxa.com/en/dragon/q6a) · **G** |
| 7 | Hold the EDL button at power-on with UART connected | PBL goes to EDL instead of loading XBL: the log stops after PBL | PBL | [R16](https://docs.radxa.com/en/dragon/q6a/hardware-use/edl) [R7](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) |

## 7. Security notes

- The **UART boot log is an information leak** (secure-boot state, serial number, OEM ID, versions): production devices disable or lock it.
- **EDL** stays reachable after fusing, but then only **signed** firehose programmers run.
- Flashing firmware from untrusted sources replaces your whole chain of trust on an unfused board: use only Radxa's official snapshots or images you built.

## References

| Ref. | Source | Used for |
|---|---|---|
| R1 | [Radxa: Install system to microSD from USB (flashing log)](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-microsd) | `uefi.elf`, `aop.mbn`, `tz.mbn`, `cpucp.elf`, `shrm.elf`, `imagefv.elf`, `gpt_backup0.bin`, patch step |
| R2 | [Radxa: Install system to UFS (flashing log)](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-ufs) | `devcfg.mbn`, `hypvm.mbn`, `qupv3fw.elf`; UFS 4096-byte images |
| R3 | [Radxa: Install system to eMMC (flashing log)](https://docs.radxa.com/en/dragon/q6a/getting-started/install-system/usb-system/usb-emmc) | `gpt_main0.bin`, `fat12test.bin` skipped |
| R4 | [Radxa forum: flashing log of firmware 260120](https://forum.radxa.com/t/bluescreen-followed-by-endless-boot-loop-on-armbian/30782) | `smbios.bin`, `Fat12.bin`, `xbl.elf`, `xbl_config.elf`, `aop.mbn`, `tz.mbn`, firehose upload via Sahara |
| R5 | [Radxa: Flashing BIOS firmware](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw) | `edl-ng` commands, `prog_firehose_ddr.elf`, `erase-part ddr / uefi / devcfg / xbl / VarStore` |
| R6 | [Qualcomm: Troubleshoot using the PBL/XBL log](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) | Log names (`SBL1`, `SHRM`, `AOP`, `QSEE`, `QHEE`, `CPUCPFW`, `APPSBL`), DDR training |
| R7 | [Qualcomm: Boot architecture](https://dragonwingdocs.qualcomm.com/System/Boot/boot-architecture) | PBL loads XBL into internal memory, XBL inits DDR, XBL_CFG, U-Boot alternative |
| R8 | [Qualcomm: APSS cold boot flow](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) | Stage order, exception levels, QTEE → hypervisor → UEFI → systemd-boot → kernel |
| R9 | [Qualcomm: Security features](https://dragonwingdocs.qualcomm.com/System/Security/security-features) | QTEE, access control, secure PIL |
| R10 | [Radxa: Build guide](https://docs.radxa.com/en/dragon/q6a/low-dev/build) | Kernel/image build, `qupv3fw.elf` in `/lib/firmware/qcom/qcm6490/` |
| R11 | [Radxa forum: Dragon Q6A firmware snapshot](https://forum.radxa.com/t/radxa-dragon-q6a-firmware-snapshot/28886) | Firmware releases, `rsetup`, UEFI embedded DTB updates |
| R12 | [Radxa: UART debug](https://docs.radxa.com/en/dragon/q6a/system-config/uart-debug) | Pins 6/8/10, 115200 baud |
| R13 | [Radxa forum: DDR problem (UART log)](https://forum.radxa.com/t/radxa-dragon-q6a-with-ddr-problem/29863) | `QC_IMAGE_VERSION_STRING`, `Boot Interface: SPI`, `Secure Boot: Off` |
| R14 | [Radxa forum: DDR_ABORT after first boot](https://forum.radxa.com/t/dragon-q6a-ddr-abort-only-rank-1-of-memory-device-detected-after-first-boot/31080) | DDR failure inside XBL |
| R15 | [Radxa: Downloads](https://docs.radxa.com/en/dragon/q6a/download) | Firmware ↔ OS version matching |
| R16 | [Radxa: Entering EDL mode](https://docs.radxa.com/en/dragon/q6a/hardware-use/edl) | EDL button, USB A-to-A connection |
| R17 | [Radxa: Dragon Q6A product page](https://docs.radxa.com/en/dragon/q6a) | 32 MB QSPI NOR, storage options, supported OSs |
| R18 | [Qualcomm: U-Boot on Qualcomm Linux](https://dragonwingdocs.qualcomm.com/System/Boot/u-boot-on-qualcomm-linux) | `qcs6490_defconfig`, UFS support |
| R19 | [OpenEmbedded layer index: meta-qcom](https://layers.openembedded.org/layerindex/branch/wrynose/layer/meta-qcom/) | `firmware-qcom-boot-qcs6490` for RB3 Gen 2 |
| R20 | [LKML: Dragon Q6A device tree submission](https://lkml.iu.edu/2510.3/11431.html) | Mainline DTS; board ships a modified Qualcomm Linux boot firmware |
| R21 | [Qualcomm: Set the QFPROM fuses](https://dragonwingdocs.qualcomm.com/System/Security/set-the-qfprom-fuses) | Fuse table, secure-boot enable |
| R22 | [Qualcomm: Debug QTEE and secure devices](https://dragonwingdocs.qualcomm.com/System/Security/debug-qualcomm-tee-and-secure-devices) | APDP / debug policy, SecTools secure-debug |

**G** = general knowledge of Qualcomm and UEFI platforms; not stated in the sources above. Confirm on your board (UART log, `rawprogram0.xml`, `dmidecode`, `mdir`).
