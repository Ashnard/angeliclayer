-- Debug warp (project: Angelic Layer GBA). From a cold boot, wait for a safe point then:
--   * press-only scenes: replay a short deterministic input schedule (L.press) to open a screen
--   * RAM scenes (future): write SCENES[scene].poke bytes and call its trigger()
--   devices: --var "SCENE='story_open'" (and SCENE_FLAG/SCENE_VAL when driven by scene_states.py)
--   options, each --var NAME=1: GOD, NOENC, FAST (placeholders until battle/field addresses are mapped)
-- GA/NDS/PS1 addresses are CPU bus addresses: GBA 0x02000000/0x03000000/0x08000000.

local mem = emu.memType.gbaMemory
local function peek(a)
  if SYSTEM == "gba" then return emu.read(a, mem) end
  if SYSTEM == "snes" then return emu.read(a, emu.memType.snesMemory) end
  return emu.read(a, mem)
end
local function poke(a, v)
  if SYSTEM == "gba" then return emu.write(a, v, mem) end
  if SYSTEM == "snes" then return emu.write(a, v, emu.memType.snesMemory) end
  return emu.write(a, v, mem)
end
local function peek16(a) return peek(a) + peek(a + 1) * 256 end
local function peek32(a) return peek(a) + peek(a + 1) * 256 + peek(a + 2) * 65536 + peek(a + 3) * 16777216 end

-- PROJECT 1: a RAM value that means title/story control is available (title menu or field)
local SAFE_ADDR, SAFE_VAL = 0x03000D3C, nil  -- no generic safe byte yet; scenes use schedules

-- PROJECT 2: per scene writes / input schedules
-- press = { {spec, frames}, ... } fed through L.press; poke = { [addr] = value } RAM writes (future scenes)
local SCENES = {
  story_open = {
    press = { {"-", 300}, {"start", 6}, {"-", 120}, {"a", 6}, {"-", 120}, {"a", 6}, {"-", 120}, {"a", 6},
              {"-", 120}, {"a", 6}, {"-", 120} },
  },
}

-- PROJECT 3: future RAM warp trigger hook (called once when safe)
local function trigger() end

-- PROJECT 4: opt-in cheats (addresses to be mapped)
local function cheats()
  -- GOD / NOENC / FAST placeholders
end

local scene = SCENE and SCENE ~= "" and SCENES[SCENE] or nil
if SCENE and SCENE ~= "" and not scene then error("warp.lua: no scene " .. tostring(SCENE)) end
local scheduled = false
local last = nil
L.on_frame(function(n)
  cheats()
  if scene and not scheduled then
    scheduled = true
    if scene.press then
      for _, step in ipairs(scene.press) do L.press(step[1], step[2]) end
    end
    if scene.poke then
      for a, v in pairs(scene.poke) do poke(a, v) end
      if trigger then trigger() end
    end
    L.log("WARP " .. tostring(SCENE) .. " scheduled at frame " .. n)
  end
  if SCENE_FLAG then
    local cur
    if SCENE_FLAG >= 0x02000000 then cur = peek32(SCENE_FLAG) else cur = peek(SCENE_FLAG) end
    local ok = (cur == SCENE_VAL)
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last = ok
    end
  end
end)
