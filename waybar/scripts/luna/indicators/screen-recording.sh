#!/usr/bin/env bash
# Waybar JSON feed: highlight while a screen recorder is running.
set -u
if pgrep -x wl-screenrec >/dev/null 2>&1 || pgrep -x wf-recorder >/dev/null 2>&1; then
    printf '{"text":"\\uf03d","class":"active","tooltip":"Screen recording"}\n'
else
    printf '{"text":"","class":""}\n'
fi
