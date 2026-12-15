-- Log every `ns` archive entry loaded through 0x08014638 once (name + frame), to map screens to archive assets.
--   emu.py ROM --out work/qa/nslog --route-str "900 -" --frames 900 --script tools/debug/nslog.lua
local seen = {}
L.on_exec(0x08014638, 0x08014639, function()
  local s = emu.getState()
  local pc = s['cpu.pipeline.execute.address'] or 0
  if pc ~= 0x08014638 then return end
  local r0 = s['cpu.r0'] or 0
  local name = ''
  if type(r0) == 'number' and r0 >= 0x08000000 then
    for i = 0, 15 do
      local b = emu.read(r0 + i, emu.memType.gbaMemory)
      if b == 0 then break end
      name = name .. string.char(b)
    end
  end
  if name ~= '' and not seen[name] then
    seen[name] = true
    L.log(string.format('LOAD f%d %s', L.frame, name))
  end
end)
