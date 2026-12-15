-- Trace the story glyph caller, cell position and character code during a cold boot.
L.on_exec(0x08012C80, 0x08012C81, function()
  local s = emu.getState()
  L.log(string.format("glyph f%d lr=%08x x=%d y=%d code=%04x", L.frame,
    s["cpu.r14"] or 0, s["cpu.r0"], s["cpu.r1"], s["cpu.r2"]))
end)
