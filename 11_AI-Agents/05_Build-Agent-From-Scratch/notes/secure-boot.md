# Secure boot

Secure boot is a chain of trust. The boot ROM inside the chip checks the signature of the bootloader with a public key whose hash is burned into fuses. The bootloader then checks the kernel, and the kernel checks what it loads.

If a signature check fails, the device refuses to run that image. This stops attackers from running modified firmware.

Anti-rollback counters stop an attacker from installing an older, signed but vulnerable image.
