#!/usr/bin/env python3
"""Fixed Docker fixture for a disposable Linux CI worker; never accepts candidate code."""
import json
import subprocess
import tempfile
import uuid
from pathlib import Path


def command(*args, timeout=30):
    result = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError(f"{args[0]} {args[1]} failed: {result.stderr[-1000:]}")
    return result.stdout.strip()


def require(value, description):
    if not value:
        raise RuntimeError("FAIL: " + description)
    print("PASS: " + description, flush=True)


def inspect(name):
    return json.loads(command("docker", "inspect", name))[0]


def run_fixture(image, hang=False):
    name = "s2p-probe-" + uuid.uuid4().hex
    try:
        command("docker", "create", "--pull=never", "--name", name,
                "--network=none", "--read-only", "--cap-drop=ALL",
                "--security-opt=no-new-privileges", "--pids-limit=16",
                "--memory=64m", "--memory-swap=64m", "--cpus=0.5",
                "--user=65534:65534", "--cgroupns=private", "--ipc=private",
                image, *(["hang"] if hang else []))
        info = inspect(name)
        host = info["HostConfig"]
        require(host["ReadonlyRootfs"] and host["NetworkMode"] == "none"
                and not host["Privileged"] and not info["Mounts"],
                "read-only root, no network, no mounts, not privileged")
        require(host["PidsLimit"] == 16 and host["Memory"] == 64 * 1024 * 1024
                and host["MemorySwap"] == host["Memory"] and host["NanoCpus"] == 500000000,
                "configured PID, memory, swap and CPU limits")
        require("ALL" in host["CapDrop"] and any(
                x.startswith("no-new-privileges") for x in host["SecurityOpt"])
                and info["Config"]["User"] == "65534:65534"
                and host["PidMode"] != "host" and host["IpcMode"] == "private"
                and host["CgroupnsMode"] == "private", "configured privilege boundaries")
        if hang:
            try:
                command("docker", "start", "-a", name, timeout=5)
            except subprocess.TimeoutExpired as exc:
                out = exc.stdout or b""
                if isinstance(out, bytes):
                    out = out.decode(errors="replace")
                require("HANG FIXTURE STARTED" in out, "running parent/child fixture hit deadline")
            else:
                raise RuntimeError("FAIL: hang fixture did not time out")
        else:
            result = command("docker", "start", "-a", name, timeout=15)
            print(result, flush=True)
            require("CONTROLLED CONTAINER PROBE PASS ONLY" in result and
                    inspect(name)["State"]["ExitCode"] == 0, "fixed probe exit status")
    finally:
        # Only our randomly named fixture is removed; check daemon response and absence.
        present = command("docker", "ps", "-a", "--filter", "name=^/" + name + "$",
                          "--format", "{{.Names}}")
        if present == name:
            command("docker", "rm", "-f", name)
        require(not command("docker", "ps", "-a", "--filter", "name=^/" + name + "$",
                            "--format", "{{.Names}}"), "fixture container removed")


def main():
    command("docker", "info", "--format", "{{.ServerVersion}}")
    source = Path(__file__).resolve().with_name("container_probe.c")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        command("cc", "-static", "-std=c11", "-Wall", "-Wextra", "-Werror",
                str(source), "-o", str(root / "probe"))
        # Scratch image, no external base image or dependencies.
        (root / "Dockerfile").write_text(
            'FROM scratch\nLABEL org.spec-to-proof.fixture="' + uuid.uuid4().hex +
            '"\nCOPY probe /probe\nENTRYPOINT ["/probe"]\n', encoding="utf-8")
        image = None
        try:
            command("docker", "build", "--network=none", "--pull=false",
                    "--iidfile", str(root / "iid"), str(root), timeout=60)
            image = (root / "iid").read_text().strip()
            if not image.startswith("sha256:") or len(image) != 71:
                raise RuntimeError("unexpected fixture image identity")
            run_fixture(image)
            run_fixture(image, hang=True)
            print("CONTROLLED CONTAINER AND DEADLINE FIXTURES PASS", flush=True)
        finally:
            if image:
                command("docker", "image", "rm", image)


if __name__ == "__main__":
    main()
