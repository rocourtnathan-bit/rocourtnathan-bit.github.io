"""Designs the five builds + avenue, bridge and signs."""
import math
from world import World, sign

# Region the build occupies (relative to the player's feet)
X1, X2 = -92, 104
Z1, Z2 = -46, 46
TOP = 42

LEAVES = {}  # no block states anywhere


def ground(w):
    # foundation + surface. OT side (west) = desert sandstone, NT side (east) = green moss
    w.prebox(X1, -4, Z1, X2, -2, Z2, "stone")
    w.prebox(X1, -1, Z1, -9, -1, Z2, "sandstone")
    w.prebox(9, -1, Z1, X2, -1, Z2, "moss_block")
    # river between the testaments
    w.prebox(-8, -4, Z1, 8, -4, Z2, "sand")
    w.box(-8, -3, Z1, 8, -1, Z2, "water")
    for x in (-9, 9):
        w.box(x, -1, Z1, x, 0, Z2, "stone_bricks")
    w.box(0, -4, Z1, 0, -4, Z2, "sea_lantern")  # glowing line along the riverbed


def avenue(w):
    # Old Testament road: sandstone + gold edge; New Testament road: quartz + gold edge
    w.box(X1, -1, -3, -9, -1, 3, "sandstone")
    w.box(X1, -1, -2, -9, -1, 2, "polished_andesite")
    w.box(X1, -1, 0, -9, -1, 0, "gold_block")
    w.box(9, -1, -3, 70, -1, 3, "smooth_quartz")
    w.box(9, -1, -3, 70, -1, -3, "gold_block")
    w.box(9, -1, 3, 70, -1, 3, "gold_block")
    # lamp posts every 8 blocks
    for x in range(-86, -10, 8):
        for z in (-5, 5):
            w.box(x, 0, z, x, 2, z, "sandstone")
            w.set(x, 3, z, "torch")
    for x in range(14, 70, 8):
        for z in (-5, 5):
            w.box(x, 0, z, x, 2, z, "quartz_pillar")
            w.set(x, 3, z, "lantern")


def bridge(w):
    # deck across the river, gold rails, four glowing pylons
    w.box(-9, -1, -4, 9, -1, 4, "smooth_quartz")
    w.box(-9, -1, -1, 9, -1, 1, "light_blue_concrete")
    w.box(-9, 0, -3, -9, 0, 3, "air")  # no lip where the road meets the bridge
    w.box(9, 0, -3, 9, 0, 3, "air")
    for z in (-4, 4):
        w.box(-9, 0, z, 9, 0, z, "gold_block")
        for x in range(-6, 7, 3):
            w.set(x, 1, z, "lantern")
    for x in (-3, 3):  # supports under the deck
        w.box(x, -3, -4, x, -2, 4, "quartz_pillar")
    for x in (-10, 10):
        for z in (-5, 5):
            w.box(x, 0, z, x, 9, z, "quartz_pillar")
            w.set(x, 10, z, "gold_block")
            w.set(x, 11, z, "sea_lantern")
            w.set(x, 12, z, "end_rod")
    # Overhead arch on the bridge
    for x in range(-10, 11):
        h = 13 + int(round(3 * math.cos(x / 10 * math.pi / 2)))
        w.set(x, h, -5, "gold_block")
        w.set(x, h, 5, "gold_block")
    # a glowing dove-white walkway light strip in the deck centre
    w.box(-8, -1, 0, 8, -1, 0, "sea_lantern")


# ---------------- 1. RUAH (Genesis 1:2) ----------------
def ruah(w, cx, cz):
    # The primeval waters with the breath/wind of God swirling above them
    w.disk(cx, -1, cz, 13.5, "prismarine_bricks")
    w.cyl(cx, -4, -2, cz, 13.5, "dark_prismarine")
    w.cyl(cx, -3, -1, cz, 12, "water")
    w.ring(cx, 0, cz, 13.5, "dark_prismarine", 1.5)
    for a in range(0, 360, 45):  # glowing rim lights
        r = math.radians(a)
        w.set(cx + round(13 * math.cos(r)), 1, cz + round(13 * math.sin(r)), "sea_lantern")
    # central spring of light with a beacon: a light-blue beam of "breath" rising from the deep
    w.cyl(cx, -3, -2, cz, 1.6, "sea_lantern")
    w.box(cx - 1, -1, cz - 1, cx + 1, -1, cz + 1, "iron_block")
    w.set(cx, 0, cz, "beacon")
    w.set(cx, 1, cz, "glass")
    # three spiral arms of wind (white + light blue glass), widening as they rise
    arms = [("white_stained_glass", 0), ("light_blue_stained_glass", 120), ("white_stained_glass", 240)]
    for blk, a0 in arms:
        t = 0.0
        while t <= 26:
            ang = math.radians(a0) + t * 0.33
            r = 2.5 + t * 0.32
            x = cx + r * math.cos(ang)
            z = cz + r * math.sin(ang)
            y = int(round(t)) + 1
            for dx, dz in ((0, 0), (1, 0), (0, 1)):
                w.set(round(x) + dx, y, round(z) + dz, blk)
            t += 0.2
    # clouds of breath crowning the vortex
    for i, (dx, dz) in enumerate([(-6, -3), (5, -5), (7, 4), (-4, 6), (-1, -8)]):
        w.blob(cx + dx, 29 + (i % 2), cz + dz, 2, "white_wool")


# ---------------- 2. SPIRIT OF THE LORD (Isaiah 11:2) ----------------
def lord(w, cx, cz):
    # Temple court of the anointed king. Front faces north (toward the avenue).
    w.disk(cx, 0, cz, 13.5, "sandstone")
    w.ring(cx, 0, cz, 13.5, "gold_block", 1)
    # three-tier dais
    w.disk(cx, 1, cz, 6.5, "sandstone"); w.ring(cx, 1, cz, 6.5, "gold_block", 1)
    w.disk(cx, 2, cz, 4.5, "lapis_block"); w.ring(cx, 2, cz, 4.5, "gold_block", 1)
    # royal carpet up the steps to the throne
    w.box(cx - 1, 1, cz - 13, cx + 1, 1, cz - 7, "red_carpet")
    w.box(cx - 1, 2, cz - 6, cx + 1, 2, cz - 5, "red_carpet")
    w.box(cx - 1, 3, cz - 4, cx + 1, 3, cz - 2, "red_carpet")
    # golden base = beacon pyramid; beacon under a glass seat, so a golden beam
    # of light rises straight through the throne ("the Spirit of the LORD shall rest upon him")
    w.box(cx - 1, 3, cz - 1, cx + 1, 3, cz + 1, "gold_block")
    w.set(cx, 4, cz, "beacon")
    w.set(cx, 5, cz, "yellow_stained_glass")  # seat
    w.box(cx - 2, 4, cz + 1, cx + 2, 4, cz + 1, "gold_block")
    w.box(cx - 1, 5, cz + 1, cx + 1, 10, cz + 1, "gold_block")  # tall backrest
    w.box(cx - 2, 5, cz + 1, cx - 2, 8, cz + 1, "gold_block")
    w.box(cx + 2, 5, cz + 1, cx + 2, 8, cz + 1, "gold_block")
    w.set(cx, 11, cz + 1, "diamond_block")
    w.set(cx - 1, 11, cz + 1, "gold_block"); w.set(cx + 1, 11, cz + 1, "gold_block")
    w.box(cx - 2, 5, cz - 1, cx - 2, 5, cz, "gold_block")  # armrests
    w.box(cx + 2, 5, cz - 1, cx + 2, 5, cz, "gold_block")
    w.set(cx - 2, 6, cz - 1, "lantern"); w.set(cx + 2, 6, cz - 1, "lantern")
    # seven great pillars in a half-circle behind the throne, each crowned with fire
    # (Isaiah 11:2-3 is where the Church gets the seven gifts)
    tops = []
    for k in range(7):
        a = math.radians(180 * k / 6)
        px = cx + round(10.5 * math.cos(a))
        pz = cz + round(10.5 * math.sin(a))
        w.box(px - 1, 1, pz - 1, px + 1, 1, pz + 1, "gold_block")
        w.box(px - 1, 2, pz - 1, px, 13, pz, "sandstone")
        w.box(px - 1, 14, pz - 1, px + 1, 14, pz + 1, "gold_block")
        w.set(px, 15, pz, "gold_block")
        w.set(px, 16, pz, "campfire")
        tops.append((px, pz))
    # golden lintels linking the pillar tops into a crown
    for (x1, z1), (x2, z2) in zip(tops, tops[1:]):
        n = max(abs(x2 - x1), abs(z2 - z1))
        for i in range(n + 1):
            w.set(round(x1 + (x2 - x1) * i / n), 14, round(z1 + (z2 - z1) * i / n), "gold_block")
    # horn of anointing oil (1 Samuel 16:13: David anointed, the Spirit of the LORD came upon him)
    hx, hz = cx + 6, cz - 6
    w.box(hx, 1, hz, hx, 3, hz, "dark_oak_fence")
    for dx, dy in [(0, 4), (1, 5), (2, 5), (3, 6), (3, 7)]:
        w.set(hx + dx, dy, hz, "gold_block")
    w.set(hx + 3, 8, hz, "end_rod")
    # torches of welcome at the front
    for x in (cx - 4, cx + 4):
        w.box(x, 1, cz - 12, x, 3, cz - 12, "sandstone")
        w.set(x, 4, cz - 12, "lantern")


# ---------------- 3. ADVOCATE / PARACLETE (John 14:16) ----------------
def advocate(w, cx, cz):
    # Hall of justice. Front faces south (toward the avenue at z=0).
    xa, xb = cx - 12, cx + 12
    zb = cz + 10  # front
    za = cz - 10  # back
    # steps
    w.box(xa, 0, za, xb, 0, zb, "smooth_quartz")
    w.box(xa, 1, za, xb, 1, zb - 1, "smooth_quartz")
    w.box(xa, 2, za, xb, 2, zb - 2, "quartz_block")
    w.box(xa, 2, za + 2, xb, 2, zb - 4, "polished_diorite")  # interior floor
    # columns all around
    for x in range(xa, xb + 1, 4):
        for z in (zb - 2, za):
            w.set(x, 3, z, "chiseled_quartz_block")
            w.box(x, 4, z, x, 11, z, "quartz_pillar")
            w.set(x, 12, z, "chiseled_quartz_block")
    for z in range(za, zb - 1, 4):
        for x in (xa, xb):
            w.set(x, 3, z, "chiseled_quartz_block")
            w.box(x, 4, z, x, 11, z, "quartz_pillar")
            w.set(x, 12, z, "chiseled_quartz_block")
    # back wall
    w.box(xa + 1, 3, za, xb - 1, 12, za, "quartz_block")
    w.box(cx - 2, 6, za, cx + 2, 10, za, "gold_block")  # emblem
    w.box(cx - 1, 7, za, cx + 1, 9, za, "white_stained_glass")
    # entablature + roof
    w.box(xa, 13, za, xb, 13, zb - 2, "smooth_quartz")
    w.box(xa, 13, zb - 2, xb, 13, zb - 2, "gold_block")
    w.box(xa, 14, za, xb, 14, zb - 2, "quartz_block")
    # pediment (triangle) on the front, and roof ridge
    for k in range(0, 7):
        w.box(xa + 2 * k, 15 + k, za, xb - 2 * k, 15 + k, zb - 2, "smooth_quartz")
        w.set(xa + 2 * k, 15 + k, zb - 2, "gold_block")
        w.set(xb - 2 * k, 15 + k, zb - 2, "gold_block")
    # interior: the judge's bench at the back, advocate stands beside the accused
    w.box(cx - 4, 3, za + 2, cx + 4, 4, za + 3, "dark_oak_planks")
    w.box(cx - 4, 5, za + 2, cx + 4, 5, za + 2, "gold_block")
    w.box(cx - 5, 3, zb - 6, cx - 3, 3, zb - 6, "dark_oak_planks")  # defense table
    w.box(cx + 3, 3, zb - 6, cx + 5, 3, zb - 6, "dark_oak_planks")  # prosecution table
    w.box(cx - 1, 3, za + 4, cx + 1, 3, zb - 3, "red_carpet")
    for x in (xa + 2, xb - 2):
        w.set(x, 3, za + 2, "lantern")
        w.set(x, 3, zb - 4, "lantern")
    # giant golden scales of justice on the roof
    sx, sz = cx, cz - 2
    w.box(sx, 15, sz, sx, 27, sz, "gold_block")
    w.box(sx - 7, 27, sz, sx + 7, 27, sz, "gold_block")
    w.set(sx, 28, sz, "sea_lantern")
    for px in (sx - 7, sx + 7):
        w.box(px, 23, sz, px, 26, sz, "iron_bars")
        w.box(px - 2, 22, sz - 1, px + 2, 22, sz + 1, "gold_block")
        w.box(px - 1, 22, sz, px + 1, 22, sz, "yellow_concrete")


# ---------------- 4. SPIRIT OF TRUTH (John 16:13) ----------------
def truth(w, cx, cz):
    # A lighthouse guiding a ship through the dark - "he will guide you into all truth"
    w.cyl(cx, -4, -4, cz, 13.5, "stone")
    w.cyl(cx, -3, -1, cz, 13.5, "water")
    w.ring(cx, -1, cz, 13.5, "stone_bricks", 1)
    w.ring(cx, -3, cz, 13.5, "stone_bricks", 1)
    w.ring(cx, -2, cz, 13.5, "stone_bricks", 1)
    w.ring(cx, 0, cz, 13.5, "stone_bricks", 1)
    # rocky island
    w.cyl(cx, -3, 0, cz, 6, "stone")
    w.disk(cx, 0, cz, 6, "mossy_cobblestone")
    w.disk(cx, 0, cz, 4.5, "cobblestone")
    # dock from the north edge (avenue side) to the island
    w.box(cx - 1, 0, cz - 13, cx + 1, 0, cz - 6, "spruce_planks")
    for z in (cz - 12, cz - 9):
        w.set(cx - 2, 0, z, "spruce_planks"); w.set(cx - 2, 1, z, "lantern")
        w.set(cx + 2, 0, z, "spruce_planks"); w.set(cx + 2, 1, z, "lantern")
    # striped tower
    for y in range(1, 25):
        blk = "red_concrete" if (y // 4) % 2 else "white_concrete"
        w.ring(cx, y, cz, 3.2, blk, 1.1)
    w.box(cx, 1, cz - 3, cx, 2, cz - 3, "air")  # doorway facing the dock
    for y in (6, 14, 20):
        w.set(cx, y, cz - 3, "yellow_stained_glass")  # windows
        w.set(cx + 3, y + 2, cz, "yellow_stained_glass")
    # gallery deck + railing
    w.disk(cx, 25, cz, 5, "smooth_quartz")
    w.ring(cx, 26, cz, 5, "iron_bars", 1)
    # lantern room: a beacon whose golden beam shoots out of the top of the lighthouse
    w.box(cx - 1, 26, cz - 1, cx + 1, 26, cz + 1, "iron_block")
    w.set(cx, 27, cz, "beacon")
    w.ring(cx, 26, cz, 2.3, "yellow_stained_glass", 1.1)
    w.ring(cx, 27, cz, 2.3, "yellow_stained_glass", 1.1)
    w.ring(cx, 28, cz, 2.3, "yellow_stained_glass", 1.1)
    w.ring(cx, 29, cz, 2.3, "yellow_stained_glass", 1.1)
    # gold-rimmed glass dome (glass lets the beam through)
    w.disk(cx, 30, cz, 3, "gold_block")
    w.disk(cx, 30, cz, 1.6, "yellow_stained_glass")
    w.disk(cx, 31, cz, 2, "gold_block")
    w.disk(cx, 31, cz, 1, "yellow_stained_glass")
    w.set(cx, 32, cz, "yellow_stained_glass")
    # little ship sailing toward the light
    bx, bz = cx + 8, cz + 5
    w.box(bx - 3, -1, bz, bx + 3, -1, bz, "oak_planks")
    w.box(bx - 4, 0, bz - 1, bx + 4, 0, bz + 1, "oak_planks")
    w.box(bx - 3, 0, bz, bx + 3, 0, bz, "air")
    w.set(bx - 4, 0, bz, "oak_planks"); w.set(bx + 4, 0, bz, "oak_planks")
    w.box(bx - 3, -1, bz - 1, bx + 3, -1, bz + 1, "oak_planks")
    w.box(bx, 1, bz, bx, 7, bz, "oak_fence")
    w.box(bx - 2, 3, bz, bx + 2, 7, bz, "white_wool")
    w.box(bx, 1, bz, bx, 7, bz, "oak_fence")
    w.set(bx + 4, 1, bz, "lantern")


# ---------------- 5. SPIRIT OF ADOPTION (Romans 8:15) ----------------
def adoption(w, x0):
    # The Father's house at the end of the road, doors wide open. Front faces west.
    xa, xb = x0, x0 + 22
    za, zb = -11, 11
    w.box(xa - 1, 0, za - 1, xb + 1, 0, zb + 1, "polished_andesite")
    # walls with dark-oak timber framing
    w.hollow(xa, 1, za, xb, 11, zb, "white_concrete")
    for x in (xa, xb):
        for z in (za, zb, -4, 4):
            w.box(x, 1, z, x, 12, z, "dark_oak_log")
    for z in (za, zb):
        for x in range(xa, xb + 1, 5):
            w.box(x, 1, z, x, 12, z, "dark_oak_log")
    w.box(xa, 12, za, xb, 12, zb, "dark_oak_planks")
    w.box(xa - 1, 12, za - 1, xb + 1, 12, za - 1, "gold_block")  # gold eaves
    w.box(xa - 1, 12, zb + 1, xb + 1, 12, zb + 1, "gold_block")
    # big open doorway in front (west wall), framed in gold
    w.box(xa, 1, -2, xa, 7, 2, "air")
    w.box(xa, 8, -3, xa, 8, 3, "gold_block")
    w.box(xa, 1, -3, xa, 8, -3, "gold_block")
    w.box(xa, 1, 3, xa, 8, 3, "gold_block")
    # windows
    for z in (-8, 7):
        w.box(xa, 3, z, xa, 8, z + 1, "yellow_stained_glass")
    for x in range(xa + 3, xb - 1, 5):
        w.box(x, 3, za, x + 1, 8, za, "yellow_stained_glass")
        w.box(x, 3, zb, x + 1, 8, zb, "yellow_stained_glass")
    # stepped roof, ridge running east-west (gable faces the road)
    for k in range(0, 13):
        z1, z2 = za - 1 + k, zb + 1 - k
        if z1 > z2:
            break
        w.box(xa - 1, 13 + k, z1, xb + 1, 13 + k, z1, "deepslate_tiles")
        w.box(xa - 1, 13 + k, z2, xb + 1, 13 + k, z2, "deepslate_tiles")
        if z2 - z1 >= 2:
            w.box(xa, 13 + k, z1 + 1, xa, 13 + k, z2 - 1, "white_concrete")  # front gable
            w.box(xb, 13 + k, z1 + 1, xb, 13 + k, z2 - 1, "white_concrete")  # back gable
    # giant heart on the front gable
    heart = [".##.##.", "#######", "#######", ".#####.", "..###..", "...#..."]
    for r, row in enumerate(heart):
        for c, px in enumerate(row):
            if px == "#":
                w.set(xa - 1, 22 - r, -3 + c, "red_concrete")
    for z in (-1, 0, 1):
        w.set(xa - 1, 20, z, "shroomlight")
    w.set(xa - 1, 19, 0, "shroomlight")
    # chimney
    w.box(xb - 4, 13, 6, xb - 3, 24, 7, "stone_bricks")
    w.set(xb - 4, 25, 6, "campfire")
    # grand portico with "ABBA" (Romans 8:15: "we cry, Abba! Father!")
    w.box(xa - 7, 0, -10, xa - 1, 0, 10, "smooth_quartz")
    sign(w, (xa - 6, 0), (0, 1), 8, [("ABBA", "gold_block")], back="white_concrete",
         frame="gold_block", pillars="quartz_pillar", cap="lantern")
    for z in (-5, 5):
        w.box(xa - 6, 1, z, xa - 6, 7, z, "quartz_pillar")
    w.box(xa - 5, 8, -9, xa - 1, 8, 9, "smooth_quartz")
    # inside: the family feast (the father's welcome, Luke 15:22-24)
    w.box(xa + 1, 0, za + 1, xb - 1, 0, zb - 1, "oak_planks")
    w.box(xa + 7, 1, -1, xb - 4, 1, 1, "dark_oak_planks")
    for x in range(xa + 8, xb - 4, 3):
        w.set(x, 2, 0, "cake")
        w.set(x + 1, 2, -1, "lantern")
    w.box(xa + 1, 1, -1, xa + 6, 1, 1, "red_carpet")
    for x in range(xa + 3, xb - 1, 4):
        w.set(x, 11, -6, "shroomlight"); w.set(x, 11, 6, "shroomlight")
    # welcome path + blossom trees
    w.box(xa - 10, 0, -2, xa - 8, 0, 2, "smooth_quartz")
    w.box(xa - 10, 1, -1, xa - 1, 1, 1, "red_carpet")
    for z in (-14, 14):
        cherry(w, xa - 4, z)


def cherry(w, x, z, h=5):
    w.blob(x, h + 2, z, 3, "cherry_leaves")
    w.box(x, 0, z, x, h - 1, z, "cherry_log")


def palm(w, x, z):
    pts = [(0, 0), (0, 0), (0, 0), (1, 0), (1, 0), (1, 0), (2, 0), (2, 0)]
    for y, (dx, dz) in enumerate(pts):
        w.set(x + dx, y, z + dz, "jungle_log")
    tx, ty = x + 2, len(pts)
    w.set(tx, ty, z, "jungle_leaves")
    for ddx, ddz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
        for k in (1, 2, 3):
            w.set(tx + ddx * k, ty - (1 if k == 3 else 0), z + ddz * k, "jungle_leaves")


def build():
    w = World()
    ground(w)
    avenue(w)
    bridge(w)
    ruah(w, -56, -26)
    lord(w, -30, 26)
    advocate(w, 34, -26)
    truth(w, 58, 27)
    adoption(w, 80)
    # ---- signs ----
    # Title gate at the start of the road
    sign(w, (-90, 0), (0, 1), 7, [("5 NAMES OF", "white_concrete"), ("THE SPIRIT", "gold_block")],
         pillars="sandstone")
    # Zone gates (one line each)
    sign(w, (-81, 0), (0, 1), 7, [("OLD TESTAMENT", "gold_block")],
         back="brown_concrete", frame="sandstone", pillars="sandstone", cap="torch")
    sign(w, (13, 0), (0, 1), 7, [("NEW TESTAMENT", "gold_block")])
    # Name signs stand beside each build, facing you as you walk east down the road
    def side_sign(x, north, lines, **kw):
        from world import line_width
        W = max(line_width(t) for t, _ in lines) + 4
        cz = -(6 + W // 2) if north else (6 + W // 2)
        assert 6 + W <= 46, (lines, W)
        sign(w, (x, cz), (0, 1), 1, lines, **kw)
    side_sign(-73, True, [("RUAH", "white_concrete"), ("BREATH", "light_blue_concrete"),
                          ("GEN 1:2", "gold_block")], pillars="sandstone")
    side_sign(-47, False, [("SPIRIT OF", "white_concrete"), ("THE LORD", "white_concrete"),
                           ("ISA 11:2", "gold_block")], pillars="sandstone")
    side_sign(19, True, [("ADVOCATE", "white_concrete"), ("PARACLETE", "light_blue_concrete"),
                         ("JN 14:16", "gold_block")])
    side_sign(43, False, [("SPIRIT OF", "white_concrete"), ("TRUTH", "white_concrete"),
                          ("JN 16:13", "gold_block")])
    side_sign(68, True, [("SPIRIT OF", "white_concrete"), ("ADOPTION", "white_concrete"),
                         ("ROM 8:15", "gold_block")])

    # side paths from the avenue to each build
    for cx, z1, z2, blk in ((-56, -12, -4, "polished_andesite"), (-30, 4, 12, "polished_andesite"),
                            (34, -15, -4, "smooth_quartz"), (58, 4, 13, "smooth_quartz")):
        w.box(cx - 1, -1, z1, cx + 1, -1, z2, blk)
    # scenery: palms on the Old Testament side, blossom trees on the New Testament side.
    # A tree is skipped if it would touch anything already built.
    def try_tree(fn, x, z):
        t = World()
        fn(t, x, z)
        near = [(px + dx, py, pz + dz) for (px, py, pz) in t.v for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
        if any(w.get(*p) not in (None, "air") for p in near if p[1] >= 0):
            return
        w.v.update(t.v)
    for x, z in ((-84, 14), (-70, 18), (-64, 36), (-80, -30), (-38, -14), (-22, -30), (-48, 40),
                 (-16, 12), (-86, -16), (-30, -40), (-14, -14), (-60, 12)):
        try_tree(palm, x, z)
    for x, z in ((22, 12), (28, 38), (16, -36), (50, -14), (46, -40), (70, -24), (74, 38), (92, 26),
                 (96, -24), (24, -8), (84, 40), (100, 0), (62, -10)):
        try_tree(cherry, x, z)
    remap(w)
    return w


# Only block names that have NEVER been renamed across Minecraft versions, and no block
# states (no [...] in any command), so no command can fail with "Syntax error".
SAFE = {
    "smooth_quartz": "quartz_block", "quartz_pillar": "quartz_block", "chiseled_quartz_block": "gold_block",
    "prismarine_bricks": "prismarine", "dark_prismarine": "deepslate_tiles", "stone_bricks": "deepslate_bricks",
    "polished_andesite": "polished_deepslate", "polished_diorite": "calcite",
    "jungle_log": "bamboo_block", "oak_planks": "bamboo_planks", "spruce_planks": "mangrove_planks",
    "dark_oak_planks": "mangrove_planks", "dark_oak_log": "mangrove_log",
    "oak_fence": "mangrove_fence", "dark_oak_fence": "mangrove_fence",
    # colours: use blocks whose names never changed
    "black_concrete": "coal_block", "brown_concrete": "coal_block", "white_concrete": "quartz_block",
    "red_concrete": "redstone_block", "yellow_concrete": "gold_block", "light_blue_concrete": "diamond_block",
    "white_stained_glass": "glass", "light_blue_stained_glass": "packed_ice", "yellow_stained_glass": "glass",
    "white_wool": "snow",
    # leaves can rot away; use glowing blossoms (cherry) and moss (palms) instead
    "cherry_leaves": "pearlescent_froglight", "jungle_leaves": "moss_block",
}
ALLOWED = {
    "air", "stone", "sand", "sandstone", "cobblestone", "mossy_cobblestone", "water", "glass", "packed_ice", "snow",
    "quartz_block", "prismarine", "gold_block", "iron_block", "diamond_block", "lapis_block", "coal_block",
    "redstone_block", "nether_wart_block", "beacon", "sea_lantern", "shroomlight", "pearlescent_froglight",
    "moss_block", "calcite", "deepslate_tiles", "deepslate_bricks", "polished_deepslate", "cherry_log",
    "bamboo_block", "bamboo_planks", "mangrove_log", "mangrove_planks", "mangrove_fence", "torch", "lantern",
    "campfire", "cake", "end_rod", "iron_bars",
}


def remap(w):
    # red carpet -> colour the floor under it red instead (no carpet block needed)
    for (x, y, z), b in list(w.v.items()):
        if b == "red_carpet":
            w.v[(x, y, z)] = "air"
            if w.v.get((x, y - 1, z)) not in (None, "air", "water"):
                w.v[(x, y - 1, z)] = "nether_wart_block"
    for p, b in w.v.items():
        w.v[p] = SAFE.get(b, b)
    w.pre = [(*bx[:6], SAFE.get(bx[6], bx[6])) for bx in w.pre]
    bad = {b for b in w.v.values() if b not in ALLOWED} | {bx[6] for bx in w.pre if bx[6] not in ALLOWED}
    assert not bad, bad


if __name__ == "__main__":
    w = build()
    print(len(w.v), "voxels")
