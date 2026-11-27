-- Scenario interpreter position (docs/re/debug.md §Text read log): logs "POS <frame> <part> <block> <off> <hex>" each
-- time the script pointer of the mode-0 interpreter (0x8006F560) changes. G = [0x80108410], A = G + 0x10000:
-- block = [G+0x21790] + [[A+0x56B8] + 4*h[A+0x56DE] + 4], pointer = block + [A+0x56C0].
local mem = PCSX.getMemPtr()
local function rd32(a)
  local v = 0; for i = 0, 3 do v = v | (mem[a + i] << (8 * i)) end
  return v < 0 and v + 0x100000000 or v
end
local function rd16s(a) local v = mem[a] | (mem[a + 1] << 8); return v >= 0x8000 and v - 0x10000 or v end
local function ram(a) a = a & 0x1FFFFF; return a end
local last = nil
INPUT_MASH = INPUT_MASH or {"circle", "start", "circle", "left", "circle"}
L.on_frame(function(n)
  local g = rd32(0x108410)
  if g < 0x80000000 or g >= 0x80200000 then return end
  local A = ram(g + 0x10000)
  local tbl = rd32(A + 0x56B8)
  if tbl < 0x80000000 or tbl >= 0x80200000 then return end
  local idx = rd16s(A + 0x56DE)
  if idx < 0 or idx > 4096 then return end
  local base = rd32(ram(g + 0x21790))
  local pos = rd32(ram(tbl + 4 * idx + 4)) + rd32(A + 0x56C0)   -- byte offset in the script text entry
  if pos > 0x100000 then return end
  -- parked on an `o<letter>` input screen (name entry etc.): warp.lua's mash uses this instead (type one char,
  -- Start = Done, circle, the confirm defaults to No: left, circle)
  local b0 = mem[ram(base + pos)]
  MASH_OVERRIDE = (b0 == 0x6F) and INPUT_MASH or nil
  if pos == last then return end
  last = pos
  local st = rd32(0x108234)
  local part = (st >= 0x80000000 and st < 0x80200000) and mem[ram(st + 0x72)] or 0xFF
  local p, hex = ram(base + pos), {}
  for i = 0, 7 do hex[#hex + 1] = string.format('%02X', mem[p + i]) end
  L.log(string.format('POS %d %02X %X %s', n, part, pos, table.concat(hex)))
end)
