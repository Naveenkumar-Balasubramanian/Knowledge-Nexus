/* TA properties (GP Internal Core API: gpd.ta.* properties) */
#ifndef USER_TA_HEADER_DEFINES_H
#define USER_TA_HEADER_DEFINES_H
#include <gp_lab.h>

#define TA_UUID          GP_SERVICE_UUID
/* single instance shared by all sessions, several sessions at once, stay loaded between sessions */
#define TA_FLAGS         (TA_FLAG_SINGLE_INSTANCE | TA_FLAG_MULTI_SESSION | TA_FLAG_INSTANCE_KEEP_ALIVE)
#define TA_STACK_SIZE    (8 * 1024)
#define TA_DATA_SIZE     (64 * 1024)
#define TA_VERSION       "1.0"
#define TA_DESCRIPTION   "Knowledge-Nexus GP service TA"
#endif
