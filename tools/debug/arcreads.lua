-- Log every ARC read through 0x800170F8(file, dest, offset, size) as "arc FILE ENTRY f<frame>" in <out>/log.txt
-- (needs emu.py --debugger). File 0 = SYSTEM.ARC (name table 0x800F924C); the entry is found by matching the offset
-- against SYSTEM's TOC at [0x80107FAC] (other files: "arc FILE @offset"). Each (file, offset) is logged once.
local mem = PCSX.getMemPtr()
local function u32(a) a = a & 0x1FFFFF; return mem[a] | (mem[a + 1] << 8) | (mem[a + 2] << 16) | (mem[a + 3] << 24) end
local frame, seen = 0, {}
L.on_frame(function(f) frame = f end)
L.on_exec(0x800170F8, function()
  local r = PCSX.getRegisters().GPR.n
  local file, off = tonumber(r.a0), tonumber(r.a2) & 0xFFFFFFFF
  local key = file .. ":" .. off
  if seen[key] then return end
  seen[key] = true
  local what = string.format("@%X", off)
  if file == 0 then
    local toc = u32(0x80107FAC)
    for n = 0, 1600 do
      if u32(toc + 4 * n) == off then what = tostring(n); break end
    end
  end
  L.log(string.format("arc %d %s f%d", file, what, frame))
end)
