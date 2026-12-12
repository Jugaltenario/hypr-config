#!/usr/bin/env lua
-- User override for HyDE's blur selector.
--
-- Upstream only reloads Hyprland on the *first ever* selection, so picking a
-- different profile afterwards does nothing until something else triggers a
-- reload. This wrapper keeps the same item discovery and state handling but
-- always reloads, which makes "No blur (Waybar)" and the other profiles apply
-- immediately from the Waybar/HyDE menu.

local home = os.getenv("HOME") or ""
local lib = (os.getenv("LIB_DIR") or (home .. "/.local/lib")) .. "/hyde"
package.path = package.path .. ";" .. lib .. "/?.lua;" .. lib .. "/?/init.lua;"

require("luautils.init")
local xdg = require("luautils.xdg")
local common = require("luautils.selector.common")
local hyprctl = require("luautils.hypr.hyprctl")

-- Remember the last "real" blur profile so picking "No blur (Waybar)" can
-- re-apply it and only drop the bar's blur instead of resetting everything to
-- the base decoration config.
local function state_home()
    local s = os.getenv("XDG_STATE_HOME")
    if s and s ~= "" then
        return s
    end
    return (os.getenv("HOME") or "") .. "/.local/state"
end

local BASE_FILE = state_home() .. "/hyde/blur_last_profile"

local function read_base()
    local f = io.open(BASE_FILE, "r")
    if not f then
        return nil
    end
    local value = f:read("*a")
    f:close()
    value = value and value:match("^%s*(.-)%s*$")
    if not value or value == "" then
        return nil
    end
    return value
end

local function write_base(path)
    if not path or path == "" then
        return
    end
    local dir = BASE_FILE:match("^(.*)/[^/]+$")
    if dir then
        os.execute("mkdir -p '" .. dir:gsub("'", "'\\''") .. "'")
    end
    local f = io.open(BASE_FILE, "w")
    if f then
        f:write(path, "\n")
        f:close()
    end
end

local excluded = {
    lib = true,
    wobble = true,
    shadow = true,
    glow = true,
    motion_blur = true,
    window = true
}

local function load_blur_item(path, base)
    if excluded[base] or base:match("^_") then
        return nil
    end

    local ok, item = pcall(dofile, path)
    if not ok or type(item) ~= "table" then
        return nil
    end

    item.path = path
    item.key = item.key or base
    item.name = item.name or base
    item.description = item.description or "No description available"
    item.icon = item.icon or ""
    return item
end

local M = common.new({
    dirs = {
        xdg.config .. "/hypr/lua/blurs",
        xdg.data .. "/hypr/lua/blurs",
        "/usr/local/share/hypr/lua/blurs",
        "/usr/share/hypr/lua/blurs"
    },
    state_name = "blurs",
    waybar_class = "custom-blurs",
    staterc_key = "HYPR_BLUR",
    load_item = load_blur_item,
    rofi_opts = {
        env_prefix = "ROFI_BLUR",
        prompt = "Select blur",
        placeholder = "Blurs...",
        hoist_default = true
    },
    on_set = function(item)
        if item and item.key ~= "no_blur_waybar" then
            write_base(item.path)
        end
        hyprctl.reload()
    end
})

local _base_current = M.current
M.current = function()
    local env = os.getenv("HYPR_BLUR")
    if env then
        local item = M.find(env)
        if item then
            return item
        end
    end
    return _base_current()
end

local _src = debug.getinfo(1, "S").source
local _is_main = arg and arg[0] and (_src == "@" .. arg[0] or _src:sub(2):match("[^/]+$") == arg[0]:match("[^/]+$"))
if _is_main then
    -- Seed the remembered profile before the new selection replaces the state.
    if not read_base() then
        local current = M.current()
        if current and current.path and current.key ~= "no_blur_waybar" then
            write_base(current.path)
        end
    end
    common.run(M, {
        name = "hyde-shell blurs",
        description = "HyDE Blurs Selector"
    })
end

return M
