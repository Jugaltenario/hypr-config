<div align="center">

# hypr-config

### A personal Hyprland desktop for Arch & CachyOS

Mechabar Waybar · Ghostty · rofi · swaync · Nautilus · fish · a 12-theme colour engine

<p>
  <img alt="Arch Linux and CachyOS" src="https://img.shields.io/badge/Arch-CachyOS-1793d1?style=flat-square&amp;logo=archlinux&amp;logoColor=white">
  <img alt="Hyprland on Wayland" src="https://img.shields.io/badge/Wayland-Hyprland-58e1ff?style=flat-square&amp;logo=wayland&amp;logoColor=white">
  <img alt="fish shell" src="https://img.shields.io/badge/shell-fish-4e5d94?style=flat-square&amp;logo=fishshell&amp;logoColor=white">
  <img alt="12 themes" src="https://img.shields.io/badge/themes-12-cba6f7?style=flat-square">
  <img alt="Personal configuration" src="https://img.shields.io/badge/status-personal%20config-a6e3a1?style=flat-square">
</p>

<a href="assets/screenshots/desktop.png">
  <img src="assets/screenshots/desktop.png" alt="Hyprland desktop with the Luna V2.9e Waybar on Graphite Mono" width="100%">
</a>
<br>
<sub>Luna V2.9e Waybar · Graphite Mono · Ghostty / desktop workflow</sub>

</div>

<p align="center">
  <a href="#highlights">Highlights</a> ·
  <a href="#demo">Demo</a> ·
  <a href="#gallery">Gallery</a> ·
  <a href="#themes">Themes</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#keybindings">Keybindings</a> ·
  <a href="#documentation">Docs</a>
</p>

---

This repo is my daily-driver Hyprland setup: a tiling desktop with dwindle and
scrolling layouts, a Niri-style overview, the hand-built **mechabar** Waybar, a
theme engine that recolours the whole desktop, and the small scripts that keep
it all reproducible.

It is a personal configuration, not a desktop distribution. Review the scripts
before running them, and back up your existing config first.

## Highlights

| | |
| :--- | :--- |
| **Tiling that flows**<br>Dwindle and scrolling layouts, a vertical workspace stack and a Niri-style overview with live window previews, drag-to-swap and drag-to-workspace. | **Waybar, your way**<br>The mechabar plus 90 Luna waybar themes, switchable from one themed picker. Every Luna theme follows the active HyDE palette; mechabar keeps its rounded pill. |
| **One theme everywhere**<br>12 HyDE themes recolour Waybar, Ghostty, GTK apps, icons, cursor and wallpaper together — including animated GIF/WebP wallpapers. | **Notifications without noise**<br>HyDE's swaync defaults, a control centre on <kbd>SUPER</kbd> + <kbd>N</kbd> and do-not-disturb on <kbd>SUPER</kbd> + <kbd>Shift</kbd> + <kbd>N</kbd>. |
| **Terminal polish**<br>Ghostty with padding, blur and a shader-driven caret that glides between cells and leaves a fading trail in the shell and in Neovim. | **Reproducible install**<br><code>install.sh</code> installs packages, the HyDE helper layer, configs, wallpapers and the overview plugin — with a backup before every overwrite. |

## Demo

<p align="center">
  <img src="assets/screenshots/demo.gif" alt="Animated demo: tiled terminals on workspace 2, Niri-style overview, and workspace switching" width="100%">
  <br>
  <sub>Workspace 2 tiling → Niri-style overview (<code>SUPER + O</code>) → workspace switching · <a href="assets/screenshots/demo.mp4">watch the full-quality MP4</a></sub>
</p>

## Gallery

<p align="center"><sub>Captured at 1920×1080 on the current setup (Graphite Mono + Luna V2.9e), with older theme previews below.</sub></p>

| Launcher · <kbd>SUPER</kbd> + <kbd>Space</kbd> | Theme picker · <kbd>SUPER</kbd> + <kbd>Shift</kbd> + <kbd>T</kbd> |
| :---: | :---: |
| [![rofi application launcher](assets/screenshots/launcher.png)](assets/screenshots/launcher.png) | [![theme picker with live wallpaper thumbnails](assets/screenshots/themes.png)](assets/screenshots/themes.png) |
| **Layout picker** · <kbd>SUPER</kbd> + <kbd>Alt</kbd> + <kbd>B</kbd> | **Animation profiles** · <kbd>SUPER</kbd> + <kbd>Shift</kbd> + <kbd>Y</kbd> |
| [![Waybar layout picker with Mechabar and Luna themes](assets/screenshots/layouts.png)](assets/screenshots/layouts.png) | [![Hyprland animation profile picker](assets/screenshots/animations.png)](assets/screenshots/animations.png) |

## Themes

A theme switch changes the wallpaper, Waybar palette, terminal colours, GTK
theme, icon theme and cursor together. Three of the twelve:

| Decay Green | Catppuccin Mocha | Rosé Pine |
| :---: | :---: | :---: |
| [![Decay Green desktop](assets/screenshots/theme-decay-green.png)](assets/screenshots/theme-decay-green.png) | [![Catppuccin Mocha desktop](assets/screenshots/theme-catppuccin-mocha.png)](assets/screenshots/theme-catppuccin-mocha.png) | [![Rosé Pine desktop](assets/screenshots/theme-ros-pine.png)](assets/screenshots/theme-ros-pine.png) |

<details>
<summary><strong>All 12 themes</strong></summary>

Catppuccin Latte · Catppuccin Mocha · Decay Green · Edge Runner · Frosted Glass ·
Graphite Mono · Gruvbox Retro · Material Sakura · Nordic Blue · Rosé Pine ·
Synth Wave · Tokyo Night

</details>

## What's inside

- **Window management** — Hyprland Lua config with dwindle and scrolling
  layouts, workspaces, scratchpad, rules, animations and media keys, plus a
  vertical workspace stack (<kbd>SUPER</kbd> + <kbd>Page Up/Down</kbd>) and the
  Niri-style overview on <kbd>SUPER</kbd> + <kbd>O</kbd>. In scrolling layout,
  browsers (Brave, Firefox, Chromium, Chrome), Spotify, VS Code/VSCodium and
  Neovim in Ghostty open at full column width automatically. Toggling layouts
  with <kbd>SUPER</kbd> + <kbd>Ctrl</kbd> + <kbd>L</kbd> remembers each layout's
  window sizes and positions and restores them when you switch back.
- **Waybar** — the mechabar layout and 90+ Luna themes, managed by
  `layout-menu`: it backs up the current files, swaps layout and style, keeps
  state in sync, reloads Waybar with `SIGUSR2` and rolls back on failure. The
  Luna themes are ported from the Omarchy collection and recoloured from the
  active HyDE theme through a generated palette bridge (`mechabar-sync.py` +
  `luna-sync.py`), so custom layouts follow the selected HyDE theme. The HyDE
  layouts stay on disk but are hidden from the picker. A `No blur (Waybar)`
  blur profile keeps the bar opaque without touching the rest of the desktop.
- **Theme engine** — 12 themes, wallbash-generated palettes for Waybar,
  Ghostty, GTK and rofi, plus `awww` for animated wallpapers.
- **Editors** — Neovim, VS Code (`local.hyde-theme`) and Doom Emacs (`hyde`
  custom theme) follow the active HyDE palette through `nvim-sync.py`,
  `vscode-sync.py` and `doom-sync.py`, driven by `theme-apply.sh` on every
  theme switch through the shared `theme_palette.py` builder.
- **Notifications** — HyDE's swaync configuration, control centre, history and
  do-not-disturb, with no second notification daemon fighting for the bus.
- **Ghostty** — padding, blur, a generated theme and a shader-driven animated
  caret that works in the shell and in Neovim.
- **rofi** — application launcher, window switcher and clipboard, with Brave as
  the default browser.
- **Nautilus** — file manager with matching GTK3/GTK4 colours.
- **Install** — `install.sh` automates packages, the HyDE helper layer, configs,
  wallpapers, the overview plugin and a first theme switch.

<details>
<summary><strong>Repository layout</strong></summary>

```text
hypr/          Hyprland entrypoint, Lua config, hyprlock, keybind and animation scripts
waybar/        mechabar + 90 Luna themes, styles, picker scripts and generated palettes
ghostty/       terminal config, cursor shader and generated palette
rofi/          launcher config and themes
swaync/        notification daemon config
fish/          shell config and helper functions
fastfetch/     system info config
micro/         editor config
gtk-3.0/       GTK3 settings
gtk-4.0/       GTK4 settings; later managed by the theme switcher
nwg-look/      GTK appearance settings
hyde/          helper-layer overrides and theme-switch scripts
applications/  desktop entries
assets/        screenshots and demo media
```

</details>

## Quick start

For an existing Arch/CachyOS install that already runs Hyprland:

```bash
git clone https://github.com/Jugaltenario/hypr-config.git ~/hypr-config
cd ~/hypr-config
bash install.sh
```

The script backs up every file it replaces, installs missing packages, copies
the configs, applies a theme and builds the overview plugin. Use
`bash install.sh --dry-run` first if you want to see every step without
changing anything. Reboot, then pick Hyprland at the display manager.

Starting from a bare machine? Follow
**[Fresh install with install.sh](#fresh-install-with-installsh)**.

## Keybindings

| Shortcut | Action |
| :--- | :--- |
| <kbd>SUPER</kbd> + <kbd>Return</kbd> | Ghostty |
| <kbd>SUPER</kbd> + <kbd>B</kbd> | Brave |
| <kbd>SUPER</kbd> + <kbd>E</kbd> | Nautilus |
| <kbd>SUPER</kbd> + <kbd>Space</kbd> | rofi application launcher |
| <kbd>SUPER</kbd> + <kbd>O</kbd> | Niri-style overview |
| <kbd>SUPER</kbd> + <kbd>H</kbd>/<kbd>J</kbd>/<kbd>K</kbd>/<kbd>L</kbd> (or arrows) | Move focus left/down/up/right |
| <kbd>SUPER</kbd> + <kbd>Shift</kbd> + <kbd>H</kbd>/<kbd>J</kbd>/<kbd>K</kbd>/<kbd>L</kbd> | Move focused window left/down/up/right |
| <kbd>SUPER</kbd> + <kbd>Ctrl</kbd> + <kbd>L</kbd> | Toggle dwindle/scrolling layout |
| <kbd>SUPER</kbd> + <kbd>Ctrl</kbd> + <kbd>K</kbd> | Toggle keyboard layout (moved off plain <kbd>K</kbd>) |
| <kbd>SUPER</kbd> + <kbd>=</kbd> / <kbd>-</kbd> | Grow / shrink window width |
| <kbd>SUPER</kbd> + <kbd>Shift</kbd> + <kbd>=</kbd> / <kbd>-</kbd> | Grow / shrink window height |
| <kbd>SUPER</kbd> + <kbd>Shift</kbd> + <kbd>T</kbd> | HyDE theme picker |
| <kbd>SUPER</kbd> + <kbd>Alt</kbd> + <kbd>Up/Down</kbd> | Next / previous theme |
| <kbd>SUPER</kbd> + <kbd>Alt</kbd> + <kbd>B</kbd> | Waybar layout picker |
| <kbd>SUPER</kbd> + <kbd>Shift</kbd> + <kbd>Y</kbd> | Animation profile picker |
| <kbd>SUPER</kbd> + <kbd>N</kbd> | Notification history / control centre |
| <kbd>SUPER</kbd> + <kbd>Shift</kbd> + <kbd>N</kbd> | Toggle do-not-disturb |
| <kbd>SUPER</kbd> + <kbd>F</kbd> | Toggle true full screen |
| <kbd>SUPER</kbd> + <kbd>Alt</kbd> + <kbd>F</kbd> | Toggle full-width window (bar stays visible) |
| <kbd>SUPER</kbd> + <kbd>Ctrl</kbd> + <kbd>F</kbd> | Toggle tiled full screen (bar stays visible) |
| <kbd>SUPER</kbd> + <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>F</kbd> | Toggle full screen desktop (hide bar, remove gaps) |
| <kbd>SUPER</kbd> + <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>A</kbd> | Image → ASCII art |
| <kbd>SUPER</kbd> + <kbd>Ctrl</kbd> + <kbd>Alt</kbd> + <kbd>M</kbd> | cliamp music player |
| <kbd>SUPER</kbd> + <kbd>/</kbd> | HyDE's searchable keybind hint |

## Documentation

| Guide | What it covers |
| :--- | :--- |
| **[Quick start](#quick-start)** | clone, install and reboot |
| **[Fresh install with install.sh](#fresh-install-with-installsh)** | bare-machine walkthrough, flags and first checks |
| **[From zero](#from-zero)** | operating system → working desktop |
| **[Requirements](#requirements)** | core packages and optional extras |
| **[Install](#install)** | what the installer automates, step by step |
| **[Daily use](#daily-use)** | shortcuts, gestures and day-to-day tips |
| **[Terminal cursor animation](#terminal-cursor-animation)** | the Ghostty shader and how to tune it |
| **[Keybinding PDF](#keybinding-pdf)** | printable reference from the live config |
| **[Notes](#notes)** | gotchas, maintenance and single-display tuning |
| **[Setup PDF](#setup-pdf)** | printable version of the setup guide |
| **[Updating](#updating)** | pull changes and re-apply the theme |
| **[Credits](#credits)** | the projects this setup builds on |

## Fresh install with install.sh

Use this when you are starting from a machine with nothing set up: a fresh
Arch or CachyOS install, a TTY login and no desktop. `install.sh` installs the
packages, the HyDE helper layer, this repository's configs and overrides, the
wallpapers and the ScrollOverview plugin, then applies the theme.

No operating system yet? Do **From zero** step 1 first, then come back here.
The script targets Arch and CachyOS only (pacman + AUR); on any other distro it
stops before touching packages.

### 1. Get the network up

Boot the installed system (not the ISO), log in at the TTY and connect:

```bash
nmtui
```

If Wi-Fi does not show up, check `ip link` and try `iwctl` (iwd) or
`nmcli device wifi list` instead.

### 2. Install what the script needs to start

The script installs everything else itself, but it needs `sudo` and `git` to
bootstrap:

```bash
sudo pacman -Syu --needed git sudo
sudo systemctl enable --now NetworkManager
```

### 3. Clone and run

```bash
git clone https://github.com/Jugaltenario/hypr-config.git ~/hypr-config
cd ~/hypr-config
bash install.sh
```

Expect a long first run: it downloads packages, clones HyDE and its themes, and
builds the C++ overview plugin. The rest of the system is not upgraded unless
you pass `--upgrade`. The only questions come from the upstream HyDE installer
(GPU driver, shell, theme). Every file it overwrites is first copied to
`~/.config-backup-<timestamp>`.

### 4. Log in to Hyprland

Reboot, then choose Hyprland at the display manager (HyDE installs SDDM). If
you start from a TTY instead:

```bash
Hyprland
```

The first login is when wallbash generates the colour state and the bar,
terminal and GTK apps finally pick up the theme.

### 5. Check it

```bash
hyprctl configerrors
xdg-settings get default-web-browser
```

The first should print nothing and the second `brave-browser.desktop`. Then try
`SUPER + Return` (Ghostty), `SUPER + B` (Brave), `SUPER + E` (Nautilus),
`SUPER + Space` (launcher) and `SUPER + O` (overview).

### 6. If the run did not finish

Re-run it. The script is idempotent and takes a fresh backup every time:

```bash
cd ~/hypr-config
bash install.sh
```

| Flag | Effect |
| --- | --- |
| `--dry-run` | print every step without changing anything |
| `--yes` | non-interactive pacman/upstream defaults |
| `--no-packages` | configs only, skip package installation |
| `--no-hyde` | never clone or re-run the HyDE installer |
| `--upgrade` | run `sudo pacman -Syu` first |
| `--theme "Name"` | apply a different HyDE theme at the end |

`bash install.sh --help` lists the same flags.

### 7. Known gaps after the first run

- `~/Pictures/Wallpaper/me.jpeg` is not in the repository, so hyprlock shows no
  portrait until you add that image.
- Enable the services if they are not already on:
  `sudo systemctl enable --now NetworkManager bluetooth`.
- Rebuild the overview plugin after every Hyprland upgrade:
  `~/.config/hypr/scripts/install-scrolloverview`.

<!-- setup-guide:start -->
## From zero

This is the full path from a machine with no desktop (or no OS) to this exact
setup. Budget 30–60 minutes after the operating system is installed.

> **Before you start:** the helper-layer installer changes GRUB, SDDM, shell
> startup files and `/etc/pacman.conf`. Use a fresh install or a snapshot, and
> read the installer prompts before confirming.

### 1. Install the operating system

Skip this step if Arch or CachyOS is already installed.

1. Download the CachyOS ISO (or the Arch ISO) and write it to a USB drive.
2. Boot the USB, run the installer, create your user account, and reboot.
3. Log in at the TTY and connect to the network:

   ```bash
   nmtui
   ```

The helper layer is written for a minimal Arch install. Running it on top of an
existing desktop can conflict with your current GTK/Qt theme, SDDM and GRUB.

### 2. Prepare the base system

```bash
sudo pacman -Syu --needed git base-devel
sudo systemctl enable --now NetworkManager
```

Install the GPU driver for your hardware (CachyOS Hello can do this), then make
sure audio and Bluetooth work:

```bash
sudo pacman -S --needed pipewire pipewire-pulse wireplumber bluez bluez-utils
sudo systemctl enable --now bluetooth
```

### 3. Install the helper layer

`hyprland.lua` bootstraps the `hyde-shell` helper layer and stops with an error
if it is missing. Install that layer before copying this repository:

```bash
git clone --depth 1 https://github.com/HyDE-Project/HyDE ~/HyDE
cd ~/HyDE/Scripts
./install.sh
```

Reboot and log into the Hyprland session once. This provides Hyprland, the Lua
modules, the theme engine, rofi menus, wallpapers and the `hyde-shell` command.

### 4. Install the personal apps

The helper layer defaults to kitty and Dolphin. This setup uses Ghostty,
Nautilus and Brave instead:

```bash
sudo pacman -S --needed ghostty nautilus fish fastfetch jq grim slurp \
  wl-clipboard brightnessctl playerctl python python-gobject python-cairo \
  imagemagick ffmpeg parallel ttf-cascadia-code-nerd ttf-cascadia-mono-nerd
```

Brave is `brave-bin` on CachyOS and the AUR on plain Arch:

```bash
sudo pacman -S --needed brave-bin
# or: yay -S brave-bin
```

Then refresh the font cache:

```bash
fc-cache -f
```

See **Requirements** below for optional extras used by some binds.

### 5. Apply this repository

Follow **Install** below. It backs up your existing config, copies this repo's
files, installs the local overrides, replaces the `/home/jp` paths, adds the
wallpapers, and applies the first theme.

### 6. Verify

After the theme switch and a reload:

```bash
hyprctl configerrors
xdg-settings get default-web-browser
```

`hyprctl configerrors` should print nothing, and the browser should be
`brave-browser.desktop`. Then check the main shortcuts:

| Shortcut | Expected |
| --- | --- |
| `SUPER + Return` | Ghostty |
| `SUPER + B` | Brave |
| `SUPER + E` | Nautilus |
| `SUPER + Space` | rofi launcher |
| `SUPER + H/J/K/L` | focus left/down/up/right |
| `SUPER + Ctrl + L` | toggle dwindle/scrolling layout |
| `SUPER + Ctrl + K` | toggle keyboard layout |
| `SUPER + Shift + T` | theme picker |
| `SUPER + Alt + B` | Waybar layout picker |
| `SUPER + Shift + Y` | animation profile picker |
| `SUPER + /` | HyDE keybind hint |
| `SUPER + N` | notification history |
| `SUPER + Shift + N` | do-not-disturb |

### 7. If something is missing

- **The launcher selects an app but nothing opens** — make sure
  `hyde/lib/app.sh` was copied to `~/.local/lib/hyde/`. It runs the command
  directly when `app2unit` is not installed.
- **`SUPER + B` does nothing** — install Brave and check `browser = "brave"`
  in `~/.config/hyde/config.toml`.
- **Theme previews are blank** — rebuild that theme's thumbnails:
  `hyde-shell wallpaper --cache theme "<theme name>"`.
- **The wallpaper does not change** — re-apply it through HyDE:
  `hyde-shell wallpaper --start --global`. Animated GIF/WebP wallpapers need
  the `awww` backend (`backend = "awww"`); `hyprpaper` cannot decode them.
- **fish reports `Unknown command: bind_M_n_history`** — the files under
  `fish/functions/` were not copied. Re-run Install step 2.
- **The terminal font looks wrong** — install `ttf-cascadia-*-nerd`, run
  `fc-cache -f`, then restart Ghostty.
- **`hyde-shell open` reports a missing `lgi` module** — the browser entry in
  this repo calls Brave directly, so `SUPER + B` still works.

## Requirements

If you are starting from nothing, follow **From zero** above first.

You need a working Hyprland/Wayland session. The commands below assume
Arch/CachyOS package names.

The config also expects the helper layer used by `hyprland.lua` and the theme
switcher (`hyde-shell`, `hyde.sh`, the Lua modules and theme files). This repo
contains the personal configuration and local overrides, not that base layer.
Install the base layer first if `hyde-shell` is not already available.

Core packages:

```bash
sudo pacman -S hyprland waybar rofi swaync awww hyprlock hypridle ghostty \
  nautilus fish fastfetch jq grim slurp hyprshot wl-clipboard cliphist \
  brightnessctl playerctl python python-gobject python-cairo imagemagick \
  ffmpeg parallel btop cava pavucontrol xdg-terminal-exec pamixer wiremix \
  wf-recorder wl-screenrec
```

Ghostty 1.4 or newer is required for the animated cursor shader; older
versions ignore the `custom-shader` lines and keep a normal cursor.

Optional extras for the full set of binds and features:

```bash
sudo pacman -S lua-lgi luarocks uwsm hyprsunset wl-clip-persist satty \
  hyprpicker qt5ct qt6ct ttf-cascadia-code-nerd ttf-cascadia-mono-nerd \
  network-manager-applet udiskie blueman polkit-kde-agent chafa neovim
```

`chafa` gives the ASCII-art viewer its colour output; without it the script
falls back to `img2txt` from `libcaca`. The `cliamp` music player lives in the
AUR: `yay -S cliamp-bin`.

`ttf-cascadia-*-nerd` provides the terminal font. After installing fonts:

```bash
fc-cache -f
```

The launcher and `SUPER + B` use Brave. Install it with `sudo pacman -S
brave-bin` on CachyOS, or from the AUR on plain Arch. If you use a different
browser, change `browser` in `~/.config/hyde/config.toml` and the default
entries in `~/.config/mimeapps.list`.

## Install

These steps assume the helper layer from **From zero** step 3 is installed and
you are logged into a working session.

### Automatic install

See **[Fresh install with install.sh](#fresh-install-with-installsh)** above for
the bare-machine walkthrough. On an existing Arch/CachyOS setup with a working
session, the same script performs the whole **Install** section:

```bash
git clone https://github.com/Jugaltenario/hypr-config.git ~/hypr-config
cd ~/hypr-config
bash install.sh              # --yes for unattended, --dry-run to preview
```

It backs up everything it overwrites, installs missing packages, copies the
configs and local overrides, replaces the `/home/jp` paths, adds the wallpapers,
applies the theme and builds the overview plugin. It is idempotent, so a failed
run can simply be repeated. Read it before running it — it installs packages
and changes your login shell.

The manual steps below are exactly what it automates.

1. Clone the repo and back up anything you already have:

   ```bash
   git clone https://github.com/Jugaltenario/hypr-config.git ~/hypr-config
   cd ~/hypr-config

   backup="$HOME/.config-backup-$(date +%Y%m%d-%H%M%S)"
   mkdir -p "$backup"
   for item in hypr waybar rofi swaync ghostty fish fastfetch micro \
       gtk-3.0 gtk-4.0 nwg-look autostart mimeapps.list; do
       [ -e "$HOME/.config/$item" ] && cp -a "$HOME/.config/$item" "$backup/"
   done
   echo "Backup: $backup"
   ```

2. Copy the desktop configs:

   ```bash
   cp -r hypr waybar rofi swaync ghostty fastfetch fish micro \
     gtk-3.0 gtk-4.0 nwg-look autostart cliamp ~/.config/
   cp mimeapps.list ~/.config/
   mkdir -p ~/.local/share/applications
   cp applications/*.desktop ~/.local/share/applications/
   ```

3. Copy the helper-layer overrides and theme scripts:

   ```bash
   mkdir -p ~/.local/bin ~/.local/lib/hyde/color ~/.local/lib/hyde/wallpaper \
     ~/.config/hyde/scripts ~/.local/share/hyde ~/.local/state/hyde

   cp hyde/bin/* ~/.local/bin/
   cp hyde/lib/*.py hyde/lib/*.sh ~/.local/lib/hyde/
   cp hyde/lib/color/* ~/.local/lib/hyde/color/
   cp hyde/lib/wallpaper/* ~/.local/lib/hyde/wallpaper/
   cp hyde/config.toml ~/.config/hyde/config.toml
   cp hyde/scripts/*.sh ~/.config/hyde/scripts/
   cp hyde/share/env-theme ~/.local/share/hyde/env-theme
   cp hyde/state/staterc.example ~/.local/state/hyde/staterc

   chmod +x ~/.local/bin/* ~/.config/hyde/scripts/*.sh
   ```

4. Replace the old home path in the copied files:

   ```bash
   grep -rl '/home/jp' ~/.config/hypr ~/.config/ghostty ~/.config/fish \
     ~/.config/hyde ~/.local/share/hyde ~/.local/state/hyde \
     ~/.local/share/applications 2>/dev/null |
     xargs -r sed -i "s|/home/jp|$HOME|g"
   ```

5. Add the wallpapers:

   ```bash
   mkdir -p ~/Pictures/Wallpaper
   cp hypr/assets/wallpapers/* ~/Pictures/Wallpaper/
   ```

6. Apply a theme and generate the palettes:

   ```bash
   hyde-shell theme.switch -s "Catppuccin Mocha"
   ```

7. Build the Niri-style overview plugin (no root or hyprpm needed). Re-run this
   after every Hyprland upgrade so it is rebuilt against the new headers:

   ```bash
   ~/.config/hypr/scripts/install-scrolloverview
   ```

8. Log out and start a new Hyprland session. If you use a display manager,
   choose Hyprland there; otherwise start it from a TTY with `Hyprland`.

## Daily use

- `SUPER + Return` — Ghostty
- `SUPER + B` — Brave
- `SUPER + E` — Nautilus
- `SUPER + Space` — application launcher
- `SUPER + O` — Niri-style overview: arrows to navigate, drag a window onto
  another to swap, drag it to a workspace to move it, right-click to close
- `SUPER + H/J/K/L` — move focus left/down/up/right (arrows work too);
  `SUPER + Shift + H/J/K/L` moves the focused window
- `SUPER + Ctrl + L` — toggle dwindle/scrolling layout
- `SUPER + Ctrl + K` — toggle keyboard layout (plain `SUPER + K` is focus up)
- four-finger vertical swipe — open the overview; swipe back to close it
- three-finger vertical swipe — switch workspaces (matches the vertical stack)
- three-finger horizontal swipe — move focus to the window on the left/right
- `SUPER + Shift + T` — theme picker
- `SUPER + Alt + Up/Down` — next/previous theme
- `SUPER + Alt + B` — Waybar layout picker: Mechabar, HyDE 01–17 and Khing
- `SUPER + Shift + Y` — animation profile picker
- `SUPER + /` — HyDE's searchable keybind hint
- `SUPER + N` — notification history (swaync control centre)
- `SUPER + Shift + N` — toggle do-not-disturb
- `SUPER + F` — true full screen; `SUPER + Alt + F` fills the width on top of
  the bar; `SUPER + Ctrl + F` is a tiled full screen that keeps the bar
- `SUPER + Ctrl + Alt + F` — full screen desktop: hides the bar and removes
  the gaps and borders; press again to put the previous values back
- `SUPER + Ctrl + Alt + A` — image to ASCII art, from a screen region, an
  image file or the clipboard
- `SUPER + Ctrl + Alt + M` — cliamp music player

The theme picker's wallpaper previews come from a thumbnail cache. If a theme
shows a blank preview, rebuild that theme's thumbnails:

```bash
hyde-shell wallpaper --cache theme "Catppuccin Mocha"
```

## Terminal cursor animation

Ghostty 1.4 and later pass the text cursor's position to custom shaders, so the
caret can be animated. `ghostty/shaders/lantern-cursor-linux.glsl` (MIT, from
[AlexArrufat/ghostty-lantern-cursor](https://github.com/AlexArrufat/ghostty-lantern-cursor),
v1.1.2) glides the cursor between cells and leaves a fading trail behind long
jumps. Because it lives in the terminal, it covers the shell prompt and every
TUI, including Neovim — no editor plugin is needed.

The config in `ghostty/config.ghostty` is:

```conf
custom-shader = shaders/lantern-cursor-linux.glsl
custom-shader-animation = true
cursor-style-blink = false
```

Blinking hides the cursor and pauses the shader mid-glide, hence `false`.

The shader's light and particle effects are disabled to keep it cheap on an
integrated GPU; only the glide and trail are on. To change the feel, edit the
settings at the top of the shader file (`SLIDE`, `TRAIL`, the durations and
opacities, `CURSOR_ROUNDING`) and reload Ghostty (`ctrl+shift+comma`). Set
`GLOW`, `LANTERN`, `EMBERS` or `FOCUS_FLASH` to `true` for more effects.

The trail uses the active HyDE cursor colour, so theme switches recolour it
automatically. To check the resolved path run
`ghostty +show-config | grep custom-shader`; shader compile errors appear in
Ghostty's log. To disable the effect, remove the `custom-shader` line and
optionally set `cursor-style-blink = true` again.

## Keybinding PDF

Generate a printable reference from the running Hyprland config:

```bash
~/.config/hypr/scripts/gen-all-keybinds.py
```

The PDF is written to `~/Desktop/Keybindings.pdf` and a machine-readable copy
is written to `~/.config/hypr/keybindings.json`. Re-run it after adding or
changing a bind.

## Notes

- `~/.config/gtk-4.0` is managed by the theme switcher after the first switch.
  Do not copy a stale `gtk-4.0` directory over it later.
- Wallpaper changes are handled by `awww-daemon`, started on demand by
  `hyde-shell wallpaper`. Do not launch a second wallpaper daemon, or the
  backgrounds will compete. `awww` animates GIF/WebP wallpapers; `hyprpaper`
  only renders static images.
- If fish reports `Unknown command: bind_M_n_history`, the helper functions
  under `fish/functions/` were not copied. Re-run step 2.
- The config uses `Nautilus`, `Ghostty` and `Waybar`; if you prefer different
  applications, update the variables at the top of `hypr/hyprland.lua`.
- This setup is tuned for a single laptop display. Review the monitor block in
  `hypr/hyprland.lua` before using it on a multi-monitor desktop.

<!-- setup-guide:end -->

## Setup PDF

The **From zero** guide through **Notes** is also available as a printable
PDF. It is generated from this README, so the two always match:

```bash
~/.config/hypr/scripts/gen-setup-guide.py
# -> ~/Desktop/Setup-from-Zero.pdf
```

The script needs `python-gobject` and `python-cairo` (listed under
**Requirements**). Re-run it after editing the guide.

## Updating

```bash
cd ~/hypr-config
git pull
```

Then copy the changed files you want to keep, and re-run
`hyde-shell theme.switch -s "<theme>"` if Waybar, Ghostty or editor colours look stale.

The Ghostty cursor shader is vendored, so updates are deliberate: replace
`ghostty/shaders/lantern-cursor-linux.glsl` with the upstream release, then
re-apply the local effect switches at the top of the file (`GLOW`, `LANTERN`,
`EMBERS` and `FOCUS_FLASH` off).

## Credits

- [HyDE](https://github.com/HyDE-Project/HyDE) — helper layer, theme engine,
  swaync defaults and rofi menus.
- [hyprland-scroll-overview](https://github.com/yayuuu/hyprland-scroll-overview)
  — the Niri-style overview plugin.
- [ghostty-lantern-cursor](https://github.com/AlexArrufat/ghostty-lantern-cursor)
  — the cursor shader (MIT).
- Mechabar is the hand-built layout in `waybar/layouts/mechabar.jsonc`.

---

<p align="center"><sub>Built for one laptop, shared in case it helps. Fork it, change it, make it yours.</sub></p>
