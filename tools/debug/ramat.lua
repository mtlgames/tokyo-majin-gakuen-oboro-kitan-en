-- Dump main RAM at a few frames (RAM_AT, default the last 3 x 100 frames before 15000) to <out>/ram_<frame>.bin,
-- for ramsearch.py / value lookups (warp.py --probe tools/debug/ramat.lua; warp.py has no --var, so edit RAM_AT).
local at = RAM_AT or {14700, 14800, 14900}
local want = {}
for _, f in ipairs(at) do want[f] = true end
L.on_frame(function(f)
  if want[f] then L.dump_ram(string.format("ram_%06d.bin", f)) end
end)
