#!/usr/bin/env bash
# Waybar JSON feed: highlight while Do Not Disturb is on.
set -u
if ! command -v swaync-client >/dev/null 2>&1; then
    printf '{"text":"","class":""}\n'
    exit 0
fi
if [[ $(swaync-client -D 2>/dev/null) == "true" ]]; then
    printf '{"text":"\\uf1f6","class":"active","tooltip":"Notifications silenced"}\n'
else
    printf '{"text":"","class":"","tooltip":"Notifications enabled"}\n'
fi
