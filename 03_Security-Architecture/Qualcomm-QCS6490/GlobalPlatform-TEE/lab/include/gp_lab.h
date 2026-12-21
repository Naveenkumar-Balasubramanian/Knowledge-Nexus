/* Shared between the client applications (normal world) and the trusted applications.
 * UUIDs and command IDs are the "contract" of a GlobalPlatform TA interface. */
#ifndef GP_LAB_H
#define GP_LAB_H

/* Service TA: offers the secure services */
#define GP_SERVICE_UUID \
	{ 0x80d4e61a, 0x55fe, 0x4587, { 0xae, 0xcb, 0xd4, 0x1e, 0x3c, 0xf8, 0xbe, 0xc2 } }
/* Trusted client TA: a TA that is itself a client of the service TA (TA-to-TA) */
#define GP_TRUSTED_CLIENT_UUID \
	{ 0x3cb9dc81, 0x0a15, 0x4ba4, { 0xbf, 0xca, 0x75, 0x61, 0x48, 0x7d, 0x63, 0xe9 } }

/* Service TA commands */
#define CMD_VALUE_INC        0  /* value inout: a+1, b = client login method               */
#define CMD_REVERSE          1  /* memref inout: reverse the bytes                          */
#define CMD_SHA256           2  /* memref in data, memref out digest (32 bytes)             */
#define CMD_RANDOM           3  /* memref out: TEE_GenerateRandom                           */
#define CMD_AES_GCM_SELFTEST 4  /* memref out: tag; AES-256-GCM encrypt+decrypt inside TA   */
#define CMD_STORE_WRITE      5  /* memref in: write persistent object "lab_obj"            */
#define CMD_STORE_READ       6  /* memref out: read it back                                 */
#define CMD_STORE_DELETE     7  /* delete it                                                */
#define CMD_TIME             8  /* value out a: system time s, b: REE time s                */
#define CMD_TEE_PROPERTY     9  /* memref out: gpd.tee.description string                   */
#define CMD_CLIENT_INFO     10  /* memref out: login method + client UUID as text           */
#define CMD_HMAC_SECRET     11  /* memref in data, memref out MAC; TRUSTED-APP CLIENTS ONLY */
#define CMD_PANIC           12  /* TEE_Panic: kills the TA instance                         */

/* Trusted client TA commands */
#define TC_CMD_HMAC_VIA_SERVICE 0 /* memref in data, memref out MAC, memref out service's view of us */

#define STORE_OBJ_ID   "lab_obj"
#define KEY_OBJ_ID     "hmac_key"

#endif
