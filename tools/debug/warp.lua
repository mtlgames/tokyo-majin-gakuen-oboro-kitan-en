-- Warp from a cold boot: the hub's room dispatcher (main loop 0x80020B0C, docs/re/debug.md) runs action ACT instead
-- of the room the route picked (the route opens 講堂 and confirms 観る). Run through tools/debug/warp.py.
-- The dispatcher's loads are patched in RAM to constants, so no exec hook (and no --debugger) is needed:
--   ACT   hub action, gp+0x34: 0 S34 (3-C), 1 S27/外伝 (生物室 綺譚), 2 gallery, 3 sound, 4 S36 (弓道場),
--         5 old building (G1690 0 旧校舎, 1 螺旋洞), 6 fortune (オカルト研)
--   G40   story for ACT 1 (gp+0x40): 0 S27_1 (第零話), 1..5 S29_1 S30_1 S31_1 S32_1 S33_1 (外伝参..七)
--   G3C   S36 part for ACT 4 (gp+0x3C); G1690 room sub-option (gp+0x1690); MODE: the mode ACT 6 enters (0xC)
--   PART/CHAPTER  optional: replace the part (+0x72, 0x48 = 27_1) and chapter (+0x34) the dispatcher wrote, before
--         the scenario loader (0x8006B4AC) reads them; for parts after a chapter's first (no chapter card).
-- Without ACT nothing is patched: the run only logs room (gp+0x34), part and mode changes for warp.py to check.
local mem = PCSX.getMemPtr()
local act = ACT
local function rd32(a)   -- unsigned (Lua bit ops here are signed 32-bit)
  local v = 0; for i = 0, 3 do v = v | (mem[a + i] << (8 * i)) end
  return v < 0 and v + 0x100000000 or v
end
local function wr32(a, v) for i = 0, 3 do mem[a + i] = (v >> (8 * i)) & 0xFF end end
-- address, original word, replacement (addiu rt, $zero, value)
local PATCH = {
  {0x0211AC, 0x8F830034, 0x24030000 | (act or 0)},      -- lw  v1, 0x34(gp)    action
  {0x021218, 0x8F821690, 0x24020000 | (G1690 or 0)},    -- lw  v0, 0x1690(gp)  生物室 綺譚/ロード
  {0x021238, 0x8F830040, 0x24030000 | (G40 or 0)},      -- lw  v1, 0x40(gp)    story
  {0x02128C, 0x93820040, 0x24020000 | (G40 or 0)},      -- lbu v0, 0x40(gp)
  {0x0212D8, 0x9382003C, 0x24020000 | (G3C or 0)},      -- lbu v0, 0x3c(gp)    S36 part
  {0x021300, 0x8F841690, 0x24040000 | (G1690 or 0)},    -- lw  a0, 0x1690(gp)  旧校舎/螺旋洞
  {0x021384, 0x2402000C, 0x24020000 | (MODE or 0xC)},   -- addiu v0, zero, 0xC  ACT 6's mode (MODE: any mode)
}
local patched, overridden = act == nil, PART == nil
L.on_frame(function(n)
  if not patched then
    if rd32(PATCH[1][1]) ~= PATCH[1][2] then return end   -- EXE not loaded yet
    for _, p in ipairs(PATCH) do
      if rd32(p[1]) ~= p[2] then L.fail(string.format("warp: %08X is %08X, not %08X (EXE changed?)", p[1], rd32(p[1]), p[2])) end
      wr32(p[1], p[3])
    end
    patched = true
    L.log(string.format("f%d warp: dispatcher patched, act %d", n, act))
  end
  local st = rd32(0x108234)
  if (st >> 21) & 0x7FF ~= 0x400 then return end
  st = st & 0x1FFFFF
  if not overridden and mem[st + 0x72] ~= 0 then
    L.log(string.format("f%d warp: part %02X -> %02X, chapter %02X -> %02X", n, mem[st + 0x72], PART,
      mem[st + 0x34], CHAPTER or mem[st + 0x34]))
    mem[st + 0x72] = PART
    if CHAPTER then mem[st + 0x34] = CHAPTER end
    overridden = true
  end
end)
-- HUB_KEYS (warp.py, hub scenes): pressed once the hub is up, not at a fixed frame, so a build whose data loads at
-- another speed still lands on the same room. 0x801084B8 goes 0 -> 1 when the school map loads (RAM diff of a cold
-- boot, ~f11750 on the original); HUB_SETTLE frames later the cursor takes input.
if HUB_KEYS then
  local up, sent = nil, false
  local mash, mi, lastm = {}, 0, nil    -- WMASH "a,b,c": one press of each in turn (e.g. "r1+circle,r1+circle,start")
  for k in string.gmatch(WMASH or "", "[^,]+") do mash[#mash + 1] = k end
  L.on_frame(function(n)
    if not L.route_done() then return end
    if sent then    -- WMASH: emu.py's --mash would start at route end, before the keys
      local m = MASH_OVERRIDE or mash   -- set by a probe (scriptpos.lua: input screens)
      if m ~= lastm then mi, lastm = 0, m end
      if #m > 0 then mi = mi % #m + 1; L.press(m[mi], 6); L.press("-", 54) end
      return
    end
    if mem[0x1084B8] ~= 1 then up = nil; return end
    up = up or n
    if n - up < (HUB_SETTLE or 90) then return end
    L.log(string.format("f%d hub ready: keys", n))
    for k in HUB_KEYS:gmatch("%S+") do
      local w = k:match("^w(%d+)$")
      if w then L.press("-", tonumber(w)) else L.press(k, 6); L.press("-", 20) end
    end
    sent = true
  end)
end
-- log every part the scenario loader starts (proof of the scene for warp.py)
local lastpart, lastmode, lastroom, lastmovie = -1, -1, -1, -1
L.on_frame(function(n)
  local room = rd32(0x106904)   -- gp+0x34: hub room under the cursor / entered
  if room ~= lastroom then L.log(string.format("f%d room %d", n, room)); lastroom = room end
  local movie = rd32(0x107F98)  -- gp+0x16C8: next title-idle movie (0 MAJINKOU, 1 TOMA2, 2 TOMA1)
  if movie ~= lastmovie then L.log(string.format("f%d movie idx %d", n, movie)); lastmovie = movie end
  local st = rd32(0x108234)
  if (st >> 21) & 0x7FF ~= 0x400 then return end
  local mode = rd32(0x107F8C)   -- gp+0x16BC
  local p = mem[(st & 0x1FFFFF) + 0x72]
  if p ~= lastpart or mode ~= lastmode then
    L.log(string.format("f%d part %02X mode %d", n, p, mode)); lastpart, lastmode = p, mode
  end
end)
