#!/usr/bin/env bash
# PJRC Linux x86-64. Fetch into a new local directory without root privileges.
set -euo pipefail
cd "$(dirname "$0")"
: "${T4:?Set T4 to an absolute, new toolchain directory}"
[[ "$T4" == /* && ! -e "$T4" ]] || { echo 'Use a new absolute T4 path'; exit 1; }
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
mkdir "$T4"
while read -r url && read -r checksum; do
    curl -fsSL --retry 2 -o "$scratch/pkg.zst" "$url"
    echo "${checksum#SHA-256:}  $scratch/pkg.zst" | sha256sum -c -
    case "$url" in
      *teensy-package*) tar xf "$scratch/pkg.zst" -C "$T4" avr/cores/teensy4 avr/libraries/SPI ;;
      *) tar xf "$scratch/pkg.zst" -C "$T4" ;;
    esac
done < toolchain.txt
