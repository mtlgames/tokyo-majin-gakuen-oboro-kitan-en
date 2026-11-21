-- Poke RAM every frame from POKE_FROM (default 1) to POKE_TO (default forever), for stress / inventory tests.
-- --var POKE='"GS+0x3e:45:1;0x80100000:2:0xff"': ADDR:COUNT:BYTE; "GS+off" = offset into the game state struct
-- (pointer at 0x80108234, docs/re/debug.md). With POKE_ONCE=1 each poke is written once, at POKE_FROM.
local mem = PCSX.getMemPtr()
local function gs()
  local p = 0
  for i = 0, 3 do p = p | (mem[0x108234 + i] << (8 * i)) end
  return p & 0x1FFFFF
end
local pokes = {}
for item in string.gmatch(POKE or "", "[^;]+") do
  local a, n, v = item:match("^%s*([^:]+):([^:]+):([^:]+)%s*$")
  assert(a, "bad POKE item " .. item)
  local rel = a:match("^GS%+(.+)$")
  pokes[#pokes + 1] = {rel = rel ~= nil, a = tonumber(rel or a), n = tonumber(n), v = tonumber(v)}
end
L.on_frame(function(f)
  if f < (POKE_FROM or 1) or f > (POKE_TO or 1e12) then return end
  if POKE_ONCE and f ~= (POKE_FROM or 1) then return end
  for _, p in ipairs(pokes) do
    local base = p.rel and (gs() + p.a) or (p.a & 0x1FFFFF)
    for i = 0, p.n - 1 do mem[base + i] = p.v end
  end
end)
