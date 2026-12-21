// SPDX-License-Identifier: BSD-2-Clause
/* Minimal /init for the GP lab: mount kernel file systems, start tee-supplicant
 * (normal-world helper that loads TAs from /lib/optee_armtz and provides storage),
 * run the GP client test, then power off. No shell, no BusyBox needed. */
#include <stdio.h>
#include <unistd.h>
#include <sys/mount.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <sys/reboot.h>

static pid_t start(const char *path)
{
	pid_t pid = fork();

	if (pid == 0) {
		execl(path, path, (char *)NULL);
		perror(path);
		_exit(127);
	}
	return pid;
}

int main(void)
{
	int status = 0;
	pid_t pid;

	mount("proc", "/proc", "proc", 0, NULL);
	mount("sysfs", "/sys", "sysfs", 0, NULL);
	mount("devtmpfs", "/dev", "devtmpfs", 0, NULL);
	mkdir("/data", 0700);
	mkdir("/data/tee", 0700);

	printf("init: /dev/tee0 %s, /dev/teepriv0 %s\n",
	       access("/dev/tee0", F_OK) ? "missing" : "present",
	       access("/dev/teepriv0", F_OK) ? "missing" : "present");
	start("/usr/sbin/tee-supplicant");
	sleep(1);

	pid = start("/usr/bin/gp_client");
	waitpid(pid, &status, 0);
	printf("init: gp_client exit status %d\n", WIFEXITED(status) ? WEXITSTATUS(status) : -1);

	sync();
	reboot(RB_POWER_OFF);
	return 0;
}
