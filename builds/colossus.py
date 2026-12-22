# The Kneeling One: a war machine as tall as a church, switched off mid-step.
P = {"white_concrete": 4, "calcite": 3, "light_gray_concrete": 2, "diorite": 1, "bone_block": 1}
R = union
# the leg it kneels on, the leg it stands on
b.fill(capsule((-7, 3, 9), (-6, 4, -6), 3.1, 3.6), P)
b.fill(capsule((-6, 4, -6), (-5, 17, -3), 3.6, 4), P)
b.fill(capsule((8, 2, 2), (7.5, 13, 4), 3, 3.4), P)
b.fill(capsule((7.5, 14, 4), (5, 18, -4), 3.6, 4), P)
b.box(4, 0, -2, 12, 2, 8, DARK)
b.box(-10, 0, 7, -4, 2, 13, DARK)
for c, r in (((-6, 4.5, -7), 3.9), ((7.5, 13.5, 5), 3.9), ((-5, 17, -3), 3.4), ((5, 17.5, -4), 3.4)):
    b.fill(torus(c, r - .6, 1.3, "x"), DARK)
# hips, belly, chest
b.fill(R(ellipsoid((0, 19, -3), (8, 4, 5)), blend=0), DARK)
b.fill(capsule((0, 20, -3), (0, 27, -1), 4.2, 5), DARK)
b.fill(R(ellipsoid((0, 32, 1), (11.5, 7.5, 7.5)), ellipsoid((0, 36, 0), (12, 4.4, 6.5)), blend=2), P)
b.fill(box(-9, 27, 6, 9, 29, 9) & ellipsoid((0, 32, 1), (12.5, 8.6, 8.6)), {"orange_concrete": 2, "orange_terracotta": 2})
b.carve(cylinder(0, 0, 0, 5, 3.4).rotate("x", 90, (0, 0, 0)).move(0, 32, 5))
b.fill(sphere((0, 32, 5), 2.4), {"waxed_exposed_copper": 2, "tinted_glass": 3})
b.fill(torus((0, 32, 8), 3.6, .8, "z"), DARK)
# shoulders, one arm on the ground, the other gone at the elbow
for s in (-1, 1):
    b.fill(ellipsoid((s * 14, 36.5, 0), (5, 5, 5)), P)
    b.fill(box(s * 14 - 5, 38, -2, s * 14 + 5, 39, 2) & ellipsoid((s * 14, 36.5, 0), (5.6, 5.6, 5.6)), "orange_concrete")
b.fill(capsule((-15, 33, 1), (-17, 21, 8), 2.8, 3.2), P)
b.fill(sphere((-17, 20, 8.5), 3), DARK)
b.fill(capsule((-17, 19, 9), (-15, 5, 14), 2.8, 3.6), P)
b.fill(R(ellipsoid((-15, 2.6, 15), (4, 3, 4)), blend=0), DARK)
for i in range(4):
    b.fill(capsule((-18 + i * 2, 2, 17), (-19 + i * 2.3, 0, 21), .9, .8), DARK)
b.fill(capsule((15, 33, 1), (18, 24, 5), 2.8, 2.4), P)
for i in range(6):
    b.fill(capsule((18, 24, 5), (18 + random.uniform(-1.5, 2.5), 20 - i % 3 * 1.6, 5 + random.uniform(-1, 3)), .5, .4), {"waxed_copper_block": 1, "red_concrete": 1, "black_concrete": 2})
b.fill(capsule((16, 2, 13), (24, 1.6, 19), 2.6, 3), P)
# the head, bowed
b.fill(capsule((0, 40, 0), (0, 43, 3), 2.4, 2.4), DARK)
b.fill(R(ellipsoid((0, 45, 5), (4.6, 4.4, 5)), box(-3, 41, 6, 3, 43, 10, round=1), blend=1.2), P)
b.fill(box(-3, 45, 8, 3, 46, 11) & ellipsoid((0, 45, 5), (5, 4.8, 5.4)), "black_concrete")
b.set(-1, 45, 10, "redstone_lamp|lit=false")
b.fill(capsule((3, 48, 3), (5, 55, 0), .6, .4), DARK)
b.fill(capsule((-3, 48, 3), (-4, 51, 1), .6, .4), DARK)
b.erase(sphere((9, 35, 7), 4).rough(1.4, 2.6, seed=2))
b.paint(box(-30, 0, -30, 30, 60, 30), {**P, "moss_block": 1, "mossy_cobblestone": 1, "terracotta": 1}, faces="top")
b.scatter({"moss_carpet": 3, "short_grass": 1}, .16, faces="top")
# what people left at its feet
rubble(2, 11, 5, 2)
rubble(-20, -10, 4, 2.4)
rubble(18, -8, 4, 2)
for i in range(9):
    a = math.radians(20 + i * 17)
    b.set(round(math.cos(a) * 19), 1, round(math.sin(a) * 19), random.choice(["candle|lit=true,candles=3", "candle|lit=true,candles=4", "red_candle|lit=true,candles=2", "flower_pot"]))
b.box(-3, 0, 16, 3, 0, 22, "polished_andesite")
b.set(0, 1, 18, "yellow_shulker_box")
b.set(-9, 1, -14, "gray_shulker_box")
b.set(12, 1, -12, "barrel|facing=up")
b.set(0, 1, -11, "barrel|facing=up")
b.set(1, 1, -11, "barrel|facing=up")
crates(20, 6)
