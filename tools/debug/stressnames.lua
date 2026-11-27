-- Stress names (load BEFORE scriptpos.lua): every S27_1 input screen gets R2 x3 (A-Z page on the name screen) and
-- circle until the field is full (surname 5 + given 6 letters as pairs = every cell), then Done / Yes. Coverage
-- runs with it show the {pm}/{pn}/{pa} dialogue at its widest (glyphs.NAME_CELLS budget).
INPUT_MASH = {"r2", "r2", "r2"}
for _ = 1, 14 do INPUT_MASH[#INPUT_MASH + 1] = "circle" end
for _, k in ipairs({"start", "circle", "left", "circle"}) do INPUT_MASH[#INPUT_MASH + 1] = k end
