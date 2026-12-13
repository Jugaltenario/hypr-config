#!/usr/bin/env bash
# Waybar JSON feed: highlight when the idle daemon is disabled.
set -u
if pgrep -x hypridle >/dev/null 2>&1; then
    printf '{"text":"","class":"","tooltip":"Idle enabled"}\n'
else
    printf '{"text":"\\uf236","class":"active","tooltip":"Idle disabled"}\n'
fi
