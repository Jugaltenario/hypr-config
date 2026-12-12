#!/usr/bin/env bash
# Route HyDE's animation selector to the Waybar-friendly, theme-matched one.
# The upstream Lua selector needs lgi/lfs, which this session's Lua lacks.
set -u
ANIM="$HOME/.config/hypr/scripts/animations-menu"

case "${1:-menu}" in
    --select | -s | select) exec "$ANIM" menu ;;
    --current | -c | current) exec "$ANIM" current ;;
    --next | -n | next) exec "$ANIM" next ;;
    --prev | -p | prev) exec "$ANIM" prev ;;
    --set | -S | set)
        shift
        [[ $# -gt 0 ]] || { echo "animations: --set needs a profile key" >&2; exit 2; }
        exec "$ANIM" apply "$1"
        ;;
    menu) exec "$ANIM" menu ;;
    *)
        echo "animations: routing to the Waybar animation picker" >&2
        exec "$ANIM" menu
        ;;
esac
