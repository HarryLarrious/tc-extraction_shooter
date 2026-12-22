# Two concrete housing blocks, one of them leaning on its own rubble. Every floor can be walked.
def block(x, z, w, d, floors, seed, bite):
    r = random.Random(seed)
    p = Canvas()
    H = floors * 5
    p.box(-w, 0, -d, w, H, d, CONC)
    for f in range(floors):
        y = f * 5
        p.carve(box(-w + 1, y + 1, -d + 1, w - 1, y + 4, d - 1))
        p.box(-w + 1, y, -d + 1, w - 1, y, d - 1, {"smooth_stone": 4, "andesite": 2, "gray_concrete": 1, "cracked_stone_bricks": 1})
        for i in range(-w + 2, w - 1, 4):                 # windows, some still glazed, balconies under them
            for side in (-d, d):
                p.carve(box(i, y + 2, side, i + 1, y + 3, side))
                if r.random() < .3:
                    p.box(i, y + 2, side, i + 1, y + 3, side, "gray_stained_glass_pane")
                if f and r.random() < .55:
                    s = 1 if side > 0 else -1
                    p.box(i - 1, y, side + s, i + 2, y, side + s * 2, "smooth_stone_slab|type=top")
                    p.box(i - 1, y + 1, side + s * 2, i + 2, y + 1, side + s * 2, "iron_bars")
        p.box(-1, y + 1, -d + 1, -1, y + 4, d - 5, CONCD)      # an inner wall with a gap
        p.carve(box(-1, y + 1, -1, -1, y + 2, 0))
        # stairs up in the south east corner, flights turning about a wall
        if f < floors - 1:
            for i in range(5):
                xx = w - 6 + i
                p.set(xx, y + 1 + i, d - 1, "stone_brick_stairs|facing=east")
                if i:
                    p.box(xx, y + 1, d - 1, xx, y + i, d - 1, "stone_bricks")
        if f:
            p.carve(box(w - 6, y, d - 1, w - 2, y, d - 1))
        if r.random() < .8:
            p.set(-w + 1, y + 1, r.randint(-d + 2, d - 3), "barrel|facing=up")
        if r.random() < .5:
            p.set(w - 2, y + 1, -d + 1, "barrel|facing=up")
        if f == floors - 1:
            p.set(-w + 2, y + 1, -d + 1, "gray_shulker_box")
        for _ in range(3):
            p.set(r.randint(-w + 2, w - 3), y + 1, r.randint(-d + 2, d - 4), r.choice(["cobblestone_slab|type=bottom", "gravel", "spruce_trapdoor|half=bottom", "flower_pot"]))
    p.walls(-w, H + 1, -d, w, H + 1, d, "smooth_stone_slab|type=bottom")
    p.box(-w + 2, H + 1, -2, -w + 4, H + 3, 0, "gray_concrete")
    p.box(w - 3, H + 1, -d + 2, w - 3, H + 7, -d + 2, "lightning_rod")
    p.paint(box(-w, 0, -d, w, 3, d), {"light_gray_concrete": 2, "gray_concrete": 2, "mossy_cobblestone": 1, "andesite": 2}, faces="sides")
    for bx, by, bz, br in bite:
        hole = sphere((bx, by, bz), br).rough(1.7, 3, seed=seed)
        rim = sphere((bx, by, bz), br + 1.2).rough(1.7, 3, seed=seed) - hole
        p.erase(hole)
        for (cx, cy, cz, _) in p.surface("sides", on=None, within=rim)[::7]:
            p.set(cx, cy, cz, "iron_bars")
    b.paste(p, x, 0, z)


block(-13, -8, 10, 7, 8, 5, [(9, 37, 6, 9), (-10, 22, -7, 5)])
block(14, 9, 9, 7, 5, 11, [(-8, 22, -6, 8)])
rubble(-1, -1, 7, 4, {**RUBBLE, "light_gray_concrete": 4})
rubble(4, -3, 4, 2.4)
rubble(-22, 4, 3, 2)
b.fill(box(-3, 0, -4, 9, 1, 2).rotate("z", 24, (0, 0, 0)).move(-3, 3, 0), CONC, only="empty")
# a playground between them
b.box(-14, 0, 6, -4, 0, 16, {"red_concrete_powder": 2, "coarse_dirt": 3, "sand": 2})
for x in (-12, -7):
    b.box(x, 1, 10, x, 4, 10, "red_nether_brick_wall")
b.box(-12, 5, 10, -7, 5, 10, "nether_brick_fence")
b.box(-10, 3, 10, -10, 4, 10, "iron_chain")
b.set(-10, 2, 10, "spruce_slab|type=bottom")
car(-1, 20, 90, "yellow_terracotta")
car(20, -9, 0, "gray_terracotta")
car(3, -16, 270, "green_terracotta")
crates(-6, 18)
crates(22, -15, rare=True)
for x, z in ((3, 14), (-20, 13), (6, -10)):
    lamp(x, z)
b.tree(-18, 1, 17, 9, "birch", seed=2)
