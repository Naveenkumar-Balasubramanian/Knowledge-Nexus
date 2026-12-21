#ifndef USER_TA_HEADER_DEFINES_H
#define USER_TA_HEADER_DEFINES_H
#include <gp_lab.h>

#define TA_UUID          GP_TRUSTED_CLIENT_UUID
#define TA_FLAGS         (TA_FLAG_SINGLE_INSTANCE | TA_FLAG_MULTI_SESSION)
#define TA_STACK_SIZE    (8 * 1024)
#define TA_DATA_SIZE     (32 * 1024)
#define TA_VERSION       "1.0"
#define TA_DESCRIPTION   "Knowledge-Nexus GP trusted-client TA (calls gp_service)"
#endif
