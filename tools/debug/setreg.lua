-- Set a CPU register when an EXE address executes (needs emu.py --debugger), e.g. force a rand() result:
-- --var "SETREG='80069A00:v0:2'" (credits roll: profile chunk = 2 + rand() % 5, so v0=2 shows CREDITS-04).
-- Several: 'addr:reg:value;addr:reg:value'. Registers by MIPS name (v0, a0, s1, ...).
for item in string.gmatch(SETREG or "", "[^;]+") do
  local a, reg, v = item:match("^%s*(%x+):(%w+):(%-?%w+)%s*$")
  assert(a, "bad SETREG item " .. item)
  local value = tonumber(v)
  L.on_exec(tonumber(a, 16), function()
    PCSX.getRegisters().GPR.n[reg] = value
  end)
end
