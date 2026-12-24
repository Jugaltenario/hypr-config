#!/usr/bin/env bash
# Re-render the mechabar/Luna waybar palettes, the Ghostty theme and the editor
# palettes (Neovim, VS Code, Doom Emacs) from the colours HyDE just wrote for
# the active theme.
set +u

LIB_DIR="${LIB_DIR:-$HOME/.local/lib}"
# shellcheck disable=SC1091
source "$LIB_DIR/hyde/globalcontrol.sh"

theme_dir="${HYDE_THEME_DIR:-$HOME/.config/hyde/themes/$HYDE_THEME}"
theme_name="${HYDE_THEME:-HyDE}"

# colour.set.sh writes ~/.config/waybar/theme.css; give the (async) theme
# switch a moment on a cold session start before falling back.
theme_css="$HOME/.config/waybar/theme.css"
for _ in 1 2 3 4 5 6 7 8 9 10; do
    [ -s "$theme_css" ] && break
    sleep 0.3
done

# Re-apply per-theme overrides (Edge Runner yellow highlight) before the sync
# scripts read the rendered palette, so a theme-patcher re-import cannot undo
# them.
if [[ -x $HOME/.local/bin/luna-theme-accent ]]; then
    "$HOME/.local/bin/luna-theme-accent" "$theme_name" "$theme_dir" "$theme_css" || true
fi

python3 "$LIB_DIR/hyde/mechabar-sync.py" \
    --theme-css "$theme_css" \
    --theme-dir "$theme_dir" \
    --theme-name "$theme_name" \
    --out "$HOME/.config/waybar/themes/hyde.css" || true

python3 "$LIB_DIR/hyde/luna-sync.py" \
    --hyde-css "$HOME/.config/waybar/themes/hyde.css" \
    --theme-dir "$theme_dir" \
    --theme-name "$theme_name" \
    --out "$HOME/.config/waybar/themes/luna.css" \
    --merge-theme-css "$theme_css" || true

python3 "$LIB_DIR/hyde/nvim-sync.py" \
    --theme-css "$theme_css" \
    --theme-dir "$theme_dir" \
    --theme-name "$theme_name" \
    --out "$HOME/.config/nvim/lua/luna-palette.lua" || true

python3 "$LIB_DIR/hyde/vscode-sync.py" \
    --theme-css "$theme_css" \
    --theme-dir "$theme_dir" \
    --theme-name "$theme_name" || true

python3 "$LIB_DIR/hyde/doom-sync.py" \
    --theme-css "$theme_css" \
    --theme-dir "$theme_dir" \
    --theme-name "$theme_name" || true

python3 "$LIB_DIR/hyde/ghostty-sync.py" \
    --theme-dir "$theme_dir" \
    --theme-name "$theme_name" \
    --out "$HOME/.config/ghostty/hyde-theme.conf" || true

python3 "$LIB_DIR/hyde/btop-sync.py" \
    --theme-css "$theme_css" \
    --theme-dir "$theme_dir" \
    --theme-name "$theme_name" \
    --out "$HOME/.config/btop/themes/hyde.theme" \
    --conf "$HOME/.config/btop/btop.conf" || true

# Waybar re-reads style.css on SIGUSR2; ghostty reloads its config on SIGUSR2.
pkill -SIGUSR2 -x waybar 2>/dev/null || true
pkill -SIGUSR2 -x ghostty 2>/dev/null || true

# If an Emacs daemon is running, pick up the regenerated Doom theme without a
# restart (best effort; no daemon is perfectly fine).
if command -v emacsclient >/dev/null 2>&1; then
    timeout 2 emacsclient --eval "(progn (load-file \"$HOME/.config/doom/themes/hyde-theme.el\") (load-theme 'hyde t))" >/dev/null 2>&1 || true
fi
