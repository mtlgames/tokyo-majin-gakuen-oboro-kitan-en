-- Battle units: dump them to <out>/units.tsv at UNITS_AT (default frame 2), and optionally move them at UNITS_AT
-- with --var "UNITPOS='0:5:7;2:6:6'" (unit index:x:y). Units = [0x80108318], stride 0x29C, count [0x80108280];
-- unit +4 = character record (+0x59 char id, +0x5A state, +0x2E flags), +0x258/+0x25A tile x/y, +0x270 status.
-- Combo (方陣技) rule and the tile neighbours: docs/re/debug.md "Combo".
local mem = PCSX.getMemPtr()
local function u32(a) a = a & 0x1FFFFF; return mem[a] | (mem[a + 1] << 8) | (mem[a + 2] << 16) | (mem[a + 3] << 24) end
local function s16(a) a = a & 0x1FFFFF; local v = mem[a] | (mem[a + 1] << 8); return v >= 0x8000 and v - 0x10000 or v end
local function w16(a, v) a = a & 0x1FFFFF; v = v & 0xFFFF; mem[a] = v & 0xFF; mem[a + 1] = v >> 8 end
local at = UNITS_AT or 2
L.on_frame(function(f)
  if f ~= at then return end
  local base, n = u32(0x80108318), u32(0x80108280)
  for item in string.gmatch(UNITPOS or "", "[^;]+") do
    local i, x, y = item:match("^(%d+):(%-?%d+):(%-?%d+)$")
    assert(i, "bad UNITPOS item " .. item)
    local u = base + tonumber(i) * 0x29C
    w16(u + 0x258, tonumber(x)); w16(u + 0x25A, tonumber(y))
  end
  local rows = {"i\tunit\tchar\tid\tstate5a\tflag0\tflag2e\tx\ty\tstatus270\n"}
  local fh = {write = function(_, s) rows[#rows + 1] = s end}
  for i = 0, n - 1 do
    local u = base + i * 0x29C
    local c = u32(u + 4)
    local id, st, f0, f2e = 0, 0, 0, 0
    if c ~= 0 then
      local ca = c & 0x1FFFFF
      id, st, f0, f2e = mem[ca + 0x59], mem[ca + 0x5A], mem[ca], mem[ca + 0x2E]
    end
    fh:write(string.format("%d\t%08X\t%08X\t%d\t%d\t%02X\t%02X\t%d\t%d\t%04X\n", i, u, c, id, st, f0, f2e,
      s16(u + 0x258), s16(u + 0x25A), s16(u + 0x270) & 0xFFFF))
  end
  L.write_file("units.tsv", table.concat(rows))
end)
