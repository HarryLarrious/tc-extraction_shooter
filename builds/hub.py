# The Cistern: a flooded reservoir forty metres down where the raiders live.
# y = 0 is the floor. The deploy lift stands in the middle; the range runs north.
R, H = 31, 25
STONE = {"stone_bricks": 5, "andesite": 2, "polished_andesite": 1, "cracked_stone_bricks": 1, "mossy_stone_bricks": 1, "tuff_bricks": 2}
FLOOR = {"polished_andesite": 4, "stone_bricks": 3, "smooth_stone": 2, "tuff_bricks": 2}
b.fill(cylinder(0, 0, -5, H + 5, R + 4), "deepslate")
b.carve(cylinder(0, 0, 1, H - 6, R))
b.carve(ellipsoid((0, H - 6, 0), (R, 9, R)) & box(-40, H - 6, -40, 40, H + 4, 40))
b.fill(cylinder(0, 0, -3, 0, R), FLOOR)
b.fill((cylinder(0, 0, 1, H - 6, R + 1.2) - cylinder(0, 0, 1, H - 6, R)), STONE)
b.fill((ellipsoid((0, H - 6, 0), (R + 1.5, 10.5, R + 1.5)) - ellipsoid((0, H - 6, 0), (R, 9, R))) & box(-40, H - 6, -40, 40, H + 6, 40), STONE)
# the canal round the middle, with bridges on the four ways
b.fill(cylinder(0, 0, -2, 0, 17) - cylinder(0, 0, -2, 0, 12.5), "water")
b.fill(cylinder(0, 0, -3, -3, 17.5), "prismarine_bricks")
for r in (12.2, 17.6):
    b.fill(cylinder(0, 0, 0, 0, r + .5) - cylinder(0, 0, 0, 0, r - .5), "waxed_oxidized_cut_copper")
for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    x1, z1, x2, z2 = (d[0] * 11, -3, d[0] * 19, 3) if d[0] else (-3, d[1] * 11, 3, d[1] * 19)
    b.box(min(x1, x2), 0, min(z1, z2), max(x1, x2), 0, max(z1, z2), "waxed_weathered_cut_copper")
    for q in range(12, 19):
        for s in (-3, 3):
            b.set(d[0] * q if d[0] else s, 1, s if d[0] else d[1] * q, "waxed_oxidized_copper_bars" if False else "iron_bars")
for i in range(26):
    a = random.uniform(0, 6.28)
    x, z = round(math.cos(a) * 14.8), round(math.sin(a) * 14.8)
    if b.get(x, 0, z) and "water" in b.get(x, 0, z):
        b.set(x, 1, z, "lily_pad")
# sixteen columns carrying ribs into the dome
for i in range(16):
    a = math.radians(i * 22.5 + 11.25)
    c, s = math.cos(a), math.sin(a)
    x, z = c * 26, s * 26
    b.fill(cylinder(x, z, 1, 17, 1.5), {"polished_andesite": 3, "stone_bricks": 2, "tuff_bricks": 1})
    b.fill(cylinder(x, z, 1, 2, 2.3), "polished_deepslate")
    b.fill(cylinder(x, z, 15, 17, 2.3), "waxed_oxidized_cut_copper")
    b.fill(tube([(x, 17, z), (c * 18, 24, s * 18), (c * 9, 27, s * 9)], .9, .8), {"polished_andesite": 2, "tuff_bricks": 1}, only="empty")
    b.set(round(c * 24), 9, round(s * 24), "waxed_copper_bulb|lit=true")
    if i % 2:
        b.line((round(c * 22), 13, round(s * 22)), (round(c * 22), 19, round(s * 22)), "iron_chain")
        b.set(round(c * 22), 12, round(s * 22), "lantern|hanging=true")
# the lift
b.fill(cylinder(0, 0, 0, 0, 8.4), "polished_deepslate")
b.fill(cylinder(0, 0, 0, 0, 8.4) - cylinder(0, 0, 0, 0, 7.4), "yellow_concrete")
b.box(-3, 0, -3, 3, 0, 3, "waxed_copper_grate")
for x in (-4, 4):
    for z in (-4, 4):
        b.box(x, 1, z, x, H + 3, z, "polished_deepslate")
        for y in (4, 10, 16):
            b.set(x, y, z, "waxed_copper_bulb|lit=true")
for y in (7, 13, 19):
    b.walls(-4, y, -4, 4, y, 4, "waxed_oxidized_cut_copper")
b.carve(box(-3, 1, -3, 3, H + 4, 3))
b.box(-3, H + 4, -3, 3, H + 4, 3, "polished_deepslate")
for x in (-1, 1):
    b.box(x, 8, 0, x, H + 3, 0, "iron_chain")
b.box(-3, 7, -3, 3, 7, 3, "waxed_copper_grate")
for x in (-4, 4):
    for z in range(-3, 4):
        b.box(x, 1, z, x, 2, z, "iron_bars")
for x in range(-3, 4):
    b.box(x, 1, -4, x, 2, -4, "iron_bars")
b.set(6, 1, 5, "polished_deepslate")
b.set(6, 2, 5, "lectern|facing=south")
# stalls set back into the wall: angle, name, colour
def stall(deg, colour, wood, stock):
    p = Canvas()
    p.box(-5, 0, 0, 5, 0, 6, {"spruce_planks": 3, "stripped_spruce_wood": 1})
    p.box(-5, 1, 6, 5, 6, 6, {wood + "_planks": 3, "stripped_" + wood + "_wood": 1})
    p.box(-5, 1, 0, 5, 1, 0, "stripped_" + wood + "_wood")
    p.box(-5, 2, 0, 5, 2, 0, "smooth_stone_slab|type=bottom")
    p.carve(box(4, 1, 0, 5, 2, 0))
    for x in (-5, 5):
        for z in (0, 6):
            p.box(x, 1, z, x, 5, z, "stripped_dark_oak_log")
    for i, z in enumerate((-2, -1, 0, 1, 2, 3)):
        for x in range(-6, 7):
            p.set(x, 5 + i // 2, z, (colour if (x // 2) % 2 else "white") + "_wool" if i % 2 == 0 else (colour if (x // 2) % 2 else "white") + "_wool")
    for x, y, q in stock:
        p.set(x, y, 5, q)
    p.set(-3, 4, 3, "lantern|hanging=true")
    p.set(3, 4, 3, "lantern|hanging=true")
    p.set(-3, 5, 3, "iron_chain")
    p.set(3, 5, 3, "iron_chain")
    # placed facing the middle on the four diagonals and beside the east and west ways
    ang = math.radians(deg)
    turn = {90: 0, 0: 270, 180: 90, 270: 180}[deg]
    b.paste(p, round(math.cos(ang) * 23), 0, round(math.sin(ang) * 23), rotate=turn)
shelf = lambda *q: [(x, y, k) for y in (1, 2, 3) for x, k in zip(range(-4, 5), (q * 9)[y:y + 9])]
stall(0, "red", "spruce", shelf("barrel|facing=north", "smithing_table", "gray_shulker_box", "stripped_spruce_wood"))
stall(180, "cyan", "dark_oak", shelf("bookshelf", "barrel|facing=north", "chiseled_bookshelf|facing=north", "decorated_pot"))
# the stash: a wall of lockers to the south west; the bench: south east
for sx, kind in ((-1, "locker"), (1, "bench")):
    for i in range(-4, 5):
        x, z = sx * 17 + i, 21
        b.box(x, 0, z - 4, x, 0, z + 3, {"polished_deepslate": 3, "deepslate_tiles": 2})
        if kind == "locker":
            b.box(x, 1, z + 2, x, 4, z + 2, "gray_concrete" if i % 2 else "iron_block")
            b.set(x, 2, z + 1, "iron_trapdoor|open=true,facing=north")
            b.set(x, 4, z + 1, "iron_trapdoor|open=true,facing=north")
        else:
            b.set(x, 1, z + 2, ("anvil|facing=east", "smithing_table", "crafting_table", "grindstone|face=floor", "blast_furnace|facing=north,lit=true", "crafting_table", "cartography_table", "barrel|facing=up", "smoker|facing=north")[i + 4])
            b.box(x, 2, z + 3, x, 5, z + 3, {"bricks": 3, "stone_bricks": 1})
    b.box(sx * 17 - 5, 5, 23, sx * 17 + 5, 5, 23, "waxed_weathered_cut_copper")
    b.set(sx * 17, 5, 22, "waxed_copper_bulb|lit=true")
# contracts: a board by the south way
b.box(-9, 1, 25, -6, 5, 25, "stripped_dark_oak_wood")
b.box(-9, 2, 24, -6, 4, 24, "dark_oak_trapdoor|facing=north,open=true")
b.set(-10, 1, 25, "lantern")
# places to sit: a bar, beds, a fire, plants
b.box(6, 1, 25, 11, 1, 25, "stripped_spruce_wood")
for x in range(6, 12):
    b.set(x, 2, 25, random.choice(["spruce_slab|type=bottom", "candle|candles=3,lit=true", "flower_pot"]))
for x in (6, 8, 10):
    b.set(x, 1, 23, "spruce_stairs|facing=north")
for a in (35, 55, 125, 145):
    c, s = math.cos(math.radians(-a)), math.sin(math.radians(-a))
    b.set(round(c * 21), 1, round(s * 21), "campfire|lit=true")
    for q in (-2, 2):
        b.set(round(c * 21) + q, 1, round(s * 21), "spruce_stairs|facing=" + ("west" if q < 0 else "east"))
        b.set(round(c * 21), 1, round(s * 21) + q, "spruce_stairs|facing=" + ("north" if q < 0 else "south"))
    b.fill(ellipsoid((c * 27, 0, s * 27), (2.4, 1.6, 2.4)), "moss_block", only="empty")
    b.tree(round(c * 27), 1, round(s * 27), 7, "cherry", seed=a)
for i in range(40):
    a, y = random.uniform(0, 6.28), random.randint(8, 17)
    x, z = math.cos(a) * 30.4, math.sin(a) * 30.4
    for k in range(random.randint(1, 4)):
        q = (round(x), y - k, round(z))
        if not b.solid(*q):
            b.set(*q, "hanging_roots" if k == 0 else "cave_vines_plant|berries=" + random.choice(["true", "false"]))
# the range: a tunnel north, 46 long
b.box(-7, -3, -80, 7, 9, -29, "deepslate")
b.box(-6, 0, -79, 6, 7, -29, {"stone_bricks": 3, "tuff_bricks": 2, "polished_andesite": 1})
b.carve(box(-5, 1, -78, 5, 6, -29))
b.box(-5, 0, -78, 5, 0, -29, {"smooth_stone": 3, "polished_andesite": 2})
b.carve(box(-4, 1, -33, 4, 5, -27))
b.box(-5, 0, -36, 5, 0, -36, "yellow_concrete")
b.box(-5, 1, -36, 5, 1, -36, "polished_deepslate_slab|type=top")
b.carve(box(-5, 1, -36, -4, 1, -36))
for z in range(-76, -33, 7):
    b.box(-5, 6, z, 5, 6, z, "polished_deepslate")
    b.set(0, 6, z, "waxed_copper_bulb|lit=true")
    for x in (-5, 5):
        b.box(x, 1, z, x, 6, z, "polished_deepslate")
b.box(-5, 1, -78, 5, 5, -77, {"coarse_dirt": 2, "packed_mud": 2, "gravel": 1})
