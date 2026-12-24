#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# install.sh — one-shot installer for the hypr-config desktop
#
# Does everything README.md describes under "From zero" and "Install":
#
#   1. installs the Arch/CachyOS packages this configuration needs
#   2. installs the upstream HyDE helper layer when it is missing
#   3. backs up the targets it is about to overwrite
#   4. copies every config shipped in this repo and the local HyDE overrides
#   5. replaces the /home/jp paths, adds wallpapers, applies the theme
#   6. builds the ScrollOverview plugin and verifies the result
#
# Because the installer copies every repo item (except assets/hyde/apps) into
# ~/.config, any config added to the repo is deployed automatically on a fresh
# clone + install.
#
# Usage:
#   bash install.sh                  # interactive, full install
#   bash install.sh --yes            # unattended (pacman/upstream defaults)
#   bash install.sh --dry-run        # print the steps, change nothing
#   bash install.sh --no-packages    # configs only, skip package installs
#   bash install.sh --no-hyde        # never touch the upstream HyDE layer
#   bash install.sh --upgrade        # run pacman -Syu before installing
#   bash install.sh --theme NAME     # theme to apply (default: Catppuccin Mocha)
#   bash install.sh --help
#
# The script is idempotent: re-running it takes a fresh backup and re-copies
# the configs. It refuses to run as root (makepkg cannot run as root); sudo is
# used where needed.
#
# Arch Linux does not support partial upgrades. If package resolution fails,
# run `sudo pacman -Syu` (or pass --upgrade) and try again.
# ---------------------------------------------------------------------------

set -uo pipefail

REPO_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)

CONFIG_HOME=${XDG_CONFIG_HOME:-$HOME/.config}
DATA_HOME=${XDG_DATA_HOME:-$HOME/.local/share}
STATE_HOME=${XDG_STATE_HOME:-$HOME/.local/state}

HYDE_DIR=${HYDE_DIR:-$HOME/HyDE}
HYDE_REPO=${HYDE_REPO:-https://github.com/HyDE-Project/HyDE}
THEME=${HYDE_THEME:-Catppuccin Mocha}
BACKUP_DIR=$HOME/.config-backup-$(date +%Y%m%d-%H%M%S)

ASSUME_YES=0
DRY_RUN=0
DO_PACKAGES=1
DO_HYDE=1
DO_SHELL=1
DO_UPGRADE=0
AUR_HELPER=""

STEP=0
FAILURES=()
WARNINGS=()
MISSING_CMDS=()

# ---------------------------------------------------------------- output ----

if [[ -t 1 ]]; then
    C_RESET=$'\033[0m'
    C_BOLD=$'\033[1m'
    C_BLUE=$'\033[34m'
    C_GREEN=$'\033[32m'
    C_YELLOW=$'\033[33m'
    C_RED=$'\033[31m'
    C_DIM=$'\033[2m'
else
    C_RESET="" C_BOLD="" C_BLUE="" C_GREEN="" C_YELLOW="" C_RED="" C_DIM=""
fi

say() { printf '%s\n' "$*"; }
info() { printf '  %s\n' "$*"; }
ok() { printf '  %s[ok]%s   %s\n' "$C_GREEN" "$C_RESET" "$*"; }
note() { printf '  %s[skip]%s %s\n' "$C_DIM" "$C_RESET" "$*"; }
warn() {
    WARNINGS+=("$*")
    printf '  %s[warn]%s %s\n' "$C_YELLOW" "$C_RESET" "$*"
}
fail() {
    FAILURES+=("$*")
    printf '  %s[fail]%s %s\n' "$C_RED" "$C_RESET" "$*"
}

step() {
    STEP=$((STEP + 1))
    printf '\n%s==> [%d] %s%s\n' "$C_BOLD$C_BLUE" "$STEP" "$*" "$C_RESET"
}

run() {
    if ((DRY_RUN)); then
        printf '  %s[dry-run]%s' "$C_DIM" "$C_RESET"
        printf ' %q' "$@"
        printf '\n'
        return 0
    fi
    "$@"
}

have() { command -v "$1" >/dev/null 2>&1; }

die() {
    printf '\n%sError:%s %s\n' "$C_RED$C_BOLD" "$C_RESET" "$*" >&2
    exit 1
}

# ------------------------------------------------------------ arguments ----

usage() {
    cat <<'EOF'
Usage: bash install.sh [OPTIONS]

Options:
  -y, --yes           Assume yes: pacman/upstream installers run non-interactively
  -n, --dry-run       Show what would run without changing anything
      --no-packages   Skip package installation (configs only)
      --no-hyde       Never install or restart the upstream HyDE helper layer
      --no-shell      Leave the login shell unchanged (e.g. to keep zsh)
      --upgrade       Run `sudo pacman -Syu` before installing packages
  -t, --theme NAME    Theme to apply (default: "Catppuccin Mocha")
  -h, --help          Show this help

Environment:
  HYDE_DIR            Where the HyDE checkout lives (default: ~/HyDE)
  HYDE_REPO           HyDE git URL
  HYDE_THEME          Default theme name

This script only targets Arch Linux and CachyOS (pacman + AUR).
EOF
}

while (($#)); do
    case "$1" in
    -y | --yes) ASSUME_YES=1 ;;
    -n | --dry-run) DRY_RUN=1 ;;
    --no-packages) DO_PACKAGES=0 ;;
    --no-hyde) DO_HYDE=0 ;;
    --no-shell) DO_SHELL=0 ;;
    --upgrade) DO_UPGRADE=1 ;;
    -t | --theme)
        [[ $# -ge 2 ]] || die "--theme needs a value"
        THEME=$2
        shift
        ;;
    -h | --help)
        usage
        exit 0
        ;;
    *)
        printf 'Unknown option: %s\n\n' "$1" >&2
        usage >&2
        exit 2
        ;;
    esac
    shift
done

# ------------------------------------------------------------ preflight ----

preflight() {
    step "Preflight"

    ((EUID != 0)) || die "do not run this script as root; run it as your user (sudo is used internally)"

    if [[ ! -r /etc/os-release ]]; then
        ((DO_PACKAGES)) && die "cannot read /etc/os-release; this script only supports Arch Linux and CachyOS"
    else
        # shellcheck disable=SC1091
        . /etc/os-release
        case " ${ID:-} ${ID_LIKE:-} " in
        *arch* | *cachyos*) ok "detected ${PRETTY_NAME:-${ID:-Arch Linux}}" ;;
        *)
            if ((DO_PACKAGES)); then
                die "${PRETTY_NAME:-this distro} is not Arch-based; re-run with --no-packages to copy configs only"
            fi
            warn "not an Arch-based system; package steps will be skipped"
            ;;
        esac
    fi

    have sudo || die "'sudo' is required; install it as root first (pacman -S sudo)"
    if ((DO_PACKAGES == 0)); then
        have git || die "'git' is required (re-run without --no-packages to have it installed)"
    fi

    command -v pacman >/dev/null 2>&1 || ((DO_PACKAGES == 0)) ||
        die "'pacman' not found; re-run with --no-packages to copy configs only"

    [[ -d $REPO_DIR/hypr && -d $REPO_DIR/hyde ]] ||
        die "$REPO_DIR does not look like the hypr-config repository"

    export PATH="$HOME/.local/bin:$PATH"
    export XDG_CONFIG_HOME="$CONFIG_HOME"
    export XDG_DATA_HOME="$DATA_HOME"
    export XDG_STATE_HOME="$STATE_HOME"

    if ((DO_PACKAGES || DO_HYDE)); then
        run sudo -v || die "sudo is required for package installation"
    fi

    ok "repository: $REPO_DIR"
    ok "user: $(id -un) · home: $HOME"
}

# ---------------------------------------------------------------- pacman ----

pkg_installed() { pacman -Qq -- "$1" >/dev/null 2>&1; }

in_repo() {
    pacman -Si -- "$1" >/dev/null 2>&1 && return 0
    pacman -Sg -- "$1" >/dev/null 2>&1 && return 0
    return 1
}

ensure_aur_helper() {
    local cand
    [[ -n $AUR_HELPER ]] && return 0

    for cand in yay paru; do
        if have "$cand"; then
            AUR_HELPER=$cand
            return 0
        fi
    done

    ((DRY_RUN)) && {
        AUR_HELPER=yay
        note "dry-run: would build yay-bin from the AUR"
        return 0
    }

    info "no AUR helper found; building yay-bin"
    local tmp
    tmp=$(mktemp -d) || return 1
    if git clone --depth 1 https://aur.archlinux.org/yay-bin.git "$tmp/yay-bin" &&
        (cd "$tmp/yay-bin" && makepkg -si --needed --noconfirm); then
        rm -rf "$tmp"
        hash -r
        if have yay; then
            AUR_HELPER=yay
            ok "installed yay"
            return 0
        fi
    fi
    rm -rf "$tmp"
    return 1
}

install_repo_batch() {
    local label=$1
    shift
    local -a pkgs=("$@")
    ((${#pkgs[@]})) || return 0

    info "$label: pacman — ${pkgs[*]}"
    if run sudo pacman -S --needed --noconfirm "${pkgs[@]}"; then
        return 0
    fi

    warn "batch install failed for $label; retrying one package at a time"
    local bad=0 p
    for p in "${pkgs[@]}"; do
        pkg_installed "$p" && continue
        run sudo pacman -S --needed --noconfirm "$p" || {
            fail "could not install $p"
            bad=1
        }
    done
    return "$bad"
}

install_aur_batch() {
    local label=$1
    shift
    local -a pkgs=("$@")
    ((${#pkgs[@]})) || return 0

    if ! ensure_aur_helper; then
        fail "$label: no AUR helper available for: ${pkgs[*]}"
        return 1
    fi

    info "$label: $AUR_HELPER — ${pkgs[*]}"
    if run "$AUR_HELPER" -S --needed --noconfirm "${pkgs[@]}"; then
        return 0
    fi

    warn "AUR batch install failed for $label; retrying one package at a time"
    local bad=0 p
    for p in "${pkgs[@]}"; do
        pkg_installed "$p" && continue
        run "$AUR_HELPER" -S --needed --noconfirm "$p" || {
            fail "could not install $p from the AUR"
            bad=1
        }
    done
    return "$bad"
}

# install_pkgs <label> <required|optional> <pkg>...
install_pkgs() {
    local label=$1 mode=$2
    shift 2

    local -a repo=() aur=()
    local p
    for p in "$@"; do
        pkg_installed "$p" && continue
        if in_repo "$p"; then
            repo+=("$p")
        else
            aur+=("$p")
        fi
    done

    if ((${#repo[@]} == 0 && ${#aur[@]} == 0)); then
        ok "$label: already installed"
        return 0
    fi

    local rc=0
    install_repo_batch "$label" "${repo[@]}" || rc=1
    install_aur_batch "$label" "${aur[@]}" || rc=1

    if ((rc == 0)); then
        ok "$label: installed"
    elif [[ $mode == optional ]]; then
        warn "$label: some optional packages are missing"
        rc=0
    else
        fail "$label: some packages are missing"
    fi
    return "$rc"
}

# ---------------------------------------------------------------- hyde -----

hyde_ready() {
    have hyde-shell && [[ -f $DATA_HOME/hypr/hyde.lua ]]
}

install_hyde() {
    step "HyDE helper layer"

    if hyde_ready; then
        ok "already installed ($(command -v hyde-shell))"
        return 0
    fi

    if ((DO_HYDE == 0)); then
        fail "HyDE is not installed and --no-hyde was given; install it before logging in"
        return 1
    fi

    if ((DRY_RUN)); then
        note "dry-run: would clone $HYDE_REPO into $HYDE_DIR and run Scripts/install.sh -i -r -s"
        return 0
    fi

    if [[ ! -d $HYDE_DIR/.git ]]; then
        if ! have git; then
            fail "git is required to clone HyDE"
            return 1
        fi
        info "cloning $HYDE_REPO into $HYDE_DIR (shallow)"
        run git clone --depth 1 "$HYDE_REPO" "$HYDE_DIR" || {
            fail "could not clone HyDE"
            return 1
        }
    else
        note "using existing checkout at $HYDE_DIR"
    fi

    # Upstream's help advertises the combined -irs form, but its argument
    # parser only accepts one flag at a time.
    local -a args=(-i -r -s)
    ((ASSUME_YES)) && args=(-d -r -s)

    say ""
    say "  The upstream HyDE installer may ask questions on a first run"
    say "  (GPU / shell / theme). Answer them for this machine."
    say ""

    if (cd "$HYDE_DIR/Scripts" && ./install.sh "${args[@]}"); then
        hash -r
        export PATH="$HOME/.local/bin:$PATH"
        if hyde_ready; then
            ok "HyDE installed"
            return 0
        fi
        fail "HyDE installer finished but hyde-shell / hyde.lua are missing"
        info "try: cd $HYDE_DIR/Scripts && ./install.sh -p && ./install.sh -i -r -s"
        return 1
    fi

    fail "the upstream HyDE installer failed"
    info "retry manually: cd $HYDE_DIR/Scripts && ./install.sh -p && ./install.sh -i -r -s"
    return 1
}

# -------------------------------------------------------------- backup -----

backup_one() {
    local src=$1 rel
    [[ -e $src ]] || return 0
    case "$src" in
    "$HOME"/*) rel=${src#"$HOME"/} ;;
    *) rel=$(basename -- "$src") ;;
    esac
    run mkdir -p "$BACKUP_DIR/$(dirname -- "$rel")"
    run cp -a -- "$src" "$BACKUP_DIR/$rel"
}

# Repo items that are copied as ~/.config/<name>. Everything else is either
# handled specially (hyde, applications, assets) or is repo metadata.
repo_config_items() {
    local item base
    for item in "$REPO_DIR"/* "$REPO_DIR"/.[!.]* "$REPO_DIR"/..?*; do
        [[ -e $item ]] || continue
        base=$(basename -- "$item")
        case "$base" in
        .git | .gitignore | README.md | install.sh | assets | hyde | applications) continue ;;
        esac
        printf '%s\n' "$base"
    done
}

backup_existing() {
    step "Back up existing files"

    if ((DRY_RUN)); then
        note "dry-run: would back up current configs to $BACKUP_DIR"
        return 0
    fi

    if ! run mkdir -p "$BACKUP_DIR"; then
        fail "could not create $BACKUP_DIR"
        return 1
    fi

    local item
    while IFS= read -r item; do
        [[ -n $item ]] || continue
        backup_one "$CONFIG_HOME/$item"
    done < <(repo_config_items)

    for item in \
        "$HOME/.local/bin/hyq" \
        "$HOME/.local/bin/ghostty-launch" \
        "$HOME/.local/lib/hyde" \
        "$CONFIG_HOME/hyde/config.toml" \
        "$CONFIG_HOME/hyde/scripts" \
        "$DATA_HOME/hyde/env-theme" \
        "$DATA_HOME/applications/hyde-theme.desktop" \
        "$STATE_HOME/hyde/staterc"; do
        backup_one "$item"
    done

    ok "backup: $BACKUP_DIR"
}

# --------------------------------------------------------------- configs ---

copy_configs() {
    step "Copy desktop configs"

    run mkdir -p "$CONFIG_HOME" "$DATA_HOME"

    # Copy every config directory/file the repo carries, so a fresh clone
    # reproduces the full setup (including any future additions) without manual
    # post-install steps.
    local item
    while IFS= read -r item; do
        [[ -n $item ]] || continue
        if [[ ! -e $REPO_DIR/$item ]]; then
            warn "missing in repository: $item"
            continue
        fi
        run cp -a -- "$REPO_DIR/$item" "$CONFIG_HOME/" || fail "could not copy $item"
    done < <(repo_config_items)

    run mkdir -p "$DATA_HOME/applications"
    if [[ -d $REPO_DIR/applications ]]; then
        run cp -a -- "$REPO_DIR/applications/." "$DATA_HOME/applications/" ||
            fail "could not copy desktop entries"
    fi

    # Ensure deployed scripts are executable (safe on re-runs).
    if ((DRY_RUN == 0)); then
        local f
        while IFS= read -r -d '' f; do
            chmod +x -- "$f"
        done < <(find "$CONFIG_HOME/hypr/scripts" "$CONFIG_HOME/waybar/scripts" -type f -print0 2>/dev/null)
        while IFS= read -r -d '' f; do
            [[ -f $f ]] && chmod +x -- "$f"
        done < <(find "$HOME/.local/bin" -maxdepth 1 -type f \( -name 'luna-*' -o -name 'hyq' -o -name 'ghostty-launch' -o -name 'waybar-*' \) -print0 2>/dev/null)
    fi

    ok "configs copied to $CONFIG_HOME"
}

copy_overrides() {
    step "Copy local HyDE overrides"

    run mkdir -p "$HOME/.local/bin" \
        "$HOME/.local/lib/hyde/color" \
        "$HOME/.local/lib/hyde/wallpaper" \
        "$CONFIG_HOME/hyde/scripts" \
        "$DATA_HOME/hyde" \
        "$STATE_HOME/hyde" || fail "could not create the override directories"

    local src=$REPO_DIR/hyde

    if [[ -d $src/bin ]]; then
        run cp -a -- "$src/bin/." "$HOME/.local/bin/" || fail "could not copy hyde/bin"
    else
        fail "missing $src/bin"
    fi
    if [[ -d $src/lib ]]; then
        run cp -a -- "$src/lib/." "$HOME/.local/lib/hyde/" || fail "could not copy hyde/lib"
    else
        fail "missing $src/lib"
    fi
    if [[ -f $src/config.toml ]]; then
        run cp -a -- "$src/config.toml" "$CONFIG_HOME/hyde/config.toml" ||
            fail "could not copy hyde/config.toml"
    else
        fail "missing $src/config.toml"
    fi
    if [[ -d $src/scripts ]]; then
        run cp -a -- "$src/scripts/." "$CONFIG_HOME/hyde/scripts/" ||
            fail "could not copy hyde/scripts"
    else
        fail "missing $src/scripts"
    fi
    if [[ -f $src/share/env-theme ]]; then
        run cp -a -- "$src/share/env-theme" "$DATA_HOME/hyde/env-theme" ||
            fail "could not copy env-theme"
    else
        fail "missing $src/share/env-theme"
    fi

    # staterc holds the live theme/wallpaper state; seed it only once so
    # re-running the installer does not reset the user's selection.
    if [[ -f $src/state/staterc.example ]]; then
        if [[ -f $STATE_HOME/hyde/staterc ]]; then
            note "keeping existing $STATE_HOME/hyde/staterc"
        else
            run cp -a -- "$src/state/staterc.example" "$STATE_HOME/hyde/staterc" ||
                fail "could not seed staterc"
        fi
    fi

    # Install repo-carried per-theme overrides (e.g. waybar.theme accent hooks)
    # on top of the HyDE-installed themes.
    if [[ -d $src/themes ]]; then
        local theme_dir
        for theme_dir in "$src"/themes/*; do
            [[ -d $theme_dir ]] || continue
            local name
            name=$(basename -- "$theme_dir")
            run mkdir -p "$CONFIG_HOME/hyde/themes/$name"
            run cp -a -- "$theme_dir/." "$CONFIG_HOME/hyde/themes/$name/" ||
                warn "could not copy theme override: $name"
        done
        ok "theme overrides installed"
    fi

    if ((DRY_RUN == 0)); then
        local f
        for f in "$HOME/.local/bin/hyq" "$HOME/.local/bin/ghostty-launch" \
            "$HOME"/.local/bin/luna-* "$HOME"/.local/bin/waybar-* \
            "$HOME"/.local/lib/hyde/*.sh "$HOME"/.local/lib/hyde/*.py \
            "$CONFIG_HOME"/hyde/scripts/*.sh "$CONFIG_HOME"/hypr/scripts/*; do
            [[ -f $f ]] && chmod +x -- "$f"
        done
        while IFS= read -r -d '' f; do
            chmod +x -- "$f"
        done < <(find "$CONFIG_HOME/waybar/scripts" -type f -print0 2>/dev/null)
    fi

    ok "overrides installed (bin, lib, color, wallpaper, scripts, env, state)"
}

# --------------------------------------------------------------- rewrite ---

rewrite_home_path() {
    step "Replace /home/jp with $HOME"

    local -a targets=()
    local item
    while IFS= read -r item; do
        [[ -n $item ]] && targets+=("$CONFIG_HOME/$item")
    done < <(repo_config_items)
    local extra
    for extra in         "$CONFIG_HOME/hyde"         "$DATA_HOME/hyde"         "$DATA_HOME/applications"         "$STATE_HOME/hyde"; do
        targets+=("$extra")
    done
    local -a existing=()
    local path

    for path in "${targets[@]}"; do
        [[ -e $path ]] && existing+=("$path")
    done
    ((${#existing[@]})) || {
        warn "no targets to rewrite"
        return 0
    }

    if ((DRY_RUN)); then
        local count
        count=$(grep -rl -- '/home/jp' "${existing[@]}" 2>/dev/null | wc -l)
        note "dry-run: would rewrite $count file(s)"
        return 0
    fi

    local escaped_home=${HOME//&/\\&}
    local rewritten=0

    while IFS= read -r -d '' file; do
        sed -i "s#/home/jp#${escaped_home}#g" -- "$file" && rewritten=$((rewritten + 1))
    done < <(grep -rlZ -- '/home/jp' "${existing[@]}" 2>/dev/null)

    ok "rewrote $rewritten file(s)"
}

# ------------------------------------------------------- HyDE data fixes ---

# The upstream HyDE data directory is not tracked by this repo, so changes that
# must survive a reinstall are applied here: use the CachyOS glyph in the window
# title module, and drop the macOS Waybar layout/style (the layout picker also
# hides it defensively).
patch_hyde_data() {
    step "Patch HyDE Waybar data"

    local window_module=$DATA_HOME/waybar/modules/hyprland-window.jsonc
    if [[ -f $window_module ]] && grep -q '\\uf303' "$window_module"; then
        if ((DRY_RUN)); then
            note "dry-run: replace the Arch glyph with the CachyOS glyph"
        else
            run sed -i 's/\\uf303/\\uf385/g' -- "$window_module" ||
                warn "could not update the window-module glyph"
        fi
    fi

    local file
    for file in \
        "$DATA_HOME/waybar/layouts/macos.jsonc" \
        "$DATA_HOME/waybar/styles/macos.css"; do
        [[ -e $file ]] || continue
        if ((DRY_RUN)); then
            note "dry-run: would remove ${file#"$HOME"/}"
        else
            run rm -f -- "$file" || warn "could not remove ${file#"$HOME"/}"
        fi
    done

    ok "HyDE Waybar data patched"
}

# ------------------------------------------------------------- wallpaper ---

install_wallpapers() {
    step "Install wallpapers"

    local dir=$HOME/Pictures/Wallpaper
    run mkdir -p "$dir" || {
        fail "could not create $dir"
        return 1
    }

    local f name added=0
    for f in "$REPO_DIR"/hypr/assets/wallpapers/*; do
        [[ -f $f ]] || continue
        name=$(basename -- "$f")
        if [[ -e $dir/$name ]]; then
            continue
        fi
        run cp -a -- "$f" "$dir/" || {
            fail "could not copy $name"
            return 1
        }
        added=$((added + 1))
    done

    if ((added == 0)); then
        ok "no new wallpapers (target already populated)"
    else
        ok "copied $added wallpaper(s) to $dir"
    fi
}

# ------------------------------------------------------------------ fish ---

patch_fish() {
    step "Fish shell"

    if ((DO_SHELL == 0)); then
        note "--no-shell: leaving the login shell unchanged"
        return 0
    fi

    if ((DRY_RUN)); then
        note "dry-run: would patch the CachyOS fish include and set the login shell to fish"
        return 0
    fi

    local cfg=$CONFIG_HOME/fish/config.fish
    local cachy=/usr/share/cachyos-fish-config/cachyos-config.fish

    if [[ -f $cfg && ! -f $cachy ]]; then
        if grep -q '^source /usr/share/cachyos-fish-config/cachyos-config.fish' "$cfg"; then
            run sed -i \
                's#^source /usr/share/cachyos-fish-config/cachyos-config.fish.*#\# Disabled by install.sh: this file only exists on CachyOS#' \
                "$cfg" || fail "could not patch fish/config.fish"
            note "commented out the CachyOS-only fish include"
        fi
    fi

    if have fish; then
        if ! fish -n "$cfg" >/dev/null 2>&1; then
            warn "fish -n reported a syntax problem in $cfg"
        fi
    else
        warn "fish is not installed; skipping syntax check"
    fi

    local fish_bin=/usr/bin/fish current
    [[ -x $fish_bin ]] || {
        warn "$fish_bin not found; leaving the login shell unchanged"
        return 0
    }
    current=$(getent passwd "$(id -un)" | cut -d: -f7)
    if [[ $current == "$fish_bin" ]]; then
        ok "login shell is already fish"
        return 0
    fi

    if ((DRY_RUN)); then
        note "dry-run: would set the login shell for $(id -un) to $fish_bin"
        return 0
    fi

    if ! grep -qx "$fish_bin" /etc/shells 2>/dev/null; then
        run sudo sh -c "printf '%s\n' '$fish_bin' >> /etc/shells" || {
            warn "could not add $fish_bin to /etc/shells"
            return 0
        }
    fi

    if run sudo usermod -s "$fish_bin" "$(id -un)"; then
        ok "login shell set to fish"
    else
        warn "could not change the login shell; run: chsh -s $fish_bin"
    fi
}

# ----------------------------------------------------------------- theme ---

apply_theme() {
    step "Apply theme \"$THEME\""

    if ((DRY_RUN)); then
        note "dry-run: would run hyde-shell theme.switch -s \"$THEME\""
        return 0
    fi

    if ! have hyde-shell; then
        fail "hyde-shell not found; theme not applied"
        return 1
    fi

    local in_session=0
    [[ -n ${HYPRLAND_INSTANCE_SIGNATURE:-} ]] && in_session=1

    if hyde-shell theme.switch -s "$THEME"; then
        ok "theme applied"
    else
        fail "hyde-shell theme.switch -s \"$THEME\" failed"
        info "run it inside a Hyprland session to see the full error"
        return 1
    fi

    if ((in_session == 0)); then
        note "not in a Hyprland session; log in and run: hyprctl reload"
    fi
}

# ---------------------------------------------------------------- plugin ---

build_overview() {
    step "Build ScrollOverview plugin"

    local script=$CONFIG_HOME/hypr/scripts/install-scrolloverview
    local so=$HOME/.local/lib/hyprland/scrolloverview.so

    if ((DRY_RUN)); then
        note "dry-run: would build the plugin with $script"
        return 0
    fi

    if [[ ! -f $script ]]; then
        fail "$script is missing"
        return 1
    fi
    chmod +x -- "$script"

    if ! have git || ! have make || ! have g++ || ! have pkg-config; then
        fail "git, make, g++, pkg-config are required to build the plugin"
        return 1
    fi

    if ! pkg-config --exists hyprland 2>/dev/null; then
        fail "Hyprland development headers not found (pkg-config hyprland)"
        info "install the 'hyprland' package, then re-run this step"
        return 1
    fi

    local -a args=(--no-load)
    if [[ -n ${HYPRLAND_INSTANCE_SIGNATURE:-} ]] && have hyprctl; then
        args=()
    fi

    if ((DRY_RUN)); then
        note "dry-run: would run $script ${args[*]}"
        return 0
    fi

    if "$script" "${args[@]}"; then
        if [[ -f $so ]]; then
            ok "installed $so"
        else
            warn "build reported success but $so is missing"
        fi
    else
        fail "ScrollOverview build failed"
        info "rebuild later with: ~/.config/hypr/scripts/install-scrolloverview"
    fi
}

# -------------------------------------------------------------- verify -----

verify() {
    step "Verify installation"

    if ((DRY_RUN)); then
        note "dry-run: would run the post-install checks"
        return 0
    fi

    local cmd
    for cmd in hyde-shell ghostty nautilus fish waybar rofi swaync-client \
        hyprlock hypridle hyprshot wl-copy wl-paste cliphist brightnessctl playerctl \
        jq grim slurp python3 magick ffmpeg parallel fc-cache kitty btop cava \
        pavucontrol xdg-terminal-exec nmcli rfkill; do
        have "$cmd" || MISSING_CMDS+=("$cmd")
    done

    # Screen recording: HyDE scripts accept wl-screenrec or wf-recorder.
    if ! have wl-screenrec && ! have wf-recorder; then
        MISSING_CMDS+=("wl-screenrec|wf-recorder")
    fi

    if ((${#MISSING_CMDS[@]})); then
        warn "missing commands: ${MISSING_CMDS[*]}"
    else
        ok "all expected commands are on PATH"
    fi

    local f
    for f in "$HOME/.local/bin/hyq" "$HOME/.local/bin/ghostty-launch" \
        "$HOME/.local/bin/luna-menu" "$HOME/.local/bin/luna-launch-wifi" \
        "$HOME/.local/bin/luna-launch-bluetooth" "$HOME/.local/bin/luna-capture-screenrecording" \
        "$CONFIG_HOME/hyde/config.toml" "$CONFIG_HOME/hyde/scripts/theme-apply.sh" \
        "$HOME/.local/lib/hyde/nvim-sync.py" "$HOME/.local/lib/hyde/mechabar-sync.py" \
        "$HOME/.local/lib/hyde/luna-sync.py" "$HOME/.local/lib/hyde/theme_palette.py" \
        "$HOME/.local/lib/hyde/vscode-sync.py" "$HOME/.local/lib/hyde/doom-sync.py" \
        "$DATA_HOME/hyde/env-theme" "$STATE_HOME/hyde/staterc" \
        "$CONFIG_HOME/waybar/config.jsonc" "$CONFIG_HOME/hypr/hyprland.lua"; do
        [[ -e $f ]] || warn "expected file missing: $f"
    done

    # Ensure critical scripts are executable.
    local script
    for script in "$HOME"/.local/bin/luna-* "$CONFIG_HOME"/hypr/scripts/*; do
        [[ -e $script && ! -x $script ]] && warn "not executable: $script"
    done
    while IFS= read -r -d '' script; do
        [[ -x $script ]] || warn "not executable: $script"
    done < <(find "$CONFIG_HOME/waybar/scripts" -type f -print0 2>/dev/null)

    # Catch stale hardcoded paths from source configs.
    if grep -rl -- '/home/jp' "$CONFIG_HOME/hypr" "$CONFIG_HOME/waybar" "$CONFIG_HOME/hyde" "$CONFIG_HOME/ghostty" "$CONFIG_HOME/fish" "$DATA_HOME/applications" "$STATE_HOME/hyde" >/dev/null 2>&1; then
        warn "found leftover /home/jp paths in deployed config"
    else
        ok "no leftover /home/jp paths in deployed config"
    fi

    if [[ -f $HOME/.local/lib/hyprland/scrolloverview.so ]]; then
        ok "ScrollOverview plugin present"
    else
        warn "ScrollOverview plugin not built yet"
    fi

    if have xdg-settings; then
        if ((DRY_RUN == 0)); then
            xdg-settings set default-web-browser brave-browser.desktop 2>/dev/null ||
                warn "could not set Brave as the default browser"
        fi
        local browser
        browser=$(xdg-settings get default-web-browser 2>/dev/null || true)
        if [[ $browser == brave-browser.desktop ]]; then
            ok "default browser: $browser"
        elif [[ -n $browser ]]; then
            warn "default browser is '$browser' (expected brave-browser.desktop)"
        fi
    fi

    if have xdg-user-dirs-update && ((DRY_RUN == 0)); then
        xdg-user-dirs-update >/dev/null 2>&1 ||
            warn "xdg-user-dirs-update failed"
    fi

    if [[ -n ${HYPRLAND_INSTANCE_SIGNATURE:-} ]] && have hyprctl && ((DRY_RUN == 0)); then
        hyprctl reload >/dev/null 2>&1 || warn "hyprctl reload failed"
        local errors
        errors=$(hyprctl configerrors 2>/dev/null || true)
        if [[ -z $errors ]]; then
            ok "hyprctl configerrors: clean"
        else
            warn "hyprctl configerrors reported:"
            printf '%s\n' "$errors" | sed 's/^/      /'
        fi
    else
        note "config errors will show on the next login: hyprctl configerrors"
    fi
}

# --------------------------------------------------------------- summary ---

summary() {
    printf '\n%s==> Summary%s\n' "$C_BOLD$C_BLUE" "$C_RESET"

    if ((DRY_RUN)); then
        say "  dry-run: nothing was changed"
    else
        say "  backup: ${BACKUP_DIR}"
    fi
    say "  theme:  ${THEME}"

    if ((${#WARNINGS[@]})); then
        say ""
        say "  Warnings:"
        local w
        for w in "${WARNINGS[@]}"; do
            say "   · $w"
        done
    fi

    if ((${#FAILURES[@]})); then
        say ""
        printf '  %sFailures:%s\n' "$C_RED" "$C_RESET"
        local f
        for f in "${FAILURES[@]}"; do
            say "   · $f"
        done
    fi

    cat <<EOF

  Next steps:
   1. Log out and start a Hyprland session (or reboot and pick Hyprland).
   2. Enable the services the configuration expects, if not already on:
        sudo systemctl enable --now NetworkManager bluetooth
   3. If hyprlock shows no portrait, drop your image at:
        ~/Pictures/Wallpaper/me.jpeg
   4. Rebuild the overview plugin after every Hyprland upgrade:
        ~/.config/hypr/scripts/install-scrolloverview
   5. Neovim, VS Code and Doom Emacs palettes are synced on each theme switch
        via ~/.local/lib/hyde/*-sync.py (wired through theme-apply.sh).
   6. Press SUPER + / for the keybind cheat sheet.

EOF

    if ((${#FAILURES[@]})); then
        printf '%sFinished with errors.%s\n' "$C_RED$C_BOLD" "$C_RESET"
        return 1
    fi
    printf '%sDone.%s\n' "$C_GREEN$C_BOLD" "$C_RESET"
    return 0
}

# ------------------------------------------------------------------ main ---

main() {
    say "${C_BOLD}hypr-config installer${C_RESET}"
    say "This installs packages, the HyDE helper layer, the configs and the"
    say "ScrollOverview plugin for $(id -un)@$(hostname)."
    if ((DRY_RUN)); then
        say "Mode: dry-run (nothing will change)"
    elif ((ASSUME_YES)); then
        say "Mode: unattended"
    fi

    preflight

    if ((DO_PACKAGES)); then
        step "System packages"
        if ((DO_UPGRADE)); then
            info "running a full system upgrade first"
            run sudo pacman -Syu --noconfirm || warn "pacman -Syu failed; continuing"
        fi

        install_pkgs "core" required \
            hyprland waybar rofi swaync hyprlock hypridle ghostty nautilus fish \
            fastfetch jq grim slurp hyprshot wl-clipboard cliphist \
            brightnessctl playerctl python python-gobject python-cairo \
            imagemagick ffmpeg parallel btop cava pavucontrol

        install_pkgs "support" required \
            base-devel git sudo curl unzip tar xdg-utils xdg-user-dirs xdg-terminal-exec \
            pipewire pipewire-pulse wireplumber wiremix pamixer \
            networkmanager network-manager-applet bluez bluez-utils blueman \
            udiskie polkit-kde-agent pacman-contrib fzf libnotify libpulse kitty \
            wf-recorder wl-screenrec \
            pixman libdrm pango cairo libinput systemd-libs wayland \
            libxkbcommon lua

        install_pkgs "optional extras" optional \
            uwsm hyprsunset wl-clip-persist satty hyprpicker qt5ct qt6ct \
            nwg-look awww starship duf eza micro luarocks libgirepository \
            chafa cliamp-bin neovim

        install_pkgs "fonts & theming" required \
            ttf-cascadia-code-nerd ttf-cascadia-mono-nerd \
            ttf-jetbrains-mono-nerd ttf-mononoki-nerd cantarell-fonts \
            bibata-cursor-theme

        install_pkgs "icon theme" optional tela-circle-icon-theme-dracula

        install_pkgs "Google Sans Code font" optional ttf-google-sans-code-nf

        install_pkgs "Brave" optional brave-bin

        # Fallback for the Google Sans Code Nerd Font when the AUR package is
        # unavailable (e.g. AUR helper failed, outdated mirror, no network to
        # the AUR but GitHub works).
        if ((DRY_RUN == 0)) && ! fc-list 2>/dev/null | grep -qi 'Google Sans Code'; then
            info "Google Sans Code not in the font list; downloading the Nerd Font build"
            local font_dir=$DATA_HOME/fonts/GoogleSansCode
            local tmp
            tmp=$(mktemp -d) || true
            if [[ -n ${tmp:-} ]] &&
                curl -fsSL -o "$tmp/GoogleSansCode.zip" \
                    https://github.com/ryanoasis/nerd-fonts/releases/latest/download/GoogleSansCode.zip &&
                mkdir -p "$font_dir" &&
                unzip -qo "$tmp/GoogleSansCode.zip" -d "$font_dir"; then
                ok "installed GoogleSansCode into $font_dir"
            else
                warn "could not install the Google Sans Code Nerd Font (waybar font)"
            fi
            [[ -n ${tmp:-} ]] && rm -rf "$tmp"
        fi

        if ((DRY_RUN == 0)) && have fc-cache; then
            run fc-cache -f >/dev/null 2>&1 || warn "fc-cache -f failed"
            ok "font cache refreshed"
        fi
    else
        step "System packages"
        note "--no-packages: skipping"
    fi

    # Back up first: the upstream HyDE installer writes into ~/.config too, so
    # this must capture the state before anything touches it.
    backup_existing
    install_hyde

    copy_configs
    copy_overrides
    rewrite_home_path
    patch_hyde_data
    install_wallpapers
    patch_fish
    apply_theme
    build_overview
    verify

    summary
}

main "$@"
