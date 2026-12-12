#!/usr/bin/env bash
# Keep the mechabar layout in charge of ~/.config/waybar.
#
# HyDE's waybar.py rewrites config.jsonc from staterc before it even parses
# arguments, so merely asking for --help can replace the bar. This wrapper
# never lets that happen: layout commands are routed to the safe picker in
# ~/.config/waybar/scripts/layout-menu, and theme hooks only reload Waybar.
set -u

LIB_DIR="${LIB_DIR:-$HOME/.local/lib}"
LAYOUT_MENU="$HOME/.config/waybar/scripts/layout-menu"

usage() {
    cat <<'EOF'
Usage: hyde-shell waybar [command]

  (no command), -n, --next, -L, --select-layout, -S, --select
                              open the Waybar layout picker
  -p, --prev                  previous Waybar layout
  --set NAME                  apply a layout by name
  -u, -g, -i, -b, --update    reload Waybar after a theme change
  -k, --kill                  restart Waybar
  --hide                      toggle Waybar visibility
  -h, --help                  this help

Layouts are managed by ~/.config/waybar/scripts/layout-menu.
HyDE's own layout switcher is disabled because it overwrites the mechabar config.
EOF
}

action=""
reload=0
hide=0
restart=0
set_name=""
unknown=""
args=("$@")

for ((i = 0; i < ${#args[@]}; i++)); do
    arg="${args[$i]}"
    case "$arg" in
        --set)
            set_name="${args[$((i + 1))]:-}"
            ((i++))
            ;;
        -n | --next | -L | --select-layout | -S | --select)
            action=menu
            ;;
        -p | --prev)
            action=prev
            ;;
        -u | --update | -g | --update-global-css | -i | --update-icon-size | -b | --update-border-radius)
            reload=1
            ;;
        -w | --watch)
            # Waybar is already started by the session; nothing to watch.
            ;;
        -k | --kill)
            restart=1
            ;;
        --hide)
            hide=1
            ;;
        -c | --config | -s | --style)
            # Source config/style are not used: every layout brings its own.
            ((i++))
            ;;
        -G | --generate-includes)
            echo "waybar: includes are managed by HyDE; refusing to regenerate them." >&2
            exit 1
            ;;
        -h | --help)
            usage
            exit 0
            ;;
        -v | --version)
            echo "waybar layout bridge (mechabar + HyDE layouts)"
            exit 0
            ;;
        -[!-]*)
            # Expand clustered short options such as -ubg from HyDE's menu.
            cluster="${arg#-}"
            for ((j = 0; j < ${#cluster}; j++)); do
                case "${cluster:j:1}" in
                    n | L | S) action=menu ;;
                    p) action=prev ;;
                    u | g | i | b) reload=1 ;;
                    w) ;;
                    k) restart=1 ;;
                    h) usage; exit 0 ;;
                    *) unknown="$arg" ;;
                esac
            done
            ;;
        -*)
            unknown="$arg"
            ;;
        *)
            unknown="$arg"
            ;;
    esac
done

if [[ -n "$unknown" ]]; then
    echo "waybar: refusing '$unknown'; HyDE would overwrite ~/.config/waybar." >&2
    usage >&2
    exit 1
fi

if [[ -n "$set_name" ]]; then
    exec "$LAYOUT_MENU" apply-name "$set_name"
fi

case "$action" in
    prev)
        exec "$LAYOUT_MENU" prev
        ;;
    menu)
        exec "$LAYOUT_MENU" menu
        ;;
esac

if ((${#args[@]} == 0)); then
    exec "$LAYOUT_MENU" menu
fi

if ((restart)); then
    pkill -x waybar 2>/dev/null || true
    sleep 0.3
    setsid waybar >/dev/null 2>&1 &
elif ((hide)); then
    pkill -SIGUSR1 -x waybar 2>/dev/null || true
elif ((reload)); then
    pkill -SIGUSR2 -x waybar 2>/dev/null || true
fi
