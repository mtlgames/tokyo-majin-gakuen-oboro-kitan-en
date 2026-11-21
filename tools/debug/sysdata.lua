-- Log the system data the game loaded from the card at boot: RAM [0x80108244], 0x128 bytes (save.py's layout),
-- at frame SYS_AT (default 3000, after "システムデータ読み込み中"). tests/test_debug.py compares it with the card.
local mem = PCSX.getMemPtr()
L.on_frame(function(n)
  if n ~= (SYS_AT or 3000) then return end
  local p = 0
  for i = 0, 3 do p = p | (mem[0x108244 + i] << (8 * i)) end
  p = p & 0x1FFFFF
  local t = {}
  for i = 0, 0x127 do t[#t + 1] = string.format("%02x", mem[p + i]) end
  L.log("sysdata " .. table.concat(t))
end)
