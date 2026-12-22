# A village the road went through. Roofs are in, gardens have won.
def cottage(x, z, w, d, turn, wall, roof, ruin):
    p = Canvas()
    p.walls(-w, 0, -d, w, 4, d, wall)
    p.box(-w, 0, -d, w, 0, d, {"spruce_planks": 3, "coarse_dirt": 1, "cobblestone": 1})
    for sx in (-w, w):
        for sz in (-d, d):
            p.box(sx, 0, sz, sx, 5, sz, "stripped_spruce_log")
    p.walls(-w, 0, -d, w, 0, d, "cobblestone")
    p.gable_roof(-w, -d, w, d, 5, roof, along="x", overhang=1, gable=max(wall, key=wall.get))
    p.carve(box(-1, 1, d, 0, 2, d))
    for i in (-w + 2, w - 2):
        p.carve(box(i, 2, d, i + 1, 3, d))
        p.carve(box(i, 2, -d, i + 1, 3, -d))
    p.box(-w + 1, 1, -d + 1, -w + 1, 5 + d, -d + 1, "bricks")
    p.set(-w + 1, 6 + d, -d + 1, "brick_wall")
    p.set(w - 1, 1, -d + 1, "barrel|facing=up")
    p.set(w - 2, 1, -d + 1, "crafting_table")
    p.set(-w + 2, 1, -d + 1, "furnace|facing=south")
    p.box(w - 1, 1, 0, w - 1, 1, 1, "spruce_slab|type=top")
    p.set(w - 1, 1, d - 1, "bookshelf")
    if ruin:                         # a corner and half the roof gone
        r = random.Random(x * 31 + z)
        hole = sphere((w * .7, 6.5, d * .4), 3.2 + r.random() * 1.8).rough(1.3, 2.5, seed=x + z)
        p.erase(hole & box(-w - 2, 3, -d - 2, w + 2, 14, d + 2))
        p.fill(ellipsoid((w * .6, 1, d * .4), (2.2, 1.1, 1.8)).rough(.6, 2, seed=x), RUBBLE, only="empty")
    b.paste(p, x, 0, z, rotate=turn, air=True)


W1 = {"white_terracotta": 4, "calcite": 2, "mud_bricks": 1, "diorite": 1}
W2 = {"stone_bricks": 3, "cobblestone": 2, "mossy_stone_bricks": 2, "mossy_cobblestone": 1}
W3 = {"mud_bricks": 4, "packed_mud": 2, "terracotta": 1}
b.fill(prism([(-24, -2), (-10, -4), (4, 2), (24, 0), (24, 4), (4, 6), (-10, 1), (-24, 2)], 0, 0), {"gravel": 3, "coarse_dirt": 2, "cobblestone": 2, "andesite": 1})
b.fill(prism([(-2, 4), (2, 4), (4, 24), (0, 24)], 0, 0), {"gravel": 3, "coarse_dirt": 2, "cobblestone": 1})
cottage(-15, -11, 5, 4, 0, W1, "dark_oak", True)
cottage(1, -13, 5, 4, 0, W2, "spruce", False)
cottage(16, -10, 4, 4, 0, W3, "dark_oak", True)
cottage(-15, 12, 5, 4, 180, W2, "dark_oak", False)
cottage(15, 14, 5, 4, 180, W1, "spruce", True)
# the well
b.fill(cylinder(-3, 6, 0, 1, 2.3) - cylinder(-3, 6, 0, 1, 1.4), "mossy_stone_bricks")
b.fill(cylinder(-3, 6, -3, 0, 1.4), "water")
for z in (4, 8):
    b.box(-3, 2, z, -3, 4, z, "spruce_fence")
b.box(-4, 5, 4, -2, 5, 8, "dark_oak_slab|type=bottom")
car(6, 3, 90, "light_blue_terracotta")
car(-20, 1, 0, "red_terracotta")
for x, z in ((9, -3), (-9, 3), (21, 6)):
    lamp(x, z, 4)
for x in range(-22, -9, 1):
    if random.random() < .7:
        b.set(x, 1, 19, "spruce_fence")
for x in range(9, 23):
    if random.random() < .6:
        b.set(x, 1, 20, "mossy_cobblestone_wall")
b.box(-20, 0, 20, -12, 0, 23, "farmland|moisture=7")
for x in range(-20, -11):
    for z in range(20, 24):
        if random.random() < .5:
            b.set(x, 1, z, "wheat|age=7")
crates(8, -13)
b.set(-9, 1, -9, "gray_shulker_box")
b.tree(8, 1, 9, 9, "oak", seed=4)
b.tree(-23, 1, -20, 8, "oak", seed=9)
