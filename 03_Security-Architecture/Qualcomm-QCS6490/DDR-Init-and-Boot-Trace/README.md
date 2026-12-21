# Qualcomm QCS6490 DDR init and boot trace (Dragon Q6A)

[← QCS6490 features](../README.md) · Related: [Firmware-and-Boot](../Firmware-and-Boot/README.md) (UART wiring, flashing, full boot timeline)

> [!WARNING]
> **Heads-up: how this content was made.** Written from **public documents** with the help of **Claude** (Anthropic's AI assistant). The sources are Qualcomm Dragonwing boot and LPDDR pages, Radxa documentation and forum posts, the Linux kernel, and public LPDDR training descriptions from Cadence, Microchip and AMD. **No Qualcomm NDA material is used.** Qualcomm's DDR driver (DSF) is closed, so the inside of each step is explained from **general LPDDR knowledge**, marked **G**. The script and its 3 tests were run; the two sample logs are copied from public posts, not from my board.

**What this page gives you:**

1. Why DDR needs "init" and "training" at all.
2. Where on the QCS6490 it happens: before any RAM works, inside XBL.
3. Every DDR line of a real Qualcomm boot log, explained, with timings.
4. A script that pulls the DDR part out of **your** UART log, and labs to see full training versus restore on your Dragon Q6A.
5. What Linux shows about DDR after boot.
6. How to read a DDR failure (`DDR_ABORT`).
7. The security angles.

## 1. Why DDR needs init and training

DRAM chips are "dumb". After power-on they don't know their speed, latency or drive strength. At 5500 MT/s (the speed Radxa gives for the Dragon Q6A's LPDDR5), one data bit lasts about **0.18 ns**. Tiny differences in PCB trace length, temperature and voltage shift the signals by more than that.

So the SoC's **DDR controller** and **PHY** (the analog I/O block) must first set the chip up, then **measure** where each signal's "eye" (its valid window) is, and place the sampling point in its centre. That measuring is **training**.

| Item on the Dragon Q6A | Value | Ref. |
|---|---|---|
| Memory | LPDDR5, 4/6/8/12/16 GB, soldered on the board | [R1](https://docs.radxa.com/en/dragon/q6a) |
| Bus | 2 channels × 16 bit | [R2](https://www.qualcomm.com/internet-of-things/products/q6-series/qcs6490) |
| SoC support | LPDDR5 at 3200 MHz or LPDDR4X at 2133 MHz | [R2](https://www.qualcomm.com/internet-of-things/products/q6-series/qcs6490) |
| Board speed | Up to 5500 MT/s | [R3](https://radxa.com/products/dragon/q6a) |
| Who does it | **XBL**, the second boot stage, with Qualcomm's **DSF** (DDR System Firmware) | [R4](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) [R5](https://dragonwingdocs.qualcomm.com/Linux/devices/iq9075-evk/peripherals-interfaces/LPDDR_memory) |

### 1.1 The general LPDDR5 bring-up sequence (G)

This is the standard JEDEC LPDDR5 order (JESD209-5, a paid standard, so it is named only here). Public LPDDR5 model and controller documents list the same steps ([R10](https://www.cadence.com/en_US/home/tools/system-design-and-verification/verification-ip/simulation-vip/memory-models/dram/lpddr5.html) [R11](https://community.cadence.com/cadence_blogs_8/b/fv/posts/device-trainings-for-high-speed-drams) [R12](https://onlinedocs.microchip.com/oxy/GUID-FF8061A7-7A15-470F-A6F5-E733C24D85F0-en-US-11/GUID-ADB89B4C-E615-4A2A-9AC1-9E840AC2D9E0.html)).

```mermaid
sequenceDiagram
    participant XBL as XBL + DSF (CPU, running from SRAM)
    participant PHY as DDR controller + PHY (in the SoC)
    participant DRAM as LPDDR5 chip
    XBL->>PHY: power rails on (PMIC), clocks at a safe low speed
    XBL->>PHY: program timing parameters (from CDT / XBL config)
    PHY->>DRAM: RESET_n released, wait tINIT, start clock
    PHY->>DRAM: ZQ calibration (tune output drivers and termination)
    PHY->>DRAM: mode-register writes (latency, drive, ODT)
    PHY->>DRAM: mode-register reads: vendor, type, density
    Note over PHY,DRAM: TRAINING, low frequency first
    PHY->>DRAM: 1 command bus training (CA/CS vs CK, Vref CA)
    PHY->>DRAM: 2 WCK2CK leveling (write clock vs command clock)
    DRAM->>PHY: 3 read gate / RDQS training (when to open the read window)
    DRAM->>PHY: 4 read DQ calibration (known pattern, per-bit deskew, Vref DQ)
    PHY->>DRAM: 5 write training (write, read back, centre DQ, Vref DQ)
    Note over PHY,DRAM: switch frequency set point (FSP), repeat 1-5 at higher speeds
    XBL->>XBL: save results (Qualcomm: 'ddr' partition), RAM usable
```

| # | Training step (LPDDR5 name) | What it aligns | Why it's needed |
|---|---|---|---|
| 0 | **ZQ calibration** | Output driver strength and on-die termination, against an external precision resistor | Clean edges, even as temperature and voltage change |
| 1 | **Command bus training (CBT)** | Command/address and chip-select signals to the clock CK, plus the CA reference voltage | The DRAM must read commands correctly before anything else works |
| 2 | **WCK2CK leveling** (LPDDR5's form of write leveling) | The fast write clock WCK to CK at the DRAM | Board traces delay the clocks by different amounts |
| 3 | **Read gate / RDQS training** | When the controller opens its window for the returning read strobe | It must not sample noise before the strobe arrives |
| 4 | **Read DQ calibration** | Each read data bit to the strobe (per-bit deskew), plus the controller's DQ reference voltage | The DRAM sends a known pattern; the PHY slides its sampling point to the middle of the eye |
| 5 | **Write training** | Each write data bit to WCK, plus the DRAM's DQ reference voltage | Write a pattern, read it back through the FIFO, and find the passing window |
| 6 | **Per frequency set point** | Steps 1–5 again at each speed | LPDDR5 keeps settings for up to three operating frequencies in its mode registers ([R10](https://www.cadence.com/en_US/home/tools/system-design-and-verification/verification-ip/simulation-vip/memory-models/dram/lpddr5.html)), so it can switch speed fast later |

Training takes time, because each step sweeps delays and voltages. That's why Qualcomm **saves the results** and only **restores** them on later boots (section 3).

## 2. Where it happens on the QCS6490

Until DDR works, the only RAM is the small **internal SRAM (IMEM)**. So PBL and the first part of XBL run there, and everything big waits.

```mermaid
flowchart TD
    PON([Power on]) --> PBL["PBL (boot ROM)<br/>loads + authenticates XBL"]
    PBL --> X1["XBL in internal SRAM<br/>pre-DDR device tree, platform ID"]
    X1 --> SHRM["load SHRM firmware<br/>(DDR subsystem's own controller)"]
    SHRM --> CDT["load CDT<br/>(board ID + DDR parameters)"]
    CDT --> PRE["sbl1_hw_pre_ddr_init<br/>clocks, PMIC rails"]
    PRE --> LTD["sbl1_load_ddr_training_data<br/>read 'ddr' partition (SPI NOR)"]
    LTD --> INIT["sbl1_ddr_set_params + sbl1_ddr_init<br/>detect LP5, read vendor + ranks,<br/>Row Hammer check"]
    INIT --> Q{"valid saved<br/>training data?"}
    Q -- yes --> RES["Training RESTORE<br/>(tens of ms)"]
    Q -- "no (first boot, erased,<br/>changed board)" --> FULL["FULL training<br/>(much longer, then saved)"]
    RES --> POST["DDR - Image Load<br/>RAM usable: QTEE, hypervisor,<br/>UEFI are loaded into DDR"]
    FULL --> POST
    INIT -- "chip not answering /<br/>training fails" --> ABORT["DDR_ABORT<br/>error handler, board stays in XBL"]
```

Most step names in this diagram come straight from Qualcomm's public sample log ([R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log)). What each step does inside is **G**. The `ddr` partition on the 32 MB SPI NOR holds the saved training data, and Radxa documents erasing it ([R7](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw)).

## 3. Every DDR line of a real log, explained

Qualcomm's public sample log ([R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log)) is copied in [sample_ddr_restore.txt](sample_ddr_restore.txt). Note that this board had **LPDDR4 and UFS**. On the Dragon Q6A, expect `LP5 DDR detected` and `Boot Interface: SPI` ([R8](https://forum.radxa.com/t/radxa-dragon-q6a-with-ddr-problem/29863)).

**How to read the lines:**
- `B` = microseconds since power-on reset.
- `D` = how long that step took.
- `S` = information.

| Time | Log line | What happens | Source of meaning |
|---|---|---|---|
| 258.6 ms | `DTB Found: [pre-ddr]…` | XBL finds the small device tree it needs **before** DDR | R6 + G |
| 410.8 ms | `SHRM - Image Load` (35 752 bytes) | Loads firmware for the DDR subsystem's own controller. It handles DDR frequency switches later. | R6 + G |
| 435.5 ms | `CDT - Image Load`, `CDT Version:3,Platform ID:32…` | Configuration Data Table: board identity and DDR parameters | R6 + G |
| took 339.3 ms | `sbl1_hw_pre_ddr_init` | Hardware set-up before DDR: clocks and PMIC rails. The longest pre-DDR step. | R6 + G |
| took 2.9 ms | `sbl1_load_ddr_training_data` | Reads the saved training results | R6 |
| 803.0 ms | `Pre_DDR_clock_init` | Starts DDR clocks at a safe speed | R6 + G |
| took 12.9 ms | `sbl1_ddr_set_params` | Programs controller and PHY timings | R6 + G |
| 814.7 ms | `sbl1_ddr_init, Start` | **DDR init begins** | R5 R6 |
| 818.2 ms | `LP4 DDR detected` | Memory type identified (`LP5` on the Q6A) | R5 R8 |
| 832.8 ms | `eCDT MRR - Data Starting Address: …` | Mode-register reads (MRR) stored in an extended CDT | R6 + G |
| 838.4 ms | `DSF version = 262.0.46` | Version of Qualcomm's DDR System Firmware | R5 R6 |
| 841.8 ms | `Manufacturer ID = 1, Device Type = 7` | DRAM vendor from mode register MR5. ID 1 = Samsung in the kernel's JEDEC table ([R9](https://github.com/torvalds/linux/blob/master/drivers/memory/jedec_ddr.h)). Qualcomm says to check the ID against its preferred vendor list. | R5 R9 |
| 845.4 ms | `Rank 0 size = 2048 MB, Rank 1 size = 4096 MB` | Density per rank (chip select). The sum is the installed RAM. | R5 R6 |
| 850–886 ms | `Row Hammer Check : … for CH0 & CS0` (×4) | Reads each channel/rank's Row Hammer capability from a mode register | R6 + G |
| took 81.9 ms | `sbl1_ddr_init` | Init finished | R6 |
| 904.3 ms | `do_ddr_training, Start` | Training phase starts | R6 |
| 945.5 ms | `DDR: Start of DDR Training Restore` | **Restore**: the saved results are reused | R6 |
| 949.1 ms | `Current DDR Freq = 1709 MHz` / `Max enabled DDR Freq = 2092 MHz` | Speed now, and the highest speed enabled for this board | R5 R6 |
| took 51.1 ms | `do_ddr_training, Delta` | The whole training phase, in restore mode | R6 |
| 996.3 ms | `DDR - Image Load, Start` | **First image loaded into DDR: RAM works from here** | R6 |
| took 22.1 ms | `sbl1_post_ddr_init` | Set-up that needs RAM | R6 |

**In this sample:**
- From power-on to usable DDR took **about 1.0 s**.
- The DDR part itself (init + restore) took about **133 ms**.
- Most of the rest was the pre-DDR hardware set-up.

## 4. See it on your board

### 4.1 Capture the log

Wire the UART and capture with `picocom -b 115200 --logfile bootlog.txt /dev/ttyUSB0` (full steps in [Firmware-and-Boot §3](../Firmware-and-Boot/README.md#3-read-the-boot-log-over-uart)). Then:

```bash
grep -nE "ddr|DDR|Rank|Freq|Row Ham|DSF|CDT|SHRM" bootlog.txt     # quick look
python3 ddr_trace.py bootlog.txt                                 # DDR card + explained steps + verdict
python3 ddr_trace.py bootlog.txt --csv > ddr_steps.csv           # for a spreadsheet
python3 -m pytest -q test_ddr_trace.py                           # 3 passed
```

Output on the public sample (shortened):

```text
DDR card:
  DRAM type               LP4
  Vendor (MR5)            1 = Samsung
  Ranks                   rank 0: 2048 MB, rank 1: 4096 MB
  Total                   6144 MB
  DSF version             262.0.46
  Frequency               1709 MHz now, 2092 MHz max enabled
  Training                RESTORE (saved data reused)
  Row Hammer checks       4
  DDR init took           81.9 ms
  Training took           51.1 ms
  Power-on -> DDR usable  996.3 ms

Steps (B = time since power-on, D = duration of the step):
  B at       814.7 ms  sbl1_ddr_init, Start          <- DDR init starts: power-up sequence, reset, ZQ calibration, mode registers
  B at       818.2 ms  LP4 DDR detected              <- DRAM answered: the memory type was identified
  ...
  B at       945.5 ms  DDR: Start of DDR Training Restore   <- Training RESTORE: saved results reused, no full training
  B at       996.3 ms  DDR -  Image Load, Start      <- First image loaded INTO DDR: RAM works from here on
Verdict:
  DDR is up; XBL starts loading images into DDR at 996.3 ms.
```

The step explanations the script prints are this page's (**G**), not Qualcomm's text.

### 4.2 Labs

| # | Experiment | How | What you should see | Risk |
|---|---|---|---|---|
| 1 | **Your DDR card** | Capture a cold boot; run `ddr_trace.py` | `LP5`, your vendor ID, ranks adding up to your RAM size (e.g. 8192 MB), DSF version, frequencies | ✅ read-only |
| 2 | **Cold boot vs reboot** | Log a power-on, then `sudo reboot` and log again; run `python3 ddr_trace.py cold.txt reboot.txt` | Whether XBL redoes DDR init on a warm reset, and how long each takes | ✅ |
| 3 | **Full training vs restore** | 1. Enter EDL mode.<br/>2. Run `sudo edl-ng --memory spinor -l prog_firehose_ddr.elf erase-part ddr` (Radxa's command, [R7](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw)).<br/>3. Power on and log `first.txt`.<br/>4. Power-cycle and log `second.txt`.<br/>5. Run `python3 ddr_trace.py first.txt second.txt`. | **G:** the first boot trains fully (a longer `do_ddr_training`, no "Restore") and saves new data. The second boot restores. The compare table shows the time saved. | ⚠️ Erase **only** `ddr`, never `xbl`/`uefi`/`devcfg`. Radxa warns that erased boot firmware stops booting until you re-flash. Recover by re-flashing the snapshot ([Firmware-and-Boot §4.3](../Firmware-and-Boot/README.md)). |
| 4 | **Hot vs cold board** | Repeat lab 3 after 30 min of `stress-ng --cpu 8`, then from cold | Whether the restore still passes and the training time changes when the board is hot versus cold | ✅ |
| 5 | **Linux view** | Run the commands in section 5 | RAM in Linux is less than the rank total: carve-outs for QTEE, hypervisor and firmware | ✅ |
| 6 | **DDR speed changes at run time** | Watch the interconnect summary while idle and under `stress-ng --vm 2 --vm-bytes 1G` | Bandwidth votes go up under load. **G:** on Qualcomm, Linux votes for bandwidth and the firmware (AOP/SHRM) picks the DDR frequency. | ✅ needs debugfs |
| 7 | **Memory test** | `sudo apt install memtester` then `sudo memtester 1G 2` | All tests "ok". Any failure on a board that trained OK points at marginal DDR. | ✅ |

## 5. What Linux shows after boot

```bash
free -h; grep -E "MemTotal|MemAvailable" /proc/meminfo     # usable RAM (less than ranks total)
sudo grep -i "System RAM" /proc/iomem                       # RAM ranges; gaps = reserved carve-outs
ls /sys/firmware/devicetree/base/reserved-memory/           # named carve-outs from the device tree
dmesg | grep -iE "Memory:|reserved|ddr"                     # kernel's memory summary
ls /sys/class/devfreq/                                      # devfreq devices (names differ per kernel)
sudo cat /sys/kernel/debug/interconnect/interconnect_summary | grep -iE "ebi|ddr|mc_virt" | head
ls /sys/devices/system/edac/mc/ 2>/dev/null                 # ECC/EDAC counters, if a driver is present
```

Qualcomm's LPDDR guide for its IQ-series boards uses `dmesg | grep -i ddr`, `/proc/meminfo`, `/proc/iomem` and EDAC counters for this ([R5](https://dragonwingdocs.qualcomm.com/Linux/devices/iq9075-evk/peripherals-interfaces/LPDDR_memory)). Its frequency path `/sys/class/devfreq/soc:qcom,cpu-llcc-ddr-bw/` is for Qualcomm Linux on those boards. On the Q6A, check what `ls /sys/class/devfreq/` shows on your image (**G**).

**Why MemTotal is smaller than your RAM:** the rank sizes in the XBL log are the **physical** RAM. Linux only gets what's left after the secure-world and firmware carve-outs (QTEE, hypervisor, modem/DSP/GPU firmware regions) and the kernel's own reservations. Look at the `reserved-memory` nodes to see each one (**G**).

## 6. When it fails: reading `DDR_ABORT`

A public Radxa post shows a Dragon Q6A where the chip is detected and DDR init then aborts ([R8](https://forum.radxa.com/t/radxa-dragon-q6a-with-ddr-problem/29863)). Its lines are in [sample_ddr_abort.txt](sample_ddr_abort.txt):

```text
B -    678991 - LP5 DDR detected
B -    694027 - DDR_ABORT: REASON=NO_MEMORY_DEVICE_DETECTED,FREQ=DC,CHANNEL=0,CHIPSELECT=DC,BYTE=DC,BIT=DC,LIMIT=0x0,VALUE=0
B -    699944 - Error code 84 at boot_platforminfo.c Line 76
```

| Field | Meaning (G, from the field names) |
|---|---|
| `REASON` | What failed. Public Q6A posts show `NO_MEMORY_DEVICE_DETECTED` and `ONLY_RANK_1_OF_MEMORY_DEVICE_DETECTED` ([R8](https://forum.radxa.com/t/radxa-dragon-q6a-with-ddr-problem/29863) [R13](https://forum.radxa.com/t/dragon-q6a-ddr-abort-only-rank-1-of-memory-device-detected-after-first-boot/31080)) |
| `FREQ` | Frequency of the failing step; `DC` = don't care / not applicable |
| `CHANNEL`, `CHIPSELECT` | Which of the 2 channels and which rank |
| `BYTE`, `BIT` | Which byte lane and data bit, when a training step fails on one signal |
| `LIMIT`, `VALUE` | The pass limit, and the measured value |

**What to try, in order:**

1. **Check the power supply.** One forum user fixed the same symptom by replacing a faulty 12 V adapter ([R8](https://forum.radxa.com/t/radxa-dragon-q6a-with-ddr-problem/29863)).
2. **Re-flash Radxa's SPI firmware snapshot** in EDL mode. Radxa staff say the board can't be permanently bricked this way ([R8](https://forum.radxa.com/t/radxa-dragon-q6a-with-ddr-problem/29863)).
3. **Erase `ddr`** so that stale training data isn't restored (lab 3), then boot again.
4. **Ask Radxa for an RMA.** If the abort persists, the forum replies point to a memory hardware fault ([R8](https://forum.radxa.com/t/radxa-dragon-q6a-with-ddr-problem/29863) [R13](https://forum.radxa.com/t/dragon-q6a-ddr-abort-only-rank-1-of-memory-device-detected-after-first-boot/31080)).

Qualcomm's own troubleshooting list for its IQ-series boards ([R5](https://dragonwingdocs.qualcomm.com/Linux/devices/iq9075-evk/peripherals-interfaces/LPDDR_memory)) covers three cases:

| Symptom | What it suggests | What to check |
|---|---|---|
| No DDR lines at all | DRAM not detected | Supply voltages |
| Hang after detection | Training problem | Temperature and voltage stability, signal integrity; also try a lower frequency (if that boots, the cause is signal integrity) |
| Crashes later | Runtime instability | Cooling and power |

## 7. Security notes

| Topic | Why it matters | Status |
|---|---|---|
| **Saved training data on SPI NOR** | XBL reads the `ddr` partition **before** RAM works and uses it to set the PHY timing. The public Qualcomm pages don't say whether it is signed or integrity-checked. On an unfused board, anyone with EDL access can erase or replace it. At worst that means a board that won't boot or runs with marginal timings. | ❓ Treat it as an open threat-model question. Don't assume it's protected. |
| **UART leaks hardware identity** | The log prints DRAM vendor, ranks, DSF version and platform IDs. That helps an attacker fingerprint the device and pick exploits. | Close or lock the UART on production devices (see [Firmware-and-Boot §7](../Firmware-and-Boot/README.md#7-security-notes)) |
| **Row Hammer** | XBL logs a Row Hammer capability check per channel and rank ([R6](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log)). Rowhammer lets one process flip bits in a neighbour's memory, including across the normal-world/secure-world boundary. | Log the check lines on your board; see [SoC hardware attacks: Rowhammer](../../../18_SoC-Hardware-Attacks/01-Attack-Types.md) |
| **Ramdump on failure** | After a DDR error, a public Q6A log shows `Ramdump allowed. Trying to enter DLOAD` ([R13](https://forum.radxa.com/t/dragon-q6a-ddr-abort-only-rank-1-of-memory-device-detected-after-first-boot/31080)). Memory dumps over USB are a data-leak path. | **G:** check that debug/ramdump is disabled on fused production parts (APDP, see [Secure-Boot](../Secure-Boot/README.md)) |
| **DRAM is outside the SoC** | Secrets in DDR can be read by physical attacks: cold boot, or bus interposers on boards with socketed parts. The secure-world carve-outs are protected by access control **inside** the SoC, not against probing the chip. | **G:** keep keys in the TEE or hardware key store, not in plain DDR |

## References

| Ref. | Source | Used for |
|---|---|---|
| R1 | [Radxa: Dragon Q6A product page](https://docs.radxa.com/en/dragon/q6a) | LPDDR5, 4–16 GB |
| R2 | [Qualcomm: QCS6490 product page](https://www.qualcomm.com/internet-of-things/products/q6-series/qcs6490) | 2 channels × 16 bit, LPDDR5 3200 MHz / LPDDR4X 2133 MHz |
| R3 | [Radxa: Dragon Q6A overview](https://radxa.com/products/dragon/q6a) | Up to 5500 MT/s |
| R4 | [Qualcomm: APSS cold boot flow](https://dragonwingdocs.qualcomm.com/System/Boot/apss-cold-boot-flow) | XBL initialises DDR |
| R5 | [Qualcomm: LPDDR memory (IQ-9075 EVK)](https://dragonwingdocs.qualcomm.com/Linux/devices/iq9075-evk/peripherals-interfaces/LPDDR_memory) | DSF, DDR log lines, PVL, Linux checks, troubleshooting |
| R6 | [Qualcomm: Troubleshoot using the PBL/XBL log](https://dragonwingdocs.qualcomm.com/System/Boot/troubleshoot-using-pbl-xbl-log) | The sample log and its DDR lines |
| R7 | [Radxa: Flashing BIOS firmware](https://docs.radxa.com/en/dragon/q6a/low-level-dev/spi-fw) | `erase-part ddr`, warning about erasing boot firmware |
| R8 | [Radxa forum: Dragon Q6A with DDR problem](https://forum.radxa.com/t/radxa-dragon-q6a-with-ddr-problem/29863) | `LP5 DDR detected`, `DDR_ABORT` log, suggested fixes |
| R9 | [Linux: drivers/memory/jedec_ddr.h](https://github.com/torvalds/linux/blob/master/drivers/memory/jedec_ddr.h) | Manufacturer IDs (MR5) |
| R10 | [Cadence: LPDDR5 memory model](https://www.cadence.com/en_US/home/tools/system-design-and-verification/verification-ip/simulation-vip/memory-models/dram/lpddr5.html) | LPDDR5 training modes, frequency set points |
| R11 | [Cadence blog: Device training for high-speed DRAMs](https://community.cadence.com/cadence_blogs_8/b/fv/posts/device-trainings-for-high-speed-drams) | WCK2CK leveling = LPDDR5 write leveling |
| R12 | [Microchip: LPDDR4 initialisation steps](https://onlinedocs.microchip.com/oxy/GUID-FF8061A7-7A15-470F-A6F5-E733C24D85F0-en-US-11/GUID-ADB89B4C-E615-4A2A-9AC1-9E840AC2D9E0.html) | Typical init + training order |
| R13 | [Radxa forum: DDR_ABORT, only rank 1 detected](https://forum.radxa.com/t/dragon-q6a-ddr-abort-only-rank-1-of-memory-device-detected-after-first-boot/31080) | Second abort reason, error handler and ramdump lines |
| R14 | [LKML: Sahara DDR training data patch](https://lkml.iu.edu/hypermail/linux/kernel/2603.1/03582.html) | Another Qualcomm design: a flashless device sends its training data to the host and gets it back on later boots, to save boot time |

**G** = general DDR or Qualcomm-platform knowledge, not stated in these sources. Confirm it on your board with the labs.
