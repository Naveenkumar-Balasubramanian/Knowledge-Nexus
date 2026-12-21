// SPDX-License-Identifier: BSD-2-Clause
/*
 * GP trusted-client TA: a Trusted Application that is a *client* of another TA.
 * It uses the TA-to-TA part of the GP Internal Core API (TEE_OpenTASession,
 * TEE_InvokeTACommand, TEE_CloseTASession). The service TA sees this caller with
 * login = TEE_LOGIN_TRUSTED_APP and this TA's UUID, and therefore allows the HMAC
 * with the device secret that it refuses to normal-world clients.
 */
#include <string.h>
#include <tee_internal_api.h>
#include <tee_internal_api_extensions.h>
#include <gp_lab.h>

TEE_Result TA_CreateEntryPoint(void) { return TEE_SUCCESS; }
void TA_DestroyEntryPoint(void) { }

TEE_Result TA_OpenSessionEntryPoint(uint32_t pt, TEE_Param p[4], void **ctx)
{
	(void)pt; (void)p; (void)ctx;
	return TEE_SUCCESS;
}

void TA_CloseSessionEntryPoint(void *ctx) { (void)ctx; }

static TEE_Result hmac_via_service(uint32_t pt, TEE_Param p[4])
{
	const TEE_UUID svc = GP_SERVICE_UUID;
	TEE_TASessionHandle sess = TEE_HANDLE_NULL;
	TEE_Param q[4];
	uint32_t origin = 0;
	uint8_t data[256], mac[32];
	char info[128];
	TEE_Result res;

	if (pt != TEE_PARAM_TYPES(TEE_PARAM_TYPE_MEMREF_INPUT, TEE_PARAM_TYPE_MEMREF_OUTPUT,
				  TEE_PARAM_TYPE_MEMREF_OUTPUT, TEE_PARAM_TYPE_NONE))
		return TEE_ERROR_BAD_PARAMETERS;
	if (p[0].memref.size > sizeof(data) || p[1].memref.size < sizeof(mac) ||
	    p[2].memref.size < sizeof(info)) {
		p[1].memref.size = sizeof(mac);
		p[2].memref.size = sizeof(info);
		return TEE_ERROR_SHORT_BUFFER;
	}
	/* Copy the normal-world input into private memory before handing it on */
	TEE_MemMove(data, p[0].memref.buffer, p[0].memref.size);

	res = TEE_OpenTASession(&svc, TEE_TIMEOUT_INFINITE, 0, NULL, &sess, &origin);
	if (res != TEE_SUCCESS) {
		EMSG("open service session failed 0x%x origin %u", res, origin);
		return res;
	}
	/* 1) ask the service how it sees us */
	TEE_MemFill(q, 0, sizeof(q));
	q[0].memref.buffer = info;
	q[0].memref.size = sizeof(info);
	res = TEE_InvokeTACommand(sess, TEE_TIMEOUT_INFINITE, CMD_CLIENT_INFO,
				  TEE_PARAM_TYPES(TEE_PARAM_TYPE_MEMREF_OUTPUT, TEE_PARAM_TYPE_NONE,
						  TEE_PARAM_TYPE_NONE, TEE_PARAM_TYPE_NONE),
				  q, &origin);
	/* 2) use the trusted-only service */
	if (res == TEE_SUCCESS) {
		TEE_MemFill(q, 0, sizeof(q));
		q[0].memref.buffer = data;
		q[0].memref.size = p[0].memref.size;
		q[1].memref.buffer = mac;
		q[1].memref.size = sizeof(mac);
		res = TEE_InvokeTACommand(sess, TEE_TIMEOUT_INFINITE, CMD_HMAC_SECRET,
					  TEE_PARAM_TYPES(TEE_PARAM_TYPE_MEMREF_INPUT,
							  TEE_PARAM_TYPE_MEMREF_OUTPUT,
							  TEE_PARAM_TYPE_NONE, TEE_PARAM_TYPE_NONE),
					  q, &origin);
	}
	TEE_CloseTASession(sess);
	if (res != TEE_SUCCESS)
		return res;
	TEE_MemMove(p[1].memref.buffer, mac, sizeof(mac));
	p[1].memref.size = sizeof(mac);
	TEE_MemMove(p[2].memref.buffer, info, strlen(info) + 1);
	p[2].memref.size = strlen(info) + 1;
	return TEE_SUCCESS;
}

TEE_Result TA_InvokeCommandEntryPoint(void *ctx, uint32_t cmd, uint32_t pt, TEE_Param p[4])
{
	(void)ctx;
	if (cmd == TC_CMD_HMAC_VIA_SERVICE)
		return hmac_via_service(pt, p);
	return TEE_ERROR_NOT_SUPPORTED;
}
