#!/usr/bin/env bash
# Generate the Wayland bindings outside the source tree.
set -euo pipefail
cd -- "$(dirname -- "$0")"
tmp=$(mktemp -d .activity.XXXXXXXX)
trap 'rm -rf -- "$tmp"' EXIT
data=$(pkg-config --variable=pkgdatadir wayland-protocols)
xml="$data/staging/ext-idle-notify/ext-idle-notify-v1.xml"
wayland-scanner client-header "$xml" "$tmp/ext-idle.h"
wayland-scanner private-code "$xml" "$tmp/ext-idle.c"
# shellcheck disable=SC2046
"${CC:-cc}" -std=c17 -Wall -Wextra -O2 -I"$tmp" activity.c "$tmp/ext-idle.c" \
    $(pkg-config --cflags --libs wayland-client) -o "$tmp/vegas-ascii-activity"
mv -f -- "$tmp/vegas-ascii-activity" ./vegas-ascii-activity
