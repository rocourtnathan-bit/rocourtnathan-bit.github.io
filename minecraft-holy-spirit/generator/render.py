"""Quick isometric preview renderer for the voxel model (not a Minecraft renderer!)."""
import sys
from PIL import Image, ImageDraw

COL = {
    "stone": (125, 125, 125), "sandstone": (219, 207, 163), "moss_block": (89, 109, 45),
    "sand": (219, 211, 160), "water": (52, 95, 218), "stone_bricks": (122, 121, 122),
    "polished_andesite": (132, 135, 134), "gold_block": (246, 208, 61), "smooth_quartz": (236, 230, 223),
    "quartz_pillar": (235, 229, 222), "quartz_block": (236, 230, 223), "chiseled_quartz_block": (231, 226, 218),
    "torch": (255, 200, 80), "lantern": (255, 190, 90), "light_blue_concrete": (36, 137, 199),
    "sea_lantern": (190, 220, 215), "end_rod": (240, 235, 230), "prismarine_bricks": (99, 171, 158),
    "dark_prismarine": (51, 91, 75), "white_stained_glass": (245, 245, 245), "light_blue_stained_glass": (120, 180, 230),
    "white_concrete": (207, 213, 214), "white_wool": (234, 236, 237), "lapis_block": (31, 67, 140),
    "red_carpet": (160, 39, 34), "beacon": (120, 220, 215), "yellow_stained_glass": (230, 220, 60),
    "diamond_block": (98, 237, 228), "campfire": (255, 120, 30), "dark_oak_fence": (66, 43, 20),
    "polished_diorite": (192, 193, 194), "dark_oak_planks": (66, 43, 20), "iron_bars": (150, 150, 150),
    "yellow_concrete": (241, 175, 21), "mossy_cobblestone": (110, 118, 94), "cobblestone": (127, 127, 127),
    "spruce_planks": (114, 84, 48), "red_concrete": (142, 32, 32), "lightning_rod": (200, 110, 80),
    "oak_planks": (162, 130, 78), "oak_fence": (162, 130, 78), "dark_oak_log": (60, 46, 26),
    "deepslate_tiles": (54, 54, 55), "shroomlight": (240, 146, 70), "cake": (240, 230, 225),
    "cherry_log": (54, 33, 44), "cherry_leaves": (229, 172, 194), "black_concrete": (8, 10, 15),
    "brown_concrete": (96, 59, 31), "jungle_log": (85, 67, 25), "jungle_leaves": (48, 140, 30),
    "iron_block": (220, 220, 220), "prismarine": (99, 156, 151), "deepslate_bricks": (70, 70, 72),
    "polished_deepslate": (72, 72, 73), "calcite": (223, 224, 220), "mangrove_leaves": (60, 140, 40),
    "bamboo_block": (180, 170, 60), "bamboo_planks": (195, 173, 80), "mangrove_planks": (117, 54, 48),
    "mangrove_log": (84, 66, 36), "mangrove_fence": (117, 54, 48), "cherry_planks": (227, 179, 173), "beam_blue": (150, 210, 255), "coal_block": (16, 16, 18), "redstone_block": (175, 24, 5), "packed_ice": (141, 180, 250), "snow": (249, 254, 254), "glass": (215, 235, 240), "nether_wart_block": (115, 3, 2), "pearlescent_froglight": (245, 225, 230), "beam_gold": (255, 230, 120),
}
SEE_THROUGH = {"water", "white_stained_glass", "light_blue_stained_glass", "yellow_stained_glass", "torch",
               "lantern", "red_carpet", "campfire", "iron_bars", "oak_fence", "dark_oak_fence", "end_rod",
               "lightning_rod", "cake", "beacon", "cherry_leaves", "jungle_leaves", "mangrove_leaves", "mangrove_fence", "beam_blue", "beam_gold", "glass"}


def render(v, path, view=0, s=5, crop=None):
    # view 0: camera to the south-east; 1: camera to the north-west; 2: south-west; 3: north-east
    def rot(x, z):
        return [(x, z), (-x, -z), (-z, x), (z, -x)][view]

    pts = {}
    for (x, y, z), b in v.items():
        if b == "air":
            continue
        if crop and not (crop[0] <= x <= crop[1] and crop[2] <= z <= crop[3]):
            continue
        rx, rz = rot(x, z)
        pts[(rx, y, rz)] = b
    opaque = {p for p, b in pts.items() if b not in SEE_THROUGH}

    a, bb, c = s * 0.866, s * 0.5, s
    xs = [(x - z) * a for x, y, z in pts]
    ys = [(x + z) * bb - y * c for x, y, z in pts]
    ox, oy = -min(xs) + 2 * s, -min(ys) + 3 * s
    W, H = int(max(xs) - min(xs) + 4 * s), int(max(ys) - min(ys) + 6 * s)
    img = Image.new("RGB", (W, H), (150, 195, 240))
    d = ImageDraw.Draw(img, "RGBA")
    for (x, y, z) in sorted(pts, key=lambda p: (p[0] + p[2], p[1])):
        b = pts[(x, y, z)]
        col = COL.get(b, (255, 0, 255))
        alpha = 150 if b in SEE_THROUGH else 255
        sx, sy = (x - z) * a + ox, (x + z) * bb - y * c + oy
        top = [(sx, sy - c), (sx + a, sy - c + bb), (sx, sy - c + 2 * bb), (sx - a, sy - c + bb)]
        right = [(sx + a, sy - c + bb), (sx, sy - c + 2 * bb), (sx, sy + 2 * bb), (sx + a, sy + bb)]
        left = [(sx - a, sy - c + bb), (sx, sy - c + 2 * bb), (sx, sy + 2 * bb), (sx - a, sy + bb)]
        if (x, y + 1, z) not in opaque:
            d.polygon(top, fill=col + (alpha,))
        if (x + 1, y, z) not in opaque:
            d.polygon(right, fill=tuple(int(k * 0.72) for k in col) + (alpha,))
        if (x, y, z + 1) not in opaque:
            d.polygon(left, fill=tuple(int(k * 0.86) for k in col) + (alpha,))
    img.save(path)
    return img.size


if __name__ == "__main__":
    sys.path.insert(0, ".")
    from build import build
    w = build()
    out = sys.argv[1] if len(sys.argv) > 1 else "preview.png"
    print(render(w.v, out, view=int(sys.argv[2]) if len(sys.argv) > 2 else 0))
