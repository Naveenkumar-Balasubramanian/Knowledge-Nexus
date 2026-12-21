// SPDX-License-Identifier: BSD-2-Clause
/*
 * gp_client: NON-TRUSTED client application (normal world, Linux) exercising the
 * GlobalPlatform TEE Client API against the lab TAs.
 *
 *   TEEC_InitializeContext / TEEC_FinalizeContext
 *   TEEC_OpenSession (login PUBLIC and USER) / TEEC_CloseSession
 *   TEEC_InvokeCommand with VALUE, MEMREF_TEMP, registered and allocated shared memory
 *     (MEMREF_PARTIAL, MEMREF_WHOLE), short-buffer protocol, return origins
 *   Access control by client type, TA-to-TA via the trusted-client TA, TA panic.
 *
 * Written for the Knowledge-Nexus GlobalPlatform lab (OP-TEE in QEMU). LAB CODE.
 */
#include <stdio.h>
#include <string.h>
#include <tee_client_api.h>
#include "gp_lab.h"

static int pass, fail;

#define CHECK(cond, ...) do { \
	int ok_ = (cond); \
	printf("[%s] ", ok_ ? "PASS" : "FAIL"); printf(__VA_ARGS__); printf("\n"); \
	if (ok_) pass++; else fail++; \
} while (0)

static const char *origin_name(uint32_t o)
{
	switch (o) {
	case TEEC_ORIGIN_API:         return "API";
	case TEEC_ORIGIN_COMMS:       return "COMMS";
	case TEEC_ORIGIN_TEE:         return "TEE";
	case TEEC_ORIGIN_TRUSTED_APP: return "TRUSTED_APP";
	default:                      return "?";
	}
}

static void hex(const char *label, const uint8_t *b, size_t n)
{
	printf("        %s", label);
	for (size_t i = 0; i < n; i++)
		printf("%02x", b[i]);
	printf("\n");
}

static TEEC_Result open_session(TEEC_Context *ctx, TEEC_Session *s, const TEEC_UUID *u,
				uint32_t login)
{
	uint32_t origin = 0;
	TEEC_Result r = TEEC_OpenSession(ctx, s, u, login, NULL, NULL, &origin);

	if (r != TEEC_SUCCESS)
		printf("        open session: 0x%08x origin %s\n", r, origin_name(origin));
	return r;
}

static TEEC_Result invoke(TEEC_Session *s, uint32_t cmd, TEEC_Operation *op, uint32_t *origin)
{
	return TEEC_InvokeCommand(s, cmd, op, origin);
}

static void client_info(TEEC_Session *s, char *out, size_t n)
{
	TEEC_Operation op = { 0 };
	uint32_t origin;

	op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_TEMP_OUTPUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
	op.params[0].tmpref.buffer = out;
	op.params[0].tmpref.size = n;
	if (invoke(s, CMD_CLIENT_INFO, &op, &origin) != TEEC_SUCCESS)
		snprintf(out, n, "(failed)");
}

int main(void)
{
	const TEEC_UUID svc_uuid = GP_SERVICE_UUID, tc_uuid = GP_TRUSTED_CLIENT_UUID;
	TEEC_Context ctx;
	TEEC_Session s, s_user, s_tc;
	TEEC_Operation op;
	TEEC_Result r;
	uint32_t origin;
	char text[256];
	uint8_t buf[64];

	printf("== GlobalPlatform TEE Client API test (non-trusted client, normal world) ==\n");
	r = TEEC_InitializeContext(NULL, &ctx);
	CHECK(r == TEEC_SUCCESS, "TEEC_InitializeContext (default TEE)");
	if (r != TEEC_SUCCESS)
		return 1;

	/* 1. Session with login PUBLIC */
	r = open_session(&ctx, &s, &svc_uuid, TEEC_LOGIN_PUBLIC);
	CHECK(r == TEEC_SUCCESS, "TEEC_OpenSession service TA, login PUBLIC");
	if (r != TEEC_SUCCESS)
		return 1;
	client_info(&s, text, sizeof(text));
	printf("        service sees: %s\n", text);
	CHECK(strstr(text, "login=PUBLIC") != NULL, "TA identifies the client as PUBLIC (gpd.client.identity)");

	/* 2. VALUE parameters */
	memset(&op, 0, sizeof(op));
	op.paramTypes = TEEC_PARAM_TYPES(TEEC_VALUE_INOUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
	op.params[0].value.a = 41;
	r = invoke(&s, CMD_VALUE_INC, &op, &origin);
	CHECK(r == TEEC_SUCCESS && op.params[0].value.a == 42, "VALUE_INOUT: 41 -> %u", op.params[0].value.a);

	/* 3. MEMREF_TEMP (temporary shared memory, copied/mapped per call) */
	strcpy((char *)buf, "GlobalPlatform");
	memset(&op, 0, sizeof(op));
	op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_TEMP_INOUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
	op.params[0].tmpref.buffer = buf;
	op.params[0].tmpref.size = strlen((char *)buf);
	r = invoke(&s, CMD_REVERSE, &op, &origin);
	CHECK(r == TEEC_SUCCESS && memcmp(buf, "mroftalPlabolG", 14) == 0,
	      "MEMREF_TEMP_INOUT reverse -> %.14s", buf);

	/* 4. Registered shared memory (client buffer registered once) + MEMREF_PARTIAL */
	{
		char reg[32] = "xxABCDEFyy";
		TEEC_SharedMemory shm = { .buffer = reg, .size = sizeof(reg),
					  .flags = TEEC_MEM_INPUT | TEEC_MEM_OUTPUT };

		r = TEEC_RegisterSharedMemory(&ctx, &shm);
		CHECK(r == TEEC_SUCCESS, "TEEC_RegisterSharedMemory (%zu bytes)", shm.size);
		memset(&op, 0, sizeof(op));
		op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_PARTIAL_INOUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
		op.params[0].memref.parent = &shm;
		op.params[0].memref.offset = 2;   /* only "ABCDEF" */
		op.params[0].memref.size = 6;
		r = invoke(&s, CMD_REVERSE, &op, &origin);
		CHECK(r == TEEC_SUCCESS && memcmp(reg, "xxFEDCBAyy", 10) == 0,
		      "MEMREF_PARTIAL_INOUT on registered memory (offset 2, size 6) -> %.10s", reg);
		TEEC_ReleaseSharedMemory(&shm);
	}

	/* 5. Allocated shared memory + MEMREF_WHOLE, SHA-256 known answer */
	{
		static const uint8_t abc_sha256[32] = {
			0xba,0x78,0x16,0xbf,0x8f,0x01,0xcf,0xea,0x41,0x41,0x40,0xde,0x5d,0xae,0x22,0x23,
			0xb0,0x03,0x61,0xa3,0x96,0x17,0x7a,0x9c,0xb4,0x10,0xff,0x61,0xf2,0x00,0x15,0xad };
		TEEC_SharedMemory in = { .size = 3, .flags = TEEC_MEM_INPUT };
		TEEC_SharedMemory out = { .size = 32, .flags = TEEC_MEM_OUTPUT };

		r = TEEC_AllocateSharedMemory(&ctx, &in);
		CHECK(r == TEEC_SUCCESS && TEEC_AllocateSharedMemory(&ctx, &out) == TEEC_SUCCESS,
		      "TEEC_AllocateSharedMemory (in 3 B, out 32 B)");
		memcpy(in.buffer, "abc", 3);
		memset(&op, 0, sizeof(op));
		op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_WHOLE, TEEC_MEMREF_WHOLE, TEEC_NONE, TEEC_NONE);
		op.params[0].memref.parent = &in;
		op.params[1].memref.parent = &out;
		r = invoke(&s, CMD_SHA256, &op, &origin);
		hex("SHA-256(\"abc\") = ", out.buffer, 32);
		CHECK(r == TEEC_SUCCESS && memcmp(out.buffer, abc_sha256, 32) == 0,
		      "MEMREF_WHOLE + TEE_DigestDoFinal matches the FIPS 180-2 test vector");
		TEEC_ReleaseSharedMemory(&in);
		TEEC_ReleaseSharedMemory(&out);
	}

	/* 6. Short-buffer protocol */
	memset(&op, 0, sizeof(op));
	op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_TEMP_INPUT, TEEC_MEMREF_TEMP_OUTPUT, TEEC_NONE, TEEC_NONE);
	op.params[0].tmpref.buffer = (void *)"abc";
	op.params[0].tmpref.size = 3;
	op.params[1].tmpref.buffer = buf;
	op.params[1].tmpref.size = 16;            /* too small on purpose */
	r = invoke(&s, CMD_SHA256, &op, &origin);
	CHECK(r == TEEC_ERROR_SHORT_BUFFER && op.params[1].tmpref.size == 32,
	      "16-byte output -> TEEC_ERROR_SHORT_BUFFER, TA asks for %zu bytes", op.params[1].tmpref.size);

	/* 7. Random from the TEE */
	memset(&op, 0, sizeof(op));
	op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_TEMP_OUTPUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
	op.params[0].tmpref.buffer = buf;
	op.params[0].tmpref.size = 16;
	r = invoke(&s, CMD_RANDOM, &op, &origin);
	hex("random = ", buf, 16);
	CHECK(r == TEEC_SUCCESS, "TEE_GenerateRandom (16 bytes)");

	/* 8. Authenticated encryption inside the TA */
	memset(&op, 0, sizeof(op));
	op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_TEMP_OUTPUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
	op.params[0].tmpref.buffer = buf;
	op.params[0].tmpref.size = 16;
	r = invoke(&s, CMD_AES_GCM_SELFTEST, &op, &origin);
	hex("GCM tag = ", buf, 16);
	CHECK(r == TEEC_SUCCESS, "AES-256-GCM encrypt/decrypt round trip + tampered tag rejected (TEE_AE*)");

	/* 9. Trusted storage */
	{
		const char *secret = "stored in TEE trusted storage";
		char back[64] = { 0 };

		memset(&op, 0, sizeof(op));
		op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_TEMP_INPUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
		op.params[0].tmpref.buffer = (void *)secret;
		op.params[0].tmpref.size = strlen(secret);
		r = invoke(&s, CMD_STORE_WRITE, &op, &origin);
		CHECK(r == TEEC_SUCCESS, "TEE_CreatePersistentObject (TEE_STORAGE_PRIVATE)");
		memset(&op, 0, sizeof(op));
		op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_TEMP_OUTPUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
		op.params[0].tmpref.buffer = back;
		op.params[0].tmpref.size = sizeof(back) - 1;
		r = invoke(&s, CMD_STORE_READ, &op, &origin);
		CHECK(r == TEEC_SUCCESS && strcmp(back, secret) == 0, "TEE_ReadObjectData -> \"%s\"", back);
		memset(&op, 0, sizeof(op));
		op.paramTypes = TEEC_PARAM_TYPES(TEEC_NONE, TEEC_NONE, TEEC_NONE, TEEC_NONE);
		r = invoke(&s, CMD_STORE_DELETE, &op, &origin);
		CHECK(r == TEEC_SUCCESS, "TEE_CloseAndDeletePersistentObject1");
		memset(&op, 0, sizeof(op));
		op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_TEMP_OUTPUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
		op.params[0].tmpref.buffer = back;
		op.params[0].tmpref.size = sizeof(back);
		r = invoke(&s, CMD_STORE_READ, &op, &origin);
		CHECK(r == TEEC_ERROR_ITEM_NOT_FOUND && origin == TEEC_ORIGIN_TRUSTED_APP,
		      "read after delete -> TEEC_ERROR_ITEM_NOT_FOUND (origin %s)", origin_name(origin));
	}

	/* 10. Time and TEE properties */
	memset(&op, 0, sizeof(op));
	op.paramTypes = TEEC_PARAM_TYPES(TEEC_VALUE_OUTPUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
	r = invoke(&s, CMD_TIME, &op, &origin);
	CHECK(r == TEEC_SUCCESS, "TEE_GetSystemTime = %u s, TEE_GetREETime = %u s",
	      op.params[0].value.a, op.params[0].value.b);
	memset(&op, 0, sizeof(op));
	op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_TEMP_OUTPUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
	op.params[0].tmpref.buffer = text;
	op.params[0].tmpref.size = sizeof(text);
	r = invoke(&s, CMD_TEE_PROPERTY, &op, &origin);
	printf("        %s\n", text);
	CHECK(r == TEEC_SUCCESS, "TEE_GetPropertyAsString (TEE_PROPSET_TEE_IMPLEMENTATION)");

	/* 11. Access control: non-trusted client asks for the device-secret HMAC */
	memset(&op, 0, sizeof(op));
	op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_TEMP_INPUT, TEEC_MEMREF_TEMP_OUTPUT, TEEC_NONE, TEEC_NONE);
	op.params[0].tmpref.buffer = (void *)"message";
	op.params[0].tmpref.size = 7;
	op.params[1].tmpref.buffer = buf;
	op.params[1].tmpref.size = 32;
	r = invoke(&s, CMD_HMAC_SECRET, &op, &origin);
	CHECK(r == TEEC_ERROR_ACCESS_DENIED && origin == TEEC_ORIGIN_TRUSTED_APP,
	      "non-trusted client -> HMAC with device secret refused: TEEC_ERROR_ACCESS_DENIED (origin %s)",
	      origin_name(origin));

	/* 12. Login USER: the TEE derives a client UUID from the Linux uid */
	r = open_session(&ctx, &s_user, &svc_uuid, TEEC_LOGIN_USER);
	CHECK(r == TEEC_SUCCESS, "TEEC_OpenSession service TA, login USER");
	if (r == TEEC_SUCCESS) {
		client_info(&s_user, text, sizeof(text));
		printf("        service sees: %s\n", text);
		CHECK(strstr(text, "login=USER") != NULL, "TA identifies the client as USER with a uid-derived UUID");
		memset(&op, 0, sizeof(op));
		op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_TEMP_INPUT, TEEC_MEMREF_TEMP_OUTPUT, TEEC_NONE, TEEC_NONE);
		op.params[0].tmpref.buffer = (void *)"message";
		op.params[0].tmpref.size = 7;
		op.params[1].tmpref.buffer = buf;
		op.params[1].tmpref.size = 32;
		r = invoke(&s_user, CMD_HMAC_SECRET, &op, &origin);
		CHECK(r == TEEC_ERROR_ACCESS_DENIED, "login USER is still a normal-world client -> refused");
		TEEC_CloseSession(&s_user);
	}

	/* 13. Trusted client: TA-to-TA */
	r = open_session(&ctx, &s_tc, &tc_uuid, TEEC_LOGIN_PUBLIC);
	CHECK(r == TEEC_SUCCESS, "TEEC_OpenSession trusted-client TA");
	if (r == TEEC_SUCCESS) {
		uint8_t mac1[32], mac2[32];
		char seen[128];

		for (int i = 0; i < 2; i++) {
			memset(&op, 0, sizeof(op));
			op.paramTypes = TEEC_PARAM_TYPES(TEEC_MEMREF_TEMP_INPUT, TEEC_MEMREF_TEMP_OUTPUT,
							 TEEC_MEMREF_TEMP_OUTPUT, TEEC_NONE);
			op.params[0].tmpref.buffer = (void *)"message";
			op.params[0].tmpref.size = 7;
			op.params[1].tmpref.buffer = i ? mac2 : mac1;
			op.params[1].tmpref.size = 32;
			op.params[2].tmpref.buffer = seen;
			op.params[2].tmpref.size = sizeof(seen);
			r = invoke(&s_tc, TC_CMD_HMAC_VIA_SERVICE, &op, &origin);
			if (r != TEEC_SUCCESS)
				break;
		}
		printf("        service sees: %s\n", r == TEEC_SUCCESS ? seen : "(failed)");
		CHECK(r == TEEC_SUCCESS && strstr(seen, "login=TRUSTED_APP uuid=3cb9dc81") != NULL,
		      "service identifies the caller as TRUSTED_APP with the trusted-client TA UUID");
		hex("HMAC-SHA256(device secret, \"message\") = ", mac1, 32);
		CHECK(r == TEEC_SUCCESS && memcmp(mac1, mac2, 32) == 0,
		      "trusted client gets the HMAC; same key on every call (persistent object)");
		TEEC_CloseSession(&s_tc);
	}

	/* 14. Wrong parameter types */
	memset(&op, 0, sizeof(op));
	op.paramTypes = TEEC_PARAM_TYPES(TEEC_VALUE_INPUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
	r = invoke(&s, CMD_REVERSE, &op, &origin);
	CHECK(r == TEEC_ERROR_BAD_PARAMETERS, "wrong parameter types -> TEEC_ERROR_BAD_PARAMETERS");

	/* 15. TA panic: instance dies, session becomes unusable, a new session works */
	memset(&op, 0, sizeof(op));
	r = invoke(&s, CMD_PANIC, &op, &origin);
	CHECK(r == TEEC_ERROR_TARGET_DEAD && origin == TEEC_ORIGIN_TEE,
	      "TEE_Panic -> TEEC_ERROR_TARGET_DEAD (origin %s)", origin_name(origin));
	memset(&op, 0, sizeof(op));
	op.paramTypes = TEEC_PARAM_TYPES(TEEC_VALUE_INOUT, TEEC_NONE, TEEC_NONE, TEEC_NONE);
	r = invoke(&s, CMD_VALUE_INC, &op, &origin);
	CHECK(r == TEEC_ERROR_TARGET_DEAD, "same session after panic -> TEEC_ERROR_TARGET_DEAD");
	TEEC_CloseSession(&s);
	r = open_session(&ctx, &s, &svc_uuid, TEEC_LOGIN_PUBLIC);
	CHECK(r == TEEC_SUCCESS, "new session after panic -> TA instance re-created");
	if (r == TEEC_SUCCESS)
		TEEC_CloseSession(&s);

	TEEC_FinalizeContext(&ctx);
	printf("\n%s: %d passed, %d failed\n", fail ? "SOME TESTS FAILED" : "ALL TESTS PASSED", pass, fail);
	return fail ? 1 : 0;
}
