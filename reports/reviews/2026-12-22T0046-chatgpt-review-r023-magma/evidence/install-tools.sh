#!/usr/bin/env bash
# Linux x86-64 reproduction recipe. This script itself was not run end-to-end.
set -euo pipefail
root="${1:-$PWD/cuboid-tools}"
mkdir -p "$root/downloads"
root="$(cd "$root" && pwd)"
cd "$root/downloads"
curl -fL -o pari-2.19.1.tar.gz https://pari.math.u-bordeaux.fr/pub/pari/unix/pari-2.19.1.tar.gz
printf '%s  %s\n' 419553b11ff8c3ecb8e9031b7d91d7cee003a5d721e685fcb499565c96fe2943 pari-2.19.1.tar.gz | sha256sum -c -
tar -xzf pari-2.19.1.tar.gz
(cd pari-2.19.1 && ./Configure --prefix="$root/pari" && make -j4 all && make install)
curl -fL -o lean-4.37.0-linux.tar.zst https://github.com/leanprover/lean4/releases/download/v4.37.0/lean-4.37.0-linux.tar.zst
printf '%s  %s\n' 7b808df6098591a7f3ce1d473e7a6d55043683fc9fb35242db744ce871f25a43 lean-4.37.0-linux.tar.zst | sha256sum -c -
mkdir -p "$root/lean"
tar --zstd -xf lean-4.37.0-linux.tar.zst -C "$root/lean" --strip-components=1
printf 'Installed in %s\n' "$root"
"$root/lean/bin/lean" --version
printf 'print(version());quit\n' | "$root/pari/bin/gp" -q -f
