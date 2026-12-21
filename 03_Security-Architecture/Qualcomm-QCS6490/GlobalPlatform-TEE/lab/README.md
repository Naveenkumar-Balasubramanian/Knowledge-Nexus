# GlobalPlatform TEE lab: one non-trusted client, one trusted client, one service TA

> [!WARNING]
> **Heads-up: how this content was made.** This lab was written and run **with the help of Claude** (Anthropic's AI assistant). It was built and run in QEMU on an x86-64 Ubuntu 24.04 host; the logs in this folder come from that run. It is lab code for learning, not production code.

Everything here builds from public source and runs in **QEMU**, so no board, no Qualcomm licence and no
signing keys are needed. The GlobalPlatform API calls are the same ones you would use with QTEE on the
Dragon Q6A; only the TEE underneath (OP-TEE here) and the TA packaging differ. See
[the folder README](../README.md#6-from-op-tee-in-qemu-to-qtee-on-the-dragon-q6a) for the QTEE mapping.

## 1. What runs

```mermaid
flowchart LR
  subgraph NW["Normal world (Linux, EL0/EL1)"]
    CA["gp_client<br/>non-trusted client<br/>(TEE Client API, libteec)"]
    SUP["tee-supplicant<br/>loads TAs, REE storage"]
    DRV["Linux TEE driver<br/>/dev/tee0, /dev/teepriv0"]
  end
  subgraph SW["Secure world (OP-TEE, S-EL1/S-EL0)"]
    SVC["gp_service TA<br/>80d4e61a-..."]
    TC["gp_trusted_client TA<br/>3cb9dc81-..."]
  end
  CA -- "TEEC_OpenSession / InvokeCommand" --> DRV
  DRV -- "SMC via TF-A BL31" --> SVC
  CA -- "TC_CMD_HMAC_VIA_SERVICE" --> TC
  TC -- "TEE_OpenTASession (login = TRUSTED_APP)" --> SVC
  SUP <--> DRV
```

| Piece | File | Role |
|---|---|---|
| Shared contract | [include/gp_lab.h](include/gp_lab.h) | UUIDs, command IDs, object names: what CA and TA agree on |
| Service TA | [ta/gp_service/](ta/gp_service/) | Offers 13 commands; checks who the caller is; one command is for one named TA only |
| Trusted client TA | [ta/gp_trusted_client/](ta/gp_trusted_client/) | A TA that is itself a **client** of the service TA (TA-to-TA) |
| Non-trusted client | [host/gp_client.c](host/gp_client.c) | Linux program that runs 29 checks through the TEE Client API |
| Init | [rootfs/init.c](rootfs/init.c) | Tiny `/init`: mounts, starts tee-supplicant, runs the tests, powers off |
| Build | [build_all.sh](build_all.sh), [kernel.config](kernel.config), [make_dtb.sh](make_dtb.sh) | Builds OP-TEE, TF-A, optee_client, the TAs, the CA, the initramfs, Linux and the DTB |
| Run | [run_qemu.sh](run_qemu.sh) | Boots it; normal-world log on the terminal, secure-world log in `secure.log` |
| Reference output | [expected_normal_world.log](expected_normal_world.log), [expected_secure_world.log](expected_secure_world.log) | What a good run prints |

## 2. Build and run

Host: x86-64 Ubuntu 24.04 (an Ubuntu VM on the Windows laptop works). About 6 GB of disk; the
first build takes 20 to 40 minutes on two cores, mostly the Linux kernel.

```bash
sudo apt install git build-essential gcc-aarch64-linux-gnu python3-pyelftools python3-cryptography \
     cmake device-tree-compiler cpio qemu-system-arm uuid-dev flex bison bc libssl-dev
./build_all.sh                  # everything goes to ~/gp-tee-work (set WORK=... to change)
~/gp-tee-work/run/run_qemu.sh   # about one minute; ends with "ALL TESTS PASSED" and powers off
cat ~/gp-tee-work/run/secure.log
```

Boot chain in this lab: **TF-A BL1 → BL2 → BL31 (EL3 monitor) → OP-TEE (BL32, secure world) → Linux
as BL33**, with QEMU preloading the kernel, DTB and initramfs into RAM. On the Dragon Q6A the same
roles are PBL → XBL → TZ/QTEE → UEFI → Linux (see [Firmware-and-Boot](../../Firmware-and-Boot/README.md)).

### Problems hit while building it (and the fixes, already in the scripts)

| Symptom | Cause | Fix |
|---|---|---|
| Hangs after `BL31: Built …` with UEFI (QEMU_EFI.fd) as BL33 | the distro UEFI didn't hand over to the kernel in this setup | boot Linux directly as BL33 (`ARM_LINUX_KERNEL_AS_BL33=1`) |
| `Some ROM regions are overlapping … dtb` | with `-bios`, QEMU already puts a DTB at 0x40000000 | pass our DTB with `-dtb` instead of a loader device |
| No kernel output at all | no console until the UART driver probes | `earlycon=pl011,0x9000000` in bootargs |
| `synchronous external abort` in `amba_device_add` | probing the GPIO/RTC/secure-UART PrimeCell nodes with this tiny kernel | `make_dtb.sh` deletes those nodes (not needed for the lab) |
| `optee … IRQ index 0 not found`, no `/dev/tee0` | OP-TEE has async notifications on (`CFG_CORE_ASYNC_NOTIF_GIC_INTID=219`); the driver then needs an interrupt in the DT node | add `interrupts = <0 187 4>` (SPI 187 = INTID 219) to the `optee` node |
| TA panics in `TEE_ReadObjectData` | reading secure storage straight into normal-world shared memory | read into `TEE_Malloc` memory, then copy out |
| `cmake --install` fails on RPATH | static tee-supplicant has no RPATH to rewrite | `-DCMAKE_SKIP_RPATH=ON` |

## 3. What the 29 checks prove

| # | Check | GP API / concept | Result in the log |
|---|---|---|---|
| 1 | Context + session, login PUBLIC | `TEEC_InitializeContext`, `TEEC_OpenSession` | service sees `login=PUBLIC uuid=00000000-…` |
| 2 | VALUE parameter | `TEEC_VALUE_INOUT` | 41 → 42 |
| 3 | Temporary memory | `TEEC_MEMREF_TEMP_INOUT` | "GlobalPlatform" reversed |
| 4 | Registered memory, partial | `TEEC_RegisterSharedMemory` + `TEEC_MEMREF_PARTIAL_INOUT` (offset 2, size 6) | only the middle 6 bytes change: `xxFEDCBAyy` |
| 5 | Allocated memory, whole | `TEEC_AllocateSharedMemory` + `TEEC_MEMREF_WHOLE`, `TEE_DigestDoFinal` | SHA-256("abc") = `ba7816bf…15ad` (FIPS 180-2 vector) |
| 6 | Short-buffer protocol | TA returns `TEE_ERROR_SHORT_BUFFER` and the size it needs | 16-byte buffer → asks for 32 |
| 7 | Random | `TEE_GenerateRandom` | 16 random bytes |
| 8 | Authenticated encryption | `TEE_AEInit/AEEncryptFinal/AEDecryptFinal`, AES-256-GCM | round trip OK and a flipped tag gives `TEE_ERROR_MAC_INVALID` |
| 9 | Trusted storage | `TEE_CreatePersistentObject`, `TEE_ReadObjectData`, `TEE_CloseAndDeletePersistentObject1` | write, read back, delete, then `ITEM_NOT_FOUND` (origin TRUSTED_APP) |
| 10 | Time | `TEE_GetSystemTime`, `TEE_GetREETime` | seconds since boot |
| 11 | TEE properties | `TEE_GetPropertyAsString` on `TEE_PROPSET_TEE_IMPLEMENTATION` | `gpd.tee.description=OPTEE; gpd.tee.apiversion=…` |
| 12 | **Access control** (non-trusted client) | `gpd.client.identity` → login PUBLIC | device-secret HMAC refused: `TEEC_ERROR_ACCESS_DENIED` |
| 13 | Login USER | `TEEC_LOGIN_USER` | TEE derives a UUID from the Linux uid; still refused |
| 14 | **Trusted client** (TA-to-TA) | `TEE_OpenTASession`, `TEE_InvokeTACommand` | service sees `login=TRUSTED_APP uuid=3cb9dc81-…`; HMAC returned, same on every call (key kept in secure storage) |
| 15 | Wrong parameter types | TA checks `paramTypes` first | `TEEC_ERROR_BAD_PARAMETERS` |
| 16 | TA panic | `TEE_Panic(0xdead)` | `TEEC_ERROR_TARGET_DEAD` (origin TEE), session dead, a new session re-creates the TA |

"Non-trusted client" and "trusted client" here mean what GlobalPlatform means: a **Client Application**
in the normal world (whatever Linux user it runs as, the TEE cannot fully trust it), versus a **TA**
calling another TA, whose identity the TEE itself vouches for (login method `TEE_LOGIN_TRUSTED_APP`
plus the caller's UUID, which comes from its signed header).

## 4. Try these changes

1. Make a third TA with a new UUID that calls `CMD_HMAC_SECRET`. It is refused: the service checks the caller's UUID, not only "is a TA".
2. In `gp_service_ta.c`, remove the `copy_in()` in `cmd_store_write` and think about what a malicious CA could do by changing the buffer while the TA works on it (TOCTOU).
3. Comment out the `paramTypes` check in `cmd_reverse` and pass a VALUE where the TA expects a MEMREF. The TA now treats two client-chosen numbers as a pointer and a length. Watch what happens in `secure.log`; this "type confusion" is a classic real-world TA bug, and the reason GlobalPlatform later published an extension that makes the TEE do some of these checks.
4. Start `gp_client` twice at the same time (drop `TA_FLAG_SINGLE_INSTANCE` first) and look at how many instances `secure.log` reports.

## Sources

- OP-TEE documentation, GlobalPlatform API and build pages: https://optee.readthedocs.io/en/latest/architecture/globalplatform_api.html
- optee_examples (official CA/TA examples): https://github.com/linaro-swg/optee_examples
- TF-A QEMU platform: https://trustedfirmware-a.readthedocs.io/en/latest/plat/qemu.html
- Linux TEE subsystem: https://docs.kernel.org/tee/index.html
