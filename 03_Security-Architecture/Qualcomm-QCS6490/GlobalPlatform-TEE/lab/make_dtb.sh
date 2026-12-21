#!/usr/bin/env bash
# Make the DTB for Linux-as-BL33: QEMU's own virt DTB + /chosen (bootargs, initrd) +
# the OP-TEE node, minus peripherals this tiny kernel doesn't need.
#   ./make_dtb.sh <run-dir containing rootfs.cpio.gz>
set -euo pipefail
cd "${1:?run directory}"
MACHINE="virt,secure=on,gic-version=2"
qemu-system-aarch64 -machine "$MACHINE,dumpdtb=virt.dtb" -cpu cortex-a57 -smp 2 -m 1024 -nographic >/dev/null 2>&1 || true
dtc -q -I dtb -O dts virt.dtb -o virt.dts
GIC=$(grep -B30 "interrupt-controller;" virt.dts | grep -o "phandle = <0x[0-9a-f]*>" | tail -1 | grep -o "0x[0-9a-f]*")
END=$(printf "0x%x" $((0x48000000 + $(stat -c %s rootfs.cpio.gz))))
cat virt.dts - > virt-optee.dts <<DTS

/ {
	chosen {
		bootargs = "console=ttyAMA0 earlycon=pl011,0x9000000 rdinit=/init";
		linux,initrd-start = <0x0 0x48000000>;
		linux,initrd-end = <0x0 $END>;
	};
	firmware {
		optee {
			compatible = "linaro,optee-tz";
			method = "smc";
			/* OP-TEE async notification: CFG_CORE_ASYNC_NOTIF_GIC_INTID=219 = SPI 187 */
			interrupt-parent = <$GIC>;
			interrupts = <0x0 187 0x4>;
		};
	};
	/* GPIO/RTC/secure-UART nodes: probing them with this minimal kernel ended in a
	 * synchronous external abort, and the lab doesn't need them. */
	/delete-node/ gpio-keys;
	/delete-node/ gpio-poweroff;
	/delete-node/ gpio-restart;
	/delete-node/ pl061@9030000;
	/delete-node/ pl061@90b0000;
	/delete-node/ pl011@9040000;
	/delete-node/ pl031@9010000;
};
DTS
dtc -q -I dts -O dtb virt-optee.dts -o virt-optee.dtb
echo "wrote $(pwd)/virt-optee.dtb (GIC phandle $GIC, initrd end $END)"
