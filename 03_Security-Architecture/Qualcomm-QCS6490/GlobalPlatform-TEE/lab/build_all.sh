#!/usr/bin/env bash
# Build the whole GlobalPlatform lab from source on an x86-64 Ubuntu 24.04 host (no GPU needed).
#   ./build_all.sh            -> everything into $WORK (default ~/gp-tee-work)
#   ./run_qemu.sh             -> boots it and runs the GP client tests (about 1 minute)
# Steps: OP-TEE OS -> TF-A (BL1/BL2/BL31 + FIP, Linux as BL33) -> optee_client (libteec,
#        tee-supplicant) -> the two TAs -> the CA + /init -> initramfs -> Linux -> DTB.
set -euo pipefail
LAB=$(cd "$(dirname "$0")" && pwd)
WORK=${WORK:-$HOME/gp-tee-work}
CC=aarch64-linux-gnu-
J=$(nproc)
OPTEE_TAG=${OPTEE_TAG:-master}      # pin a release tag (e.g. 4.x) for reproducible builds
TFA_TAG=${TFA_TAG:-master}
LINUX_TAG=${LINUX_TAG:-v6.12}
mkdir -p "$WORK" && cd "$WORK"

need="git make gcc ${CC}gcc python3 cmake dtc cpio gzip qemu-system-aarch64"
for t in $need; do command -v "$t" >/dev/null || { echo "missing $t. Install:
 sudo apt install git build-essential gcc-aarch64-linux-gnu python3-pyelftools python3-cryptography \\
   cmake device-tree-compiler cpio qemu-system-arm uuid-dev flex bison bc libssl-dev"; exit 1; }; done

clone() { [ -d "$2" ] || git clone --depth 1 --branch "$3" "$1" "$2"; }
clone https://github.com/OP-TEE/optee_os.git optee_os "$OPTEE_TAG"
clone https://github.com/OP-TEE/optee_client.git optee_client "$OPTEE_TAG"
clone https://github.com/ARM-software/arm-trusted-firmware.git tfa "$TFA_TAG"

echo "== 1. OP-TEE OS (secure world kernel, BL32) + TA dev kit"
make -C optee_os O="$WORK/optee_out" PLATFORM=vexpress-qemu_armv8a CFG_ARM64_core=y \
  CROSS_COMPILE=$CC CROSS_COMPILE_core=$CC CROSS_COMPILE_ta_arm64=$CC CFG_USER_TA_TARGETS=ta_arm64 \
  CFG_TEE_CORE_LOG_LEVEL=2 CFG_TEE_TA_LOG_LEVEL=3 -j"$J"

echo "== 2. TF-A: BL1 + FIP(BL2, BL31, BL32=OP-TEE); BL33 = Linux preloaded by QEMU"
# TF-A's dtc submodule lives on git.kernel.org; if your network blocks it, clone the same
# commit from https://github.com/dgibson/dtc into tfa/contrib/dtc.
make -C tfa PLAT=qemu CROSS_COMPILE=$CC SPD=opteed BL32_RAM_LOCATION=tdram \
  BL32="$WORK/optee_out/core/tee-header_v2.bin" \
  BL32_EXTRA1="$WORK/optee_out/core/tee-pager_v2.bin" \
  BL32_EXTRA2="$WORK/optee_out/core/tee-pageable_v2.bin" \
  ARM_LINUX_KERNEL_AS_BL33=1 PRELOADED_BL33_BASE=0x40200000 ARM_PRELOADED_DTB_BASE=0x40000000 \
  all fip -j"$J"
mkdir -p run
dd if=tfa/build/qemu/release/bl1.bin of=run/flash.bin bs=4096 conv=notrunc status=none
dd if=tfa/build/qemu/release/fip.bin of=run/flash.bin seek=64 bs=4096 conv=notrunc status=none

echo "== 3. optee_client: libteec (GP Client API) + tee-supplicant, static for the tiny rootfs"
cmake -S optee_client -B client_build -DCMAKE_C_COMPILER=${CC}gcc -DCMAKE_INSTALL_PREFIX="$WORK/client_out" \
  -DBUILD_SHARED_LIBS=OFF -DCMAKE_EXE_LINKER_FLAGS=-static -DWITH_TEEACL=OFF -DRPMB_EMU=ON -DCMAKE_SKIP_RPATH=ON >/dev/null
cmake --build client_build -j"$J" && cmake --install client_build >/dev/null

echo "== 4. Trusted applications"
for ta in gp_service gp_trusted_client; do
  make -C "$LAB/ta/$ta" CROSS_COMPILE=$CC TA_DEV_KIT_DIR="$WORK/optee_out/export-ta_arm64" O="$WORK/ta_out/$ta"
done

echo "== 5. Non-trusted client application + /init"
${CC}gcc -std=gnu11 -Wall -Wextra -Werror -O2 -static -I"$LAB/include" -I"$WORK/client_out/include" \
  -o "$WORK/gp_client" "$LAB/host/gp_client.c" -L"$WORK/client_out/lib" -lteec -lpthread
${CC}gcc -Wall -Wextra -Werror -O2 -static -o "$WORK/init_bin" "$LAB/rootfs/init.c"

echo "== 6. initramfs"
rm -rf rootfs && mkdir -p rootfs/{dev,proc,sys,data/tee,lib/optee_armtz,usr/bin,usr/sbin}
cp init_bin rootfs/init; cp gp_client rootfs/usr/bin/; cp client_out/sbin/tee-supplicant rootfs/usr/sbin/
cp ta_out/*/*-*-*-*-*.ta rootfs/lib/optee_armtz/
(cd rootfs && find . | cpio -o -H newc --quiet | gzip -9 > ../run/rootfs.cpio.gz)

echo "== 7. Linux (small config with OP-TEE driver)"
if [ ! -f run/Image ]; then
  clone https://github.com/torvalds/linux.git linux "$LINUX_TAG"
  make -C linux O="$WORK/kout" ARCH=arm64 CROSS_COMPILE=$CC tinyconfig
  cat "$LAB/kernel.config" >> kout/.config
  make -C linux O="$WORK/kout" ARCH=arm64 CROSS_COMPILE=$CC olddefconfig
  make -C linux O="$WORK/kout" ARCH=arm64 CROSS_COMPILE=$CC Image -j"$J"
  cp kout/arch/arm64/boot/Image run/
fi

echo "== 8. Device tree"
"$LAB/make_dtb.sh" run
cp "$LAB/run_qemu.sh" run/
echo "done. cd $WORK/run && ./run_qemu.sh"
