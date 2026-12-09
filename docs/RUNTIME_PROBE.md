# Controlled Linux runtime probe

Status: local controlled fixture executed; general runtime isolation and independent deployment are unverified.

Run only the fixed, reviewed fixture in a disposable Linux environment with unshare, mount, GNU timeout, a C compiler and static C libraries. No arbitrary candidate program, build hook, script or input is accepted. Do not grant sudo or relax host protections when unavailable. The script creates and removes only its own temporary directory; mount changes are private to the new namespace.

```sh
sh examples/runtime-probe/run_runtime_probe.sh
```

## Observed local evidence

Environment: Linux 6.18.64 x86_64, GCC 14.2.0, util-linux 2.41.5, GNU coreutils 9.7. Local environment UID was 0 inside an already disposable container; this does not establish deployment as an independent unprivileged service. The fixture was compiled statically with warnings treated as errors. Command exited 0. Exact local Git blob hashes:

- runtime_probe.c: 60c6fa06d241045b726f04744800d0fa745f315a
- run_runtime_probe.sh: 0f0b50eb99215ef5a9a284b479586678d12c448d

Observed output:

```text
PASS: fixed fixture arguments
PASS: private PID namespace
PASS: host sentinel exists before confinement
PASS: separate filesystem root
PASS: no new privileges
PASS: capability bounding-set exhaustion
PASS: drop effective/permitted capabilities
PASS: no effective or permitted capabilities
PASS: CPU and address-space limits installed
PASS: host sentinel inaccessible
PASS: read-only fixture root
PASS: network probe socket
PASS: reserved test address
PASS: no route outside network namespace
CONTROLLED RUNTIME PROBE PASS ONLY
```

## Limits and promotion

This is a controlled mechanism probe, not a general sandbox. It does not test arbitrary malicious code, kernel exploits, inherited file descriptors, all filesystem/network escape paths, total memory across a process tree, process-count/cgroup enforcement, seccomp, authenticated output transport, or a separately administered issuer. The test checks installation of CPU/address-space limits, not forced termination under resource exhaustion. The fixed fixture is trusted and runs within the same host used by the maintainer. Never replace it with arbitrary candidate code or use the result to approve Strict. Missing namespaces or tool support is BLOCKED, not a pass. Before a consumer runtime pilot, independently review the isolation design and use a separately controlled mature runtime (for example a restricted container or VM with verified host policy), dedicated credentials and receipt authority. Verify denial paths and timeout/cleanup on the actual target host.

Published Git tree at 07e396a83672c678fbf535b976fedb5172646baf contains both exact tested blob IDs above. All three workflows on that revision completed successfully; the namespace probe itself was executed locally, not in GitHub CI.

## Controlled host deadline observations

In the same disposable local environment, a Python parent invoked GNU timeout with an outer five-second subprocess timeout, measured with time.monotonic(). Actual results:

| Fixed argv | Return code observed by Python | Elapsed |
| --- | --- | --- |
| `timeout --kill-after=1s 1s sleep 10` | 124 | 1.002 s |
| `timeout --kill-after=1s 1s python3 -c 'import signal,time; signal.signal(signal.SIGTERM,signal.SIG_IGN); time.sleep(10)'` | -9 (SIGKILL) | 2.006 s |

Both expected outcomes were asserted successfully. These fixed harmless processes exercised ordinary deadline and escalation paths. They did not test a real agent, process-tree/cgroup cleanup, or authenticated journal integration. Do not generalize to arbitrary candidate execution. Keep production circuit breaker partial until the actual trusted host enforces and records these controls.
