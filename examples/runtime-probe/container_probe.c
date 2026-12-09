/* Fixed runtime fixture. No untrusted candidate code is accepted. */
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <linux/capability.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/syscall.h>
#include <unistd.h>

static void check(int ok, const char *message) {
    if (!ok) { fprintf(stderr, "FAIL: %s (%d)\n", message, errno); exit(1); }
    printf("PASS: %s\n", message);
}

int main(int argc, char **argv) {
    struct __user_cap_header_struct header = {_LINUX_CAPABILITY_VERSION_3, 0};
    struct __user_cap_data_struct caps[2] = {{0}};
    struct sockaddr_in address = {0};
    int fd;
    if (argc == 2 && strcmp(argv[1], "hang") == 0) {
        pid_t child = fork();
        if (child < 0) return 2;
        if (child > 0) { puts("HANG FIXTURE STARTED"); fflush(stdout); }
        for (;;) pause();
    }
    if (argc != 1) return 2;
    check(getuid() == 65534 && getgid() == 65534, "nonroot user");
    check(getpid() == 1, "private PID namespace");
    check(prctl(PR_GET_NO_NEW_PRIVS, 0, 0, 0, 0) == 1, "no new privileges");
    check(syscall(SYS_capget, &header, caps) == 0 &&
          !caps[0].effective && !caps[1].effective &&
          !caps[0].permitted && !caps[1].permitted, "no effective or permitted capabilities");
    fd = open("/unexpected", O_CREAT | O_EXCL | O_WRONLY, 0600);
    check(fd < 0 && (errno == EROFS || errno == EACCES), "root write denied");
    fd = socket(AF_INET, SOCK_STREAM | SOCK_NONBLOCK, 0);
    check(fd >= 0, "network probe socket");
    address.sin_family = AF_INET;
    address.sin_port = htons(9);
    check(inet_pton(AF_INET, "192.0.2.1", &address.sin_addr) == 1, "reserved test address");
    check(connect(fd, (struct sockaddr *)&address, sizeof(address)) < 0 &&
          errno == ENETUNREACH, "no external network route");
    close(fd);
    puts("CONTROLLED CONTAINER PROBE PASS ONLY");
    return 0;
}
