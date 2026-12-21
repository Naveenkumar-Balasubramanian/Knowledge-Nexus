#!/usr/bin/env bash
# Storage benchmark for the Dragon Q6A (or any Linux board): same fio jobs on every medium.
#
#   sudo ./storage_bench.sh <label> <directory-on-the-medium> [file-size] [seconds-per-test]
#   e.g. sudo ./storage_bench.sh nvme  /mnt/nvme   2G 30
#        sudo ./storage_bench.sh ufs   /mnt/ufs    2G 30
#        sudo ./storage_bench.sh sd    /mnt/sd     2G 30
#        sudo ./storage_bench.sh usb   /mnt/usb    2G 30
#
# Writes ONLY a test file inside <directory> (deleted afterwards), never the raw device.
# Results are appended to results.csv next to this script; compare with compare_results.py.
set -euo pipefail

LABEL=${1:?label, e.g. nvme|ufs|sd|usb|emmc}
DIR=${2:?directory on the medium to test}
SIZE=${3:-2G}
RUNTIME=${4:-30}
HERE=$(cd "$(dirname "$0")" && pwd)
CSV="$HERE/results.csv"
FILE="$DIR/.fio_bench_$$.dat"

command -v fio >/dev/null || { echo "Install fio first: sudo apt install fio"; exit 1; }
[ -d "$DIR" ] && [ -w "$DIR" ] || { echo "$DIR is not a writable directory"; exit 1; }

# ---- describe the medium (so results are comparable later) ----
SRC=$(findmnt -n -o SOURCE --target "$DIR")
FSTYPE=$(findmnt -n -o FSTYPE --target "$DIR")
DEV=$(lsblk -no PKNAME "$SRC" 2>/dev/null | head -1); DEV=${DEV:-$(basename "$SRC")}
echo "== $LABEL: $DIR on $SRC ($FSTYPE), disk /dev/$DEV =="
lsblk -d -o NAME,TRAN,MODEL,SIZE,ROTA "/dev/$DEV" 2>/dev/null || true
LINK=""
case "$DEV" in
  nvme*) C=/sys/class/nvme/${DEV%n*}/device
         [ -r "$C/current_link_speed" ] && LINK="PCIe $(cat "$C/current_link_speed") x$(cat "$C/current_link_width")";;
  mmcblk*) H=${DEV%%p*}; I=/sys/kernel/debug/${H/blk/}/ios
         [ -r "$I" ] && LINK=$(grep -E "timing spec|clock:" "$I" | tr -s ' ' | paste -sd' ');;
  sd*)   T=$(lsblk -dno TRAN "/dev/$DEV" 2>/dev/null || true)
         if [ "$T" = "usb" ]; then
           S=$(readlink -f "/sys/block/$DEV/device" | grep -o '/[0-9]-[0-9.]*/' | tail -1 | tr -d /)
           [ -n "$S" ] && [ -r "/sys/bus/usb/devices/$S/speed" ] && LINK="USB $(cat /sys/bus/usb/devices/$S/speed) Mb/s"
         else LINK="${T:-scsi} (UFS shows as sdX)"; fi;;
esac
echo "link: ${LINK:-unknown}"
echo "temperature before: $(cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null || echo n/a)"

# ---- the tests: direct I/O so the page cache doesn't hide the medium ----
sync; echo 3 > /proc/sys/vm/drop_caches 2>/dev/null || true
run() { # name rw bs iodepth
  fio --name="$1" --filename="$FILE" --size="$SIZE" --rw="$2" --bs="$3" --iodepth="$4" \
      --ioengine=libaio --direct=1 --time_based --runtime="$RUNTIME" --ramp_time=2 \
      --numjobs=1 --group_reporting --output-format=json 2>/dev/null
}
parse() { python3 "$HERE/fio_parse.py"; }

[ -f "$CSV" ] || echo "date,label,device,fs,link,test,MBps,IOPS,p99_us" > "$CSV"
printf "%-26s %10s %10s %10s\n" test MB/s IOPS p99_us
for t in "seq_read_1M_qd8 read 1M 8" "seq_write_1M_qd8 write 1M 8" \
         "rand_read_4K_qd1 randread 4k 1" "rand_write_4K_qd1 randwrite 4k 1" \
         "rand_read_4K_qd32 randread 4k 32" "rand_write_4K_qd32 randwrite 4k 32"; do
  set -- $t
  R=$(run "$1" "$2" "$3" "$4" | parse)
  IFS=, read -r MB IOPS P99 <<< "$R"
  printf "%-26s %10s %10s %10s\n" "$1" "$MB" "$IOPS" "$P99"
  echo "$(date -Iseconds),$LABEL,$DEV,$FSTYPE,\"$LINK\",$1,$MB,$IOPS,$P99" >> "$CSV"
done
rm -f "$FILE"
echo "temperature after:  $(cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null || echo n/a)"
echo "appended to $CSV"
