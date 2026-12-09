"""Voxel model + command emitter for the 'Names of the Spirit' Minecraft build.

All coordinates are relative to the player's feet (0, 0, 0). The block under
the player's feet is y = -1. +x = east, +z = south, -z = north.
"""
import math

MAX_FILL = 32768  # Bedrock /fill volume limit


class World:
    def __init__(self):
        self.v = {}  # (x, y, z) -> block id ("air" means explicitly carved)
        self.pre = []  # big boxes emitted first as single /fill commands (later detail overwrites them)

    def prebox(self, x1, y1, z1, x2, y2, z2, b):
        self.pre.append((min(x1, x2), min(y1, y2), min(z1, z2), max(x1, x2), max(y1, y2), max(z1, z2), b))
        self.box(x1, y1, z1, x2, y2, z2, b)

    # ---------- primitives ----------
    def set(self, x, y, z, b):
        self.v[(int(x), int(y), int(z))] = b

    def box(self, x1, y1, z1, x2, y2, z2, b):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    self.v[(x, y, z)] = b

    def hollow(self, x1, y1, z1, x2, y2, z2, b):
        xa, xb = sorted((x1, x2)); ya, yb = sorted((y1, y2)); za, zb = sorted((z1, z2))
        for x in range(xa, xb + 1):
            for y in range(ya, yb + 1):
                for z in range(za, zb + 1):
                    if x in (xa, xb) or z in (za, zb):
                        self.v[(x, y, z)] = b

    def disk(self, cx, y, cz, r, b, inner=-1.0):
        ri = int(math.ceil(r))
        for x in range(-ri, ri + 1):
            for z in range(-ri, ri + 1):
                d = math.hypot(x, z)
                if d <= r + 0.35 and d > inner + 0.35:
                    self.v[(cx + x, y, cz + z)] = b

    def ring(self, cx, y, cz, r, b, w=1.0):
        self.disk(cx, y, cz, r, b, inner=r - w)

    def cyl(self, cx, y1, y2, cz, r, b, inner=-1.0):
        for y in range(y1, y2 + 1):
            self.disk(cx, y, cz, r, b, inner)

    def ball(self, cx, cy, cz, r, b):
        ri = int(math.ceil(r))
        for x in range(-ri, ri + 1):
            for y in range(-ri, ri + 1):
                for z in range(-ri, ri + 1):
                    if x * x + y * y + z * z <= r * r + 0.5:
                        self.v[(cx + x, cy + y, cz + z)] = b

    def blob(self, cx, cy, cz, r, b):
        """Chunky rounded canopy/cloud made of three overlapping boxes (cheap in commands)."""
        self.box(cx - r, cy - r + 1, cz - r + 1, cx + r, cy + r - 1, cz + r - 1, b)
        self.box(cx - r + 1, cy - r + 1, cz - r, cx + r - 1, cy + r - 1, cz + r, b)
        self.box(cx - r + 1, cy - r, cz - r + 1, cx + r - 1, cy + r, cz + r - 1, b)

    def get(self, x, y, z):
        return self.v.get((x, y, z))


# ---------- 5-row pixel font ----------
FONT_SRC = {
    "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "B": ["##.", "#.#", "##.", "#.#", "##."],
    "C": [".##", "#..", "#..", "#..", ".##"],
    "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "E": ["###", "#..", "##.", "#..", "###"],
    "F": ["###", "#..", "##.", "#..", "#.."],
    "G": [".###", "#...", "#.##", "#..#", ".###"],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "J": ["..#", "..#", "..#", "#.#", ".#."],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"],
    "N": ["#..#", "##.#", "#.##", "#..#", "#..#"],
    "O": [".##.", "#..#", "#..#", "#..#", ".##."],
    "P": ["##.", "#.#", "##.", "#..", "#.."],
    "R": ["##.", "#.#", "##.", "#.#", "#.#"],
    "S": [".##", "#..", ".#.", "..#", "##."],
    "T": ["###", ".#.", ".#.", ".#.", ".#."],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "V": ["#.#", "#.#", "#.#", "#.#", ".#."],
    "W": ["#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "Y": ["#.#", "#.#", ".#.", ".#.", ".#."],
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "2": ["##.", "..#", ".#.", "#..", "###"],
    "3": ["##.", "..#", ".#.", "..#", "##."],
    "4": ["#.#", "#.#", "###", "..#", "..#"],
    "5": ["###", "#..", "##.", "..#", "##."],
    "6": [".##", "#..", "###", "#.#", "###"],
    "7": ["###", "..#", ".#.", ".#.", ".#."],
    "8": ["###", "#.#", "###", "#.#", "###"],
    "9": ["###", "#.#", "###", "..#", "##."],
    ":": [".", "#", ".", "#", "."],
    " ": ["..", "..", "..", "..", ".."],
}


def line_width(s):
    return sum(len(FONT_SRC[c][0]) for c in s) + (len(s) - 1)


def sign(w, center, u, bottom_y, lines, back="black_concrete", frame="gold_block",
         pillars="quartz_pillar", cap="sea_lantern"):
    """Billboard in the plane spanned by u (horizontal unit vector) and +y.

    center = (x, z) of the panel's middle. lines = [(text, block), ...] top to bottom.
    Text reads left-to-right along +u. Pillars hold it up at both ends.
    """
    ux, uz = u
    widths = [line_width(t) for t, _ in lines]
    W = max(widths) + 4  # 1 frame + 1 padding each side
    H = len(lines) * 5 + (len(lines) - 1) * 2 + 4
    cx, cz = center
    half = W // 2

    def at(i, j):  # i along u from left edge, j up from bottom
        return (cx + ux * (i - half), bottom_y + j, cz + uz * (i - half))

    (x1, y1, z1), (x2, y2, z2) = at(0, 0), at(W - 1, H - 1)
    w.prebox(x1, y1, z1, x2, y2, z2, frame)
    (x1, y1, z1), (x2, y2, z2) = at(1, 1), at(W - 2, H - 2)
    w.prebox(x1, y1, z1, x2, y2, z2, back)
    # letters
    top = H - 2  # first text row (top) index
    for li, (text, blk) in enumerate(lines):
        lw = widths[li]
        i0 = (W - lw) // 2
        row_top = top - li * 7
        i = i0
        for ch in text:
            g = FONT_SRC[ch]
            for r, row in enumerate(g):
                for c, px in enumerate(row):
                    if px == "#":
                        x, y, z = at(i + c, row_top - r)
                        w.set(x, y, z, blk)
            i += len(g[0]) + 1
    # pillars at both ends, from ground up to the panel, capped with a light on top
    for i in (0, W - 1):
        x, _, z = at(i, 0)
        w.box(x, 0, z, x, bottom_y - 1, z, pillars)
        w.set(x, bottom_y + H, z, cap)
    return W, H


# ---------- emit /fill commands ----------
ATTACHED = {"torch", "lantern", "soul_lantern", "campfire", "soul_campfire", "red_carpet",
            "white_carpet", "yellow_carpet", "cake", "end_rod", "lightning_rod", "iron_bars",
            "oak_fence", "dark_oak_fence", "flower_pot"}
LAST = {"water"}


def greedy_boxes(cells):
    """Merge a set of (x,y,z) cells into boxes (x1,y1,z1,x2,y2,z2)."""
    left = set(cells)
    out = []
    for c in sorted(cells, key=lambda p: (p[1], p[2], p[0])):
        if c not in left:
            continue
        x, y, z = c
        x2 = x
        while (x2 + 1, y, z) in left:
            x2 += 1
        z2 = z
        while all((xx, y, z2 + 1) in left for xx in range(x, x2 + 1)):
            z2 += 1
        y2 = y
        while all((xx, y2 + 1, zz) in left for xx in range(x, x2 + 1) for zz in range(z, z2 + 1)):
            if (x2 - x + 1) * (z2 - z + 1) * (y2 + 2 - y) > MAX_FILL:
                break
            y2 += 1
        for xx in range(x, x2 + 1):
            for yy in range(y, y2 + 1):
                for zz in range(z, z2 + 1):
                    left.discard((xx, yy, zz))
        out.append((x, y, z, x2, y2, z2))
    return out


def split_box(x1, y1, z1, x2, y2, z2):
    """Split a big box into pieces under the /fill volume limit (slab by y, then x)."""
    out = []
    area = (x2 - x1 + 1) * (z2 - z1 + 1)
    if area <= MAX_FILL:
        h = max(1, MAX_FILL // area)
        y = y1
        while y <= y2:
            out.append((x1, y, z1, x2, min(y2, y + h - 1), z2))
            y += h
        return out
    step = max(1, MAX_FILL // (z2 - z1 + 1))
    for y in range(y1, y2 + 1):
        x = x1
        while x <= x2:
            out.append((x1 if False else x, y, z1, min(x2, x + step - 1), y, z2))
            x += step
    return out


def emit(world, clear_box, block_states=None):
    # NOTE: cells below the clear box that the model leaves untouched keep whatever the world had.
    """Return a list of (x1,y1,z1,x2,y2,z2, block) fills in a safe order."""
    block_states = block_states or {}
    cmds = []
    for b in split_box(*clear_box):
        cmds.append((*b, "air"))
    state = {}
    for (x1, y1, z1, x2, y2, z2, blk) in world.pre:
        for b in split_box(x1, y1, z1, x2, y2, z2):
            cmds.append((*b, blk + block_states.get(blk, "")))
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                for z in range(z1, z2 + 1):
                    state[(x, y, z)] = blk
    by_block = {}
    for p, b in world.v.items():
        if state.get(p, "air") == b:
            continue  # already correct after the clear + big pre-fills
        by_block.setdefault(b, []).append(p)

    def phase(b):
        return 2 if b in LAST else (1 if b in ATTACHED else 0)

    for b in sorted(by_block, key=lambda b: (phase(b), b)):
        for bx in greedy_boxes(by_block[b]):
            cmds.append((*bx, b + block_states.get(b, "")))
    return cmds
