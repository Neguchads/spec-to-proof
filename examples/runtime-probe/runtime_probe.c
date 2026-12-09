/* Controlled Linux fixture only. This is not an untrusted-code sandbox. */
#define _GNU_SOURCE
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <linux/capability.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/prctl.h>
#include <sys/resource.h>
#include <sys/socket.h>
#include <sys/syscall.h>
#include <unistd.h>

static void check(int condition, const char *message) {
    if (!condition) { fprintf(stderr, "FAIL: %s (errno=%d)\n", message, errno); exit(1); }
    printf("PASS: %s\n", message);
}

int main(int argc, char **argv) {
    struct __user_cap_header_struct header = {_LINUX_CAPABILITY_VERSION_3, 0};
    struct __user_cap_data_struct caps[2] = {{0}};
    struct rlimit cpu = {2, 2}, memory = {64 * 1024 * 1024, 64 * 1024 * 1024};
    struct sockaddr_in address = {0};
    int fd;
    check(argc == 3, "fixed fixture arguments");
    check(getpid() == 1, "private PID namespace");
    check(access(argv[2], F_OK) == 0, "host sentinel exists before confinement");
    check(chroot(argv[1]) == 0 && chdir("/") == 0, "separate filesystem root");
    check(prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) == 0, "no new privileges");
    for (int cap = 0; cap < 64; ++cap) {
        if (prctl(PR_CAPBSET_DROP, cap, 0, 0, 0) != 0) {
            check(errno == EINVAL, "capability bounding-set exhaustion");
            break;
        }
    }
    check(syscall(SYS_capset, &header, caps) == 0, "drop effective/permitted capabilities");
    check(syscall(SYS_capget, &header, caps) == 0 &&
          !caps[0].effective && !caps[1].effective && !caps[0].permitted && !caps[1].permitted,
          "no effective or permitted capabilities");
    check(setrlimit(RLIMIT_CPU, &cpu) == 0 && setrlimit(RLIMIT_AS, &memory) == 0,
          "CPU and address-space limits installed");
    check(access(argv[2], F_OK) != 0 && errno == ENOENT, "host sentinel inaccessible");
    fd = open("/unexpected", O_WRONLY | O_CREAT | O_EXCL, 0600);
    check(fd < 0 && errno == EROFS, "read-only fixture root");
    fd = socket(AF_INET, SOCK_STREAM | SOCK_NONBLOCK, 0);
    check(fd >= 0, "network probe socket");
    address.sin_family = AF_INET;
    address.sin_port = htons(9);
    check(inet_pton(AF_INET, "192.0.2.1", &address.sin_addr) == 1, "reserved test address");
    check(connect(fd, (struct sockaddr *)&address, sizeof(address)) < 0 && errno == ENETUNREACH,
          "no route outside network namespace");
    close(fd);
    puts("CONTROLLED RUNTIME PROBE PASS ONLY");
    return 0;
}
