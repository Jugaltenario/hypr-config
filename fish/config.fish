source /usr/share/cachyos-fish-config/cachyos-config.fish

# Disable the CachyOS fastfetch greeting
function fish_greeting
end

# opencode
fish_add_path /home/jp/.opencode/bin

# Pretty listings (eza). This must come after the CachyOS include above, which
# also defines ls/la and would otherwise override these.
if type -q eza
    alias ls='eza -lh --icons=auto --group-directories-first'
    alias la='eza -lha --icons=auto --group-directories-first'
    alias ll='eza -lha --icons=auto --sort=name --group-directories-first'
    alias l='eza -lh --icons=auto'
    alias lt='eza --icons=auto --tree'
end
if type -q bat
    alias cat='bat --style=plain --paging=never --color auto'
end
