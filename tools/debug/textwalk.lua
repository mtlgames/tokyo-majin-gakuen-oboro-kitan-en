-- Text walker (docs/re/debug.md §Script interpreter): load after scriptpos.lua. When a part's script text is in RAM,
-- every '>' (block end) line but the last becomes a '/' comment line, so the interpreter runs on from the first block it
-- enters to the end of the text, whatever the story flags pick. Coverage runs only: the story then makes no sense
-- (choices are flow-driven and are skipped; CHOICE ids need their own runs).
local mem = PCSX.getMemPtr()
local function rd32(a)
  local v = 0; for i = 0, 3 do v = v | (mem[a + i] << (8 * i)) end
  return v < 0 and v + 0x100000000 or v
end
local done = {}
L.on_frame(function(n)
  local g = rd32(0x108410)
  if g < 0x80000000 or g >= 0x80200000 then return end
  local A = (g + 0x10000) & 0x1FFFFF
  local tbl = rd32(A + 0x56B8)
  if tbl < 0x80000000 or tbl >= 0x80200000 then return end
  local base = rd32((g + 0x21790) & 0x1FFFFF)
  if base < 0x80000000 or base >= 0x80200000 then return end
  local b = base & 0x1FFFFF
  -- a new text: key on base + its first bytes (parts may reuse the buffer)
  local key = string.format('%X:%02X%02X%02X%02X', b, mem[b], mem[b + 1], mem[b + 2], mem[b + 3])
  if done[key] then return end
  done[key] = true
  local ends, us, p, lim = {}, {}, b, b + 0x60000
  while p < lim and mem[p] ~= 0 do
    local bol = p == b or mem[p - 1] == 0x0A
    if bol and mem[p] == 0x3E and mem[p + 1] == 0x0D and mem[p + 2] == 0x0A then
      ends[#ends + 1] = p
    elseif bol and mem[p] == 0x69 and mem[p + 1] == 0x6E then   -- 'inNNN' jumps (in999 restarts the part)
      mem[p] = 0x2F
    elseif mem[p] == 0x5F and mem[p + 1] == 0x0D and mem[p + 2] == 0x0A and p > b then
      us[#us + 1] = p   -- a line ending '_' also ends the block (flow labels = '>' + '_' ends)
    end
    p = p + 1
  end
  -- keep only the text's last block end: the last '>' unless '_'-ended blocks follow it (S27_2's emotion-input
  -- responses sit past its last '>', which stopped the walk at 0x2685)
  local keep_u = #us > 0 and (#ends == 0 or us[#us] > ends[#ends])
  for i = 1, #ends - (keep_u and 0 or 1) do mem[ends[i]] = 0x2F end   -- '/' = comment line (CR alone is not)
  for i = 1, #us - (keep_u and 1 or 0) do   -- 'wc_' -> 'wcc', text'_' -> text'w'
    mem[us[i]] = mem[us[i] - 1] == 0x63 and 0x63 or 0x77
  end
  L.log(string.format('TEXTWALK %d base %X len %X ends %d unders %d keep %s', n, b, p - b, #ends, #us,
    keep_u and '_' or '>'))
end)
