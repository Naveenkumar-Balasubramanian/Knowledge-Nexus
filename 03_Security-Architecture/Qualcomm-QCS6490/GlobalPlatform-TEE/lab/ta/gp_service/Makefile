# Build:  make CROSS_COMPILE=aarch64-linux-gnu- TA_DEV_KIT_DIR=<optee_os out>/export-ta_arm64
BINARY = 80d4e61a-55fe-4587-aecb-d41e3cf8bec2
-include $(TA_DEV_KIT_DIR)/mk/ta_dev_kit.mk
ifeq ($(wildcard $(TA_DEV_KIT_DIR)/mk/ta_dev_kit.mk), )
clean:
	@echo 'Note: $$(TA_DEV_KIT_DIR)/mk/ta_dev_kit.mk not found, cannot clean TA'
endif
