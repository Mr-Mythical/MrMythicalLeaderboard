-- Run from the repository root with Lua; minimal stand-ins for the WoW UI.
local addonLoaded
function CreateFrame()
    return {
        RegisterEvent = function() end,
        SetScript = function(_, _, callback) addonLoaded = callback end,
    }
end
function strsplit(delimiter, text)
    local parts = {}
    for part in (text .. delimiter):gmatch("(.-)" .. delimiter) do
        parts[#parts + 1] = part
    end
    return (unpack or table.unpack)(parts)
end
GameTooltip = { SetHyperlink = function() end }
TooltipDataProcessor = { AddTooltipPostCall = function() end }
Enum = { TooltipDataType = { Item = 1 } }
SlashCmdList = {}
date = os.date
unpack = unpack or table.unpack

assert(loadfile("Data/RankingsSnapshot.lua"))()
assert(loadfile("Data/GradientsData.lua"))()
assert(loadfile("Utils/KeystoneUtils.lua"))()
assert(loadfile("Utils/ColorUtils.lua"))()
assert(loadfile("Utils/TimeUtils.lua"))()
assert(loadfile("Core.lua"))()
addonLoaded(nil, "ADDON_LOADED", "MrMythicalLeaderboard")

local function getTooltip(mapID)
    local lines = {}
    local tooltip = {
        AddLine = function(_, line) lines[#lines + 1] = line end,
        Show = function(self) self.visible = true end
    }
    GameTooltip.SetHyperlink(tooltip, "keystone:180653:" .. mapID .. ":12")
    return tooltip, table.concat(lines, "\n")
end

local data = MrMythicalLeaderboard.Data
assert(type(data.season) == "string" and data.season ~= "")
local count, ranked = 0, 0
for mapID, dungeon in pairs(data.dungeons) do
    count = count + 1
    assert(type(mapID) == "number" and dungeon.slug and dungeon.name)
    local tooltip, lines = getTooltip(mapID)
    if #dungeon.runs > 0 then
        ranked = ranked + 1
        assert(tooltip.visible and lines:find("World Record For This Key", 1, true))
        assert(lines:find("+" .. dungeon.runs[1].level, 1, true))
    else
        assert(not tooltip.visible and lines == "")
    end
end
assert(count > 0 and ranked > 0)
local old = print
local output = {}
print = function(line) output[#output + 1] = line end
SlashCmdList.MRMYTHICALLEADERBOARD("")
print = old
local result = table.concat(output, "\n")
for _, dungeon in pairs(data.dungeons) do
    if #dungeon.runs > 0 then
        assert(result:find(dungeon.name, 1, true), dungeon.name)
    end
end
local unknown, lines = getTooltip(99999)
assert(not unknown.visible and lines == "")
print("Leaderboard tooltip and /mrmlb smoke tests passed for " .. ranked .. "/" .. count .. " maps")
