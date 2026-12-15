#!/bin/bash
# Build a standalone file-backed Ex-word Linux executable; no kernel module.
set -euo pipefail
if [ "$#" != 2 ]; then
    echo "usage: $0 /absolute/path/to/sh4aeb-buildroot-linux-musl- OUT" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
cross=$(realpath -m "$1")
out=$(realpath -m "$2")
mkdir -p "$out"
cd "$root"
autoreconf -fi
mkdir -p "$out/build"
cd "$out/build"
CC="${cross}gcc" CFLAGS="-Os -ffunction-sections -fdata-sections" \
    LDFLAGS="-static -Wl,--gc-sections" "$root/configure" \
    --host="$("${cross}gcc" -dumpmachine)" --disable-siocgstamp --without-systemd
make -j"$(nproc)" -C src sntpd
"${cross}strip" -s src/sntpd -o "$out/SNTPD.BIN"
"${cross}readelf" -h -l "$out/SNTPD.BIN" > "$out/elf.txt"
grep -q 'big endian' "$out/elf.txt"
grep -q 'sh4a-nofpu' "$out/elf.txt"
! grep -q INTERP "$out/elf.txt"
cp "$root/COPYING" "$out/COPYING"
(cd "$out" && sha256sum SNTPD.BIN > SHA256.TXT)
