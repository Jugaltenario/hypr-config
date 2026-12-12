-- Keep the active blur look (glass/frost/etc.) for windows and menus, but
-- leave the Waybar layer crisp.
--
-- HyDE's layer_rules.lua blurs the whole "waybar" layer. A layer rule added
-- later (this profile is loaded from lua_state.blurs after layer_rules) wins
-- for the properties it sets, so this only turns blur off for the bar.
--
-- `~/.config/hyde/scripts/blurs.lua` records the last real blur profile in
-- $XDG_STATE_HOME/hyde/blur_last_profile. Re-apply it first so switching to
-- this option does not reset the rest of the desktop to the base blur config.
--
-- Select with: hyde-shell blurs --select
local item = {
    name = "No blur (Waybar)",
    key = "no_blur_waybar",
    icon = "󰵢",
    description = "Crisp bar islands; keep the current blur everywhere else"
}

if not hl then
    return item
end

local function state_home()
    local s = os.getenv("XDG_STATE_HOME")
    if s and s ~= "" then
        return s
    end
    return (os.getenv("HOME") or "") .. "/.local/state"
end

local base_file = state_home() .. "/hyde/blur_last_profile"
local f = io.open(base_file, "r")
if f then
    local base = f:read("*a")
    f:close()
    base = base and base:match("^%s*(.-)%s*$")
    if base and base ~= "" and base:match("%.lua$") and not base:match("/no_blur_waybar%.lua$") then
        -- Loaded in Hyprland's Lua context, so the profile's hl.config() call
        -- applies directly. A broken/removed file simply leaves the base
        -- decoration config in place.
        pcall(dofile, base)
    end
end

-- Declared after HyDE's own named layer rules (this profile is loaded at the
-- end of the user config), so it wins for the waybar namespace only. Do not
-- set `order`: that changes space reservation, not rule priority.
hl.layer_rule(
    {
        name = "user_no_blur_waybar",
        match = {namespace = "waybar"},
        blur = false
    }
)

return item
