-- Log the first frame each EXE address in HIT (comma list of hex) executes, to <out>/log.txt ("hit 80022978 f123").
-- python emu.py ... --script tools/debug/hit.lua --var "HIT='80022978,80025C0C'"
local seen, frame = {}, 0
L.on_frame(function(f) frame = f end)
for a in string.gmatch(HIT or "", "[^,%s]+") do
  local addr = tonumber(a, 16)
  L.on_exec(addr, function()
    if not seen[addr] then seen[addr] = true; L.log(string.format("hit %08X f%d", addr, frame)) end
  end)
end
