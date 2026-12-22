# An extraction lift: a freight cage over the shaft down to the Cistern.
b.fill(cylinder(0, 0, -3, 0, 9.4), CONC)
b.fill(cylinder(0, 0, 0, 0, 9.4) - cylinder(0, 0, 0, 0, 8.4), "yellow_concrete")
for a in range(0, 360, 30):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    b.set(round(c * 9), 0, round(s * 9), "black_concrete")
b.box(-4, 0, -4, 4, 0, 4, "polished_deepslate")
b.box(-3, 0, -3, 3, 0, 3, "waxed_copper_grate")
for x, z in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
    b.box(x, 1, z, x, 11, z, "polished_deepslate")
    b.set(x, 12, z, "waxed_copper_bulb|lit=true")
    b.fill(capsule((x, 1, z), (x * 1.9, 0, z * 1.9), .6, .6), DARK, only="empty")
for y in (6, 11):
    b.walls(-4, y, -4, 4, y, 4, "waxed_oxidized_cut_copper")
b.box(-4, 11, 0, 4, 11, 0, "polished_deepslate")
b.box(0, 11, -4, 0, 11, 4, "polished_deepslate")
b.box(-1, 12, -1, 1, 13, 1, "gray_concrete")
b.fill(cylinder(0, 0, 14, 14, 1.4), "iron_block")
b.box(0, 7, 0, 0, 10, 0, "iron_chain")
for x in (-4, 4):
    for z in (-2, -1, 0, 1, 2):
        b.set(x, 1, z, "iron_bars")
        b.set(x, 2, z, "iron_bars")
for x in (-3, -2, -1, 0, 1, 2, 3):
    b.set(x, 1, -4, "iron_bars")
    b.set(x, 2, -4, "iron_bars")
# the console, and a mast with a light that can be seen from far off
b.box(6, 1, 3, 7, 1, 4, "polished_deepslate")
b.set(6, 2, 3, "lectern|facing=west")
b.set(7, 2, 4, "waxed_copper_bulb|lit=true")
b.set(7, 2, 3, "lightning_rod")
b.box(-7, 1, -5, -7, 17, -5, "polished_deepslate_wall")
b.fill(cylinder(-7, -5, 18, 18, 1.5), "green_concrete")
b.set(-7, 19, -5, "sea_lantern")
b.set(-7, 20, -5, "lightning_rod")
crates(5, -6)
b.set(-6, 1, 5, "barrel|facing=up")
rubble(7, -2, 2, 1.2)
