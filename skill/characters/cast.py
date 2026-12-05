"""THE CAST LIBRARY (tutorial step 4): every person of a film and every face, each a SAVED ASSET in library.blend.

In a film script (one call, the person comes with the standard skeleton on and takes every motion of motions.py):
    import cast
    h = cast.get("soldier")               # then stage.actor(h, (x, y), cam), M.idle(h, ...), M.play(h, "face_shock", ...)
    cast.names()                          # who is in the library
    cast.OUTFITS["baker"] = dict(build="stout", jacket="#f4f2ea", pants="#5a5048", boots="#3a2a20", hat="hair", hair="#6a4a32")
    b = cast.get("baker")                 # a NEW film's own person: an outfit table (the keys person() reads), drawn on the spot.
                                          # Put the table in a film's people.py and run `cast.py -- build <people.py>`: it joins
                                          # the library and gets a cast sheet and a turn sheet in that film's out/ folder.

Rebuild the library and its sheets (headless, about a minute each):
    blender -b --factory-startup --python cast.py -- build [people.py]     draws everyone -> library.blend, out/face_tiles/, out/CAST.jpg
                                                               (people.py = a film's own outfit tables: `OUTFITS.update({...})`; the sheets
                                                               then show only those people and go to that film's out/ folder)
    blender -b --factory-startup --python cast.py -- turn      fetches everyone with get(), turns each to 8 angles -> out/CAST_TURN.jpg,
                                                               then plays a face take, a walk and a pose on each and runs the motion checks
    blender -b --factory-startup --python cast.py -- move      hands, arms and legs ANIMATED in Blender -> out/CAST_MOVES.mp4 + .blend
    python face_refs.py sheet                                  the faces beside their reference frames -> out/FACES_vs_REF.jpg

WHERE THE NUMBERS COME FROM. The people and outfits of the V-2 rocket short are the engine's own
(cartoon-short/src/videos/rocket/people.ts, ghost/people.ts on engine/toon.ts, read only): BUILD is the engine's build
table, the body layout (chin, torso bean, shoulders, hips, feet), the peaked cap, the bowler, the steel helmet, the
moustaches, pockets, tabs, ribbons, belt, bow tie, buttons and every colour are its numbers, turned into head widths
(1 engine head width = 1.0 here, 1 u = 0.01). Drawn from the look of the approved cast sheet, NOT from engine numbers
(I did not read those lines): the nose, the ears, the glasses, the fedora, the hair lines, the eagle badge.
HANDS (user 2026-11-22: "hands do not pass"): the engine's skin-coloured hands are NOT carried over. In every reference
frame a hand is a small dark knob the colour of the arm (hand_refs.py, out/HANDS_vs_REF.jpg): radius about 5.5 % of
the head, the arm line about 5.3 % wide, no skin colour, no fingers at rest. An outfit may still ask for `hand=`
(a glove), but nobody in the library does. Arms hang beside the body with a soft elbow, as the references' do.
The drawing itself (ink ring, shadow side, lit strip, limb tubes) is toon_bl's, measured on the references.

A person is a dict (OUTFITS). Everything a turn must move with the chest is named badge* / button* / tie* / bow*
(they ride the skeleton's `front` bone); things fixed on the face (nose, moustache, glasses) ride its `face` bone.
"""
import json, math, os, random, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
import toon_bl as T
from toon_bl import blob, ellipse, stroke, bend, mix, rgb

LIB = os.path.join(HERE, "library_R.blend" if os.environ.get("CHAR_LIGHT") == "R" else "library.blend")      # _R: the same cast with the drawn light from the right (toon_bl CHAR_LIGHT)
FAT_SH = 0.06                               # a fat build's shoulders: this far below a normal shoulder (was 0.16: the arm came out of the chest, cannon notes #48 #51 "not at the shoulder")
CHIN, HH = -0.45, 0.9                      # the plain head's chin and height (engine: b = 0.94 a), in head widths
# engine BUILD: head half-width in px (adult 118), torso and legs in head heights, torso width in head widths
BUILD = {"adult": (118, 1.1, 1.4, 0.8), "stout": (118, 1.15, 1.32, 0.92), "kid": (112, 0.85, 1.0, 0.72), "tall": (112, 1.18, 1.75, 0.7), "fat": (122, 1.32, 1.08, 1.62),
         "slim": (118, 1.05, 1.4, 0.636),     # slim: the Mirror man (Horse Race f225; toon_bl.study): body 0.63 of the head wide, straight sides
         "squat": (118, 0.97, 1.4, 1.06)}     # squat: the Railroads boss (f495): body 1.05 head widths wide, its bottom 0.91 head widths under the chin      # slim: the Mirror man (Horse Race f225): body 0.56 of the head wide, 1.05 head heights tall
SH_FELT, SH_HAIR = (0.66, 0.66, 0.78), (0.70, 0.68, 0.80)      # lint:ok   shadow-side multipliers (engine SH_FELT; hair by eye)
# things rig() cannot place from the name alone: (name start -> bone)
ROLES = {"ear": "head", "backhair": "head", "hairside": "head", "nose": "face", "stache": "face", "glasses": "face", "fold": "face"}

KHAKI = "#9a8656"
_HITLER = dict(skin="#f9eee0", face=dict(long=1.3, narrow=0.82, taper=-0.12, jaw=2.3, nose=True, ears=True), hat="hair", hair="#3a2a22", part="lock",
               moustache="#2a1f1a", stache="brush", jacket="#f4f2ea", vest="#76806a", tie="#1e1c22", pants="#24232b", trousers=True, boots="#1e1a20",
               buttons="#b8bcc2", pockets=True, iron=True, sam="#5a3820", back="#3a2a22")
_GEN = dict(jacket=KHAKI, pants="#8c7a52", trousers=True, boots="#4a2c1a", buttons="#c9a84a", pockets=True, tabs="#c8322a", sam="#6a3a1e", cross=True)
OUTFITS = {
    "hitler": _HITLER,
    "hitler_cap": {**_HITLER, "hat": "visor", "cap": "#76806a", "band": "#2f3a30", "cord": "#e2b14a", "badge": "#e2b14a"},
    "churchill": dict(build="fat", skin="#f9eee0", face=dict(long=0.86, narrow=1.18, taper=0.1, jaw=1.9, nose=True, ears=True, folds=True), hat="bowler", cap="#1e1c24",
                      tufts="#d6cfc4", jacket="#f4f2ea", vest="#34323e", suit="#22202a", bow="#1e2c5e", dots="#f4f2ea", square="#f4f2ea", chain="#e2b14a",
                      pants="#3a3842", trousers=True, boots="#1a161c", buttons="#3a3842"),
    "general_a": {**_GEN, "build": "tall", "skin": "#fbf2e6", "face": dict(long=1.25, narrow=0.84, taper=-0.06, nose=True, ears=True), "hat": "visor", "cap": "#8a7a50",
                  "band": "#c8322a", "badge": "#e2b14a", "moustache": "#a8a29a", "stache": "neat", "glasses": "#3a3440", "back": "#5e5650",
                  "ribbons": ["#c8322a/#f4f2ea/#1e3a8a", "#e8c84a/#2a6a3a/#e8c84a", "#7a1e2a/#1e2a5a"]},
    "general_b": {**_GEN, "build": "fat", "skin": "#f8e2d6", "face": dict(long=0.95, narrow=1.08, jaw=2.4, nose=True, ears=True, folds=True), "hat": "hair", "hair": "#e8e4dc",
                  "moustache": "#ece8e0", "stache": "walrus", "back": "#ece8e0",
                  "ribbons": ["#c8322a/#f4f2ea/#1e3a8a", "#7a1e2a/#1e2a5a", "#e8c84a/#2a6a3a/#e8c84a", "#2a5a9a/#f4f2ea/#2a5a9a", "#c87a2a/#1e1e24/#c87a2a", "#6a2a7a/#e8c84a/#6a2a7a", "#1e6a3a/#c8322a/#1e6a3a"]},
    "soldier": dict(skin="#f7ecdc", jacket="#6b7a5a", pants="#4a5044", boots="#1e1a20", buttons="#9aa0a0", hat="stahl", cap="#5f6b56", moustache="#3a2a26", stache="bar",
                    pockets=True, tabs="#3d4a3a", back="#3a2a26"),
    "farmer": dict(build="stout", skin="#fbf2e6", jacket="#e8e0cc", vest="#7a6448", pants="#6a5a42", trousers=True, boots="#3a2a20", buttons="#4a3a2a", hat="fedora",
                   cap="#5a4a38", moustache="#8a7a6a", stache="bar", back="#8a7a6a"),
    "wife": dict(skin="#f9eee0", jacket="#5a7aa8", dress="#5a7aa8", hem=0.72, pants="#3a3440", boots="#3a2a20", buttons="#f0e8d8", hat="hair", hair="#8a5a3a", long_hair=True, back="#8a5a3a"),
    "pilot": dict(skin="#fcf5ec", jacket="#6e4a30", pants="#5e5a40", boots="#3a2a22", buttons="#3a2a22", hat="hair", hair="#6a4a32", collar=True, back="#6a4a32"),
}


def shade(h, k): return "#%02x%02x%02x" % tuple(min(255, max(0, round(255 * c * k))) for c in rgb(h))
def mixh(a, b, t): return "#%02x%02x%02x" % tuple(round(255 * v) for v in mix(rgb(a), rgb(b), t))


def span(pts, z):
    """left and right edge of an outline at height z"""
    xs = [a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(pts, pts[1:] + pts[:1]) if (a[1] - z) * (b[1] - z) < 0]
    return (min(xs), max(xs)) if xs else (0.0, 0.0)


def span_z(pts, x):
    """bottom and top of an outline at a given x"""
    zs = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(pts, pts[1:] + pts[:1]) if (a[0] - x) * (b[0] - x) < 0]
    return (min(zs), max(zs)) if zs else (0.0, 0.0)


def patch(c, name, pts, colour, ink=0.012, ink_col=T.INK):
    """a flat shape with an ink line round it (any shape: the line is drawn as a closed stroke under the fill)"""
    if ink: c.ink(name + ".o", stroke(list(pts) + [pts[0]], 2 * ink), ink_col)
    return c.ink(name, list(pts), colour)


def rect(x0, z0, x1, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def between(c, name, top, bot, colour, ink=0.02):
    """a flat shape between an upper edge and a lower edge (both left to right, same number of points), built as a row
    of four-sided faces: a shape with a hollow edge (a helmet over a brow) fills wrongly as one many-sided face"""
    n = len(top); c.ink(name + ".o", stroke(top + bot[::-1] + [top[0]], 2 * ink))
    return c._obj(name, top + bot, [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], T.flat_mat(colour))


def recentre(obs, x0):
    """give objects their own middle at x0 (so a turn can slide and narrow each about itself)"""
    for ob in obs:
        for v in ob.data.vertices: v.co.x -= x0
        ob.location.x = x0


# ---------------------------------------------------------------- headwear and hair ----------------------------------------------------------------
def _arc(z, w, sag=0.03, n=14):
    """the engine's arcAt: a hat's lower edge, sagging a little in the middle"""
    return [(w * (2 * i / n - 1), z - sag * math.sqrt(max(0.0, 1 - (2 * i / n - 1) ** 2))) for i in range(n + 1)]


def visor(c, o, top):
    """the peaked cap (engine hat "visor"): band 0.11 HH high and 0.47 wide each way, the top 0.6 wide and 0.4 HH high, the peak 0.38"""
    col, band = o["cap"], o.get("band", "#2f3a30"); zb, bh, wb, wt, ht = top - 0.2 * HH, 0.11 * HH, 0.47, 0.6, 0.4 * HH      # the engine sets the band 0.28 HH down; 0.2 here, so the brows show under it
    c.shaded("capband", _arc(zb, wb)[::-1] + _arc(zb + bh, wb + 0.01), band, SH_FELT, off=0.2, soft=0.05, ink=0.02, rings=4)
    crown = [(wt * (1 - 2 * i / 18), zb + bh + 0.03 * HH + (ht - bh) * max(0.0, 1 - (1 - 2 * i / 18) ** 2) ** 0.45) for i in range(19)]
    patch(c, "captop", _arc(zb + bh - 0.02, wt * 0.98) + crown, col, 0.018)
    c.ink("capshade", [p for p in crown if p[0] > 0.18] [::-1] + [(x, z) for x, z in _arc(zb + bh - 0.02, wt * 0.98) if x > 0.18][::-1], shade(col, 0.8))
    c.ink("capwelt", stroke(_arc(zb + bh + 0.012, wt * 0.9), 0.03), shade(col, 0.82))
    c.ink("cappeak.o", [p for p in ellipse(0.38 + 0.012, 0.062, 40, 0.0, zb - 0.03) if p[1] <= zb - 0.03 + 1e-6])
    c.ink("cappeak", [p for p in ellipse(0.38 - 0.012, 0.042, 40, 0.0, zb - 0.03) if p[1] <= zb - 0.03 + 1e-6], "#16171b" if o.get("cord") else "#4a2e1e")
    c.ink("capgloss", stroke([(0.26 * math.cos(math.radians(a)), zb - 0.035 - 0.022 * math.sin(math.radians(a))) for a in range(25, 156, 10)], 0.012), "#5a5e6a")
    bz = zb + bh + 0.17 * HH
    if o.get("cord"):                                       # German: the gold chin cord over the peak, the cockade on the band, the eagle on the top
        c.ink("capcord", stroke([(-0.85 * wb, zb + 0.012), (0.85 * wb, zb + 0.012)], 0.03), o["cord"])
        for r, col2 in ((0.046, "#c8322a"), (0.03, "#f4f2ea"), (0.014, "#1e1c22")): c.ink("capcock", ellipse(r, r, 16, 0.0, zb + 0.5 * bh), col2)
        wing = [(0.0, bz - 0.02), (0.05, bz + 0.012), (0.115, bz + 0.03), (0.105, bz + 0.005), (0.06, bz - 0.012), (0.02, bz - 0.04), (0.0, bz - 0.055)]
        patch(c, "capeagle", wing + [(-x, z) for x, z in wing[::-1][1:-1]], o.get("badge", "#d9dde0"), 0.008)
    else:                                                   # British / US: a round gold badge on the top
        c.shaded("capbadge", ellipse(0.085, 0.075, 20, 0.0, bz), o.get("badge", "#e2b14a"), SH_FELT, off=0.02, soft=0.02, ink=0.014, rings=3)
        c.ink("capbadge2", ellipse(0.035, 0.03, 12, 0.0, bz), shade(o.get("badge", "#e2b14a"), 0.7))


def bowler(c, o, top):
    """engine hat "bowler": a low dome (0.34 wide each way, 0.42 HH high) on a curled brim 0.43 wide"""
    h = o.get("bowler", {}); before = set(c.coll.all_objects)      # o["bowler"]: dome_w, and in head heights dome_h, sit, band_z, band_h; tilt in degrees
    col, zb, wt, ht = o["cap"], top - h.get("sit", 0.22) * HH, h.get("dome_w", 0.34), h.get("dome_h", 0.42) * HH
    c.shaded("hatbrim", ellipse(o.get("brim", 0.43), 0.05, 40, 0.0, zb - 0.01), shade(col, 0.7), ink=0.02, rings=3)
    dome = [(wt * math.cos(math.pi * (1 - i / 16)), zb + 0.42 * ht + 0.58 * ht * math.sin(math.pi * (1 - i / 16))) for i in range(17)]
    shape = _arc(zb, wt - 0.01, 0.02)[::-1] + dome
    c.shaded("hatdome", shape, col, SH_FELT, off=0.16, soft=0.05, ink=0.02, rings=8)
    zB, hB = zb + h.get("band_z", 0.13) * HH, h.get("band_h", 0.07) * HH; (a0, a1), (b0, b1) = span(shape, zB - hB), span(shape, zB + hB)
    c.ink("hatband", [(a0 + 0.012, zB - hB), (a1 - 0.012, zB - hB), (b1 - 0.012, zB + hB), (b0 + 0.012, zB + hB)], o.get("band") or shade(o.get("vest", o["jacket"]), 0.9))
    c.ink("hatgloss", stroke([(-0.2 * wt / 0.34, zb + 0.72 * ht), (-0.09 * wt / 0.34, zb + 0.9 * ht)], 0.02), mixh(col, "#f2f4ff", 0.35))
    if h.get("tilt"):                                       # the hat sits crooked: turn its pieces about the middle of the brim
        t = math.radians(h["tilt"])
        for ob in c.coll.all_objects:
            if ob not in before:
                for v in ob.data.vertices: x, z = v.co.x, v.co.z - zb; v.co.x, v.co.z = x * math.cos(t) - z * math.sin(t), zb + x * math.sin(t) + z * math.cos(t)


def stahl(c, o, top):
    """engine hat "stahl": the M35 steel helmet: a dome 0.6 wide each way, the skirt dropping over the ears and kicking out 0.11"""
    col, ww, fl = o["cap"], 0.6, 0.11; zt, zf, ze, zd = top + 0.13 * HH, top - 0.31 * HH, -0.24 * HH, -0.02 * HH
    dome = [(ww * math.cos(math.pi * (1 - i / 16)), zd + (zt - zd) * math.sin(math.pi * (1 - i / 16)) ** 0.8) for i in range(17)]
    # the front edge runs level across the brow, just over the eyes (the engine's height: a helmet hides the brows), and drops to the ear skirts at the sides
    half = [(-ww - fl, ze), (-0.56, ze + 0.015), (-0.47, ze + 0.07), (-0.44, ze + 0.2), (-0.42, zf - 0.07), (-0.37, zf - 0.015), (-0.22, zf)]
    low = half + [(0.0, zf + 0.012)] + [(-x, z) for x, z in half[::-1]]
    dome = [(-ww - 0.015, zd - 0.1 * HH)] + [(ww * math.cos(math.pi * (1 - i / 14)), zd + (zt - zd) * math.sin(math.pi * (1 - i / 14)) ** 0.8) for i in range(1, 14)] + [(ww + 0.015, zd - 0.1 * HH)]
    between(c, "helmet", dome, low, col)
    c.ink("helmetshade", dome[9:] + low[9:][::-1], shade(col, 0.8))
    c.ink("helmetrim", stroke([(x, z + 0.03) for x, z in low[1:-1]], 0.028), shade(col, 0.72))
    c.ink("helmetgloss", stroke([(-0.33, zt - 0.14), (-0.1, zt - 0.045)], 0.03), mixh(col, "#f2f4ff", 0.4))


def pot(c, o, top):
    """hat "pot": a plain round steel helmet (the US kind; drawn 2026-11-23 for films/barrel, by eye, NOT an engine hat and
    not measured on a reference): stahl's dome and brow line, but short sides that leave the ears free and no skirt"""
    col, ww = o["cap"], 0.535; zt, zf = top + 0.17 * HH, top - 0.31 * HH; zs = zf - 0.2 * HH; zd = zs + 0.12 * HH
    # the sides come down to the top of the ears and turn in with a cut corner (a pointed tip read as a flat cap, first try)
    half = [(-ww + 0.035, zs), (-0.47, zs + 0.012), (-0.44, zs + 0.06), (-0.415, zf - 0.05), (-0.37, zf - 0.015), (-0.3, zf - 0.003), (-0.2, zf)]
    low = half + [(0.0, zf + 0.012)] + [(-x, z) for x, z in half[::-1]]
    dome = [(-ww - 0.005, zs + 0.045)] + [(ww * math.cos(math.pi * (1 - i / 14)), zd + (zt - zd) * math.sin(math.pi * (1 - i / 14)) ** 0.8) for i in range(1, 14)] + [(ww + 0.005, zs + 0.045)]
    between(c, "helmet", dome, low, col)
    c.ink("helmetshade", dome[9:] + low[9:][::-1], shade(col, 0.8))
    c.ink("helmetrim", stroke([(x, z + 0.03) for x, z in low[1:-1]], 0.028), shade(col, 0.72))
    c.ink("helmetgloss", stroke([(-0.33, zt - 0.14), (-0.1, zt - 0.045)], 0.03), mixh(col, "#f2f4ff", 0.4))


def tanker(c, o, top):
    """hat "tanker" (bazooka 2026-11-30, by eye, not measured): the US tank crew's padded leather crash helmet of the
    1940s-60s: a round dome with padded ribs running front to back, a thick padded roll over the brow, leather ear
    flaps hanging over the ears, goggles strapped on the front above the brow. Colours: cap (the leather),
    goggle (the goggles' frame, default a grey metal), strap (default a dark olive web strap).
    The goggles are named capgog* so get() hides them when he turns away, like a cap's peak."""
    col, ww = o["cap"], 0.55; zt, zf = top + 0.16 * HH, top - 0.29 * HH; zl = zf - 0.4 * HH
    for s in (-1, 1):                                       # the ear flaps first (behind the dome): from the dome's side down over the ear, a round bottom
        xs = sorted([s * (0.39 + 0.19 * i / 10) for i in range(11)]); xc, hw = s * 0.485, 0.095
        u = lambda x: max(0.0, 1 - ((x - xc) / hw) ** 2)
        between(c, f"helmetflap{'LR'[s > 0]}", [(x, zf + 0.06) for x in xs], [(x, zl - 0.07 * math.sqrt(u(x))) for x in xs], shade(col, 0.92))
        c.ink(f"helmetflapseam{'LR'[s > 0]}", stroke([(xc - s * 0.035, zf - 0.02), (xc - s * 0.03, zl - 0.02)], 0.018), shade(col, 0.6))
    dome = [(ww * math.cos(math.pi * (1 - i / 16)), zf + (zt - zf) * math.sin(math.pi * (1 - i / 16)) ** 0.75) for i in range(17)]
    low = [(x, zf + 0.02 * (1 - (x / ww) ** 2)) for x, _ in dome]
    between(c, "helmet", dome, low, col)
    c.ink("helmetshade", dome[10:] + low[10:][::-1], shade(col, 0.8))
    for xr in (-0.36, -0.12, 0.12, 0.36):                   # the padded ribs, front to back over the top: seen from the front, lines bowing out
        c.ink(f"helmetrib{xr:+.2f}", stroke(bend((xr, zf + 0.03), (xr * 1.12, zf + 0.55 * (zt - zf)), (xr * 0.55, zt - 0.05 - 0.1 * abs(xr)), 10), 0.022, 0.012), shade(col, 0.62))
    c.ink("helmetroll", stroke([(x, z + 0.012) for x, z in low[1:-1]], 0.075), shade(col, 1.18))      # the padded roll over the brow
    c.ink("helmetrollline", stroke([(x, z - 0.02) for x, z in low[2:-2]], 0.016), shade(col, 0.55))
    zg = zf + 0.2                                            # the goggles: a strap round the dome, two round lenses on it
    c.ink("helmetstrap", stroke([(x, zg + 0.05 * (1 - (x / ww) ** 2)) for x in (ww * (i / 10 - 1) * 0.98 for i in range(21))], 0.06), o.get("strap", "#4a4a34"))
    fr = o.get("goggle", "#8a8c88")
    for s in (-1, 1):
        cx, cz = s * 0.16, zg + 0.045
        c.ink(f"capgogink{'LR'[s > 0]}", ellipse(0.145, 0.118, 32, cx, cz), T.INK)
        c.ink(f"capgogframe{'LR'[s > 0]}", ellipse(0.125, 0.1, 32, cx, cz), fr)
        c.ink(f"capgoglens{'LR'[s > 0]}", ellipse(0.085, 0.068, 32, cx, cz), "#9cbcc8")
        c.ink(f"capgogglint{'LR'[s > 0]}", stroke([(cx - 0.045, cz + 0.02), (cx - 0.015, cz + 0.045)], 0.022), "#eef6f8")
    c.ink("capgogbridge", stroke([(-0.04, zg + 0.05), (0.04, zg + 0.05)], 0.035), fr)


def brodie(c, o, top):
    """hat "brodie": the British WW1 steel helmet (Brodie Mk I, 1915-16; peegun 2026-11-30, the user: "Yes, Brodie").
    A shallow round bowl on a wide flat brim that sticks out past the head all round, worn level and high on the head:
    the brim sits on the forehead above the brows, so the face shows whole under it. From the front the brim reads as a
    thin wide lens shape (its underside a darker band), the bowl as a low dome narrower than the brim, the rolled rim
    as a dark line along the brim's edge. Sizes in head units, by the real helmet: the brim ~1.4 x the head's width,
    the bowl ~1.05 x, the bowl's height ~0.27 of the head."""
    col = o["cap"]; zb = top - 0.27 * HH; wb, tb = 0.74, 0.05 * HH; wt, ht = 0.55, 0.27 * HH
    dr = lambda x: -0.045 * (x / wb) ** 2                    # the brim tips down toward its ends, like the real one (a level brim read as a safari hat)
    # the brim: a thin lens, the front edge sagging a little toward the lens, its underside a darker band
    upper = [(x, zb + dr(x) + 0.45 * tb * math.sin(math.pi * (1 - i / 20))) for i in range(21) for x in [wb * math.cos(math.pi * (1 - i / 20))]]
    lower = [(x, zb + dr(x) - tb * math.sin(math.pi * (1 - i / 20))) for i in range(21) for x in [wb * math.cos(math.pi * (1 - i / 20))]]
    between(c, "helmetbrim", upper, lower, shade(col, 0.82))
    c.ink("helmetbrimunder", stroke([(x, z + 0.25 * tb) for x, z in lower[2:-2]], 0.026), shade(col, 0.6))
    dome = [(wt * math.cos(math.pi * (1 - i / 16)), zb + 0.3 * tb + ht * math.sin(math.pi * (1 - i / 16)) ** 0.75) for i in range(17)]
    base = [(x, zb + 0.3 * tb) for x, _ in dome]
    between(c, "helmet", dome, base, col)
    c.ink("helmetshade", dome[10:] + base[10:][::-1], shade(col, 0.8))
    c.ink("helmetrim", stroke([(x, z - 0.004) for x, z in lower[1:-1]], 0.022), shade(col, 0.55))
    c.ink("helmetgloss", stroke([(-0.27, zb + 0.72 * ht), (-0.08, zb + 0.93 * ht)], 0.028), mixh(col, "#f2f4ff", 0.4))


def fedora(c, o, top):
    """a soft felt hat: wide brim, pinched crown, darker band (from the look of the cast sheet, not engine numbers)"""
    col, zb = o["cap"], top - 0.2 * HH
    c.shaded("hatbrim", ellipse(0.62, 0.07, 40, 0.0, zb), shade(col, 0.8), SH_FELT, off=0.2, soft=0.05, ink=0.02, rings=3)
    crown = [(-0.37, zb + 0.01), (-0.33, zb + 0.3), (-0.2, zb + 0.4), (-0.02, zb + 0.34), (0.16, zb + 0.41), (0.32, zb + 0.31), (0.37, zb + 0.01)]
    c.shaded("hatcrown", _arc(zb + 0.01, 0.37, 0.025)[::-1][1:-1] + [crown[0]] + bend(crown[0], crown[1], crown[2], 6)[1:] + bend(crown[2], crown[3], crown[4], 6)[1:] + bend(crown[4], crown[5], crown[6], 6)[1:],
             col, ink=0.02, rings=8)
    c.ink("hatband", [(-0.36, zb + 0.02), (0.36, zb + 0.02), (0.35, zb + 0.11), (-0.35, zb + 0.11)], shade(col, 0.6))


def boater(c, o, top):
    """a straw boater (the Mirror man, Horse Race f225; the numbers are toon_bl.study's): a thin dark brim 0.68 of the head wide,
    a low crown 0.43 wide and 0.2 high in the cap colour, a pale band round its lower half, sitting on top of the head, a little crooked"""
    col, zb, t = o["cap"], top - 0.02, math.radians(o.get("hat_tilt", 0.0))
    spin = lambda pts: [(x * math.cos(t) - z * math.sin(t), zb + x * math.sin(t) + z * math.cos(t)) for x, z in pts]
    c.shaded("hatbrim", spin(ellipse(0.325, 0.042, 48)), o.get("brim_col", "#2a2030"), ink=0.016, rings=3)
    c.shaded("hatcrown", spin(blob(0.205, 0.095, 6, 6, egg=-0.04, seed=2, cz=0.11, n=48)), col, (0.62, 0.62, 0.7), off=0.13, soft=0.03, ink=0.018, rings=8)  # lint:ok
    c.ink("hatband", spin([(-0.198, 0.02), (0.198, 0.02), (0.2, 0.105), (-0.2, 0.105)]), o.get("band", shade(col, 0.5)))


def hair(c, o, hp, top, a):
    """hair drawn ON the head: everything of the head above a hair line. part "lock" = parted high on screen right,
    the forelock down over the screen-left brow (Hitler); plain = a wavy line across the forehead; long_hair = to the jaw"""
    col = o["hair"]
    if o.get("part") == "lock": line = lambda x: top * (0.26 + 0.16 * math.sin(2.4 * (x / a) + 0.55) - 0.2 * max(0.0, abs(x / a) - 0.72) / 0.28)
    elif o.get("part") == "sweep":                          # low at the screen-left edge, up to a parting left of the middle, then one long sweep down to the screen-right edge
        def line(x):
            u = max(-1.0, min(1.0, x / a))
            return top * (0.16 + 0.48 * ((u + 1) / 0.65) ** 0.8 if u < -0.35 else 0.64 - 0.54 * ((u + 0.35) / 1.35) ** 1.6)
    else: line = lambda x: top * (0.48 + 0.045 * math.sin(17 * x) - 0.5 * max(0.0, abs(x / a) - 0.6) / 0.4)
    big = [(1.035 * x, 1.035 * z) for x, z in hp]; n = len(big)
    cap = [p for p in big[n // 2:] + big[:1] if p[1] > max(0.03, line(p[0] / 1.035))]      # blob() runs right, bottom, left, top: the second half is the top, left to right
    x0, x1 = cap[0][0], cap[-1][0]
    edge = [(x1 + (x0 - x1) * i / 24, max(0.03, line((x1 + (x0 - x1) * i / 24) / 1.035))) for i in range(1, 24)]
    patch(c, "hair", cap + edge, col, 0.016)
    if o.get("part") == "sweep":                            # the parting, and strand lines following the sweep
        xp = -0.35 * a; zt = max(span_z(hp, xp)); c.ink("hairpart", stroke([(xp, line(xp)), (xp + 0.012, line(xp) + 0.55 * (zt - line(xp)))], 0.014), shade(col, 0.45))
        for k in range(4):
            xs = [a * (-0.22 + 1.02 * i / 9) for i in range(10)]
            c.ink("hairstrand", stroke([(x, line(x) + (k + 1) / 5.5 * (max(span_z(hp, x)) - line(x))) for x in xs], 0.004, 0.004, 0.013), mixh(col, "#ffd9a0", 0.32))
    elif sum(rgb(col)) < 1.5: c.ink("hairsheen", stroke([(-0.5 * a + 0.3 * a * i / 8, top * (0.78 + 0.1 * i / 8)) for i in range(9)], 0.022), mixh(col, "#ffffff", 0.22))


# ---------------------------------------------------------------- a person ----------------------------------------------------------------
def person(name, o, seed=3):
    """draw one person from an outfit dict, with every face, shut-eye lines and talk mouths on board"""
    c = T.Card(name, seed)
    a_px, torso, legs, tw = BUILD[o.get("build", "adult")]; fat, f = o.get("build") == "fat", o.get("face", {})
    c.k = a_px / 118.0                                      # this person's head against an adult's (stage.actor scales the card by it)
    bot = CHIN - HH * torso; sole = bot - HH * legs; Ta, Tb = tw / 2 / 1.06, 0.45 * (torso + 0.25)
    skin, cloth = o.get("skin", "#f9eee0"), o.get("suit") or o.get("vest") or o["jacket"]
    dk = shade(cloth, 0.6)
    # legs: hips 0.15 from the middle, feet 0.22 (engine), the knee halfway; real trousers are a tube 0.15 wide in the cloth colour
    leg = dict(w=0.15, col=mixh(o["pants"], "#9a9ab4", 0.22), hi=mixh(o["pants"], "#e4f4ff", 0.5), core=0.85, foot_w=0.085) if o.get("trousers") else {}
    for s in (-1, 1):
        hip, ank = (s * 0.15, bot + 0.12 * HH), (s * 0.22, sole + 0.04)
        c.limb2(f"leg{s}", hip, ((hip[0] + ank[0]) / 2 + s * 0.012, (hip[1] + ank[1]) / 2), ank, foot=s * 0.11, foot_col=o["boots"], **leg)
    shz, out = CHIN - 0.12 * HH, (0.14, 0.09)                # how far the elbow and the hand hang out from the shoulder
    squat, slim = o.get("build") == "squat", o.get("build") == "slim"
    body = blob(Ta, Tb, 2.6 if fat else 3.4 if squat else 3.0 if slim else 2.2, 2.05 if fat else 3.0 if squat else 2.6, egg=0.3 if fat else 0.05 if squat else 0.07 if slim else 0.17 if o.get("build") == "stout" else 0.12, asym=0.03, rot=math.radians(-1.5), noise=0.006, seed=seed + 7, cz=bot + Tb)
    K = o.get("arm_k", 1.0)                                 # ARM LENGTH (2026-12-03, pee-gun, the user: "Human-length arms"): 1.0 = the old 0.41 m (shoulder to wrist on a
                                                            # 1.88 m man, the wrist at his waist); 1.5 = a real man's 0.60 m, the wrist at his crotch when it hangs
    def arm(s):
        sh = (s * 0.85 * Ta, shz); el, ha = (sh[0] + s * out[0] * K, shz - 0.34 * K), (sh[0] + s * out[1] * K, shz - 0.7 * K)
        if fat:                                             # a fat body is an egg, narrow under the chin and widest at the belly. A shoulder at 0.85 of the BELLY's half width hung in the
            zs = shz - FAT_SH; E = lambda z: span(body, z)[s > 0]      # air beside the neck: a raised arm floated loose beside the head (the Bell test's sheriff, the user: "the hands were disconnected")
            Ez = lambda z: E(max(z, bot + 0.03))           # (a long arm hangs below the egg: its span is read at the egg's bottom)
            sh = (0.97 * E(zs), zs); el, ha = (Ez(zs - 0.3 * K) + s * 0.1, zs - 0.3 * K), (Ez(zs - 0.62 * K) + s * 0.07, zs - 0.62 * K)      # so: the shoulder ON the egg's slope, the arm hanging just clear of the belly
        c.limb2(f"arm{s}", sh, el, ha, hand=0.057, hand_col=o.get("hand"))
    arm(1)
    if o.get("dress"):                                      # a skirt from the waist to the hem (engine hem: head heights below the torso)
        zh = bot - o.get("hem", 0.7) * HH
        c.shaded("skirt", [(-0.8 * Ta, bot + 0.3), (0.8 * Ta, bot + 0.3), (1.25 * Ta, zh), (0.4 * Ta, zh - 0.03), (-0.4 * Ta, zh - 0.03), (-1.25 * Ta, zh)], o["dress"], T.SH_BODY, off=0.3, soft=0.06, ink=0.03, light=T.LIGHT_H, rings=8)
    c.shaded("body", body, cloth, T.SH_BODY, off=o.get("body_shadow", 0.8 * Ta), soft=0.1 * Ta, hl=0.2 * Ta, hl_col=mixh(cloth, "#e4f4ff", 0.42), light=T.LIGHT_H, rings=36)
    W = lambda z: span(body, z)
    def at_lon(lon, draw):                                  # draw things, then mark them as sitting at this longitude round the body
        before = set(c.coll.all_objects); draw()
        new = [ob for ob in c.coll.all_objects if ob not in before]; recentre(new, 0.9 * Ta * math.sin(lon))
        for ob in new: ob["lon"], ob["r"] = lon, 0.9 * Ta
    # ---- the belt goes round the body (it does not turn away), everything else on the chest is `front`
    if o.get("sam"):
        zb = bot + 0.16 * HH; (a0, a1), (b0, b1) = W(zb - 0.035), W(zb + 0.035)
        c.ink("belt", [(a0 + 0.02, zb - 0.035), (a1 - 0.02, zb - 0.035), (b1 - 0.02, zb + 0.035), (b0 + 0.02, zb + 0.035)], o["sam"])
        c.ink("beltline", stroke([(a0 + 0.03, zb + 0.022), (a1 - 0.03, zb + 0.022)], 0.008), mixh(o["sam"], "#ffffff", 0.3))
    if o.get("vest") and not o.get("suit"):                 # the shirt showing in the V of a tunic or a vest (engine: 0.1 Ta wide at 0.5 HH below the chin)
        vt, vl, vb = o.get("v", (0.3, 0.5, 0.1))            # the V: half width at the top (body half-widths), length (head heights), half width at the bottom
        c.ink("tieshirt", [(-vt * Ta, CHIN + 0.04), (vt * Ta, CHIN + 0.04), (vb * Ta, CHIN - vl * HH), (-vb * Ta, CHIN - vl * HH)], o["jacket"])
        for s in (-1, 1): c.ink("tielapel", stroke([(s * vt * Ta, CHIN + 0.02), (s * vb * Ta, CHIN - vl * HH)], 0.012), shade(cloth, 0.7))
    if o.get("suit"):                                       # Churchill: the waistcoat and shirt between the open fronts of the coat, satin lapels
        z1 = bot + 0.3
        c.ink("tievest", [(-0.3 * Ta, CHIN + 0.04), (0.3 * Ta, CHIN + 0.04), (0.36 * Ta, z1), (-0.36 * Ta, z1)], o["vest"])
        c.ink("tieshirt", [(-0.2 * Ta, CHIN + 0.04), (0.2 * Ta, CHIN + 0.04), (0.0, CHIN - 0.4 * HH)], o["jacket"])
        for s in (-1, 1):
            c.ink("tielapel", [(s * 0.3 * Ta, CHIN + 0.04), (s * 0.5 * Ta, CHIN - 0.05), (s * 0.44 * Ta, CHIN - 0.34), (s * 0.3 * Ta, CHIN - 0.62), (s * 0.3 * Ta, CHIN - 0.3)], shade(o["suit"], 1.5))
            c.ink("tiefront", stroke([(s * 0.3 * Ta, CHIN - 0.6), (s * 0.36 * Ta, z1)], 0.012), shade(o["suit"], 0.55))
    if o.get("open_shirt"):                                 # the jacket hangs open: a shirt panel down the middle, striped if asked, the jacket's edges either side
        zt, zl = CHIN + 0.04, bot + 0.05; wt, wl = 0.1, 0.13
        c.ink("tieshirt", [(-wt, zt), (wt, zt), (wl, zl), (-wl, zl)], o["open_shirt"])
        for k in (-0.45, 0.45):
            if o.get("stripes"): c.ink("tiestripe", stroke([(k * wt, zt), (k * wl, zl)], 0.04), o["stripes"])
        for sd in (-1, 1): c.ink("tielapel", stroke([(sd * wt, zt), (sd * wl, zl)], 0.02), T.INK)
    if o.get("lanyard"):                                    # two cords from the neck to a badge on the chest
        zb2 = CHIN - 0.62 * HH
        for sd in (-1, 1): c.ink("badgecord", stroke([(sd * 0.1, CHIN + 0.02), (-0.04 + sd * 0.015, zb2 + 0.08)], 0.036), o["lanyard"])
        patch(c, "badgecard", rect(-0.13, zb2 - 0.14, 0.05, zb2 + 0.08), "#f4f2ea", 0.014)
        for i in range(6): c.ink("badgebars", rect(-0.105 + i * 0.024, zb2 - 0.12, -0.093 + i * 0.024, zb2 - 0.05), "#2a2630")
    if o.get("tie"):
        patch(c, "tie", [(-0.03, CHIN - 0.02), (0.03, CHIN - 0.02), (0.045, CHIN - 0.72 * HH), (0.0, CHIN - 0.8 * HH), (-0.045, CHIN - 0.72 * HH)], o["tie"], 0.008)
    if o.get("bow"):                                        # a bow tie under the chin (engine: wings 0.055 HH high)
        bs = o.get("bow_size", 1.0)
        if o.get("bow_style") == "puffy":
            zw = CHIN - 0.135
            for sd in (-1, 1):
                wing = [(sd * x, z + zw) for x, z in ((0.03, 0.04), (0.11, 0.09), (0.19, 0.10), (0.215, 0.065), (0.22, 0.0), (0.215, -0.065), (0.19, -0.10), (0.11, -0.09), (0.03, -0.04))]
                c.shaded(f"bow{sd}", wing, o["bow"], T.SH_BODY, off=0.07, soft=0.02, ink=0.02, rings=6, light=T.LIGHT_H)
                for dx, dz in ((0.085, 0.025), (0.14, 0.055), (0.185, 0.03), (0.11, -0.03), (0.175, -0.025), (0.14, -0.065)):
                    c.ink(f"bowdot{sd}", ellipse(0.02, 0.02, 12, sd * dx, dz + zw), o.get("dots", "#ffffff"))
            c.shaded("bowknot", blob(0.05, 0.053, 4, 4, seed=3, cz=zw, n=32), shade(o["bow"], 0.94), T.SH_BODY, off=0.03, soft=0.01, ink=0.02, rings=4)
        for s in (() if o.get("bow_style") == "puffy" else (-1, 1)):
            patch(c, f"bow{s}", [(0.0, CHIN - 0.06), (s * 0.13 * bs, CHIN - 0.06 + 0.055 * HH * bs), (s * 0.12 * bs, CHIN - 0.06 - 0.055 * HH * bs)], o["bow"], 0.01)
            if o.get("dots"):
                for dx, dz in ((0.06, 0.012), (0.095, -0.016), (0.1, 0.03)): c.ink(f"bowdot{s}", ellipse(0.009 * bs, 0.009 * bs, 8, s * dx * bs, CHIN - 0.06 + dz * bs), o["dots"])
        if o.get("bow_style") != "puffy": c.ink("bowknot", ellipse(0.034 * bs, 0.036 * bs, 14, 0.0, CHIN - 0.06), shade(o["bow"], 0.8))
    first = o.get("first_button", 0.86 if o.get("tie") else 0.6)      # buttons down the front (engine: every 0.15 HH)
    if o.get("vest") or o.get("pockets") or o.get("dress"):
        for i in range(4):
            z = CHIN - (first + i * 0.15) * HH
            if z > bot + 0.08 * HH + (0.1 if o.get("sam") else 0.0):
                br = o.get("button_r", 0.03); c.ink("button", ellipse(br, br, 12, 0.0, z)); c.ink("buttonc", ellipse(br - 0.008, br - 0.008, 12, 0.0, z), o.get("buttons", "#9aa0a8"))
    if o.get("pockets"):                                    # four patch pockets (engine: at longitudes 0.55 / 0.62, 0.24 and 0.7 HH below the chin)
        for s in (-1, 1):
            for lon, z0, h in ((0.55, 0.24, 0.2), (0.62, 0.7, 0.26)):
                x, zt, hw = s * 0.9 * Ta * math.sin(lon), CHIN - z0 * HH, 0.2 * Ta
                def pocket(x=x, zt=zt, hw=hw, h=h):
                    c.ink("sidepocket", stroke(rect(x - hw, zt - h * HH, x + hw, zt) + [(x - hw, zt - h * HH)], 0.012), dk)
                    c.ink("sideflap", stroke([(x - hw, zt - 0.3 * h * HH), (x, zt - 0.42 * h * HH), (x + hw, zt - 0.3 * h * HH)], 0.011), dk)
                    c.ink("sidebtn", ellipse(0.014, 0.014, 8, x, zt - 0.3 * h * HH), o.get("buttons", "#9aa0a8"))
                at_lon(s * lon, pocket)
    if o.get("tabs"):                                       # collar tabs either side of the chin (engine: 0.3 Ta out, 0.14 Ta wide)
        for s in (-1, 1):
            x, hw = s * 0.3 * Ta, 0.14 * Ta + 0.01
            def tab(x=x, hw=hw, s=s):
                patch(c, f"sidetab{s}", rect(x - hw, CHIN - 0.02 * HH - 0.045 * HH, x + hw, CHIN - 0.02 * HH + 0.035 * HH), o["tabs"], 0.009)
                if o.get("ribbons"): c.ink("sidetabg", stroke([(x - 0.6 * hw, CHIN - 0.03 * HH), (x + 0.6 * hw, CHIN - 0.03 * HH)], 0.012), "#e2b14a")
            at_lon(s * math.asin(0.3 / 0.9), tab)
    xl = 0.9 * Ta * math.sin(0.55)                          # his left breast (screen right)
    if o.get("iron"):                                       # the Iron Cross on the left pocket (engine: 0.4 HH below the chin)
        z = CHIN - 0.4 * HH
        def cross():
            for w, col in ((0.05, "#c8ccd2"), (0.036, "#1e1c22")):
                c.ink("sidecross", rect(xl - w, z - 0.36 * w, xl + w, z + 0.36 * w), col); c.ink("sidecross2", rect(xl - 0.36 * w, z - w, xl + 0.36 * w, z + w), col)
        at_lon(0.55, cross)
    def ribbons():                                          # medal ribbons, three to a row, above the left pocket (engine: rows 0.042 HH apart)
        for i, r in enumerate(o["ribbons"]):
            row, col, n = i // 3, i % 3, min(3, len(o["ribbons"]) - (i // 3) * 3); rw, rh = min(0.13 * Ta, 0.036), 0.017 * HH
            x, z, cs = xl + (col - (n - 1) / 2) * rw * 2.05, CHIN - (0.19 - row * 0.042) * HH, r.split("/")
            c.ink("sideribbon.o", rect(x - rw - 0.006, z - rh - 0.006, x + rw + 0.006, z + rh + 0.006))
            for j, cc in enumerate(cs): c.ink("sideribbon", rect(x - rw + 2 * rw * j / len(cs), z - rh, x - rw + 2 * rw * (j + 1) / len(cs), z + rh), cc)
    if o.get("ribbons"): at_lon(0.55, ribbons)
    if o.get("sam"):
        zb = bot + 0.16 * HH
        patch(c, "badgebuckle", rect(-0.045, zb - 0.045, 0.045, zb + 0.045), "#d9b24a", 0.01); c.ink("badgebuckle2", rect(-0.022, zb - 0.022, 0.022, zb + 0.022), o["sam"])
        if o.get("cross"):                                  # the Sam Browne's cross strap: over his right shoulder down to the belt at his left hip
            c.ink("badgestrap", stroke([(-0.55 * Ta, CHIN - 0.03), (0.6 * Ta, zb + 0.03)], 0.045), o["sam"])
            c.ink("badgestrap2", stroke([(-0.55 * Ta + 0.012, CHIN - 0.02), (0.6 * Ta + 0.012, zb + 0.04)], 0.008), mixh(o["sam"], "#ffffff", 0.3))
    if o.get("square"): at_lon(0.62, lambda: patch(c, "sidesquare", [(xl * 1.1 - 0.06, CHIN - 0.3 * HH - 0.03), (xl * 1.1 - 0.035, CHIN - 0.3 * HH + 0.045), (xl * 1.1 - 0.005, CHIN - 0.3 * HH), (xl * 1.1 + 0.025, CHIN - 0.3 * HH + 0.05), (xl * 1.1 + 0.06, CHIN - 0.3 * HH - 0.03)], o["square"], 0.009))
    if o.get("chain"):                                      # a gold watch chain from a waistcoat button across to the pocket
        exk, sag, zc = o.get("chain_run", (0.42, 0.13, 0.75))      # how far across (body half-widths), how deep it hangs and how far under the chin (head heights)
        z = CHIN - zc * HH; ex = exk * Ta; run = bend((0.0, z), (0.5 * ex, z - 2 * sag * HH), (ex, z + 0.02 * HH), 12)
        if o.get("chain_links"):                            # drawn link by link: a dark ring and a gold middle for each
            for x, zz in run: c.ink("badgechain", ellipse(0.03, 0.03, 10, x, zz))
            for x, zz in run: c.ink("badgechain", ellipse(0.019, 0.019, 10, x, zz), o["chain"])
            c.ink("badgechain2", ellipse(0.04, 0.04, 12, ex, z + 0.02 * HH)); c.ink("badgechain2", ellipse(0.03, 0.03, 12, ex, z + 0.02 * HH), o["chain"])
        else:
            c.ink("badgechain", stroke(run, 0.02), o["chain"]); c.ink("badgechain2", ellipse(0.03, 0.03, 12, ex, z + 0.02 * HH), shade(o["chain"], 0.8))
    if o.get("slits"):                                      # small pocket slits: (side, head heights under the chin) each
        for i, (sd, zs) in enumerate(o.get("slit_at", ((-1, 0.22), (-1, 0.62), (1, 0.62)))):
            lon = sd * 0.7; x, zz = 0.9 * Ta * math.sin(lon), CHIN - zs * HH
            at_lon(lon, lambda x=x, zz=zz, i=i: patch(c, f"sideslit{i}", rect(x - 0.075, zz - 0.02, x + 0.075, zz + 0.02), o["slits"], 0.009))
    if o.get("collar"):                                     # the pilot's fur collar
        c.shaded("collar", [(-0.36 * Ta - 0.1, CHIN - 0.02), (0.0, CHIN + 0.03), (0.36 * Ta + 0.1, CHIN - 0.02), (0.3 * Ta, CHIN - 0.2), (0.0, CHIN - 0.13), (-0.3 * Ta, CHIN - 0.2)], "#d8c8a8", T.SH_BODY, off=0.08, soft=0.03, ink=0.02, rings=4)
    arm(-1)
    # ---- the head: the engine's bean shaped by the outfit's face (narrow, long, taper, jaw); the layout keeps the plain head's place
    a = 0.477 * f.get("narrow", 1.0); b = 0.448 * f.get("long", 1.0)
    hp = blob(a, b, 1.75, f.get("jaw", 2.3), egg=f.get("taper", -0.12), asym=0.07, rot=math.radians(-3), noise=0.006, seed=seed)
    top = max(z for _, z in hp); c.head_pts = hp
    if o.get("long_hair"): c.shaded("hairside", blob(a * 1.16, b * 1.02, 2.0, 2.6, egg=0.12, seed=seed + 2, cz=-0.05), o["hair"], SH_HAIR, off=0.12, soft=0.05, ink=0.03, rings=8)
    if f.get("ears"):
        for s in (-1, 1): c.shaded(f"ear{s}", ellipse(0.062, 0.095, 20, s * (a + 0.012), -0.02), skin, T.SH_SKIN, off=0.02, soft=0.02, ink=0.026, rings=3)
    if o.get("tufts"):                                      # Churchill: grey tufts at the temples under the hat
        for s in (-1, 1): c.shaded(f"hairside{s}", ellipse(0.045, 0.075, 20, s * (a + 0.005), 0.13), o["tufts"], SH_HAIR, off=0.02, soft=0.02, ink=0.022, rings=3)
    c.shaded("head", hp, skin, T.SH_SKIN, off=0.3 * a, soft=0.13 * a, light=T.LIGHT_HEAD, rings=28)
    if o.get("side_hair"):                                  # hair at the screen-right side of the head, from under the hat to nearly half way down, ragged below
        edge = [q for q in hp[len(hp) * 3 // 4:] + hp[:1] if q[0] > 0.5 * a]
        patch(c, "hairside_r", edge + [(0.84 * a, -0.04 * b), (0.8 * a, 0.12 * b), (0.7 * a, 0.06 * b), (0.66 * a, 0.24 * b), (0.56 * a, 0.3 * b), (0.5 * a, 0.62 * b)], o["side_hair"], 0.012)
    # ---- fixed on the face (they slide with it in a turn)
    mx, my, y0 = T.FX + 0.01, -0.185 + T.FZ, -0.185 + T.FZ + 0.075
    if f.get("nose"): c.ink("nose", stroke(bend((mx + 0.012, -0.005 + T.FZ), (mx + 0.05, -0.05 + T.FZ), (mx + 0.014, -0.068 + T.FZ), 10), 0.012, 0.012, 0.016), shade(skin, 0.68))
    if f.get("folds"):
        for s in (-1, 1): c.ink(f"fold{s}", stroke(bend((mx + s * 0.10, my + 0.09), (mx + s * 0.2, my + 0.0), (mx + s * 0.14, my - 0.07), 10), 0.02), shade(skin, 0.68))
    if o.get("moustache"):
        k, kind, col = (1.15 if o.get("build") in ("stout", "fat") else 1.0), o.get("stache", "bar"), o["moustache"]
        side = {"walrus": ((0.01, 0.055), (0.12 * k, 0.065), (0.22 * k, 0.025), (0.26 * k, -0.07), (0.19 * k, -0.06), (0.10 * k, -0.04), (0.01, -0.025)),      # raised 0.02-0.03 (note #52)
                "neat": ((0.01, 0.015), (0.08 * k, 0.026), (0.14 * k, -0.005), (0.165 * k, -0.055), (0.11 * k, -0.046), (0.05, -0.036), (0.01, -0.026)),
                "bar": ((0.01, 0.015), (0.09 * k, 0.022), (0.17 * k, -0.005), (0.22 * k, 0.05), (0.21 * k, -0.025), (0.14 * k, -0.05), (0.05, -0.034), (0.01, -0.024))}
        if kind == "brush": patch(c, "stache", [(mx - 0.065, y0 + 0.03), (mx + 0.065, y0 + 0.03), (mx + 0.075, y0 - 0.045), (mx - 0.075, y0 - 0.045)], col, 0.013)   # the toothbrush, as wide as the nose
        else:
            for s in (-1, 1): patch(c, f"stache{s}", [(mx + s * x, y0 + z) for x, z in side[kind]], col, 0.013)
    if o.get("glasses"):
        for s in (-1, 1): c.ink(f"glasses{s}", stroke(ellipse(0.098, 0.098, 28, T.FX + s * T.EX, T.EZ - 0.03 + T.FZ) + [(T.FX + s * T.EX + 0.098, T.EZ - 0.03 + T.FZ)], 0.02), o["glasses"])
        c.ink("glassesb", stroke([(T.FX - T.EX + 0.098, T.EZ - 0.02 + T.FZ), (T.FX + T.EX - 0.098, T.EZ - 0.02 + T.FZ)], 0.018), o["glasses"])
    # ---- every face rides on the card (only one shows), a narrow head pulls the face together (engine nk)
    n0 = len(c.coll.all_objects)
    for nm, fn in T.FACES.items():
        fn(c)
        for ob in c.group.objects: ob.hide_render = ob.hide_viewport = nm != "calm"
    T.shut_lines(c); T.talk_mouths(c)
    if o.get("stache") == "walrus":                         # cannon note #52 "mouth still being overlapped": a walrus hangs over the mouth's whole height,
        for coll in c.coll.children:                         # so every open/talk mouth of its wearer sits lower, clear of it (the stache itself is raised below)
            if coll.name.split(".")[1].startswith(("face_", "talk_")):
                for ob in coll.objects:
                    if ob.name.split(".")[1].startswith(("mouth", "teeth", "tongue", "gap", "bite")): ob.location.z -= 0.075
    if o.get("moustache"):                                  # cannon notes #65 #69 (2026-11-26): every mouth layer was drawn IN FRONT of the moustache
        mouthy = [ob.location.y for ob in c.coll.all_objects   # (y -0.13..-0.46 vs the stache -0.114), so an open mouth painted over it. The stache now
                  if (ob.name.split(".") + [""])[1].startswith(("mouth", "teeth", "tongue", "gap", "bite"))]   # sits in front of every face's and talk mouth's layers
        front = min(mouthy) - 0.01 if mouthy else None
        st = [ob for ob in c.coll.all_objects if (ob.name.split(".") + [""])[1].startswith("stache")]      # (+ [""]: some parts have no dot: the range crew crashed)
        if front is not None and st:
            shift = front - min(ob.location.y for ob in st)
            for ob in st: ob.location.y += shift
    nk = min(1.0, f.get("narrow", 1.0))
    if nk < 1.0:
        for coll in c.coll.children:
            if coll.name.split(".")[1].startswith(("face_", "shut", "talk_")):
                for ob in coll.objects:
                    if ob.name.split(".")[1].startswith(("tint", "puff", "drop")): continue
                    for v in ob.data.vertices: v.co.x = T.FX + (v.co.x - T.FX) * nk
    # ---- hair or hat, in front of the face; the back of the head between them
    hat = o.get("hat")
    if hat == "hair": hair(c, o, hp, top, a)
    if o.get("back") and o["back"] != skin:                 # the back of the head: hair from the crown down to a skin nape; get() shows it only when he is turned away
        zc, N = -0.3 * b, 10; hx0, hx1 = 0.965 * min(x for x, _ in hp), 0.965 * max(x for x, _ in hp)
        for i in range(N):                                  # each slice has its own middle; get() opens them one by one (nothing shows from the front)
            xa, xb = hx0 + (hx1 - hx0) * i / N, hx0 + (hx1 - hx0) * (i + 1) / N
            xs = [xa - 0.004 + (xb - xa + 0.008) * k / 4 for k in range(5)]      # a hair of overlap, so no seam shows between slices
            topz = [0.975 * max(span_z(hp, min(hx1, max(hx0, x)))) for x in xs]; botz = [min(t, zc - 0.16 * (1 - (x / a) ** 2)) for t, x in zip(topz, xs)]
            ob = c._obj(f"backhair{i}", [(x, z) for x, z in zip(xs, topz)] + [(x, z) for x, z in zip(xs, botz)], [[k, k + 1, 6 + k, 5 + k] for k in range(4)], T.flat_mat(o["back"]))
            recentre([ob], (xa + xb) / 2); ob["u"] = ((xa + xb) / 2) / a; ob.scale.x = 0.0
    if hat == "visor": visor(c, o, top)
    elif hat == "bowler": bowler(c, o, top)
    elif hat == "stahl": stahl(c, o, top)
    elif hat == "pot": pot(c, o, top)
    elif hat == "tanker": tanker(c, o, top)
    elif hat == "brodie": brodie(c, o, top)
    elif hat == "fedora": fedora(c, o, top)
    elif hat == "boater": boater(c, o, top)
    c.root["joints"], c.root["k"], c.root["sole"] = json.dumps(c.joints), c.k, sole
    c.coll.asset_mark(); c.coll.asset_data.description = "cast: " + name
    return c


def faces_only():
    """every face as its own saved asset, on the bare measuring head"""
    c = T.Card("faces", seed=7); T.head(c)
    for nm, fn in T.FACES.items():
        fn(c); c.group.asset_mark(); c.group.asset_data.description = "face: " + nm
        for ob in c.group.objects: ob.hide_render = ob.hide_viewport = nm != "calm"
    return c


# ---------------------------------------------------------------- fetch ----------------------------------------------------------------
def names():
    with bpy.data.libraries.load(LIB) as (src, _): return sorted(n for n in src.collections if n in OUTFITS)


def get(name, rig=True):
    """one person out of library.blend, as a Card the motion pack and the stage take as they are"""
    import motions as M
    with bpy.data.libraries.load(LIB) as (src, dst):
        have = name in src.collections
        if have: dst.collections = [name]
        elif name not in OUTFITS: raise KeyError(f"no '{name}' in the library or in OUTFITS: " + ", ".join(sorted(n for n in src.collections if n in OUTFITS)))
    if have:
        coll = dst.collections[0]; bpy.context.scene.collection.children.link(coll)
        c = T.Card.__new__(T.Card); c.name, c.coll, c.group, c.layer, c.rs = coll.name, coll, coll, 9999, random.Random(1)
        c.root = next(ob for ob in coll.objects if ob.type == 'EMPTY')
        c.joints = {k: tuple(tuple(p) for p in v) for k, v in json.loads(c.root["joints"]).items()}; c.k = c.root["k"]
        coll["outfit"] = name; coll["drawn_light"] = "R" if LIB.endswith("library_R.blend") else "L"      # match_light() swaps the drawn shade by these
        for i, ob in enumerate(coll.all_objects): ob["lib_i"] = i
    else:                                                   # a film's own person (an outfit table added to OUTFITS, not saved yet): drawn now
        c = person(name, OUTFITS[name], seed=11 + sum(map(ord, name)) % 50); coll = c.coll
        coll["outfit"] = name; coll["fresh"] = 11 + sum(map(ord, name)) % 50; coll["drawn_light"] = "R" if T.LIGHT[0] > 0 else "L"
        for i, ob in enumerate(coll.all_objects): ob["lib_i"] = i
    if rig:
        arm = M.rig(c, roles=ROLES)
        A = "radians(a)"
        def drive(ob, path, i, expr):
            d = ob.driver_add(path, i).driver; v = d.variables.new(); v.name, v.type = "a", 'SINGLE_PROP'
            v.targets[0].id, v.targets[0].data_path = arm, '["turn"]'; d.expression = expr
        us = sorted(ob["u"] for ob in coll.all_objects if ob.type == 'MESH' and ob.name.split(".")[1].startswith("backhair") and "u" in ob)
        ramp = 1.0 / max(0.02, (us[-1] - us[0]) / (len(us) - 1)) if len(us) > 1 else 14.0      # one slice opens while the edge crosses ITS width: a steady edge (14 = a burst then a pause every ~8 deg)
        for ob in coll.all_objects:
            if ob.type != 'MESH': continue
            tok = ob.name.split(".")[1]
            if tok.startswith("backhair"):                  # the back of the head: slices open one after another from the far side as he turns away (always inside the head's outline)
                s_ = f"max(0, min(1, {ramp:.3f} * (2 * max(0, min(1, (0.35 - cos({A})) / 1.2)) - 1 - {ob['u']:.3f} * max(-1, min(1, 20 * sin({A})))) + 0.5))"
                drive(ob, "scale", 0, s_)
                # NO SEAM (user 2026-12-04, smooth 360): a slice grew from its own middle, so the half-open one left a pale gap
                # on both sides (it opened and snapped shut every ~8 deg, 90-135). It now grows from the edge that touches the
                # slices already open (the side the opening comes from: sign of sin), so the hair spreads as one edge.
                h = (max(v.co.x for v in ob.data.vertices) - min(v.co.x for v in ob.data.vertices)) / 2
                drive(ob, "location", 0, f"{ob.location.x:.5f} - max(-1, min(1, 20 * sin({A}))) * (1 - {s_}) * {h:.5f}")
            elif tok.startswith(("cappeak", "capcord", "capcock", "capeagle", "capbadge", "capgloss", "capgog")):      # the front of a cap is gone from behind (capgog: the tanker's goggles)
                drive(ob, "scale", 0, f"max(0, min(1, 0.5 + 1.5 * cos({A})))")
            elif "lon" in ob:                               # a pocket, a medal: round the body by the engine's rule, x = r sin(turn + longitude), narrowing as it turns away
                lon, r = ob["lon"], ob["r"]
                drive(ob, "location", 0, f"{r:.4f} * sin({A} + {lon:.4f})"); drive(ob, "scale", 0, f"max(0, cos({A} + {lon:.4f})) / {math.cos(lon):.4f}")
    return c


def match_light(sc=None, cam=None):
    """THE DRAWN SHADE FOLLOWS THE SUN (user 2026-11-29: "the shadow textures of the characters are painted so when light
    sources are there the shadows are kind of opposite direction"). The shade is baked into each drawing (library.blend =
    light from the upper LEFT, library_R.blend = the same cast drawn with it from the RIGHT; rebuild _R whenever
    library.blend is rebuilt: CHAR_LIGHT=R blender ... cast.py -- build <film people.py>). At the end of a shot: if the
    sun is on the other side of the frame from the loaded drawings, every person's colours (and the limb stripes, which
    are offset toward the light) are copied from the other library onto the people in the shot; poses and keys untouched."""
    sc = sc or bpy.context.scene; cam = cam or sc.camera
    sun = next((o for o in sc.objects if o.type == "LIGHT" and o.data.type == "SUN" and not o.hide_render), None)
    if not sun or not cam: return
    f0 = sc.frame_current; sc.frame_set((sc.frame_start + sc.frame_end) // 2)
    side = sun.matrix_world.to_3x3().col[2].normalized().dot(cam.matrix_world.to_3x3().col[0].normalized())      # + = the sun is on the frame's right
    sc.frame_set(f0)
    want = "R" if side > 0.15 else "L"
    for coll in [c for c in bpy.data.collections if c.get("outfit") and c.get("drawn_light", "L") != want]:
        if "fresh" in coll:                 # drawn in the shot (a film's own person, not in a library): draw it again with the light mirrored
            flip = lambda v: (-v[0], v[1])
            keep = (T.LIGHT, T.LIGHT_H, T.LIGHT_HEAD, T.Card.shaded.__defaults__)
            if (T.LIGHT[0] > 0) != (want == "R"):
                T.LIGHT, T.LIGHT_H, T.LIGHT_HEAD = flip(T.LIGHT), flip(T.LIGHT_H), flip(T.LIGHT_HEAD)
                d_ = list(T.Card.shaded.__defaults__); d_[-1] = flip(d_[-1]); T.Card.shaded.__defaults__ = tuple(d_)
            st = random.getstate()             # a redraw must not move the dice (the blinks of every shot)
            try: other = person(coll["outfit"], OUTFITS[coll["outfit"]], seed=coll["fresh"]).coll
            finally: T.LIGHT, T.LIGHT_H, T.LIGHT_HEAD, T.Card.shaded.__defaults__ = keep; random.setstate(st)
        else:
            lib = os.path.join(HERE, "library_R.blend" if want == "R" else "library.blend")
            if not os.path.exists(lib): print("NOTE match_light: no", lib); return
            with bpy.data.libraries.load(lib) as (src, dst):
                if coll["outfit"] not in src.collections: print("NOTE match_light: not in", os.path.basename(lib), coll["outfit"]); continue
                dst.collections = [coll["outfit"]]
            other = dst.collections[0]
        theirs = list(other.all_objects); done = bad = 0
        for ob in [o for o in coll.all_objects if o.type == "MESH" and "lib_i" in o]:
            o2 = theirs[ob["lib_i"]] if ob["lib_i"] < len(theirs) else None
            if o2 is None or o2.type != "MESH" or len(o2.data.vertices) != len(ob.data.vertices): bad += 1; continue
            me, m2 = ob.data, o2.data; co = [0.0] * (3 * len(me.vertices)); m2.vertices.foreach_get("co", co); me.vertices.foreach_set("co", co)
            for at in m2.color_attributes:
                mine = me.color_attributes.get(at.name)
                if mine and len(mine.data) == len(at.data):
                    v = [0.0] * (4 * len(at.data)); at.data.foreach_get("color", v); mine.data.foreach_set("color", v)
            me.update(); done += 1
        for o2 in theirs:
            d = o2.data; bpy.data.objects.remove(o2)
            if d is not None and d.users == 0 and isinstance(d, bpy.types.Mesh): bpy.data.meshes.remove(d)
        for ch in list(other.children_recursive) + [other]: bpy.data.collections.remove(ch)
        coll["drawn_light"] = want; print("NOTE match_light", coll.name, "->", want, "parts", done, "unmatched", bad)


# ---------------------------------------------------------------- sheets ----------------------------------------------------------------
def _label(path, rows, title):
    """rows of rendered tiles under each other, with a title and a name under each figure: rows = [([png, ...], [(name, x share), ...])].
    Blender's Python has no picture library, so the pasting is done by the system Python (face_refs.py label)."""
    import subprocess
    spec = path + ".json"; json.dump({"out": path, "title": title, "rows": rows}, open(spec, "w"))
    subprocess.run(["python", os.path.join(HERE, "face_refs.py"), "label", spec], check=True)


def build(only=None, out=None):
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
    sheets = out or os.path.join(HERE, "out"); os.makedirs(sheets, exist_ok=True)
    out = os.path.join(HERE, "out_R" if os.environ.get("CHAR_LIGHT") == "R" else "out"); os.makedirs(os.path.join(out, "face_tiles"), exist_ok=True)      # the mirrored build never overwrites the approved face tiles
    cards = []
    for i, nm in enumerate(T.FACES):                        # each face alone on the bare head, for the side-by-side with its reference frame
        c = T.Card("tile_" + nm, seed=7); T.head(c); T.FACES[nm](c); c.root.location.x = 40 + 3 * i; cards.append(c)
        T.render_sheet(os.path.join(out, "face_tiles", nm + ".png"), height=1.43, centre=0.0, res=(420, 420), x=40 + 3 * i - 0.05)
    for c in cards:
        for ob in list(c.coll.all_objects): bpy.data.objects.remove(ob)
        for ch in list(c.coll.children): bpy.data.collections.remove(ch)
        bpy.data.collections.remove(c.coll)
    people = {nm: person(nm, o, seed=11 + 7 * i) for i, (nm, o) in enumerate(OUTFITS.items())}
    for i, c in enumerate(people.values()): c.root.location.x = 300 + 10 * i      # out of the sheets' view until placed
    faces_only().root.location.x = -30
    for c in people.values(): c.root.location.x = 0.0
    bpy.ops.wm.save_as_mainfile(filepath=LIB)
    for i, c in enumerate(people.values()): c.root.location.x = 300 + 10 * i
    rows, order = [], [n for n in people if not only or n in only]
    for nm in order:                                        # after the library is saved: the sheet may show a person with another face on (the library keeps calm on)
        want = OUTFITS[nm].get("face_on")
        for coll in (people[nm].coll.children if want else ()):
            part = coll.name.split(".")[1]
            if part.startswith("face_"):
                for ob in coll.objects: ob.hide_render = ob.hide_viewport = part != "face_" + want
    for r, chunk in enumerate([order[i:i + 5] for i in range(0, len(order), 5)]):      # the cast standing in rows of five, each at his own size, soles on one line
        x, tags = 0.0, []
        for nm in chunk:
            c = people[nm]; half = max(0.85, BUILD[OUTFITS[nm].get("build", "adult")][3] / 2 / 1.06 + 0.5) * c.k
            x += half; c.root.scale = (c.k,) * 3; c.root.location = (x, 0.0, -c.root["sole"] * c.k - 100 * r); tags.append((nm, x)); x += half
        p = os.path.join(out, f"_cast_row{r}.png"); T.render_sheet(p, height=4.6, centre=2.2 - 100 * r, res=(int(x * 250), 1150), x=x / 2)
        rows.append(([p], [(nm, px / x) for nm, px in tags]))
    _label(os.path.join(sheets, "CAST.jpg"), rows, "THE CAST, drawn in Blender and saved in library.blend (cast.get(name)).")
    os.makedirs(os.path.join(out, "hand_tiles"), exist_ok=True)      # close-ups of our hands, to sit under the references' (hand_refs.py sheet)
    for i, nm in enumerate(("hitler_cap", "churchill", "soldier")):
        c = people[nm]; hx, hz = c.joints["arm1"][2]; x, z = c.root.location.x + hx * c.k, c.root.location.z + hz * c.k
        T.render_sheet(os.path.join(out, "hand_tiles", f"{i}_{nm}.png"), height=0.62 * c.k, centre=z, res=(330, 330), x=x)
    print("CAST_OK", len(people), "people,", len(T.FACES), "faces")


def turn(only=None, out=None):
    import motions as M
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
    out = out or os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True); rows = []; moves = []; angles = (0, 45, 90, 135, 180, 225, 270, 315)
    for r, nm in enumerate(n for n in names() if not only or n in only):
        c = get(nm); c.root.scale = (c.k,) * 3; c.root.location = (0.0, 0.0, -c.sole * c.k - 100 * r); tiles = []
        for a in angles:
            c.arm["turn"] = float(a); c.arm.update_tag(); bpy.context.view_layer.update()
            p = os.path.join(out, f"_turn_{nm}_{a}.png"); T.render_sheet(p, height=4.6, centre=2.2 - 100 * r, res=(380, 760), x=0.0); tiles.append(p)
        rows.append((tiles, [(f"{nm}  {a} deg", (i + 0.5) / len(angles)) for i, a in enumerate(angles)]))
        # the same person through the motion pack, unchanged: a face take, an arm, a walk, a pose; then the pack's own checks
        c.arm["turn"] = 0.0; sc = bpy.context.scene; sc.frame_start, sc.frame_end = 0, 140
        M.set_face(c, "calm"); M.idle(c, 0, 60); M.play(c, "face_shock", 12, face="shock"); M.play(c, "face_change", 40, face="smug"); M.move_arm(c, "R", "point", 30)
        M.move_arm(c, "R", "rest", 52); M.face_to(c, 60, 0); M.face_to(c, 68, 50); M.walk(c, 66, 100, toward=50); M.pose(c, "sit", 104, 130, toward=50); M.blinks(c, 0, 60)
        M.selfcheck(c); print("MOTIONS_OK", nm)
        if only or nm in ("hitler_cap", "churchill", "general_a"):
            shots = []
            for fr in (11, 13, 30, 44, 84, 118):
                sc.frame_set(fr); q = os.path.join(out, f"_mo_{nm}_{fr}.png"); T.render_sheet(q, height=4.9, centre=2.3 - 100 * r, res=(400, 780), x=0.3); shots.append(q)
            moves.append((shots, [(f"{nm} f{fr}", (i + 0.5) / 6) for i, fr in enumerate((11, 13, 30, 44, 84, 118))]))
        for ob in [c.arm] + [x for x in c.coll.all_objects if x.animation_data]:
            assert all(fc.driver.is_simple_expression for fc in ob.animation_data.drivers), "a driver that needs Python will not run when the file is opened"
    _label(os.path.join(out, "CAST_TURN.jpg"), rows, "THE CAST TURNED TO 8 ANGLES (0 = facing the lens, 90 = screen right, 180 = away). Fetched with cast.get(name).")
    _label(os.path.join(out, "_CAST_MOTION_CHECK.jpg"), moves, "Check only: three of the cast through the motion pack (wind-up f11, shock f13, point f30, smug f44, walk f84, sit f118)")
    print("TURN_OK", len(rows))


def moving(who=("farmer", "wife", "soldier", "pilot"), out=None):
    """hands, arms and legs animated in Blender, on people fetched from the library -> out/CAST_MOVES.mp4 and
    out/CAST_MOVES.blend (open it: every move is a key or a strip on the skeleton `<name>.rig`; scrub it, move a key)"""
    import motions as M, subprocess, shutil
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
    out = out or os.path.join(HERE, "out"); os.makedirs(out, exist_ok=True); sc = bpy.context.scene; sc.render.fps = 30; sc.frame_start, sc.frame_end = 0, 216
    for i, nm in enumerate(who):
        c = get(nm); c.root.scale = (c.k,) * 3; c.root.location = (2.3 * i, 0.0, -c.sole * c.k); d = 4 * i      # nobody moves on the same frame as his neighbour
        M.set_face(c, "calm"); M.idle(c, 0, 132)
        M.move_arm(c, "R", "point", 12 + d, hand="point"); M.play(c, "face_change", 20 + d, face="smug")
        M.move_arm(c, "R", "rest", 40 + d, hand="knob")
        M.wave(c, "L", 52 + d, 100 + d); M.play(c, "face_change", 60 + d, face="laugh"); M.play(c, "face_change", 98 + d, face="calm")
        for S in "LR": M.move_arm(c, S, "push", 106 + d, dur=7); M.move_arm(c, S, "rest", 124 + d, dur=7)
        M.face_to(c, 130, 0); M.face_to(c, 140, 50); M.walk(c, 136, 176, toward=50); M.face_to(c, 176, 50); M.face_to(c, 186, 0)
        M.pose(c, "sit", 188, 214); M.move_arm(c, "R", "one_up", 194 + d, hand="open"); M.blinks(c, 0, 130)
        M.selfcheck(c)
        for ob in [c.arm] + [x for x in c.coll.all_objects if x.animation_data]:
            assert all(fc.driver.is_simple_expression for fc in ob.animation_data.drivers)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "CAST_MOVES.blend"))
    tmp = os.path.join(out, "_moves"); os.makedirs(tmp, exist_ok=True); w = 2.3 * (len(who) - 1)
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f); T.render_sheet(os.path.join(tmp, f"f{f:04d}.png"), height=4.6, centre=2.15, res=(1760, 880), x=w / 2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(tmp, "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", os.path.join(out, "CAST_MOVES.mp4")], check=True)
    shutil.rmtree(tmp); print("MOVES_OK", len(who))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [""]; only = out = None
    if len(args) > 1:                                       # a film's own people: the file adds outfit tables to OUTFITS
        before = set(OUTFITS); exec(open(args[1], encoding="utf-8").read(), {"OUTFITS": OUTFITS, "KHAKI": KHAKI})
        only = [n for n in OUTFITS if n not in before]; out = os.path.join(os.path.dirname(os.path.abspath(args[1])), "out")
    if args[0] == "build": build(only, out)
    elif args[0] == "turn": turn(only, out)
    elif args[0] == "move": moving(*((tuple(only), out) if only else ()))
    else: print(__doc__)
