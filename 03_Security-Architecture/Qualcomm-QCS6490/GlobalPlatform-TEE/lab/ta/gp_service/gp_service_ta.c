// SPDX-License-Identifier: BSD-2-Clause
/*
 * GP service TA (GlobalPlatform TEE Internal Core API).
 *
 * Shows: TA entry points, parameter types, client identity (login method), shared-memory
 * copy-in (TOCTOU), digest, random, authenticated encryption, trusted storage, time,
 * TEE properties, access control by client type, and TEE_Panic.
 *
 * Written for the Knowledge-Nexus GlobalPlatform lab (OP-TEE in QEMU). LAB CODE.
 */
#include <string.h>
#include <stdio.h>
#include <tee_internal_api.h>
#include <tee_internal_api_extensions.h>
#include <gp_lab.h>

static const TEE_UUID allowed_ta = GP_TRUSTED_CLIENT_UUID;  /* HMAC allow-list */

struct session {
	TEE_Identity client;          /* who opened this session (login method + UUID) */
};

static const char *login_name(uint32_t login)
{
	switch (login) {
	case TEE_LOGIN_PUBLIC:            return "PUBLIC";
	case TEE_LOGIN_USER:              return "USER";
	case TEE_LOGIN_GROUP:             return "GROUP";
	case TEE_LOGIN_APPLICATION:       return "APPLICATION";
	case TEE_LOGIN_APPLICATION_USER:  return "APPLICATION_USER";
	case TEE_LOGIN_APPLICATION_GROUP: return "APPLICATION_GROUP";
	case TEE_LOGIN_TRUSTED_APP:       return "TRUSTED_APP";
	default:                          return "UNKNOWN";
	}
}

/* ---------- lifecycle ---------- */

TEE_Result TA_CreateEntryPoint(void)
{
	IMSG("gp_service: instance created");
	return TEE_SUCCESS;
}

void TA_DestroyEntryPoint(void)
{
	IMSG("gp_service: instance destroyed");
}

TEE_Result TA_OpenSessionEntryPoint(uint32_t ptypes, TEE_Param params[4], void **sess_ctx)
{
	struct session *s;
	TEE_Result res;

	(void)params;
	if (ptypes != TEE_PARAM_TYPES(TEE_PARAM_TYPE_NONE, TEE_PARAM_TYPE_NONE,
				      TEE_PARAM_TYPE_NONE, TEE_PARAM_TYPE_NONE))
		return TEE_ERROR_BAD_PARAMETERS;

	s = TEE_Malloc(sizeof(*s), TEE_MALLOC_FILL_ZERO);
	if (!s)
		return TEE_ERROR_OUT_OF_MEMORY;
	/* GP: the identity of the current client is a property, not a parameter */
	res = TEE_GetPropertyAsIdentity(TEE_PROPSET_CURRENT_CLIENT, "gpd.client.identity",
					&s->client);
	if (res != TEE_SUCCESS) {
		TEE_Free(s);
		return res;
	}
	IMSG("gp_service: session opened by login=%s", login_name(s->client.login));
	*sess_ctx = s;
	return TEE_SUCCESS;
}

void TA_CloseSessionEntryPoint(void *sess_ctx)
{
	TEE_Free(sess_ctx);
	IMSG("gp_service: session closed");
}

/* ---------- helpers ---------- */

#define PT(a, b) TEE_PARAM_TYPES(TEE_PARAM_TYPE_##a, TEE_PARAM_TYPE_##b, \
				 TEE_PARAM_TYPE_NONE, TEE_PARAM_TYPE_NONE)

/* Copy a client buffer into TA-private memory before using it: shared memory can change
 * under our feet (TOCTOU), so security decisions must use a private copy. */
static void *copy_in(const TEE_Param *p)
{
	void *buf = TEE_Malloc(p->memref.size ? p->memref.size : 1, TEE_MALLOC_FILL_ZERO);

	if (buf && p->memref.size)
		TEE_MemMove(buf, p->memref.buffer, p->memref.size);
	return buf;
}

static TEE_Result get_or_create_hmac_key(uint8_t key[32])
{
	TEE_ObjectHandle obj = TEE_HANDLE_NULL;
	size_t n = 0;
	TEE_Result res;

	res = TEE_OpenPersistentObject(TEE_STORAGE_PRIVATE, KEY_OBJ_ID, strlen(KEY_OBJ_ID),
				       TEE_DATA_FLAG_ACCESS_READ, &obj);
	if (res == TEE_SUCCESS) {
		res = TEE_ReadObjectData(obj, key, 32, &n);
		TEE_CloseObject(obj);
		return (res == TEE_SUCCESS && n == 32) ? TEE_SUCCESS : TEE_ERROR_CORRUPT_OBJECT;
	}
	if (res != TEE_ERROR_ITEM_NOT_FOUND)
		return res;
	TEE_GenerateRandom(key, 32);           /* device-unique secret, never leaves the TEE */
	res = TEE_CreatePersistentObject(TEE_STORAGE_PRIVATE, KEY_OBJ_ID, strlen(KEY_OBJ_ID),
					 TEE_DATA_FLAG_ACCESS_READ, TEE_HANDLE_NULL,
					 key, 32, &obj);
	if (res == TEE_SUCCESS)
		TEE_CloseObject(obj);
	return res;
}

/* ---------- commands ---------- */

static TEE_Result cmd_value_inc(struct session *s, uint32_t pt, TEE_Param p[4])
{
	if (pt != PT(VALUE_INOUT, NONE))
		return TEE_ERROR_BAD_PARAMETERS;
	p[0].value.a += 1;
	p[0].value.b = s->client.login;
	return TEE_SUCCESS;
}

static TEE_Result cmd_reverse(uint32_t pt, TEE_Param p[4])
{
	uint8_t *b, t;
	size_t i, n;

	if (pt != PT(MEMREF_INOUT, NONE))
		return TEE_ERROR_BAD_PARAMETERS;
	b = p[0].memref.buffer;
	n = p[0].memref.size;
	for (i = 0; i < n / 2; i++) {
		t = b[i];
		b[i] = b[n - 1 - i];
		b[n - 1 - i] = t;
	}
	return TEE_SUCCESS;
}

static TEE_Result cmd_sha256(uint32_t pt, TEE_Param p[4])
{
	TEE_OperationHandle op = TEE_HANDLE_NULL;
	size_t out_len = 32;
	void *in;
	TEE_Result res;

	if (pt != PT(MEMREF_INPUT, MEMREF_OUTPUT))
		return TEE_ERROR_BAD_PARAMETERS;
	if (p[1].memref.size < 32) {          /* GP short-buffer protocol: tell the size needed */
		p[1].memref.size = 32;
		return TEE_ERROR_SHORT_BUFFER;
	}
	in = copy_in(&p[0]);
	if (!in)
		return TEE_ERROR_OUT_OF_MEMORY;
	res = TEE_AllocateOperation(&op, TEE_ALG_SHA256, TEE_MODE_DIGEST, 0);
	if (res == TEE_SUCCESS)
		res = TEE_DigestDoFinal(op, in, p[0].memref.size, p[1].memref.buffer, &out_len);
	if (res == TEE_SUCCESS)
		p[1].memref.size = out_len;
	if (op != TEE_HANDLE_NULL)
		TEE_FreeOperation(op);
	TEE_Free(in);
	return res;
}

static TEE_Result cmd_random(uint32_t pt, TEE_Param p[4])
{
	if (pt != PT(MEMREF_OUTPUT, NONE))
		return TEE_ERROR_BAD_PARAMETERS;
	TEE_GenerateRandom(p[0].memref.buffer, p[0].memref.size);
	return TEE_SUCCESS;
}

/* Authenticated encryption round trip, entirely inside the TEE:
 * random AES-256 key -> GCM encrypt (with AAD) -> decrypt -> compare -> tamper tag -> must fail */
static TEE_Result cmd_aes_gcm_selftest(uint32_t pt, TEE_Param p[4])
{
	static const char aad[] = "header";
	static const char msg[] = "GlobalPlatform AE self-test";
	uint8_t iv[12], ct[sizeof(msg)], out[sizeof(msg)], tag[16];
	size_t ct_len = sizeof(ct), out_len = sizeof(out), tag_len = sizeof(tag);
	TEE_ObjectHandle key = TEE_HANDLE_NULL;
	TEE_OperationHandle enc = TEE_HANDLE_NULL, dec = TEE_HANDLE_NULL;
	TEE_Result res;

	if (pt != PT(MEMREF_OUTPUT, NONE))
		return TEE_ERROR_BAD_PARAMETERS;
	if (p[0].memref.size < sizeof(tag)) {
		p[0].memref.size = sizeof(tag);
		return TEE_ERROR_SHORT_BUFFER;
	}
	TEE_GenerateRandom(iv, sizeof(iv));
	res = TEE_AllocateTransientObject(TEE_TYPE_AES, 256, &key);
	if (res == TEE_SUCCESS)
		res = TEE_GenerateKey(key, 256, NULL, 0);
	if (res == TEE_SUCCESS)
		res = TEE_AllocateOperation(&enc, TEE_ALG_AES_GCM, TEE_MODE_ENCRYPT, 256);
	if (res == TEE_SUCCESS)
		res = TEE_AllocateOperation(&dec, TEE_ALG_AES_GCM, TEE_MODE_DECRYPT, 256);
	if (res == TEE_SUCCESS)
		res = TEE_SetOperationKey(enc, key);
	if (res == TEE_SUCCESS)
		res = TEE_SetOperationKey(dec, key);
	if (res == TEE_SUCCESS)
		res = TEE_AEInit(enc, iv, sizeof(iv), 128, 0, 0);
	if (res == TEE_SUCCESS) {
		TEE_AEUpdateAAD(enc, aad, sizeof(aad));
		res = TEE_AEEncryptFinal(enc, msg, sizeof(msg), ct, &ct_len, tag, &tag_len);
	}
	if (res == TEE_SUCCESS)
		res = TEE_AEInit(dec, iv, sizeof(iv), 128, 0, 0);
	if (res == TEE_SUCCESS) {
		TEE_AEUpdateAAD(dec, aad, sizeof(aad));
		res = TEE_AEDecryptFinal(dec, ct, ct_len, out, &out_len, tag, tag_len);
	}
	if (res == TEE_SUCCESS && (out_len != sizeof(msg) || TEE_MemCompare(out, msg, out_len)))
		res = TEE_ERROR_GENERIC;
	if (res == TEE_SUCCESS) {               /* tampered tag must be rejected */
		uint8_t bad[16];

		TEE_MemMove(bad, tag, sizeof(bad));
		bad[0] ^= 1;
		out_len = sizeof(out);
		TEE_AEInit(dec, iv, sizeof(iv), 128, 0, 0);
		TEE_AEUpdateAAD(dec, aad, sizeof(aad));
		if (TEE_AEDecryptFinal(dec, ct, ct_len, out, &out_len, bad, sizeof(bad)) !=
		    TEE_ERROR_MAC_INVALID)
			res = TEE_ERROR_GENERIC;
	}
	if (res == TEE_SUCCESS) {
		TEE_MemMove(p[0].memref.buffer, tag, sizeof(tag));
		p[0].memref.size = sizeof(tag);
	}
	if (enc != TEE_HANDLE_NULL)
		TEE_FreeOperation(enc);
	if (dec != TEE_HANDLE_NULL)
		TEE_FreeOperation(dec);
	if (key != TEE_HANDLE_NULL)
		TEE_FreeTransientObject(key);
	return res;
}

static TEE_Result cmd_store_write(uint32_t pt, TEE_Param p[4])
{
	TEE_ObjectHandle obj = TEE_HANDLE_NULL;
	void *data;
	TEE_Result res;

	if (pt != PT(MEMREF_INPUT, NONE))
		return TEE_ERROR_BAD_PARAMETERS;
	data = copy_in(&p[0]);
	if (!data)
		return TEE_ERROR_OUT_OF_MEMORY;
	res = TEE_CreatePersistentObject(TEE_STORAGE_PRIVATE, STORE_OBJ_ID, strlen(STORE_OBJ_ID),
					 TEE_DATA_FLAG_ACCESS_READ | TEE_DATA_FLAG_ACCESS_WRITE |
					 TEE_DATA_FLAG_ACCESS_WRITE_META | TEE_DATA_FLAG_OVERWRITE,
					 TEE_HANDLE_NULL, data, p[0].memref.size, &obj);
	if (res == TEE_SUCCESS)
		TEE_CloseObject(obj);
	TEE_Free(data);
	return res;
}

static TEE_Result cmd_store_read(uint32_t pt, TEE_Param p[4])
{
	TEE_ObjectHandle obj = TEE_HANDLE_NULL;
	TEE_ObjectInfo info;
	size_t n = 0;
	TEE_Result res;

	if (pt != PT(MEMREF_OUTPUT, NONE))
		return TEE_ERROR_BAD_PARAMETERS;
	res = TEE_OpenPersistentObject(TEE_STORAGE_PRIVATE, STORE_OBJ_ID, strlen(STORE_OBJ_ID),
				       TEE_DATA_FLAG_ACCESS_READ, &obj);
	if (res != TEE_SUCCESS)
		return res;
	res = TEE_GetObjectInfo1(obj, &info);
	if (res == TEE_SUCCESS && p[0].memref.size < info.dataSize) {
		p[0].memref.size = info.dataSize;
		res = TEE_ERROR_SHORT_BUFFER;
	}
	if (res == TEE_SUCCESS) {
		/* Read into TA-private memory first, then copy out: secure storage APIs
		 * are not meant to write straight into normal-world shared memory
		 * (OP-TEE panics the TA if you try). */
		void *tmp = TEE_Malloc(info.dataSize ? info.dataSize : 1, TEE_MALLOC_FILL_ZERO);

		if (!tmp) {
			res = TEE_ERROR_OUT_OF_MEMORY;
		} else {
			res = TEE_ReadObjectData(obj, tmp, info.dataSize, &n);
			if (res == TEE_SUCCESS) {
				TEE_MemMove(p[0].memref.buffer, tmp, n);
				p[0].memref.size = n;
			}
			TEE_Free(tmp);
		}
	}
	TEE_CloseObject(obj);
	return res;
}

static TEE_Result cmd_store_delete(uint32_t pt)
{
	TEE_ObjectHandle obj = TEE_HANDLE_NULL;
	TEE_Result res;

	if (pt != PT(NONE, NONE))
		return TEE_ERROR_BAD_PARAMETERS;
	res = TEE_OpenPersistentObject(TEE_STORAGE_PRIVATE, STORE_OBJ_ID, strlen(STORE_OBJ_ID),
				       TEE_DATA_FLAG_ACCESS_WRITE_META, &obj);
	if (res != TEE_SUCCESS)
		return res;
	return TEE_CloseAndDeletePersistentObject1(obj);
}

static TEE_Result cmd_time(uint32_t pt, TEE_Param p[4])
{
	TEE_Time sys, ree;

	if (pt != PT(VALUE_OUTPUT, NONE))
		return TEE_ERROR_BAD_PARAMETERS;
	TEE_GetSystemTime(&sys);    /* TEE's own time base (not changeable from Linux) */
	TEE_GetREETime(&ree);       /* time reported by the normal world: NOT trustworthy */
	p[0].value.a = sys.seconds;
	p[0].value.b = ree.seconds;
	return TEE_SUCCESS;
}

static TEE_Result cmd_tee_property(uint32_t pt, TEE_Param p[4])
{
	static const char *const names[] = {
		"gpd.tee.description", "gpd.tee.apiversion",
		"gpd.tee.internalCore.version", "gpd.tee.trustedos.implementation.version",
	};
	char *out = p[0].memref.buffer, val[96];
	size_t cap = p[0].memref.size, used = 0, i, vlen;

	if (pt != PT(MEMREF_OUTPUT, NONE))
		return TEE_ERROR_BAD_PARAMETERS;
	for (i = 0; i < sizeof(names) / sizeof(names[0]); i++) {
		vlen = sizeof(val);
		if (TEE_GetPropertyAsString(TEE_PROPSET_TEE_IMPLEMENTATION, names[i], val, &vlen) !=
		    TEE_SUCCESS)
			continue;
		used += snprintf(out + used, used < cap ? cap - used : 0, "%s=%s; ", names[i], val);
	}
	if (used >= cap) {
		p[0].memref.size = used + 1;
		return TEE_ERROR_SHORT_BUFFER;
	}
	p[0].memref.size = used + 1;
	return TEE_SUCCESS;
}

static TEE_Result cmd_client_info(struct session *s, uint32_t pt, TEE_Param p[4])
{
	const TEE_UUID *u = &s->client.uuid;
	int n;

	if (pt != PT(MEMREF_OUTPUT, NONE))
		return TEE_ERROR_BAD_PARAMETERS;
	n = snprintf(p[0].memref.buffer, p[0].memref.size,
		     "login=%s uuid=%08x-%04x-%04x-%02x%02x-%02x%02x%02x%02x%02x%02x",
		     login_name(s->client.login), u->timeLow, u->timeMid, u->timeHiAndVersion,
		     u->clockSeqAndNode[0], u->clockSeqAndNode[1], u->clockSeqAndNode[2],
		     u->clockSeqAndNode[3], u->clockSeqAndNode[4], u->clockSeqAndNode[5],
		     u->clockSeqAndNode[6], u->clockSeqAndNode[7]);
	if (n < 0 || (size_t)n >= p[0].memref.size) {
		p[0].memref.size = (n < 0 ? 0 : n) + 1;
		return TEE_ERROR_SHORT_BUFFER;
	}
	p[0].memref.size = n + 1;
	return TEE_SUCCESS;
}

/* Only TRUSTED clients (other TAs) may use the device secret. A normal-world client app,
 * whatever login method it uses, is refused. */
static TEE_Result cmd_hmac_secret(struct session *s, uint32_t pt, TEE_Param p[4])
{
	TEE_ObjectHandle key = TEE_HANDLE_NULL;
	TEE_OperationHandle op = TEE_HANDLE_NULL;
	TEE_Attribute attr;
	uint8_t k[32];
	size_t mac_len = 32;
	void *in;
	TEE_Result res;

	if (pt != PT(MEMREF_INPUT, MEMREF_OUTPUT))
		return TEE_ERROR_BAD_PARAMETERS;
	/* Access control: only one named TA may use the device secret. Checking only
	 * login == TRUSTED_APP would let ANY installed TA in; pin the caller's UUID too. */
	if (s->client.login != TEE_LOGIN_TRUSTED_APP ||
	    memcmp(&s->client.uuid, &allowed_ta, sizeof(allowed_ta))) {
		IMSG("gp_service: HMAC refused for login=%s", login_name(s->client.login));
		return TEE_ERROR_ACCESS_DENIED;
	}
	if (p[1].memref.size < 32) {
		p[1].memref.size = 32;
		return TEE_ERROR_SHORT_BUFFER;
	}
	res = get_or_create_hmac_key(k);
	if (res != TEE_SUCCESS)
		return res;
	in = copy_in(&p[0]);
	if (!in)
		return TEE_ERROR_OUT_OF_MEMORY;
	TEE_InitRefAttribute(&attr, TEE_ATTR_SECRET_VALUE, k, sizeof(k));
	res = TEE_AllocateTransientObject(TEE_TYPE_HMAC_SHA256, 256, &key);
	if (res == TEE_SUCCESS)
		res = TEE_PopulateTransientObject(key, &attr, 1);
	if (res == TEE_SUCCESS)
		res = TEE_AllocateOperation(&op, TEE_ALG_HMAC_SHA256, TEE_MODE_MAC, 256);
	if (res == TEE_SUCCESS)
		res = TEE_SetOperationKey(op, key);
	if (res == TEE_SUCCESS) {
		TEE_MACInit(op, NULL, 0);
		res = TEE_MACComputeFinal(op, in, p[0].memref.size, p[1].memref.buffer, &mac_len);
	}
	if (res == TEE_SUCCESS)
		p[1].memref.size = mac_len;
	TEE_MemFill(k, 0, sizeof(k));
	if (op != TEE_HANDLE_NULL)
		TEE_FreeOperation(op);
	if (key != TEE_HANDLE_NULL)
		TEE_FreeTransientObject(key);
	TEE_Free(in);
	return res;
}

TEE_Result TA_InvokeCommandEntryPoint(void *sess_ctx, uint32_t cmd, uint32_t pt, TEE_Param p[4])
{
	struct session *s = sess_ctx;

	switch (cmd) {
	case CMD_VALUE_INC:        return cmd_value_inc(s, pt, p);
	case CMD_REVERSE:          return cmd_reverse(pt, p);
	case CMD_SHA256:           return cmd_sha256(pt, p);
	case CMD_RANDOM:           return cmd_random(pt, p);
	case CMD_AES_GCM_SELFTEST: return cmd_aes_gcm_selftest(pt, p);
	case CMD_STORE_WRITE:      return cmd_store_write(pt, p);
	case CMD_STORE_READ:       return cmd_store_read(pt, p);
	case CMD_STORE_DELETE:     return cmd_store_delete(pt);
	case CMD_TIME:             return cmd_time(pt, p);
	case CMD_TEE_PROPERTY:     return cmd_tee_property(pt, p);
	case CMD_CLIENT_INFO:      return cmd_client_info(s, pt, p);
	case CMD_HMAC_SECRET:      return cmd_hmac_secret(s, pt, p);
	case CMD_PANIC:
		IMSG("gp_service: TEE_Panic requested");
		TEE_Panic(0xdead);
		return TEE_ERROR_GENERIC;   /* not reached */
	default:
		return TEE_ERROR_NOT_SUPPORTED;
	}
}
