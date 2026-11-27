-- Name entry cells (docs/re/text.md §Name pairs): logs "CELLS f cursor | surname | given | six-cell" hex once per
-- change. obj = [[0x80108410] + 0x256CC]; cursor +0x578, surname +0x4F2 (7 B), given +0x4F9 (7 B), six-cell +0x52A.
--   emu.py BUILD.cue --state-in S --route-str "60 -" --script tools/debug/namecells.lua
local mem = PCSX.getMemPtr()
local function rd32(a) local v = 0; for i = 0, 3 do v = v | (mem[a + i] << (8 * i)) end; return v end
local function hex(a, n) local t = {}; for i = 0, n - 1 do t[#t + 1] = string.format('%02X', mem[a + i]) end; return table.concat(t) end
local last
L.on_frame(function(n)
  local g = rd32(0x108410) & 0x1FFFFF
  if g == 0 then return end
  local obj = rd32(g + 0x256CC) & 0x1FFFFF
  if obj == 0 then return end
  local s = string.format('%d | %s | %s | %s', mem[obj + 0x578], hex(obj + 0x4F2, 7), hex(obj + 0x4F9, 7), hex(obj + 0x52A, 13))
  if s ~= last then last = s; L.log(string.format('CELLS f%d %s', n, s)) end
end)
