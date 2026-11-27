-- Stress names (load BEFORE scriptpos.lua; any warp: --probe tools/debug/stressnames.lua).
-- 1. Every S27_1 input screen gets R2 x3 (A-Z page on the name screen) and circle until the field is full, then
--    Done / Yes (surname 5 + given 5-6 letters as pairs = every cell).
-- 2. From STRESS_FROM (default 12000, the hub) the hero record (GS+0xAAB0: +1 surname, +8 given, 7 B each; found by
--    RAM search after a typed name, 2026-11-28) holds "AAAAA" / "AAAAAA" (pair EB76 = "AA", EB75 = "A "), so
--    status, formation, battle panel, save board and {pm}/{pn} dialogue show the widest name (glyphs.NAME_CELLS).
INPUT_MASH = {"r2", "r2", "r2"}
for _ = 1, 14 do INPUT_MASH[#INPUT_MASH + 1] = "circle" end
for _, k in ipairs({"start", "circle", "left", "circle"}) do INPUT_MASH[#INPUT_MASH + 1] = k end

local mem = PCSX.getMemPtr()
local NAME = {[1] = {0xEB, 0x76, 0xEB, 0x76, 0xEB, 0x75, 0}, [8] = {0xEB, 0x76, 0xEB, 0x76, 0xEB, 0x76, 0}}
L.on_frame(function(n)
  if n < (STRESS_FROM or 12000) then return end
  local g = 0
  for i = 0, 3 do g = g | (mem[0x108234 + i] << (8 * i)) end
  if (g >> 21) & 0x7FF ~= 0x400 then return end
  local rec = (g & 0x1FFFFF) + 0xAAB0
  for off, bytes in pairs(NAME) do
    for i, v in ipairs(bytes) do mem[rec + off + i - 1] = v end
  end
end)
