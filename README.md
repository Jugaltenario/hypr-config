# hypr-config

<p align="center">
  <img src="assets/screenshots/desktop.png" alt="Hyprland desktop with Ghostty, Nautilus and the mechabar" width="100%">
  <br>
  <sub>Catppuccin Mocha · Ghostty, Nautilus and the mechabar</sub>
</p>

A personal Hyprland desktop setup for Arch/CachyOS: a mechabar-style Waybar,
Ghostty terminal, rofi launcher, Nautilus, swaync notifications, fish, fastfetch
and a theme switcher that keeps the wallpaper, bar, terminal and GTK apps in
sync.

This repo is a personal configuration, not a desktop distribution. Review the
scripts before running them, and back up your existing config first.

## What you get

- **Window management** — Hyprland Lua config with dwindle and scrolling
  layouts, workspaces, scratchpad, rules, animations and media keys, plus a
  vertical workspace stack (`SUPER + Page Up/Down`) and a Niri-style overview
  (`SUPER + O`) with live windows, drag between workspaces and drag to reorder.
- **Waybar** — the mechabar layout: workspaces, window title, media, CPU, RAM,
  disk, network, Bluetooth, volume, brightness, battery, clock and tray. The
  CachyOS mark opens the HyDE animation-profile switcher (left click for the
  menu, right click for the next profile, scroll to cycle).
- **Ghostty** — terminal config with padding, blur, a generated theme and an
  animated caret (glide + trail) that works in the shell and in Neovim.
- **rofi** — application launcher, window switcher and clipboard, with Brave
  as the default browser.
- **Nautilus** — file manager with matching GTK3/GTK4 colours.
- **swaync** — notification popups and control centre.
- **Theme switching** — 12 themes that recolour Waybar, Ghostty, GTK apps,
  cursor, fonts and the wallpaper together.
- **Keybinding reference** — a generator that turns the live Hyprland config
  into a printable PDF.

## Screenshots

| Launcher · `SUPER + Space` | Theme picker · `SUPER + Shift + T` |
| --- | --- |
| [![rofi application launcher](assets/screenshots/launcher.png)](assets/screenshots/launcher.png) | [![theme picker with live wallpaper thumbnails](assets/screenshots/themes.png)](assets/screenshots/themes.png) |

## Repository layout

```text
hypr/          Hyprland entrypoint, Lua config, hyprlock, scripts
waybar/        mechabar layout and generated palette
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
```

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
| `SUPER + Shift + T` | theme picker |
| `SUPER + /` | HyDE keybind hint |
| `SUPER + N` | notification history |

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
sudo pacman -S hyprland waybar rofi swaync awww hyprlock ghostty \
  nautilus fish fastfetch jq grim slurp hyprshot wl-clipboard \
  brightnessctl playerctl python python-gobject python-cairo \
  imagemagick ffmpeg parallel
```

Ghostty 1.4 or newer is required for the animated cursor shader; older
versions ignore the `custom-shader` lines and keep a normal cursor.

Optional extras for the full set of binds and features:

```bash
sudo pacman -S lua-lgi luarocks uwsm hyprsunset wl-clip-persist satty \
  hyprpicker qt5ct qt6ct ttf-cascadia-code-nerd ttf-cascadia-mono-nerd \
  network-manager-applet udiskie blueman polkit-kde-agent
```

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
     gtk-3.0 nwg-look autostart ~/.config/
   cp mimeapps.list ~/.config/
   mkdir -p ~/.local/share/applications
   cp applications/hyde-theme.desktop ~/.local/share/applications/
   ```

3. Copy the helper-layer overrides and theme scripts:

   ```bash
   mkdir -p ~/.local/bin ~/.local/lib/hyde/color ~/.local/lib/hyde/wallpaper \
     ~/.config/hyde/scripts ~/.local/share/hyde ~/.local/state/hyde

   cp hyde/bin/hyq hyde/bin/ghostty-launch ~/.local/bin/
   cp hyde/lib/*.py hyde/lib/*.sh ~/.local/lib/hyde/
   cp hyde/lib/color/* ~/.local/lib/hyde/color/
   cp hyde/lib/wallpaper/* ~/.local/lib/hyde/wallpaper/
   cp hyde/config.toml ~/.config/hyde/config.toml
   cp hyde/scripts/*.sh ~/.config/hyde/scripts/
   cp hyde/share/env-theme ~/.local/share/hyde/env-theme
   cp hyde/state/staterc.example ~/.local/state/hyde/staterc

   chmod +x ~/.local/bin/hyq ~/.local/bin/ghostty-launch \
     ~/.config/hyde/scripts/*.sh
   ```

4. Replace the old home path in the copied files:

   ```bash
   grep -rl '/home/jp' ~/.config/hypr ~/.config/ghostty ~/.config/fish \
     ~/.config/hyde ~/.local/share/hyde ~/.local/state/hyde 2>/dev/null |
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
- four-finger vertical swipe — switch workspaces (matches the vertical stack)
- three-finger vertical swipe — open the overview; swipe down to close it
- three-finger horizontal swipe — move focus to the window on the left/right
- `SUPER + Shift + T` — theme picker
- `SUPER + Alt + Up/Down` — next/previous theme
- `SUPER + /` — HyDE's searchable keybind hint
- `SUPER + N` — notification history (swaync control centre)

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
`hyde-shell theme.switch -s "<theme>"` if Waybar or Ghostty colours look stale.

The Ghostty cursor shader is vendored, so updates are deliberate: replace
`ghostty/shaders/lantern-cursor-linux.glsl` with the upstream release, then
re-apply the local effect switches at the top of the file (`GLOW`, `LANTERN`,
`EMBERS` and `FOCUS_FLASH` off).
