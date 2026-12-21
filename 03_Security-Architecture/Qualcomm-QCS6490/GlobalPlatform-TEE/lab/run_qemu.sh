#!/bin/sh
# TF-A (BL1/BL2/BL31) -> OP-TEE (BL32, secure world) -> Linux as BL33 -> /init runs gp_client.
# QEMU places our DTB at 0x40000000; kernel and initramfs are preloaded by the generic loader.
# Normal-world console = this terminal; secure-world (OP-TEE) console = secure.log
cd "$(dirname "$0")"
exec qemu-system-aarch64 -nographic -no-reboot \
  -machine virt,secure=on,gic-version=2 -cpu cortex-a57 -smp 2 -m 1024 \
  -bios flash.bin -dtb virt-optee.dtb \
  -device loader,file=Image,addr=0x40200000,force-raw=on \
  -device loader,file=rootfs.cpio.gz,addr=0x48000000,force-raw=on \
  -serial mon:stdio -serial file:secure.log
