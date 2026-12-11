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
# The world is built in 4 slices. Before each slice you are teleported onto the road
# in the middle of it, so that part of the world is loaded (no "outside the world" errors).
# (x from, x to, where you stand on the road)
SECTIONS = [(X1, -41, -66), (-40, 8, -16), (9, 42, 26), (43, X2, 66)]


def split_sections(cmds):
    parts = []
    for xa, xb, _ in SECTIONS:
        part = []
        for (x1, y1, z1, x2, y2, z2, b) in cmds:
            lo, hi = max(x1, xa), min(x2, xb)
            if lo <= hi:
                part.append((lo, y1, z1, hi, y2, z2, b))
        parts.append(part)
    return parts


def main():
    w = build()
    cmds = emit(w, (X1, 0, Z1, X2, TOP, Z2), LEAVES)
    parts = split_sections(cmds)
    flat = [c for p in parts for c in p]
    starts = [0]
    for p in parts:
        starts.append(starts[-1] + len(p))
    blocks = sorted({c[6] for c in flat})
    idx = {b: i for i, b in enumerate(blocks)}

    # ---------- MakeCode (Code Builder) JavaScript ----------
    rows = ",\n".join("    [%d,%d,%d,%d,%d,%d,%d]" % (*c[:6], idx[c[6]]) for c in flat)
    stops = "\n".join(
        '''player.onChat("%s", function () {
    if (!built) {
        player.say("Type build first. (Or stand on the glowing line in the middle of the bridge and type here)")
    } else {
        player.execute("tp @s " + hsPos(%d, %d, %d) + " facing " + hsPos(%d, %d, %d))
    }
})''' % (n, *a, *b) for n, a, b in STOPS)
    parts_js = "\n".join(
        '''player.onChat("build%d", function () {
    if (!built) {
        player.say("Type build first. (Or stand on the glowing line in the middle of the bridge and type here)")
    } else {
        quiet()
        buildSection(%d)
        loud()
        player.say("Part %d rebuilt.")
    }
})''' % (i + 1, i, i + 1) for i in range(len(SECTIONS)))
    js = f'''// ============================================================
//  5 NAMES OF THE SPIRIT  -  Minecraft Education Code Builder
//
//  HOW TO USE
//  1. Use a NEW world with "Flat World" ON and "Activate Cheats" ON.
//  2. Press C -> MakeCode -> New Project.
//     At the top, switch to JavaScript (the one with curly braces, NOT Python, NOT Blocks).
//  3. Delete ALL the code that is already there. Paste this whole file. Click the green Play button.
//  4. Close Code Builder. Open chat and type:  test
//     If you see "Code Builder works!" you are good. Then type:  build
//  5. You get teleported along the road while it builds (4 parts). Don't touch anything until it says Done.
//
//  CHAT COMMANDS
//  build              build everything (the spot you stand on becomes the middle of the bridge)
//  start, stop1-stop5 teleport to the entrance / each build for filming
//  build1 - build4    rebuild just one part if something looks wrong
//  here               if you closed the game: stand on the glowing line in the middle of the bridge, type here
// ============================================================

const hsBlocks: string[] = {json.dumps(blocks)}

// each row: x1, y1, z1, x2, y2, z2, block  (relative to the middle of the bridge)
const hsData: number[][] = [
{rows}
]

// where each of the 4 parts starts in hsData, and where to stand while it builds
const hsStart: number[] = {json.dumps(starts)}
const hsStandX: number[] = {json.dumps([s[2] for s in SECTIONS])}

let ox: number = 0
let oy: number = 0
let oz: number = 0
let built: boolean = false

function hsPos(dx: number, dy: number, dz: number): string {{
    return (ox + dx) + " " + (oy + dy) + " " + (oz + dz)
}}

function setOrigin() {{
    let p = player.position()
    ox = Math.floor(p.getValue(Axis.X))
    oy = Math.floor(p.getValue(Axis.Y))
    oz = Math.floor(p.getValue(Axis.Z))
}}

// stop Minecraft from printing a message for every single block command
function quiet() {{
    player.execute("gamerule sendcommandfeedback false")
}}

function loud() {{
    player.execute("gamerule sendcommandfeedback true")
}}

function buildSection(s: number) {{
    player.execute("tp @s " + hsPos(hsStandX[s], 0, 0))
    loops.pause(3000)
    for (let i = hsStart[s]; i < hsStart[s + 1]; i++) {{
        let row: number[] = hsData[i]
        player.execute("fill " + hsPos(row[0], row[1], row[2]) + " " + hsPos(row[3], row[4], row[5]) + " " + hsBlocks[row[6]])
    }}
}}

player.onChat("test", function () {{
    player.say("Code Builder works! Now type build")
}})

player.onChat("build", function () {{
    setOrigin()
    built = true
    quiet()
    player.execute("time set day")
    player.execute("weather clear")
    player.say("Building 5 Names of the Spirit... hands off for a few minutes!")
    for (let s = 0; s < hsStandX.length; s++) {{
        player.say("Building part " + (s + 1) + " of " + hsStandX.length + "...")
        buildSection(s)
    }}
    loud()
    player.execute("tp @s " + hsPos(-93, 0, 0) + " facing " + hsPos(0, 6, 0))
    player.say("Done! You are at the entrance. Walk east down the road.")
}})

player.onChat("here", function () {{
    setOrigin()
    built = true
    player.say("Got it. Tour stops and build1-build4 now work from here.")
}})

{stops}

{parts_js}
'''
    with open(os.path.join(OUT, "CODE-BUILDER-paste-this.txt"), "w") as f:
        f.write(js)

    # ---------- Behavior pack (.mcpack) backup: runs instantly with /function ----------
    def rel(x, y, z):
        return f"~{x} ~{y} ~{z}"

    prep = ["# Step 1 of 2: load the area. Wait 10 seconds, then run: /function hs/build",
]
    prep += [f"tickingarea add {rel(*a)} {rel(*b)} {n}" for n, a, b in AREAS]
    prep += ["time set day", "weather clear", 'say Area loading... wait 10 seconds, then type /function hs/build']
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

    # preview only: draw the beacon beams (in the game they are light, not blocks)
    pv = dict(w.v)
    for (x, y, z), b in w.v.items():
        if b == "beacon":
            tint = "beam_blue" if w.get(x, y + 1, z) == "light_blue_stained_glass" else "beam_gold"
            for yy in range(y + 1, 60):
                if pv.get((x, yy, z)) in (None, "air"):
                    pv[(x, yy, z)] = tint
    render(pv, os.path.join(OUT, "preview.png"), view=3, s=5)
    print(len(cmds), "commands;", len(blocks), "block types")
    print("\n".join(blocks))


if __name__ == "__main__":
    main()
