#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
set -euo pipefail
source "$(dirname "$(realpath "$0")")/dependencies.sh"
packages=("${assets[@]}" "${native[@]}" "${frames_dev[@]}" "${style_dev[@]}")
case "$*" in
    '') ;;
    --tests) packages+=("${tests[@]}") ;;
    *) echo "Usage: $0 [--tests]" >&2; exit 2 ;;
esac
missing_packages "${packages[@]}"
if (( ${#missing[@]} )); then
    sudo apt-get update
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends --no-remove "${missing[@]}"
else
    echo "Build dependencies already installed."
fi
