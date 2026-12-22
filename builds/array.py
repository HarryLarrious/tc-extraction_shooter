# Listening Hill: a radio dish tipped at a sky that stopped answering.
b.fill(cylinder(-5, -4, -2, 0, 14), CONC)
b.fill(cylinder(-5, -4, 1, 15, 5, 3.6), CONC)
b.paint(cylinder(-5, -4, 1, 4, 6, 6), CONCD, faces="sides")
b.carve(cylinder(-5, -4, 1, 14, 3.6, 2.4))
for y in (6, 11):
    b.fill(cylinder(-5, -4, y, y, 5.8 - y * .08) - cylinder(-5, -4, y, y, 3.4), "waxed_oxidized_cut_copper")
b.carve(box(-6, 1, -1, -4, 3, 3))
for i in range(28):                              # stairs winding up inside
    a = i * .52
    x, z = round(-5 + math.cos(a) * 2.6), round(-4 + math.sin(a) * 2.6)
    b.set(x, 1 + i // 2, z, "smooth_stone_slab|type=" + ("bottom" if i % 2 == 0 else "top"))
b.fill(cylinder(-5, -4, 16, 18, 4.4), DARK)
b.fill(box(-9, 18, -6, -1, 23, -2) - box(-8, 18, -6, -2, 23, -2), DARK)
# the dish, tipped over to the south east
def tip(s):
    return s.rotate("x", 38, (0, 0, 0)).rotate("z", -14, (0, 0, 0)).move(-5, 24, -4)
R = 26
bowl = (sphere((0, R, 0), R) - sphere((0, R, 0), R - 1.35)) & cylinder(0, 0, -1, 7.6, 18.5)
b.fill(tip(bowl), {"white_concrete": 5, "calcite": 2, "light_gray_concrete": 2, "smooth_quartz": 1})
b.fill(tip((sphere((0, R, 0), R) - sphere((0, R, 0), R - 1.6)) & (cylinder(0, 0, 6.2, 7.8, 19) - cylinder(0, 0, 5, 9, 17.3))), "waxed_oxidized_cut_copper")
for a in range(0, 360, 60):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    b.fill(tip(capsule((c * 3, 0, s * 3), (c * 15, 3.8, s * 15), .7, .7).move(0, -1.2, 0)), DARK, only="empty")
for a in (30, 150, 270):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    b.fill(tip(capsule((c * 14, 4.4, s * 14), (0, 17, 0), .5, .5)), "iron_block", only="empty")
b.fill(tip(cylinder(0, 0, 15.5, 19, 1.6)), "red_concrete")
b.erase(tip(sphere((13, 6, 8), 4).rough(1.2, 2.5, seed=6)))
# the control block, a mast, a fence
b.walls(9, 1, 4, 23, 5, 16, CONC)
b.box(9, 0, 4, 23, 0, 16, "smooth_stone")
b.box(8, 6, 3, 24, 6, 17, DARK)
b.box(10, 7, 6, 14, 8, 9, "light_gray_concrete")
b.carve(box(9, 1, 9, 9, 3, 10) | box(12, 2, 4, 20, 3, 4) | box(12, 2, 16, 20, 3, 16))
b.box(12, 2, 4, 20, 3, 4, "gray_stained_glass_pane")
for x in range(12, 21, 2):
    b.set(x, 1, 6, "polished_deepslate")
    b.set(x, 2, 6, random.choice(["observer|facing=south", "waxed_copper_bulb|lit=true", "redstone_lamp|lit=false", "note_block"]))
b.box(15, 1, 10, 17, 1, 11, "spruce_slab|type=top")
b.set(22, 1, 15, "gray_shulker_box")
b.set(21, 1, 15, "barrel|facing=up")
b.set(22, 1, 5, "yellow_shulker_box")
b.set(-5, 15, -4, "smooth_stone")
b.set(-4, 1, -5, "barrel|facing=up")
for y in range(1, 27):
    for x, z in ((18, -16), (20, -16), (18, -14), (20, -14)):
        b.set(x, y, z, "iron_bars" if y % 4 else "red_concrete" if y % 8 else "white_concrete")
b.set(19, 27, -15, "sea_lantern")
b.set(19, 28, -15, "lightning_rod")
for i in range(-24, 25):
    for q in ((i, -24), (i, 24), (-24, i), (24, i)):
        if random.random() < .68 and abs(i) > 3:
            b.set(q[0], 1, q[1], "iron_bars")
            if random.random() < .7:
                b.set(q[0], 2, q[1], "iron_bars")
car(3, 16, 0, "white_terracotta")
crates(-14, 12)
lamp(6, 9)
lamp(-16, 4)
