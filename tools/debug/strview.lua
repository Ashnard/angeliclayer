-- String viewer (phase 2 debug tool): boots the story to the opening text cursor, then redirects every ROM text read
-- of the current message unit (base pointer written to 0x03000D3C) to another unit, so the game's own box draws it.
--   emu.py ROM --out work/qa/strview --frames 1800 --script tools/debug/strview.lua \
--       --var TARGET=0x0804bd68 --var START=0x080452a8 --var "PRESS='story_open'" ...
-- Options (--var NAME=LUA):
--   TARGET  ROM address of the NUL-terminated unit to show (default 0x0804bd68)
--   START   base pointer value that activates the swap (default 0x080452a8 = opening unit)
--   PRESS   input schedule name: "story_open" (default) or "none"
--   LOGTEXT 1 = log "TEXT <hex>" for textcover.py each time a swapped page starts
local mem = emu.memType.gbaMemory
local TARGET = TARGET or 0x0804bd68
local START = START or 0x080452a8
local SCHED = PRESS or "story_open"
local base = 0
local target_bytes = nil
local logged = false
local function load_target()
  target_bytes = {}
  local a = TARGET
  while true do
    local b = emu.read(a, mem)
    target_bytes[#target_bytes + 1] = b
    if b == 0 or #target_bytes > 8000 then break end
    a = a + 1
  end
  L.log(string.format("strview target %08x len %d", TARGET, #target_bytes))
end
L.on_frame(function(n)
  if n == 50 and not target_bytes then load_target() end
  if n == 2 and SCHED == "story_open" then
    for _, step in ipairs({{"-", 300}, {"start", 6}, {"-", 120}, {"a", 6}, {"-", 120}, {"a", 6}, {"-", 120},
                           {"a", 6}, {"-", 120}, {"a", 6}, {"-", 120}}) do
      L.press(step[1], step[2])
    end
  end
  if LOGTEXT and base ~= 0 and not logged then
    logged = true
    L.log(string.format("TEXT %06x", TARGET & 0x1FFFFFF))
  end
end)
L.on_write(0x03000D3C, 0x03000D3F, function(addr, value)
  if addr == 0x03000D3C and value >= 0x0803c000 and value < 0x0807c000 then
    if value == START then base = value; logged = false end
    L.log(string.format("BASE %08x f%d%s", value, L.frame, value == START and " START" or ""))
  end
  return value
end)
L.on_read(0x0803c000, 0x0807c000, function(addr, value)
  if target_bytes and base ~= 0 and addr >= base and addr < base + #target_bytes then
    return target_bytes[addr - base + 1]
  end
  return value
end)
