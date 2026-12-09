#!/bin/sh
# Trusted, controlled fixture only. Never pass candidate code or commands here.
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
for cmd in cc unshare mount timeout mktemp; do
    command -v "$cmd" >/dev/null || { echo "BLOCKED: missing $cmd" >&2; exit 1; }
done
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
mkdir "$work/root"
printf 'controlled sentinel\n' > "$work/host-sentinel"
cc -static -std=c11 -Wall -Wextra -Werror "$here/runtime_probe.c" -o "$work/probe"
timeout --kill-after=2s 15s unshare --user --map-root-user --mount --net --pid --fork --kill-child \
    sh -eu -c 'mount --make-rprivate /; mount --bind "$1/root" "$1/root"; mount -o remount,bind,ro "$1/root"; exec "$1/probe" "$1/root" "$1/host-sentinel"' sh "$work"
