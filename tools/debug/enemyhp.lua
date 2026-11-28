-- Set every enemy unit's HP (character record +0x18E, u16) to ENEMY_HP (default 1) at ENEMY_AT (default frame 2),
-- for reaching a battle's victory (poem) quickly (KILL_EXCEPT below); writes <out>/enemyhp.tsv with each unit's record and old HP.
-- Units = [0x80108318], stride 0x29C, count [0x80108280]; record byte 0 has 0x40 on enemies (docs/re/debug.md).
local mem = PCSX.getMemPtr()
local function u32(a) a = a & 0x1FFFFF; return mem[a] | (mem[a + 1] << 8) | (mem[a + 2] << 16) | (mem[a + 3] << 24) end
local at, hp = ENEMY_AT or 2, ENEMY_HP or 1
L.on_frame(function(f)
  if f ~= at then return end
  local base, n = u32(0x80108318), u32(0x80108280)
  local rows = {"i\trecord\tflag0\told_hp\n"}
  for i = 0, n - 1 do
    local c = u32(base + i * 0x29C + 4)
    if c ~= 0 then
      local h = (c & 0x1FFFFF) + 0x18E
      rows[#rows + 1] = string.format("%d\t%08X\t%02X\t%d\n", i, c, mem[c & 0x1FFFFF], mem[h] | (mem[h + 1] << 8))
      if mem[c & 0x1FFFFF] & 0x40 ~= 0 then
        mem[h] = hp & 0xFF; mem[h + 1] = hp >> 8
        -- KILL_EXCEPT=i: every other enemy dead (record +0x5A = 0), so killing unit i ends the battle (victory)
        if KILL_EXCEPT and i ~= KILL_EXCEPT then mem[(c & 0x1FFFFF) + 0x5A] = 0 end
      end
    end
  end
  L.write_file("enemyhp.tsv", table.concat(rows))
end)
