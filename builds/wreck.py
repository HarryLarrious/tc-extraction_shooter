# The Long Fall: what is left of an orbital hauler, nose down in its own trench.
b.fill(ellipsoid((0, -1, 0), (29, 3.2, 12)).rough(1.2, 5, seed=3), {"coarse_dirt": 3, "gravel": 3, "tuff": 2, "blackstone": 1})
b.carve(ellipsoid((0, 3.6, 0), (26, 4.2, 8.5)))
b.fill(ellipsoid((0, -1.4, 0), (25, 2.0, 8)).rough(.6, 4, seed=8), {"gravel": 3, "tuff": 2, "magma_block": 1, "blackstone": 2})
axis = lambda t: (-22 + 46 * t, 3.4 + 7 * t, 2.2 * math.sin(t * 3))
hull = union(*[capsule(axis(i / 9), axis((i + 1) / 9), 6.6 - abs(i / 9 - .55) * 3.2, 6.6 - abs((i + 1) / 9 - .55) * 3.2) for i in range(9)], blend=1)
b.fill(hull, HULL, smooth=False)
b.carve(hull.grow(-1.3))
inner = hull.grow(-1.3)
b.fill(where(lambda X, Y, Z: (Y < 4.2 + (X + 22) * .15 - 4) & (Y > 4.2 + (X + 22) * .15 - 5.4), (-28, -4, -9), (28, 14, 9)) & inner, DARK)
for i in range(10):                              # ribs
    c = axis(i / 9)
    r = 6.6 - abs(i / 9 - .55) * 3.2
    b.fill(torus(c, r - .4, .8, "x"), DARK)
tear = union(sphere((-4, 12, 5), 5.6), sphere((3, 13.5, -4), 5), sphere((12, 11, 8), 4.2)).rough(1.6, 3, seed=5)
b.erase(tear & hull)
b.carve(box(-8, 2, 5, -3, 5, 10) | box(8, 5, -10, 12, 8, -4))
b.fill(hull.grow(.6) & where(lambda X, Y, Z: (np.abs(X - 6) < 1.4) | (np.abs(X + 13) < .9), (-30, -5, -12), (30, 20, 12)) - inner - tear, {"orange_concrete": 3, "orange_terracotta": 1})
# engines, torn wing, tail
for y, z in ((12.5, -3.6), (12.5, 3.6), (8.6, 0)):
    b.fill(lathe(0, 0, [(1.4, 0), (2.8, 3), (3.4, 6)]).rotate("z", -82, (0, 0, 0)).move(23, y, z), DARK)
    b.fill(sphere((25.5, y + .3, z), 1.5), {"magma_block": 2, "orange_stained_glass": 1})
b.fill(prism([(2, 7), (16, 8), (14, 24), (9, 25)], 8, 9), HULL)
b.fill(prism([(4, 8), (7, 8), (11, 24), (9, 25)], 9, 10), "orange_concrete")
b.fill(prism([(-6, -8), (4, -7), (-2, -19), (-8, -17)], 0, 1).rotate("x", 18, (0, 0, -8)), HULL, only="empty")
b.fill(box(16, 13, -1, 23, 21, 0) & where(lambda X, Y, Z: Y < 13 + (X - 15) * 1.15, (10, 10, -4), (26, 24, 4)), HULL)
for p in ((-24, 9, 3), (-15, 15, 2.4), (19, -14, 3), (26, 12, 2)):
    rubble(p[0], p[1], p[2], 1.8, {"white_concrete": 2, "gray_concrete": 2, "gravel": 3, "iron_block": 1})
for i in range(16):
    a, r = random.uniform(0, 6.3), random.uniform(14, 28)
    b.set(round(math.cos(a) * r), 1, round(math.sin(a) * r * .8), random.choice(["heavy_core", "iron_trapdoor", "smooth_quartz_slab", "polished_deepslate_slab"]))
for x, y, z in ((-10, 1, 0), (-1, 3, 2), (6, 4, -1), (14, 5, 1)):
    for q in range(y - 3, y + 6):
        if b.solid(x, q, z) and not b.solid(x, q + 1, z):
            b.set(x, q + 1, z, "barrel|facing=up")
            break
for q in range(2, 12):
    if b.solid(18, q, 0) and not b.solid(18, q + 1, 0):
        b.set(18, q + 1, 0, "yellow_shulker_box")
        b.set(17, q + 1, 1, "gray_shulker_box")
        break
b.set(-19, 1, 9, "campfire|lit=false")
crates(-17, 10)
