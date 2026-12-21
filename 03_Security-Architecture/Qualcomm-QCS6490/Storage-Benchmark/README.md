# Storage benchmark: NVMe vs UFS vs microSD vs USB on the Dragon Q6A

[← QCS6490 features](../README.md)

> [!WARNING]
> **Heads-up: how this content was made.** This page and its scripts were written **with the help of Claude** (Anthropic's AI assistant). The scripts were run on a Linux VM, not yet on the board. The board numbers below come from Radxa's own docs; fill in your own with the scripts. Check everything before you rely on it.

This folder holds one script that runs **the same six fio tests** on every storage device of the
Radxa Dragon Q6A (QCS6490), so the numbers can be compared fairly. A second script turns the results
into Markdown tables.

| File | What it does |
|---|---|
| [storage_bench.sh](storage_bench.sh) | Runs the six fio jobs on a directory, prints the link speed and temperature, and adds the results to `results.csv` |
| [fio_parse.py](fio_parse.py) | Reads one fio JSON result and prints MB/s, IOPS and p99 latency (used by the script) |
| [compare_results.py](compare_results.py) | Turns `results.csv` into one Markdown table per test, with each device's speed relative to the slowest |

## 1. What the board has

| Medium | Interface on the Dragon Q6A | Radxa's own numbers | Source |
|---|---|---|---|
| **NVMe SSD** | M.2 M-key 2230 slot, **PCIe Gen3 x2** (about 2 GB/s ceiling). M.2 SATA SSDs don't work. | read 1649 MB/s, write 1467 MB/s | [R1], [R2] |
| **UFS module** | eMMC/UFS combo module connector | Samsung UFS 3.1 128 GB: read 1703, write 388 MB/s. Kioxia 256 GB: read 1811, write 557 MB/s (measured with `dd`) | [R3] |
| **eMMC module** | same combo connector (eMMC **or** UFS, one at a time) | (none published) | [R3] |
| **microSD** | one slot (microSD/SDHC/SDXC). The bus speed mode isn't stated; check it as in step 3. | (none published) | [R4] |
| **USB** | **one USB 3.1 OTG Type-A** (lower port of the stack) plus **three USB 2.0 Type-A**. Test USB drives on the USB 3.1 port: a USB 2.0 port caps you at about 40 MB/s. | (none published) | [R2], [R4] |
| QSPI NOR | 32 MB, holds the boot firmware. **Don't benchmark it**: writing it can brick the board. | | [R4] |

```mermaid
flowchart LR
  SoC["QCS6490"] -- "PCIe Gen3 x2" --> NVMe["M.2 2230 NVMe"]
  SoC -- "UFS 3.x / eMMC" --> UFS["UFS or eMMC module"]
  SoC -- "SD host (SDHCI)" --> SD["microSD"]
  SoC -- "USB 3.1 (lower Type-A)" --> USB3["USB 3 stick / SSD"]
  SoC -- "USB 2.0 (3 ports)" --> USB2["USB 2 (about 40 MB/s max)"]
  SoC -- "QSPI" --> NOR["32 MB NOR (boot firmware: don't test)"]
```

## 2. Why these six tests

| Test | fio settings | What it tells you |
|---|---|---|
| `seq_read_1M_qd8` / `seq_write_1M_qd8` | 1 MiB blocks, queue depth 8 | Copying big files, loading a rootfs, video: the "MB/s on the box" number |
| `rand_read_4K_qd1` / `rand_write_4K_qd1` | 4 KiB, queue depth 1 | How the device feels for boot, `apt`, databases with one thread. This is where microSD is weakest. |
| `rand_read_4K_qd32` / `rand_write_4K_qd32` | 4 KiB, queue depth 32 | How much parallelism the device can absorb (NVMe and UFS have command queues; SD and most USB sticks don't) |

Every job uses `--direct=1` (bypasses the Linux page cache), `--ioengine=libaio`, a 2-second ramp and a
fixed run time, so a device that is fast for a few seconds and then slows down (SLC cache full) shows it.
The script records **p99 latency** too: the slowest 1 % of requests, which is what you feel as stutter.

## 3. Run it on the board

```bash
sudo apt install fio            # Ubuntu / Radxa OS
lsblk -o NAME,TRAN,MODEL,SIZE,MOUNTPOINT
# NVMe -> nvme0n1   UFS -> sda.. (UFS shows up as SCSI)   microSD -> mmcblk1 (number may differ)   USB -> sdX with TRAN=usb

# mount a partition of each device that you are allowed to write a 2 GB test file on, then:
sudo ./storage_bench.sh nvme /mnt/nvme 2G 30
sudo ./storage_bench.sh ufs  /mnt/ufs  2G 30
sudo ./storage_bench.sh sd   /mnt/sd   2G 30
sudo ./storage_bench.sh usb  /mnt/usb  2G 30
python3 compare_results.py results.csv > results.md
```

- The script only writes **one test file inside the directory you give it**, and deletes it after. It never writes to the raw device.
- Use a file size larger than the device's cache (2 GB is a good start; 4 GB for an NVMe with a big SLC cache).
- Run the same device twice. If the numbers differ by more than about 10 %, look at temperature (the script prints it) and power.
- Use a 12 V / 2 A supply when an NVMe and a USB SSD are both connected. Radxa recommends at least 24 W when USB 3.1 and PCIe are fully loaded [R2].

### Check the link before you trust the number

| Medium | Command | What you want to see |
|---|---|---|
| NVMe | `cat /sys/class/nvme/nvme0/device/current_link_speed` and `current_link_width` | `8.0 GT/s PCIe` and `2` |
| UFS | `dmesg \| grep -i ufs` | gear and lane info from `ufshcd` (for example HS-G4, 2 lanes) |
| microSD | `sudo cat /sys/kernel/debug/mmc1/ios` (needs debugfs) | `timing spec: sd uhs SDR104` and the clock. `sd high-speed` means about 25 MB/s max. |
| USB | `lsusb -t` | `5000M` (USB 3) for the stick. `480M` means it's on a USB 2 port or cable. |

The script prints the NVMe and USB link itself; for UFS and microSD it tries the paths above.

## 4. Results

Fill this table from `compare_results.py`. Keep the file system the same for every row (ext4 is a
fair default).

| Medium (device, model) | Link | Seq read MB/s | Seq write MB/s | 4K QD1 read IOPS | 4K QD1 write IOPS | 4K QD32 read IOPS | 4K QD32 write IOPS |
|---|---|---|---|---|---|---|---|
| NVMe (…) | PCIe 8 GT/s x2 | | | | | | |
| UFS (…) | | | | | | | |
| microSD (…) | | | | | | | |
| USB 3 (…) | 5000 Mb/s | | | | | | |

What the script output looks like (this run was on a cloud VM's virtual disk, **not the Dragon Q6A**;
it is only here so you know the format):

```text
== sandbox-disk: /home/claude/benchtest on /dev/vda (ext4), disk /dev/vda ==
test                             MB/s       IOPS     p99_us
seq_read_1M_qd8                4068.0       4066       3719
seq_write_1M_qd8               2678.4       2676       5734
rand_read_4K_qd1                 64.0      16391         94
rand_write_4K_qd1                52.3      13394        153
rand_read_4K_qd32               703.6     180113       1303
rand_write_4K_qd32              345.8      88505       2474
```

### What to expect (rule of thumb, not measured here)

- **NVMe** should lead every column; sequential reads near the PCIe Gen3 x2 ceiling.
- **UFS** reads can match or beat this NVMe slot (Radxa measured about 1.7 to 1.8 GB/s with `dd`), but writes are much lower [R3].
- **microSD** is fine for sequential reads but very slow for 4K random writes; this is why the OS feels slow from SD.
- **USB 3** depends almost entirely on the drive: a USB SSD can reach a few hundred MB/s, a cheap stick far less.

## 5. Security notes for this folder

- Benchmarks wear flash. Don't run long write tests on the only copy of your OS, and never on a device holding keys or secure storage.
- Don't benchmark the QSPI NOR or any partition listed in `rawprogram*.xml` (see [Firmware-and-Boot](../Firmware-and-Boot/README.md)). Rewriting those is how a board gets bricked.
- UFS has an RPMB partition used by the TEE for rollback-protected storage. fio on a file system never touches it, but don't point tools at `/dev/bsg/*` or the RPMB device.

## References

| # | Source |
|---|---|
| R1 | Radxa docs, Dragon Q6A M.2 M Key 2230 slot: https://docs.radxa.com/en/dragon/q6a/hardware-use/nvme |
| R2 | Radxa Dragon Q6A product brief (rev 1.6): https://dl.radxa.com/dragon/q6a/docs/rad-doc-0150_radxa_dragon_q6a_product_brief__revision_1.6_g3ffbecb.pdf |
| R3 | Radxa docs, eMMC/UFS module combination interface: https://docs.radxa.com/en/dragon/q6a/hardware-use/ufs-emmc-com |
| R4 | Radxa docs, Dragon Q6A overview and hardware usage: https://docs.radxa.com/en/dragon/q6a and https://docs.radxa.com/en/dragon/q6a/hardware-use |
| R5 | fio documentation: https://fio.readthedocs.io/ |
