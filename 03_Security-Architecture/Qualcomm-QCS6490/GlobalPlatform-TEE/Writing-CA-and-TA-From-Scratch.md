# Writing a GlobalPlatform client application and trusted application from scratch

> [!WARNING]
> **Heads-up: how this content was made.** This page was written **with the help of Claude** (Anthropic's AI assistant). The code it points to was built and run in the [lab](lab/README.md) (OP-TEE in QEMU). Check it before you rely on it.

This page walks through the whole job in order: design the interface, write the TA, write the CA,
build both, install them, and fit them into a Linux image. Every step points at the lab code that does
it. The API names are GlobalPlatform's, so the same steps apply to OP-TEE, QTEE, Kinibi and the
others; only step 6 (packaging and signing) changes per TEE.

## Step 0. Decide what goes in the TA

A TA is worth it only for things the normal world must **not** see or change: keys, a counter that
must not roll back, a decision that must hold even if Linux is compromised. Keep the TA small; every
line in it is trusted code.

| Put in the TA | Leave in the CA |
|---|---|
| Key generation, key storage, sign/MAC/decrypt with those keys | File I/O, networking, UI, parsing big inputs |
| Policy checks that protect the secret (who may call what) | Retries, logging, user-facing errors |
| Monotonic counters, anti-rollback state | Anything that needs lots of memory or third-party libraries |

## Step 1. Write the interface contract (one header shared by both sides)

See [lab/include/gp_lab.h](lab/include/gp_lab.h). It holds:

- **The TA UUID.** Generate a fresh one per TA (`uuidgen`); the TEE loads TAs by UUID.
- **Command IDs** and, for each, the four parameter slots: type (VALUE or MEMREF), direction (INPUT, OUTPUT, INOUT) and meaning.
- Names of persistent objects, if the TA stores data.

Treat it like a network protocol: version it, and never change the meaning of an existing command ID.

## Step 2. Write the TA (GP TEE Internal Core API)

A TA is a library with **five entry points** that the TEE calls:

| Entry point | Called when | Lab code does |
|---|---|---|
| `TA_CreateEntryPoint` | instance created | logs |
| `TA_OpenSessionEntryPoint` | a client opens a session | checks params, reads **`gpd.client.identity`** and keeps it in the session context |
| `TA_InvokeCommandEntryPoint` | each command | dispatches on the command ID |
| `TA_CloseSessionEntryPoint` | session closed | frees the context |
| `TA_DestroyEntryPoint` | instance destroyed | logs |

Files of a TA (OP-TEE layout; see [lab/ta/gp_service/](lab/ta/gp_service/)):

| File | Contents |
|---|---|
| `user_ta_header_defines.h` | `TA_UUID`, `TA_FLAGS` (single/multi instance, multi-session, keep-alive), stack and heap size, version |
| `gp_service_ta.c` | the entry points and command handlers |
| `sub.mk` | source files and include paths |
| `Makefile` | `BINARY = <uuid>` and `include $(TA_DEV_KIT_DIR)/mk/ta_dev_kit.mk` |

### The rules every command handler should follow

1. **Check `paramTypes` first**, exactly, and return `TEE_ERROR_BAD_PARAMETERS` on any mismatch. Without this, a client can pass two numbers where you expect a pointer and a length.
2. **Copy shared memory into TA memory before you check or use it** (`copy_in()` in the lab). The client can change shared memory while the TA is running (time-of-check to time-of-use, TOCTOU).
3. **Check output sizes** and use the short-buffer protocol: set the size you need and return `TEE_ERROR_SHORT_BUFFER`.
4. **Decide access from the client identity**, not from anything the client sends. `TEE_GetPropertyAsIdentity(TEE_PROPSET_CURRENT_CLIENT, "gpd.client.identity", …)` gives the login method and UUID. A normal-world client shows up as PUBLIC, USER, GROUP or APPLICATION*; another TA shows up as `TEE_LOGIN_TRUSTED_APP` with its own UUID. For a sensitive command, **allow-list the exact UUIDs**; "any TA" is too wide.
5. **Never write secure-storage output directly into shared memory**: read into `TEE_Malloc` memory, then copy out (the lab's first version did this and OP-TEE panicked the TA).
6. **Keep keys inside**: generate them with `TEE_GenerateRandom` or `TEE_GenerateKey`, store them as persistent objects (`TEE_STORAGE_PRIVATE`), and return only results (MAC, signature, ciphertext), never the key.
7. **Panic on impossible states** (`TEE_Panic`): the TEE kills the instance and every client gets `TEE_ERROR_TARGET_DEAD`. Better than continuing with corrupted state.

### Calling another TA (the "trusted client")

[lab/ta/gp_trusted_client/gp_trusted_client_ta.c](lab/ta/gp_trusted_client/gp_trusted_client_ta.c):

```c
res = TEE_OpenTASession(&svc_uuid, TEE_TIMEOUT_INFINITE, 0, NULL, &sess, &origin);
res = TEE_InvokeTACommand(sess, TEE_TIMEOUT_INFINITE, CMD_HMAC_SECRET, ptypes, params, &origin);
TEE_CloseTASession(sess);
```

The callee still treats the parameters as untrusted input (it checks types and sizes and copies them
in), but it can trust **who** is calling: the TEE sets the caller's identity, and the client cannot
fake it.

## Step 3. Write the CA (GP TEE Client API)

See [lab/host/gp_client.c](lab/host/gp_client.c). The call order is always:

```text
TEEC_InitializeContext(NULL, &ctx)                     // connect to the default TEE (/dev/tee0)
TEEC_OpenSession(&ctx, &sess, &uuid, login, ...)       // the TEE loads the TA if needed
   TEEC_InvokeCommand(&sess, cmd, &op, &origin)        // as many as you like
TEEC_CloseSession(&sess)
TEEC_FinalizeContext(&ctx)
```

| Choice | Options | When |
|---|---|---|
| Login method | `TEEC_LOGIN_PUBLIC`, `USER`, `GROUP`, `APPLICATION`, … | PUBLIC unless the TA needs to tell Linux users or programs apart. What the TEE can really check depends on the driver, so don't base strong security on it. |
| Small values | `TEEC_VALUE_*` (two 32-bit numbers) | counters, flags, IDs |
| Buffer, one call | `TEEC_MEMREF_TEMP_*` | simple, the driver handles sharing per call |
| Buffer, reused | `TEEC_RegisterSharedMemory` (your buffer) or `TEEC_AllocateSharedMemory` (driver's buffer) with `TEEC_MEMREF_WHOLE` or `TEEC_MEMREF_PARTIAL_*` | big or repeated transfers |

Always print `returnOrigin` with the error: `TEEC_ORIGIN_TRUSTED_APP` means the TA said no;
`TEEC_ORIGIN_TEE` or `COMMS` means the TEE or driver failed (for example `TARGET_DEAD` after a panic).

## Step 4. Build

| Part | Build with | Output |
|---|---|---|
| TA | the TEE's **TA dev kit** (OP-TEE: `export-ta_arm64` from the optee_os build) | `<uuid>.ta` (an ELF with a signed header) |
| CA | normal cross compiler, linked with **libteec** | a Linux program |
| Daemon | **tee-supplicant** from optee_client | loads TAs from the file system and provides REE storage for the TEE |

The lab's [build_all.sh](lab/build_all.sh) shows every command.

## Step 5. Install and run on a Linux system

| Item | Where it goes (OP-TEE defaults) |
|---|---|
| `<uuid>.ta` | `/lib/optee_armtz/` (the supplicant looks there) |
| CA binary | anywhere on `PATH`, for example `/usr/bin/` |
| `libteec.so` | `/usr/lib/` (or link statically, as the lab does) |
| tee-supplicant | started at boot **before** any CA runs (systemd unit, or the lab's `/init`) |
| Secure storage | REE FS under `/data/tee/` (encrypted and MAC'd by the TEE) and/or eMMC/UFS **RPMB** |

In a Yocto image this is a recipe for the TA (depends on `optee-os-tadevkit`) and one for the CA
(depends on `optee-client`); in Buildroot, `BR2_TARGET_OPTEE_OS` plus a package for your CA and TA.

## Step 6. Sign and ship (this is where TEEs differ)

| TEE | How a TA is authenticated | Who holds the key |
|---|---|---|
| OP-TEE | TA header signed with a key whose public half is built into optee_os (`TA_SIGN_KEY`; the default dev key is public, so replace it for any real product) | the device maker |
| QTEE (Qualcomm) | TA image signed for the device's secure-boot chain; built with the Qualcomm TEE SDK | Qualcomm tools and docs are licensed; on a production device the OEM key |
| Others (Kinibi, TEEgris, iTrustee, Trusty) | vendor-specific signing and often vendor approval to load a TA at all | the TEE or device vendor |

⛔ Never use a development signing key in a product, and never commit a real signing key to git.

## Step 7. Test like an attacker

Run the lab's checks, then add your own for every command: wrong parameter types, zero and huge
sizes, output buffers that are too small, calls from the wrong identity, a TA panic in the middle of a
sequence, and two clients at once. Those are the classes of bug found most often in real TAs.

## Sources

- GlobalPlatform TEE Client API and Internal Core API (specs library): https://globalplatform.org/specs-library/
- OP-TEE: GlobalPlatform API, TA build, trusted storage, TA signing: https://optee.readthedocs.io/
- optee_examples: https://github.com/linaro-swg/optee_examples
- Qualcomm Linux security architecture (QTEE, Mink, GP client support): https://dragonwingdocs.qualcomm.com/System/Security/security-architecture
