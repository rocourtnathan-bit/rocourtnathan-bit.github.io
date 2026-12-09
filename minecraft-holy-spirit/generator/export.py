"""Writes the Code Builder script, the .mcpack backup and the preview image."""
import json
import os
import uuid
import zipfile

from build import build, X1, X2, Z1, Z2, TOP, LEAVES
from world import emit
from render import render

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# Tour stops: (name, stand at, look at)
STOPS = [
    ("start", (-93, 0, 0), (0, 6, 0)),
    ("stop1", (-56, 0, 2), (-56, 10, -26)),
    ("stop2", (-30, 0, -2), (-30, 6, 26)),
    ("stop3", (34, 0, 2), (34, 10, -26)),
    ("stop4", (58, 0, -2), (58, 14, 27)),
    ("stop5", (62, 0, 0), (84, 10, 0)),
]
AREAS = [("hs_west", (X1, 0, Z1), (5, 0, Z2)), ("hs_east", (6, 0, Z1), (X2, 0, Z2))]


def main():
    w = build()
    cmds = emit(w, (X1, 0, Z1, X2, TOP, Z2), LEAVES)
    blocks = sorted({c[6] for c in cmds})
    idx = {b: i for i, b in enumerate(blocks)}

    # ---------- MakeCode (Code Builder) JavaScript ----------
    rows = ",\n".join("    [%d,%d,%d,%d,%d,%d,%d]" % (*c[:6], idx[c[6]]) for c in cmds)
    stops = "\n".join(
        '''player.onChat("%s", function () {
    if (!built) { player.say("Type build first (or stand where you first typed build and type here)"); return }
    player.execute("tp @s " + (ox + %d) + " " + (oy + %d) + " " + (oz + %d) + " facing " + (ox + %d) + " " + (oy + %d) + " " + (oz + %d))
})''' % (n, *a, *b) for n, a, b in STOPS)
    js = f'''// ============================================================
//  5 NAMES OF THE SPIRIT  -  Minecraft Education Code Builder
//  1. Stand in the MIDDLE of a big flat area (a new Flat world is best).
//  2. Press C, open MakeCode, New Project, switch to JavaScript,
//     delete everything, paste this whole file, then click the green Play button.
//  3. Close Code Builder, open chat (T or Enter) and type:  build
//  It builds around you (about 200 blocks long, east to west). Don't fly far away
//  while it builds. Re-typing build rebuilds everything from scratch.
//  Tour helpers after building: start, stop1, stop2, stop3, stop4, stop5
// ============================================================

const B = {json.dumps(blocks)}

// each row: x1, y1, z1, x2, y2, z2, block  (relative to where you stood)
const D = [
{rows}
]

let ox = 0
let oy = 0
let oz = 0
let built = false

function at(dx: number, dy: number, dz: number): string {{
    return (ox + dx) + " " + (oy + dy) + " " + (oz + dz)
}}

function setOrigin() {{
    const p = player.position()
    ox = Math.floor(p.getValue(Axis.X))
    oy = Math.floor(p.getValue(Axis.Y))
    oz = Math.floor(p.getValue(Axis.Z))
}}

player.onChat("build", function () {{
    setOrigin()
    player.say("Loading the area... stay here!")
    player.execute("tickingarea remove hs_west")
    player.execute("tickingarea remove hs_east")
{chr(10).join(f'    player.execute("tickingarea add " + at({a[0]}, {a[1]}, {a[2]}) + " " + at({b[0]}, {b[1]}, {b[2]}) + " {n}")' for n, a, b in AREAS)}
    loops.pause(6000)
    player.execute("time set day")
    player.execute("weather clear")
    player.say("Building " + D.length + " pieces. This takes a few minutes...")
    for (let i = 0; i < D.length; i++) {{
        const d = D[i]
        player.execute("fill " + at(d[0], d[1], d[2]) + " " + at(d[3], d[4], d[5]) + " " + B[d[6]])
        if (i % 250 == 0 && i > 0) {{
            player.say("Building... " + Math.floor(i * 100 / D.length) + "%")
        }}
    }}
    player.execute("tickingarea remove hs_west")
    player.execute("tickingarea remove hs_east")
    built = true
    player.say("Done! Type start to go to the entrance gate.")
}})

// If you closed the game: stand on the glowing line in the exact middle of the bridge and type here
player.onChat("here", function () {{
    setOrigin()
    built = true
    player.say("Tour points set from here.")
}})

{stops}
'''
    with open(os.path.join(OUT, "CODE-BUILDER-paste-this.txt"), "w") as f:
        f.write(js)

    # ---------- Behavior pack (.mcpack) backup: runs instantly with /function ----------
    def rel(x, y, z):
        return f"~{x} ~{y} ~{z}"

    prep = ["# Step 1 of 2: load the area. Wait 5 seconds, then run: /function hs/build",
            "tickingarea remove hs_west", "tickingarea remove hs_east"]
    prep += [f"tickingarea add {rel(*a)} {rel(*b)} {n}" for n, a, b in AREAS]
    prep += ["time set day", "weather clear", 'say Area loading... wait 5 seconds, then type /function hs/build']
    buildf = ["# Step 2 of 2: builds everything around you"]
    buildf += [f"fill {rel(*c[:3])} {rel(*c[3:6])} {c[6]}" for c in cmds]
    buildf += ["tickingarea remove hs_west", "tickingarea remove hs_east",
               "say Done! 5 Names of the Spirit is built."]

    ns = uuid.UUID("6f1b3a52-8a4b-4b0e-9d61-2f0c9f1e5a10")
    manifest = {
        "format_version": 2,
        "header": {
            "name": "5 Names of the Spirit Builder",
            "description": "Type /function hs/prepare then /function hs/build",
            "uuid": str(uuid.uuid5(ns, "header")),
            "version": [1, 0, 0],
            "min_engine_version": [1, 21, 0],
        },
        "modules": [{"type": "data", "uuid": str(uuid.uuid5(ns, "data")), "version": [1, 0, 0]}],
    }
    pack = os.path.join(OUT, "names-of-the-spirit.mcpack")
    with zipfile.ZipFile(pack, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, indent=2))
        z.writestr("functions/hs/prepare.mcfunction", "\n".join(prep) + "\n")
        z.writestr("functions/hs/build.mcfunction", "\n".join(buildf) + "\n")

    render(w.v, os.path.join(OUT, "preview.png"), view=3, s=5)
    print(len(cmds), "commands;", len(blocks), "block types")
    print("\n".join(blocks))


if __name__ == "__main__":
    main()
