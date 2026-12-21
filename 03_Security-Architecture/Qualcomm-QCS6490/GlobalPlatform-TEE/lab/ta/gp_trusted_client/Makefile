# Build:  make CROSS_COMPILE=aarch64-linux-gnu- TA_DEV_KIT_DIR=<optee_os out>/export-ta_arm64
BINARY = 3cb9dc81-0a15-4ba4-bfca-7561487d63e9
-include $(TA_DEV_KIT_DIR)/mk/ta_dev_kit.mk
ifeq ($(wildcard $(TA_DEV_KIT_DIR)/mk/ta_dev_kit.mk), )
clean:
	@echo 'Note: $$(TA_DEV_KIT_DIR)/mk/ta_dev_kit.mk not found, cannot clean TA'
endif
