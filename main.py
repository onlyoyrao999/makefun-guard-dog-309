#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist - stdlib-only 1024x1024 PNG.

A wordless comedy scene: a proud, clueless guard dog boosts a smug raccoon
up to a kitchen counter so it can raid the cookie jar.
"""
import math, os, struct, sys, zlib

W = H = 1024
buf = bytearray(W * H * 3)

def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, x0), min(W, x1)
    if x1 <= x0:
        return
    row = bytes(c) * (x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        buf[base + x0*3:base + x1*3] = row

def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(int(cy-R), int(cy+R+1)):
        for x in range(int(cx-R), int(cx+R+1)):
            dx, dy = x-cx, y-cy
            u = dx*cr + dy*sr
            v = -dx*sr + dy*cr
            if (u/rx)**2 + (v/ry)**2 <= 1.0:
                px(x, y, c)

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def tri(p1, p2, p3, c):
    xs = [p1[0], p2[0], p3[0]]; ys = [p1[1], p2[1], p3[1]]
    def sign(a, b, p):
        return (p[0]-b[0])*(a[1]-b[1]) - (a[0]-b[0])*(p[1]-b[1])
    for y in range(min(ys), max(ys)+1):
        for x in range(min(xs), max(xs)+1):
            p = (x, y)
            d1, d2, d3 = sign(p1, p2, p), sign(p2, p3, p), sign(p3, p1, p)
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                px(x, y, c)

def polygon(pts, c):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys)+1):
        for x in range(min(xs), max(xs)+1):
            inside = False; j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]; xj, yj = pts[j]
                if ((yi > y) != (yj > y)) and (x < (xj-xi)*(y-yi)/(yj-yi) + xi):
                    inside = not inside
                j = i
            if inside:
                px(x, y, c)

def line(x0, y0, x1, y1, w, c):
    R = int(w/2) + 2
    dx, dy = x1-x0, y1-y0; L = dx*dx + dy*dy
    for y in range(min(y0, y1)-R, max(y0, y1)+R+1):
        for x in range(min(x0, x1)-R, max(x0, x1)+R+1):
            t = 0 if L == 0 else max(0, min(1, ((x-x0)*dx + (y-y0)*dy)/L))
            if math.hypot(x-(x0+t*dx), y-(y0+t*dy)) <= w/2:
                px(x, y, c)

def arc(cx, cy, r, w, c, a0, a1):
    steps = 160; prev = None
    for i in range(steps+1):
        a = a0 + (a1-a0)*i/steps
        p = (int(cx + r*math.cos(a)), int(cy + r*math.sin(a)))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p

def limb(x0, y0, x1, y1, w, c, outline):
    line(x0, y0, x1, y1, w + 14, outline)
    line(x0, y0, x1, y1, w, c)

def oellipse(cx, cy, rx, ry, c, outline, rot=0.0, ow=7):
    ellipse(cx, cy, rx + ow, ry + ow, outline, rot)
    ellipse(cx, cy, rx, ry, c, rot)

def star(cx, cy, r, c, rot=-math.pi/2):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        a = rot + i * math.pi / 5
        pts.append((int(cx + rr*math.cos(a)), int(cy + rr*math.sin(a))))
    polygon(pts, c)

def sparkle(cx, cy, r, c):
    polygon([(cx, cy-r), (cx+r//4, cy-r//4), (cx+r, cy), (cx+r//4, cy+r//4),
             (cx, cy+r), (cx-r//4, cy+r//4), (cx-r, cy), (cx-r//4, cy-r//4)], c)

def cookie(cx, cy, r, rot=0.0):
    circle(cx, cy, r + 5, (146, 92, 44))
    circle(cx, cy, r, (222, 166, 96))
    circle(cx - r//3, cy - r//3, max(4, r//5), (238, 192, 126))
    chips = [(-0.45, -0.2), (0.1, -0.5), (0.5, 0.05), (-0.15, 0.35),
             (0.35, 0.5), (-0.55, 0.45), (0.0, 0.0)]
    cr, sr = math.cos(rot), math.sin(rot)
    for fx, fy in chips:
        x = cx + (fx*cr - fy*sr) * r
        y = cy + (fx*sr + fy*cr) * r
        circle(int(x), int(y), max(4, r//6), (92, 52, 30))

# palette
INK = (52, 36, 28)
WALL = (247, 231, 199); TILE = (232, 211, 172)
FLOOR = (150, 102, 66); FLOOR_D = (122, 80, 50)
TEAL = (66, 128, 124); TEAL_D = (48, 100, 97); TEAL_L = (92, 152, 146)
WOOD = (196, 140, 84); WOOD_D = (160, 108, 60)
NIGHT = (34, 48, 92); MOON = (250, 226, 150)
DOG = (240, 178, 96); DOG_D = (206, 134, 62); DOG_CREAM = (255, 236, 198)
EAR = (150, 92, 52); PINK = (244, 130, 150); CHEEK = (250, 170, 150)
NAVY = (38, 58, 112); NAVY_D = (26, 40, 84); GOLD = (250, 196, 64)
RAC = (150, 156, 168); RAC_D = (104, 110, 124); RAC_CREAM = (238, 238, 232)
MASK = (58, 60, 72)
GLASS = (196, 228, 232); GLASS_D = (140, 190, 198)
RED = (214, 74, 64); SACK = (186, 148, 96); SACK_D = (152, 116, 70)
WHITE = (255, 255, 255)

def draw():
    # ---- room ----
    rect(0, 0, W, 838, WALL)
    for x in range(64, W, 128):                     # tile grout, subtle
        rect(x, 0, x+4, 838, TILE)
    for y in range(96, 838, 128):
        rect(0, y, W, y+4, TILE)
    rect(0, 838, W, H, FLOOR)
    rect(0, 838, W, 856, FLOOR_D)
    for y in (918, 982):
        rect(0, y, W, y+6, FLOOR_D)
    for x, y in ((220, 918), (640, 982), (920, 918), (420, 982)):
        rect(x, y-80, x+6, y, FLOOR_D)

    # window with moon (night raid)
    rect(56, 56, 316, 336, WOOD_D)
    rect(76, 76, 296, 316, NIGHT)
    circle(232, 140, 40, MOON)
    circle(214, 128, 34, NIGHT)
    for x, y, r in ((116, 116, 5), (160, 196, 4), (110, 262, 5), (262, 252, 4), (196, 286, 4)):
        sparkle(x, y, r + 5, (255, 244, 196))
    rect(178, 76, 192, 316, WOOD_D)
    rect(76, 188, 296, 202, WOOD_D)
    polygon([(56, 56), (128, 56), (104, 300), (56, 336)], RED)       # curtains
    polygon([(316, 56), (244, 56), (268, 300), (316, 336)], RED)
    rect(44, 336, 328, 356, WOOD)

    # upper cabinets, one door hanging open, shelf raided
    rect(560, 52, 996, 244, TEAL_D)
    rect(576, 68, 742, 228, TEAL)
    rect(596, 88, 722, 208, TEAL_L)
    circle(724, 150, 9, GOLD)
    rect(758, 68, 980, 228, (44, 74, 72))            # open cavity
    rect(758, 146, 980, 158, WOOD_D)                 # shelf
    # remaining jars in cavity (one tipped over)
    rect(786, 96, 830, 146, GLASS); rect(782, 86, 834, 98, RED)
    cookie(808, 122, 15)
    rect(856, 96, 904, 146, GLASS); rect(852, 86, 908, 98, GOLD)
    cookie(880, 122, 15)
    rect(792, 176, 842, 228, GLASS); rect(788, 166, 846, 178, TEAL_L)
    cookie(817, 202, 16)
    # open door swung toward viewer
    polygon([(980, 68), (1024, 96), (1024, 268), (980, 228)], TEAL)
    polygon([(990, 92), (1016, 110), (1016, 240), (990, 208)], TEAL_L)

    # hanging pans / utensils left of cabinets
    line(400, 60, 400, 108, 7, INK)
    circle(400, 152, 46, (120, 126, 138)); circle(400, 152, 34, (160, 166, 178))
    line(486, 60, 486, 116, 7, INK)
    ellipse(486, 162, 30, 48, (120, 126, 138)); ellipse(486, 162, 20, 36, (170, 176, 188))

    # ---- counter + cabinets (right) ----
    rect(452, 468, W, 838, TEAL)
    rect(452, 468, W, 492, TEAL_D)
    for x0 in (486, 700, 886):                      # drawer / door fronts
        rect(x0, 520, x0+176, 640, TEAL_L)
        rect(x0+16, 536, x0+160, 624, TEAL)
        rect(x0+58, 500, x0+118, 514, GOLD)
        rect(x0, 664, x0+176, 812, TEAL_L)
        rect(x0+16, 680, x0+160, 796, TEAL)
        circle(x0+152, 700, 9, GOLD)
    rect(408, 428, W, 472, WOOD)                     # counter slab
    rect(408, 428, W, 442, (222, 172, 112))
    rect(408, 458, W, 472, WOOD_D)
    for x in range(470, W, 130):
        rect(x, 444, x+52, 450, WOOD_D)

    # snack items on counter, far right: cereal-ish box (no letters), jam jar
    polygon([(930, 300), (1002, 300), (1002, 428), (930, 428)], RED)
    polygon([(930, 300), (1002, 300), (1002, 336), (930, 336)], (238, 150, 70))
    circle(966, 382, 30, (255, 236, 198))
    cookie(966, 382, 22)

    # rug under the dog
    ellipse(360, 946, 320, 62, (178, 84, 76))
    ellipse(360, 946, 272, 46, (206, 116, 100))
    ellipse(360, 946, 200, 32, (178, 84, 76))

    # abandoned guard flashlight + bone on the floor (post deserted)
    limb(742, 892, 814, 924, 26, (90, 96, 110), INK)
    polygon([(804, 902), (842, 920), (832, 948), (796, 936)], GOLD)
    ellipse(766, 882, 14, 10, RED, rot=0.4)
    polygon([(838, 916), (1000, 884), (1000, 952), (836, 942)], (250, 232, 160))
    # bone, untouched
    limb(884, 962, 956, 942, 24, WHITE, INK)
    for x, y in ((876, 948), (882, 976), (962, 928), (968, 956)):
        circle(x, y, 17, INK); circle(x, y, 12, WHITE)

    # loot sack overflowing, bottom left
    ellipse(150, 986, 128, 30, (110, 72, 46))
    polygon([(58, 862), (238, 862), (268, 1006), (30, 1006)], SACK)
    polygon([(58, 862), (238, 862), (252, 940), (44, 940)], SACK_D)
    oellipse(148, 866, 96, 30, (120, 84, 50), INK)
    cookie(96, 852, 34, 0.4); cookie(158, 838, 38, 1.1); cookie(212, 856, 30, 2.0)
    circle(128, 826, 17, RED); circle(122, 819, 6, WHITE)          # apple
    line(128, 810, 136, 794, 6, (90, 60, 36))
    ellipse(186, 820, 16, 24, PINK, rot=0.5)                        # candy
    tri((164, 806), (150, 790), (172, 788), PINK)
    tri((208, 834), (226, 844), (204, 850), PINK)
    arc(148, 916, 66, 10, SACK_D, math.radians(15), math.radians(165))

    # crumbs trail: counter edge -> floor -> sack
    for x, y, r in ((470, 446, 7), (520, 452, 6), (560, 444, 8), (610, 454, 6),
                    (452, 560, 7), (430, 660, 6), (470, 760, 8), (400, 858, 7),
                    (330, 902, 8), (272, 932, 6), (700, 884, 7), (790, 920, 6),
                    (880, 896, 8), (650, 946, 6)):
        circle(x, y, r, (222, 166, 96))
        circle(x + r, y + 3, max(3, r - 3), (146, 92, 44))

    # ============ DOG (center-left, standing, boosting) ============
    # wagging tail behind, with motion arcs
    arc(238, 700, 120, 46, INK, math.radians(96), math.radians(212))
    arc(238, 700, 120, 32, DOG, math.radians(96), math.radians(212))
    arc(238, 700, 120, 32, DOG_CREAM, math.radians(188), math.radians(212))
    for r in (168, 206):
        arc(238, 700, r, 9, (190, 150, 110), math.radians(150), math.radians(205))

    # hind legs + big feet planted proudly
    limb(352, 792, 322, 912, 62, DOG, INK)
    limb(478, 792, 516, 912, 62, DOG, INK)
    oellipse(306, 928, 66, 30, DOG_CREAM, INK)
    oellipse(538, 928, 66, 30, DOG_CREAM, INK)
    for cx in (306, 538):
        for dx in (-30, 0, 30):
            line(cx+dx, 910, cx+dx, 932, 6, DOG_D)

    # body, chest puffed out
    oellipse(418, 668, 152, 186, DOG, INK, rot=-0.08)
    ellipse(438, 700, 100, 140, DOG_CREAM, rot=-0.08)
    # spots
    ellipse(330, 600, 42, 58, DOG_D, rot=0.4)
    ellipse(520, 770, 34, 44, DOG_D, rot=-0.3)

    # collar + star badge (no letters)
    arc(424, 548, 104, 34, INK, math.radians(18), math.radians(162))
    arc(424, 548, 104, 22, RED, math.radians(18), math.radians(162))
    circle(452, 646, 34, INK); circle(452, 646, 28, GOLD)
    star(452, 646, 20, (255, 236, 160))

    # front legs raised high, paws flat under the raccoon like a forklift
    limb(508, 596, 606, 478, 54, DOG, INK)
    limb(540, 640, 712, 486, 54, (232, 164, 82), INK)
    # strain / effort marks near paws
    for x, y in ((566, 428), (788, 430)):
        line(x-16, y, x+16, y, 8, INK)
        line(x, y-16, x, y+16, 8, INK)

    # head
    hx, hy = 400, 404
    # floppy ears (one under the cap, one flying)
    oellipse(hx-138, hy+36, 48, 108, EAR, INK, rot=0.28)
    oellipse(hx+140, hy+20, 46, 100, EAR, INK, rot=-0.5)
    oellipse(hx, hy, 146, 134, DOG, INK)
    ellipse(hx-86, hy-72, 52, 40, DOG_D, rot=-0.5)     # head spot
    # muzzle
    oellipse(hx+34, hy+66, 88, 58, DOG_CREAM, INK)
    # nose
    oellipse(hx+78, hy+34, 34, 25, INK, INK)
    ellipse(hx+66, hy+26, 12, 8, (120, 110, 110))
    # huge proud grin + tongue lolling out
    arc(hx+30, hy+62, 62, 9, INK, math.radians(8), math.radians(150))
    oellipse(hx+52, hy+128, 30, 52, PINK, INK, rot=0.18)
    line(hx+52, hy+96, hx+58, hy+158, 6, (214, 96, 120))
    # cheeks
    ellipse(hx-92, hy+58, 30, 20, CHEEK)
    ellipse(hx+116, hy+76, 24, 16, CHEEK)
    # eyes: adoring, looking up at the raccoon
    ellipse(hx-52, hy-18, 30, 36, WHITE)
    ellipse(hx+56, hy-26, 30, 36, WHITE)
    circle(hx-38, hy-38, 15, INK); circle(hx+70, hy-46, 15, INK)
    circle(hx-33, hy-44, 5, WHITE); circle(hx+75, hy-52, 5, WHITE)
    # raised dopey eyebrows
    arc(hx-54, hy-66, 32, 9, INK, math.radians(195), math.radians(330))
    arc(hx+54, hy-74, 32, 9, INK, math.radians(200), math.radians(335))
    # proud sparkles around head
    sparkle(hx-222, hy-30, 24, GOLD)
    sparkle(hx+196, hy-150, 20, GOLD)
    sparkle(hx-170, hy+130, 18, GOLD)

    # too-big guard cap slipping down over one side
    polygon([(hx-168, hy-58), (hx-150, hy-168), (hx-40, hy-214),
             (hx+96, hy-196), (hx+150, hy-118), (hx+128, hy-66),
             (hx-20, hy-96), (hx-120, hy-84)], NAVY)
    polygon([(hx-168, hy-58), (hx-150, hy-168), (hx-96, hy-196),
             (hx-84, hy-92), (hx-120, hy-84)], NAVY_D)
    # cap outline strokes
    line(hx-168, hy-58, hx-150, hy-168, 8, INK)
    line(hx-150, hy-168, hx-40, hy-214, 8, INK)
    line(hx-40, hy-214, hx+96, hy-196, 8, INK)
    line(hx+96, hy-196, hx+150, hy-118, 8, INK)
    # brim flopping over the left eye
    oellipse(hx-134, hy-66, 96, 30, NAVY_D, INK, rot=0.32)
    ellipse(hx-134, hy-72, 84, 20, NAVY, rot=0.32)
    # gold star badge on cap
    circle(hx+8, hy-150, 30, INK); circle(hx+8, hy-150, 24, GOLD)
    star(hx+8, hy-150, 17, (255, 240, 170))

    # ============ RACCOON (boosted up, raiding the jar) ============
    rx, ry = 676, 330
    # striped tail curling down behind, over the counter edge
    arc(rx+96, ry+96, 108, 58, INK, math.radians(-38), math.radians(96))
    arc(rx+96, ry+96, 108, 44, RAC, math.radians(-38), math.radians(96))
    for a0, a1 in ((-30, -8), (14, 36), (58, 80)):
        arc(rx+96, ry+96, 108, 44, MASK, math.radians(a0), math.radians(a1))
    # dangling feet on the dog's paws
    oellipse(rx-56, ry+138, 40, 22, RAC_D, INK, rot=-0.1)
    oellipse(rx+58, ry+142, 40, 22, RAC_D, INK, rot=0.1)
    limb(rx-48, ry+92, rx-54, ry+130, 40, RAC, INK)
    limb(rx+50, ry+92, rx+56, ry+134, 40, RAC, INK)
    # body
    oellipse(rx, ry+34, 104, 112, RAC, INK, rot=0.06)
    ellipse(rx+6, ry+58, 66, 82, RAC_CREAM, rot=0.06)
    # arm reaching right into the cookie jar
    limb(rx+78, ry-6, 806, 356, 42, RAC, INK)
    # arm clutching a stack of cookies to its chest
    cookie(rx-58, ry+66, 40, 0.7)
    cookie(rx-44, ry+30, 38, 1.9)
    limb(rx-84, ry+6, rx-40, ry+74, 40, RAC, INK)
    oellipse(rx-36, ry+80, 26, 20, RAC_D, INK, rot=0.4)
    for dx in (-12, 4, 18):
        line(rx-36+dx, ry+66, rx-36+dx, ry+84, 5, MASK)
    # head
    oellipse(rx, ry-104, 96, 84, RAC, INK)
    # pointy ears
    tri((rx-82, ry-150), (rx-96, ry-222), (rx-26, ry-176), RAC)
    tri((rx+82, ry-150), (rx+96, ry-222), (rx+26, ry-176), RAC)
    tri((rx-72, ry-158), (rx-80, ry-202), (rx-40, ry-174), PINK)
    tri((rx+72, ry-158), (rx+80, ry-202), (rx+40, ry-174), PINK)
    line(rx-82, ry-150, rx-96, ry-222, 7, INK); line(rx-96, ry-222, rx-26, ry-176, 7, INK)
    line(rx+82, ry-150, rx+96, ry-222, 7, INK); line(rx+96, ry-222, rx+26, ry-176, 7, INK)
    # bandit mask
    ellipse(rx, ry-116, 94, 40, MASK, rot=-0.04)
    tri((rx-94, ry-116), (rx-128, ry-96), (rx-88, ry-88), MASK)
    tri((rx+94, ry-116), (rx+128, ry-96), (rx+88, ry-88), MASK)
    # smug half-lidded eyes, glancing at viewer
    ellipse(rx-40, ry-116, 24, 20, WHITE)
    ellipse(rx+42, ry-116, 24, 20, WHITE)
    circle(rx-34, ry-110, 10, INK); circle(rx+48, ry-110, 10, INK)
    circle(rx-31, ry-114, 3, WHITE); circle(rx+51, ry-114, 3, WHITE)
    rect(rx-66, ry-140, rx-14, ry-124, MASK)          # heavy lids
    rect(rx+16, ry-140, rx+68, ry-124, MASK)
    line(rx-66, ry-124, rx-14, ry-120, 7, INK)
    line(rx+16, ry-120, rx+68, ry-124, 7, INK)
    # sly raised brow
    arc(rx+42, ry-152, 26, 8, INK, math.radians(205), math.radians(320))
    # muzzle + smug grin, cookie crumb on chin
    oellipse(rx+8, ry-56, 56, 38, RAC_CREAM, INK)
    oellipse(rx+30, ry-76, 20, 14, INK, INK)
    arc(rx+2, ry-58, 38, 8, INK, math.radians(18), math.radians(128))
    circle(rx-16, ry-30, 7, (222, 166, 96))
    circle(rx+34, ry-26, 5, (222, 166, 96))
    for dy in (-10, 4):
        line(rx-44, ry-62+dy, rx-118, ry-72+dy*2, 4, INK)
        line(rx+58, ry-62+dy, rx+128, ry-70+dy*2, 4, INK)

    # dog's boosting paws visible under the raccoon's feet
    oellipse(614, 486, 54, 26, DOG_CREAM, INK, rot=-0.12)
    oellipse(738, 492, 54, 26, DOG_CREAM, INK, rot=0.1)
    for cx, cy in ((614, 486), (738, 492)):
        for dx in (-30, 0, 30):
            line(cx+dx, cy-14, cx+dx, cy+6, 6, DOG_D)
    oellipse(620, 462, 38, 20, RAC_D, INK, rot=-0.1)
    oellipse(734, 468, 38, 20, RAC_D, INK, rot=0.1)
    for cx, cy in ((620, 462), (734, 468)):
        for dx in (-18, 0, 18):
            line(cx+dx, cy-10, cx+dx, cy+8, 5, MASK)

    # ---- tipped cookie jar on the counter, spilling toward raccoon ----
    # jar body on its side, mouth facing left
    polygon([(806, 330), (924, 318), (936, 416), (818, 428)], GLASS)
    polygon([(806, 330), (924, 318), (928, 352), (810, 362)], (222, 242, 244))
    line(806, 330, 924, 318, 10, INK)
    line(818, 428, 936, 416, 10, INK)
    line(924, 318, 936, 416, 10, INK)
    cookie(892, 388, 32, 0.3)
    cookie(856, 348, 24, 1.4)
    # open mouth rim
    oellipse(812, 379, 26, 50, (222, 242, 244), GLASS_D, rot=0.1)
    ellipse(812, 379, 16, 38, (120, 84, 50), rot=0.1)
    cookie(800, 392, 26, 2.2)
    # raccoon paw inside the mouth, grabbing
    oellipse(806, 356, 24, 20, RAC_D, INK, rot=0.3)
    for dx in (-12, 2, 14):
        line(806+dx, 342, 806+dx, 360, 5, MASK)
    # lid rolled away on the counter
    oellipse(968, 420, 34, 14, RED, INK)
    ellipse(968, 414, 24, 8, (238, 120, 104))
    # cookies spilling out across the counter toward the edge
    cookie(776, 416, 22, 0.9)
    cookie(716, 424, 17, 2.6)

def write_png(path):
    raw = b''.join(b'\x00' + bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(t, data):
        c = struct.pack('>I', len(data)) + t + data
        return c + struct.pack('>I', zlib.crc32(t + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9))
    png += chunk(b'IEND', b'')
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)

if __name__ == '__main__':
    draw()
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.environ.get('MAKEFUN_OUTPUT_DIR'):
        out = os.path.join(os.environ['MAKEFUN_OUTPUT_DIR'], 'entry.png')
    else:
        out = '/output/entry.png'
    write_png(out)
