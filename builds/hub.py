# The Cistern: a square reservoir forty metres down where the raiders live.
# y = 0 is the floor, the lift stands in the middle, the way in is south, the range north.
#
# Everything sits on one plan, measured by distance from the middle (the larger of |x|, |z|):
#   0..9 the lift's island   10 copper   11..14 water   15 copper   16..21 the walk   22..31 the bays
# Eight pillars stand on the line at 20, beside the bays' openings and never in one.
# id, title, note, middle x, z, half width x, z, sign x, y, z
COUNTERS = [
    ("lift", "The Lift", "Go up", 0, 0, 4, 4, 0, 5.2, 5.4),
    ("shop", "Tamsin's Stores", "Buy and sell", 26, 0, 4, 6, 21.4, 7.2, 0),
    ("board", "Contracts", "Work that pays", -26, 0, 4, 6, -21.4, 7.2, 0),
    ("stash", "Your Locker", "What you keep", -26, 26, 5, 4, -26, 6.6, 21.4),
    ("bench", "Workshop", "Make and tune", 26, 26, 5, 4, 26, 6.6, 21.4),
]
WALL, ROOF = 32, 13
BRICK = "tuff_bricks"
TRIM = "waxed_oxidized_cut_copper"
PILLARS = [(x, z) for x, z in ((8, 20), (-8, 20), (8, -20), (-8, -20), (20, 8), (20, -8), (-20, 8), (-20, -8))]
ring = lambda a, c, y1, y2: box(-c, y1, -c, c, y2, c) - box(-a + 1, y1, -a + 1, a - 1, y2, a - 1)

# ---------------------------------------------------------------- the hall
b.box(-WALL - 3, -5, -WALL - 3, WALL + 3, ROOF + 3, WALL + 3, "deepslate")
b.box(-24, ROOF + 1, -24, 24, ROOF + 14, 24, "deepslate")
b.box(-WALL, 1, -WALL, WALL, ROOF, WALL, BRICK)
b.carve(box(-WALL + 1, 1, -WALL + 1, WALL - 1, ROOF - 1, WALL - 1))
for i, y in enumerate((1, 2)):                       # a dark foot, a pale line, a copper one under the vault
    b.walls(-WALL, y, -WALL, WALL, y, WALL, "deepslate_bricks")
b.walls(-WALL, 3, -WALL, WALL, 3, WALL, "polished_tuff")
b.walls(-WALL, ROOF - 2, -WALL, WALL, ROOF - 2, WALL, TRIM)
for q in range(-28, 29, 8):                          # shallow piers, so no wall is flat for long
    for s in (-WALL + 1, WALL - 1):
        b.box(q, 1, s, q, ROOF - 3, s, "polished_tuff")
        b.box(s, 1, q, s, ROOF - 3, q, "polished_tuff")
for s, inward in ((-WALL + 1, 1), (WALL - 1, -1)):
    for q in range(-28, 29, 8):
        b.set(q, 7, s + inward, "waxed_copper_bulb|lit=true")
        b.set(s + inward, 7, q, "waxed_copper_bulb|lit=true")
    for q in range(-24, 25, 8):
        if abs(q) == 8 or abs(q) == 16:
            c = "orange" if abs(q) == 8 else "cyan"
            b.set(q, 9, s, f"{c}_wall_banner|facing=" + ("south" if inward > 0 else "north"))
            b.set(s, 9, q, f"{c}_wall_banner|facing=" + ("east" if inward > 0 else "west"))
for y in (10,):
    b.walls(-WALL + 1, y, -WALL + 1, WALL - 1, y, WALL - 1, "waxed_cut_copper")
# floor: pale flags in a wide grid
b.box(-WALL + 1, 0, -WALL + 1, WALL - 1, 0, WALL - 1, "polished_tuff")
for q in range(-28, 29, 8):
    b.box(q, 0, -WALL + 1, q, 0, WALL - 1, "tuff_bricks")
    b.box(-WALL + 1, 0, q, WALL - 1, 0, q, "tuff_bricks")
b.fill(ring(21, 21, 0, 0), "polished_deepslate")
b.fill(ring(16, 16, 0, 0), "polished_deepslate")
# the vault over the middle: square rings stepping in, ribs on the pillar lines
for y in range(ROOF, ROOF + 11):
    r = 20.5 * math.sqrt(max(0, 1 - ((y - ROOF) / 11.2) ** 2))
    b.carve(box(-int(r), y, -int(r), int(r), y, int(r)))
for y in range(ROOF, ROOF + 12):
    r = int(20.5 * math.sqrt(max(0, 1 - ((y - ROOF) / 11.2) ** 2)))
    if y > ROOF:
        r0 = int(20.5 * math.sqrt(max(0, 1 - ((y - ROOF - 1) / 11.2) ** 2)))
        shell = box(-r0 - 1, y, -r0 - 1, r0 + 1, y, r0 + 1) - box(-r, y, -r, r, y, r)
        b.fill(shell, "tuff_bricks" if (y - ROOF) % 4 else TRIM)
        for p in (-8, 8):
            b.fill(shell & (box(p - 1, y, -40, p + 1, y, 40) | box(-40, y, p - 1, 40, y, p + 1)), "polished_tuff")
b.fill(ring(21, 21, ROOF - 1, ROOF), "polished_tuff")
b.fill(box(-31, ROOF, -31, 31, ROOF, 31) - box(-21, ROOF, -21, 21, ROOF, 21), "tuff_bricks")

# ---------------------------------------------------------------- the moat: exact squares, so its edge is exact
b.fill(ring(10, 15, -3, 0), TRIM)
b.fill(ring(11, 14, -3, -3), "prismarine_bricks")
b.carve(ring(11, 14, -2, 0))
b.fill(ring(11, 14, -2, 0), "water")
b.box(-9, -3, -9, 9, 0, 9, "polished_tuff")
for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):         # causeways, solid to the bed
    x1, x2, z1, z2 = (11, 14, -2, 2) if d == (1, 0) else (-14, -11, -2, 2) if d == (-1, 0) else (-2, 2, 11, 14) if d == (0, 1) else (-2, 2, -14, -11)
    b.box(x1, -3, z1, x2, 0, z2, TRIM)
    for q in range(10, 16):
        for s in (-2, 2):
            b.set(d[0] * q if d[0] else s, 1, s if d[0] else d[1] * q, "polished_deepslate_wall" if q in (10, 15) else "iron_bars")
    for s in (-2, 2):
        for q in (10, 15):
            b.set(d[0] * q if d[0] else s, 2, s if d[0] else d[1] * q, "lantern")
for x, z in ((12, 12), (-13, 12), (12, -13), (-12, -12), (13, 7), (-12, -6), (6, -13), (-7, 13)):
    b.set(x, 1, z, "lily_pad")
    b.set(x, -3, z, "sea_lantern")


# ---------------------------------------------------------------- the lift
def lift():
    p = Canvas()
    p.box(-5, 0, -5, 5, 0, 5, "polished_deepslate")
    for i in range(-5, 6):
        for q in ((i, -5), (i, 5), (-5, i), (5, i)):
            p.set(q[0], 0, q[1], "yellow_concrete" if (q[0] + q[1]) % 2 else "black_concrete")
    p.box(-3, 0, -3, 3, 0, 3, "waxed_copper_grate")
    p.walls(-3, 0, -3, 3, 0, 3, "iron_block")
    top = ROOF + 9
    for x in (-4, 4):
        for z in (-4, 4):
            p.box(x, 1, z, x, top, z, "polished_deepslate")
            p.set(x, 1, z, "chiseled_deepslate")
            for y in (5, 11, 17):
                p.set(x, y, z, "waxed_copper_bulb|lit=true")
    for y in (6, 12, 18):                             # landings, braced
        p.walls(-4, y, -4, 4, y, 4, "waxed_cut_copper")
        for i in range(-2, 3):
            for s in (-4, 4):
                p.set(i, y - 1 + abs(i) // 2 * 0, s, "waxed_copper_trapdoor|half=top,open=false,facing=" + ("north" if s > 0 else "south"))
                p.set(s, y - 1, i, "waxed_copper_trapdoor|half=top,open=false,facing=" + ("west" if s > 0 else "east"))
    for z in range(-3, 4):                            # a rail on the sides you don't board from
        p.set(-4, 1, z, "waxed_copper_bars")
        p.set(4, 1, z, "waxed_copper_bars")
    for x in (-3, 3):
        p.set(x, 1, -4, "waxed_copper_bars")
        p.set(x, 1, 4, "waxed_copper_bars")
    p.box(-1, top - 1, -1, 1, top, 1, "iron_block")   # the winch and its cables
    p.box(-4, top, 0, 4, top, 0, "polished_deepslate")
    for x in (-2, 2):
        p.box(x, 13, 0, x, top - 1, 0, "iron_chain")
    p.box(-2, 12, 0, 2, 12, 0, "iron_block")
    # the control post, clear of the way in
    p.set(6, 1, 6, "polished_deepslate_wall")
    p.set(6, 2, 6, "waxed_copper_bulb|lit=true")
    p.set(-6, 1, 6, "polished_deepslate_wall")
    p.set(-6, 2, 6, "waxed_copper_bulb|lit=true")
    return p


# ---------------------------------------------------------------- the bays. Drawn facing north (front at z = 0, back at z = 9), then turned.
def stores():
    p = Canvas()
    p.box(-6, 0, 0, 6, 0, 9, "spruce_planks")
    p.box(-6, 0, 0, 6, 0, 0, "stripped_dark_oak_log|axis=x")
    p.box(-6, 1, 9, 6, 6, 9, "dark_oak_planks")
    for x in (-6, 6):
        p.box(x, 1, 1, x, 4, 8, "spruce_planks")
        p.box(x, 1, 1, x, 1, 8, "stripped_dark_oak_log|axis=z")
        p.box(x, 3, 3, x, 3, 6, "spruce_trapdoor|facing=" + ("east" if x < 0 else "west") + ",open=true")
        p.box(x, 1, 0, x, 4, 0, "stripped_dark_oak_log")
        p.box(x, 1, 9, x, 6, 9, "stripped_dark_oak_log")
    # counter, with a flap to get behind it
    p.box(-5, 1, 2, 3, 1, 2, "dark_oak_planks")
    for x in range(-5, 4):
        p.set(x, 1, 1, "spruce_trapdoor|facing=north,open=true,half=bottom")
    p.set(-5, 2, 2, "lantern")
    p.set(2, 2, 2, "candle|candles=3,lit=true")
    # shelves on the back wall: goods between boards
    goods = [["barrel|facing=north", "barrel|facing=north", "decorated_pot", "gray_shulker_box", "barrel|facing=north", "chiseled_bookshelf|facing=north,slot_0_occupied=true,slot_2_occupied=true,slot_5_occupied=true", "red_shulker_box", "barrel|facing=north", "decorated_pot", "barrel|facing=north", "gray_shulker_box"],
             ["decorated_pot", "green_shulker_box", "barrel|facing=north", "barrel|facing=north", "red_shulker_box", "decorated_pot", "barrel|facing=north", "gray_shulker_box", "barrel|facing=north", "green_shulker_box", "barrel|facing=north"]]
    for row, y in enumerate((1, 3)):
        for i, x in enumerate(range(-5, 6)):
            p.set(x, y, 8, goods[row][i])
            p.set(x, y + 1, 8, "spruce_slab|type=top" if y == 1 else "spruce_slab|type=bottom")
    p.set(-5, 1, 4, "barrel|facing=up")
    p.set(-5, 2, 4, "barrel|facing=up")
    p.set(-5, 1, 5, "spruce_planks")
    p.set(5, 1, 6, "smoker|facing=west,lit=true")
    # the canopy: copper in two colours, stepping down over the counter
    for z, y, half in ((1, 5, "bottom"), (0, 5, "bottom"), (-1, 4, "top")):
        for x in range(-6, 7):
            c = "waxed_cut_copper" if ((x + 6) // 2) % 2 == 0 else TRIM
            p.set(x, y, z, f"{c}_slab|type={half}")
    p.box(-6, 6, 2, 6, 6, 9, "dark_oak_slab|type=bottom")
    p.box(-6, 5, 2, 6, 5, 2, "stripped_dark_oak_log|axis=x")
    for x in (-4, 0, 4):
        p.set(x, 6, 6, "waxed_copper_bulb|lit=true")
        p.set(x, 5, 6, "iron_chain")
        p.set(x, 4, 6, "lantern|hanging=true")
    return p


def contracts():
    p = Canvas()
    p.box(-6, 0, 0, 6, 0, 9, "dark_oak_planks")
    p.box(-6, 0, 0, 6, 0, 0, "polished_deepslate")
    p.box(-3, 1, 1, 3, 1, 6, "red_carpet")
    # the wall of work: a pinboard in a frame, lit from above
    p.box(-6, 1, 9, 6, 7, 9, "deepslate_bricks")
    p.box(-5, 2, 8, 5, 6, 8, "stripped_birch_wood")
    for x in (-6, 6):
        p.box(x, 1, 8, x, 7, 8, "stripped_dark_oak_log")
    p.box(-6, 7, 8, 6, 7, 8, "stripped_dark_oak_log|axis=x")
    p.box(-5, 1, 8, 5, 1, 8, "stripped_dark_oak_log|axis=x")
    for x, y, c in ((-4, 6, "white"), (-2, 6, "light_gray"), (0, 6, "red"), (2, 6, "white"), (4, 6, "cyan"), (-3, 4, "white"), (-1, 4, "white"), (1, 4, "light_gray"), (3, 4, "white")):
        p.set(x, y, 7, f"{c}_wall_banner|facing=north")
    for x in (-4, 0, 4):
        p.set(x, 7, 7, "waxed_copper_bulb|lit=true")
    # the desk
    p.box(-2, 1, 4, 2, 1, 4, "dark_oak_planks")
    p.set(-2, 2, 4, "candle|candles=2,lit=true")
    p.set(-2, 1, 3, "dark_oak_trapdoor|facing=north,open=true")
    p.set(-1, 1, 3, "dark_oak_trapdoor|facing=north,open=true")
    p.set(0, 1, 3, "dark_oak_trapdoor|facing=north,open=true")
    p.set(1, 1, 3, "dark_oak_trapdoor|facing=north,open=true")
    p.set(2, 1, 3, "dark_oak_trapdoor|facing=north,open=true")
    p.set(0, 1, 5, "dark_oak_stairs|facing=south")
    for x in (-5, 5):                                 # files and a lamp at each side
        p.box(x, 1, 7, x, 3, 7, "chiseled_bookshelf|facing=north,slot_0_occupied=true,slot_1_occupied=true,slot_3_occupied=true,slot_4_occupied=true")
        p.set(x, 1, 1, "polished_deepslate_wall")
        p.set(x, 2, 1, "polished_deepslate_wall")
        p.set(x, 3, 1, "lantern")
        p.set(x, 1, 4, "cartography_table" if x < 0 else "bookshelf")
    return p


def lockers():
    p = Canvas()
    p.box(-5, 0, 0, 5, 0, 8, "polished_deepslate")
    p.box(-5, 0, 2, 5, 0, 6, "smooth_stone")
    p.box(-5, 1, 8, 5, 6, 8, "deepslate_bricks")
    p.box(-5, 6, 6, 5, 6, 8, "polished_deepslate")
    for x in range(-5, 6):                            # steel doors, two high, between posts
        if x % 2:
            p.box(x, 1, 7, x, 5, 7, "polished_deepslate")
        else:
            p.box(x, 1, 7, x, 5, 7, "gray_concrete")
            p.door(x, 1, 6, "south", "iron")
            p.set(x, 3, 6, "iron_trapdoor|facing=north,open=true,half=bottom")
            p.set(x, 4, 6, "iron_trapdoor|facing=north,open=true,half=top")
            p.set(x, 5, 6, "waxed_copper_bulb|lit=true" if x % 4 == 0 else "gray_concrete")
    for x in range(-5, 6, 2):
        p.box(x, 1, 6, x, 5, 6, "polished_deepslate_wall")
    p.box(-3, 1, 3, 3, 1, 3, "spruce_slab|type=top")   # a bench to sit and pack on
    for x in (-3, 3):
        p.set(x, 1, 3, "stripped_spruce_wood")
    p.set(2, 2, 3, "lantern")
    for x in (-5, 5):
        p.set(x, 1, 1, "barrel|facing=up")
    return p


def workshop():
    p = Canvas()
    p.box(-5, 0, 0, 5, 0, 8, "bricks")
    p.box(-5, 0, 0, 5, 0, 0, "polished_deepslate")
    p.box(-5, 1, 8, 5, 6, 8, "bricks")
    p.box(-5, 6, 6, 5, 6, 8, "waxed_weathered_cut_copper")
    # the forge: a brick hearth with a hood and a flue
    p.box(-5, 1, 6, -2, 4, 7, "bricks")
    p.set(-4, 1, 6, "blast_furnace|facing=north,lit=true")
    p.set(-3, 1, 6, "blast_furnace|facing=north,lit=true")
    p.box(-4, 2, 6, -3, 3, 6, "air")
    p.box(-4, 2, 7, -3, 2, 7, "magma_block")
    p.box(-5, 4, 5, -2, 4, 5, "brick_slab|type=top")
    p.box(-4, 5, 7, -3, 9, 7, "waxed_copper_block")
    # the bench: a long steel top, tools on the wall over it
    p.box(0, 1, 7, 5, 1, 7, "smithing_table")
    p.box(0, 1, 6, 5, 1, 6, "smooth_stone")
    p.box(0, 2, 7, 5, 2, 7, "smooth_stone")
    p.box(0, 3, 7, 5, 4, 7, "spruce_trapdoor|facing=north,open=true")
    for x, k in ((0, "tripwire_hook|facing=north"), (2, "tripwire_hook|facing=north"), (4, "tripwire_hook|facing=north")):
        p.set(x, 5, 7, k)
    p.set(5, 2, 6, "lantern")
    p.set(1, 2, 6, "flower_pot")
    p.set(-5, 1, 2, "anvil|facing=north")
    p.set(-5, 1, 4, "grindstone|face=floor,facing=north")
    # half a machine on the stand
    p.box(2, 1, 2, 4, 1, 2, "polished_blackstone_slab|type=top")
    p.box(2, 2, 2, 4, 2, 2, "gray_concrete")
    p.set(3, 3, 2, "polished_blackstone_slab|type=bottom")
    p.set(2, 2, 1, "redstone_lamp|lit=true")
    for x in (1, 5):
        p.set(x, 2, 2, "lightning_rod|facing=" + ("west" if x == 1 else "east"))
        p.set(x, 1, 2, "polished_blackstone_wall")
    p.set(-5, 1, 1, "barrel|facing=up")
    p.box(5, 1, 3, 5, 3, 4, "waxed_copper_block")
    p.set(5, 4, 3, "waxed_copper_bulb|lit=true")
    p.set(5, 4, 4, "waxed_copper_bulb|lit=true")
    return p


def canteen():
    p = Canvas()
    p.box(-5, 0, 0, 5, 0, 8, "spruce_planks")
    p.box(-5, 0, 0, 5, 0, 0, "polished_deepslate")
    p.box(-5, 1, 8, 5, 5, 8, "stripped_spruce_log|axis=x")
    p.box(-5, 6, 7, 5, 6, 8, "dark_oak_slab|type=bottom")
    for x in range(-5, 6, 2):                          # kegs
        for y in (1, 3):
            p.set(x, y, 7, "barrel|facing=north")
            p.set(x, y + 1, 7, "dark_oak_slab|type=top")
        if x < 5:
            p.set(x + 1, 1, 7, "barrel|facing=up")
            p.set(x + 1, 3, 7, "decorated_pot")
            p.set(x + 1, 2, 7, "dark_oak_slab|type=top")
    p.box(-4, 1, 5, 4, 1, 5, "stripped_dark_oak_wood")
    for x in (-3, -1, 1, 3):
        p.set(x, 1, 3, "spruce_stairs|facing=north")
    p.set(4, 2, 5, "lantern")
    p.set(-4, 2, 5, "candle|candles=3,lit=true")
    p.set(0, 2, 5, "cake")
    for x in (-3, 3):
        p.set(x, 5, 5, "lantern|hanging=true")
    p.set(0, 5, 5, "lantern|hanging=true")
    p.box(-5, 6, 5, 5, 6, 5, "stripped_dark_oak_log|axis=x")
    p.box(-5, 6, 6, 5, 6, 6, "dark_oak_slab|type=bottom")
    for x in (-5, 5):
        p.box(x, 1, 5, x, 5, 5, "stripped_dark_oak_log")
    return p


def garden():
    p = Canvas()
    p.box(-5, 0, 0, 5, 0, 8, "mud_bricks")
    p.box(-5, 1, 4, 5, 1, 8, "mud_bricks")
    p.box(-4, 1, 5, 4, 1, 7, "moss_block")
    p.box(-4, 0, 5, 4, 0, 7, "rooted_dirt")
    for x in range(-4, 5):
        for z in (5, 6, 7):
            q = random.random()
            if q < .55:
                p.set(x, 2, z, "fern" if q < .3 else "azalea" if q < .36 else "short_grass" if q < .46 else "allium")
    for x, k in ((-3, "flowering_azalea"), (3, "flowering_azalea")):
        p.set(x, 2, 6, k)
    # one small tree in the middle of the bed, three clear of every wall
    p.box(0, 2, 6, 0, 5, 6, "cherry_log")
    p.fill(ellipsoid((0, 6.4, 6), (2.6, 1.7, 2.1)), "cherry_leaves|persistent=true", only="empty")
    p.box(-2, 1, 1, 2, 1, 1, "spruce_slab|type=top")
    for x in (-2, 2):
        p.set(x, 1, 1, "stripped_spruce_wood")
    for x in (-5, 5):
        p.set(x, 2, 4, "lantern")
    return p


def arrivals():
    p = Canvas()
    p.box(-6, 0, 0, 6, 0, 9, "smooth_stone")
    p.box(-1, 0, 0, 1, 0, 9, "polished_deepslate")
    # the door they came in by, shut for good
    p.box(-5, 1, 9, 5, 8, 9, "polished_deepslate")
    p.box(-4, 1, 8, 4, 7, 8, "iron_block")
    for x in range(-4, 5):
        p.set(x, 1, 8, "yellow_concrete" if x % 2 else "black_concrete")
        p.set(x, 7, 8, "yellow_concrete" if x % 2 else "black_concrete")
    p.box(0, 2, 8, 0, 6, 8, "polished_deepslate")
    p.box(-4, 4, 8, 4, 4, 8, "gray_concrete")
    for x in (-5, 5):
        p.box(x, 1, 8, x, 8, 8, "deepslate_bricks")
        p.set(x, 5, 7, "waxed_copper_bulb|lit=true")
        p.box(x, 1, 2, x, 1, 5, "spruce_slab|type=top")
        for z in (2, 5):
            p.set(x, 1, z, "stripped_spruce_wood")
    return p


def rangegate():
    p = Canvas()
    p.box(-6, 0, 0, 6, 0, 9, "smooth_stone")
    p.box(-4, 0, 0, 4, 0, 0, "red_concrete")
    p.box(-6, 1, 8, 6, 7, 9, "deepslate_bricks")
    p.carve(box(-4, 1, 8, 4, 5, 9))
    for x in (-5, 5):
        p.box(x, 1, 7, x, 6, 7, "polished_deepslate")
        p.set(x, 4, 7, "waxed_copper_bulb|lit=true")
        p.set(x, 1, 3, "gray_shulker_box")
        p.set(x, 1, 4, "gray_shulker_box")
        p.set(x, 2, 3, "gray_shulker_box")
    p.box(-5, 6, 7, 5, 6, 7, "polished_deepslate")
    for x in (-3, 0, 3):
        p.set(x, 6, 6, "redstone_lamp|lit=true")
    return p


b.paste(lift(), 0, 0, 0)
b.paste(stores(), 22, 0, 0, rotate=270)
b.paste(contracts(), -22, 0, 0, rotate=90)
b.paste(arrivals(), 0, 0, 22)
b.paste(rangegate(), 0, 0, -22, rotate=180)
b.paste(workshop(), 26, 0, 22)
b.paste(lockers(), -26, 0, 22)
b.paste(canteen(), 26, 0, -22, rotate=180)
b.paste(garden(), -26, 0, -22, rotate=180)
# stores of the place itself, stacked in the four far corners
for sx in (-1, 1):
    for sz in (-1, 1):
        for dx, dz, h in ((31, 20, 2), (31, 19, 3), (30, 19, 1), (20, 31, 2), (19, 31, 1), (19, 30, 1)):
            for y in range(1, h + 1):
                b.set(sx * dx, y, sz * dz, "barrel|facing=" + ("up" if y == h else "north" if sz > 0 else "south") if (dx + dz + y) % 2 else "spruce_planks")

# ---------------------------------------------------------------- the range: a tunnel north, 46 long
b.box(-7, -3, -80, 7, 9, -33, "deepslate")
b.box(-6, 0, -79, 6, 7, -33, BRICK)
b.carve(box(-5, 1, -78, 5, 6, -33))
b.carve(box(-4, 1, -34, 4, 5, -30))
b.box(-5, 0, -78, 5, 0, -33, "smooth_stone")
b.box(-5, 0, -36, 5, 0, -36, "yellow_concrete")
b.box(-5, 1, -36, 5, 1, -36, "polished_deepslate_slab|type=top")
b.carve(box(-1, 1, -36, 1, 1, -36))
for z in range(-76, -36, 8):
    b.box(-5, 6, z, 5, 6, z, "polished_deepslate")
    b.set(0, 6, z, "waxed_copper_bulb|lit=true")
    for x in (-5, 5):
        b.box(x, 1, z, x, 6, z, "polished_deepslate")
b.box(-5, 1, -78, 5, 6, -77, "packed_mud")

# ---------------------------------------------------------------- pillars last, and only where nothing stands
hits = []
for x, z in PILLARS:
    for px in range(x - 1, x + 2):
        for pz in range(z - 1, z + 2):
            for y in range(1, ROOF - 1):
                if b.solid(px, y, pz):
                    hits.append((px, y, pz, b.get(px, y, pz)))
    b.box(x - 1, 1, z - 1, x + 1, 1, z + 1, "polished_deepslate")
    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        b.box(x + dx, 2, z + dz, x + dx, ROOF - 3, z + dz, "polished_tuff")
    b.box(x - 1, ROOF - 2, z - 1, x + 1, ROOF - 2, z + 1, TRIM)
    b.box(x - 1, ROOF - 1, z - 1, x + 1, ROOF - 1, z + 1, "polished_tuff")
    ix, iz = (0, -int(math.copysign(2, z))) if abs(z) == 20 else (-int(math.copysign(2, x)), 0)
    b.set(x + ix, 5, z + iz, "waxed_copper_bulb|lit=true")
print("pillars hit", len(hits), hits[:4])
# lights over the bays
for x, z in ((26, 26), (-26, 26), (26, -26), (-26, -26), (0, 26), (0, -26), (26, 0), (-26, 0)):
    b.set(x, ROOF - 1, z, "iron_chain")
    b.set(x, ROOF - 2, z, "iron_chain")
    b.set(x, ROOF - 3, z, "lantern|hanging=true")
# the moat's promise: beside water there is water or copper, and over it nothing but air and lilies
bad = []
for x in range(-16, 17):
    for z in range(-16, 17):
        for y in (-2, -1, 0):
            if "water" in (b.get(x, y, z) or ""):
                for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                    n = b.get(q[0], y, q[1]) or "void"
                    if "water" not in n and "copper" not in n:
                        bad.append((q[0], y, q[1], n))
                over = b.get(x, y + 1, z) or "air"
                if y == 0 and over not in ("air", "lily_pad") or y < 0 and "water" not in over:
                    bad.append((x, y + 1, z, over))
print("moat faults", len(bad), bad[:4])
if hits or bad:
    raise SystemExit("the hub doesn't fit together")
