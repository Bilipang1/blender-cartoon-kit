"""OBJECT: OIL DRUM (WW1-era steel drum, ~200 l / 44 imp. gal). Batch 2 (containers). No ref video has a drum: built
from real knowledge (the welded steel barrel, Nellie Bly's 1905 pattern, in British army service as petrol / oil drums
by 1915-18); the label's drawing follows the ref's oil tin ("Why Sailors Carried Storm Oil" 45.5 / 48.5 s, crops in
drum/ref/: bold cream capitals on paint, dark line round the tin).

WHAT A REAL WW1 STEEL DRUM IS (the feature list this file builds):
  - TRUE SIZE: 585 mm across the body (R 0.2925), 880 mm tall, sheet steel ~1.2 mm. Full it weighs ~180 kg: it stands
    or lies, it is rolled on its hoops, never carried.
  - PARTS (one turned body + caps, 6 told-apart parts):
      1 the body: a straight cylinder in three bands
      2 two ROLLING HOOPS swaged OUT of the body at 1/3 and 2/3 height (r +12 mm, 3 cm wide): a lying drum rolls on
        them, so they are the widest thing on it and the one part that touches the ground on its side
      3 two CHIMES: the rolled seams where body and head meet, a fat lip top and bottom (r +9 mm, 3 cm tall)
      4 the two HEADS (lids), set 12 mm down inside the chimes (water pools there: rust ring)
      5 the BUNG: a 2" hex cap (60 mm across, 18 mm tall) on a round flange, 0.2 m off the lid's centre
      6 the VENT: a 3/4" hex cap (38 mm, 14 mm tall) on its flange, opposite the bung
  - SURFACES: body + heads = painted steel (army olive, the paint shows the metalHD_olive drawing as raw paint);
    caps = bare steel (cartoon toon metal, iron). Everything metal = cl_lib.toon_metal (look skill 2b, the pack's
    iron settings: BANDS_SOFT, rough 0.3, floor 0.5 (paint: floor 1.3, metallic 0, spec 0.12, N.L steps in place of the camera band: measured), rim_cos (0.1, 0.15), dark_cos (0.18, 0.26)), the rim a pale
    olive, never the default white rim.
  - TONES (2-3): olive paint (#646b3c, lit band to shade by the toon bands) / cream stencil (#dccfa4) / rust (two
    browns from rustHD as raw paint, #7a4420 -> #a2622f); chips show dark bare steel (#55524c).
  - LABEL (real, readable): stencilled cream on the middle band, facing the lens: the War Department broad arrow
    between W and D, MOTOR SPIRIT, 44 GALLS; the year 1916 small on the top band. Stencil bridges in the letters, a few
    letters worn through (rolled drums rub on the label side).
  - WEAR + DIRT and why: paint CHIPS on the hoops and chimes (they take every knock when the drum is rolled or dropped);
    RUST RUNS from the chips straight down (rain); a rust band at the foot (stands in wet mud); a rust ring in the lid's
    recess (water pools inside the chime). A drum that has stood a season: more rust, a DENT in the body (dropped off a
    lorry onto a corner) and a crushed chime.
  - LINE: a dark olive shell (#252913, 6 mm = 1 % of the drum: the hoops and chimes still read at 4 m), caps 3 mm.
DRAWN LOOK: toon_metal on every metal part, the colours fed in through its base socket; `python drum.py` (system
python + PIL) re-makes drum/wrap.png, the mask picture (R stencil, G chips, B rust runs) the body paint reads."""
import math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
WRAP = os.path.join(HERE, "drum", "wrap.png")
R, H = 0.2925, 0.88                     # body radius, height (m)
HOOP, CHIME, RECESS = 0.012, 0.009, 0.012
LINE = "#252913"
PAINT = "#4a4a33"; STENCIL = "#a89d7e"; BARE = "#4a4843"; RUST = ("#4a2e1c", "#5e3b24"); RIM = "#555a3d"; IRON = "#93a3ba"
# NO PLASTIC 2026-12-04: v1 paint #646b3c read lime, rust #a2622f orange, rim #9aa070 a pale streak down the side,
# the toon_metal caps (#93a3ba) mirrored the sky blue -> drawn dull steel caps, grit + grime + mud on the paint
CAP = ("#66645d", "#4f4e48", "#34332f"); MUD = "#4a3524"; GRIME = "#1e1a12"
WRAP_W, WRAP_H = 2048, 1024             # u = round the drum (u 0.75 faces -Y), v = z / H


def make_wrap(seed=4):
    """the mask picture: R = stencil letters, G = paint chips, B = rust strength (runs fade down from the chips)"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    rnd = random.Random(seed); W, Hh = WRAP_W, WRAP_H
    row = lambda v: int((1 - v) * Hh)                      # picture row of height v (0 bottom .. 1 top)
    # stencil: letters ~ real size (1 px = 0.9 mm round, 0.86 mm up)
    st = Image.new("L", (W, Hh), 0); d = ImageDraw.Draw(st); cx = int(0.75 * W)
    f = lambda s: ImageFont.truetype("C:/Windows/Fonts/STENCIL.TTF", s)

    def text(t, size, v):
        fn = f(size); bb = d.textbbox((0, 0), t, font=fn); d.text((cx - (bb[2] - bb[0]) // 2 - bb[0], row(v) - (bb[3] - bb[1]) // 2 - bb[1]), t, font=fn, fill=255)
    vm = (1 / 3 + 2 / 3) / 2                               # middle band
    for t, dx in (("W", -95), ("D", 95)):                  # W and D apart, the broad arrow between (shaft + two barbs)
        fn = f(80); b = d.textbbox((0, 0), t, font=fn); d.text((cx + dx - (b[2] - b[0]) // 2 - b[0], row(vm + 0.105) - (b[3] - b[1]) // 2 - b[1]), t, font=fn, fill=255)
    ay = row(vm + 0.105); d.line((cx, ay - 34, cx, ay + 36), fill=255, width=14)
    d.line((cx, ay - 38, cx - 30, ay - 2), fill=255, width=13); d.line((cx, ay - 38, cx + 30, ay - 2), fill=255, width=13)
    text("MOTOR SPIRIT", 74, vm - 0.005); text("44 GALLS", 92, vm - 0.11)
    text("1916", 60, 0.80)
    a = np.asarray(st, dtype=np.float32) / 255
    nz = np.asarray(Image.effect_noise((W // 8, Hh // 8), 60).resize((W, Hh), Image.BICUBIC), dtype=np.float32) / 255
    a *= (nz > 0.15)                                        # worn through in places (rolled on this side)
    # chips: small flakes, thick on the hoops + chimes, a few anywhere
    ch = Image.new("L", (W, Hh), 0); dc = ImageDraw.Draw(ch); rust = Image.new("F", (W, Hh), 0.0); dr = ImageDraw.Draw(rust)
    bands = [(0.0, 0.045, 260), (0.955, 1.0, 220), (1 / 3 - 0.025, 1 / 3 + 0.025, 200), (2 / 3 - 0.025, 2 / 3 + 0.025, 200), (0.05, 0.95, 90)]
    for v0, v1, n in bands:
        for _ in range(n):
            x = rnd.uniform(0, W); v = rnd.uniform(v0, v1); y = row(v); rx, ry = rnd.uniform(3, 16), rnd.uniform(2, 9)
            pts = [(x + rx * math.cos(t) * rnd.uniform(0.6, 1.2), y + ry * math.sin(t) * rnd.uniform(0.6, 1.2)) for t in [i * math.tau / 9 for i in range(9)]]
            dc.polygon(pts, fill=255)
            if rnd.random() < 0.55:                         # a rust run down from the chip: strong at the top, fading
                L = rnd.uniform(40, 260); w = max(2, rx * rnd.uniform(0.3, 0.7)); xx = x
                for k in range(12):
                    y0, y1 = y + L * k / 12, y + L * (k + 1) / 12; xn = xx + rnd.uniform(-2, 2)
                    dr.line((xx, y0, xn, y1), fill=float(1 - k / 12 * 0.85), width=int(max(1, w * (1 - k / 14)))); xx = xn
            dr.ellipse((x - rx, y - ry, x + rx, y + ry), fill=1.0)
    r = np.asarray(rust, dtype=np.float32)
    foot = np.clip((0.085 - (1 - np.arange(Hh)[:, None] / Hh)) / 0.06, 0, 1) * (1.5 * nz - 0.25)   # the foot stood in the wet: patchy, never one solid band
    r = np.maximum(r, np.clip(foot, 0, 1))
    r = np.asarray(Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255
    g = np.asarray(ch, dtype=np.float32) / 255
    img = np.stack([a, g, np.clip(r, 0, 1)], -1)
    os.makedirs(os.path.dirname(WRAP), exist_ok=True); Image.fromarray((img * 255).astype(np.uint8)).save(WRAP)
    return WRAP


try:
    import bpy, bmesh
    from mathutils import Vector
except ImportError:
    bpy = None

if bpy:
    import importlib
    sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
    sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
    import parts as P
    import cl_lib as CL
    import drawn as D
    from cl_lib import hx4
    TEX = os.path.join(HERE, "..", "tex_pack", "png")


def _metal(name, base=IRON, rim=RIM, floor=0.5):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; m.cycles.emission_sampling = "NONE"
    return CL.toon_metal(m, base, bands=CL.BANDS_SOFT, rough=0.3, floor=floor, rim_hex=rim, rim_cos=(0.1, 0.15), dark_cos=(0.18, 0.26))


def _img(N, L, vec, file, colour=True):
    ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(file, check_existing=True)
    if not colour: ti.image.colorspace_settings.name = "Non-Color"
    if vec is not None: L.new(vec, ti.inputs["Vector"])
    return ti


def _paint(name, wear=0.5, wrap=True):
    """painted steel: toon_metal whose base colour = olive paint (metalHD_olive as raw paint) + stencil + chips + rust.
    wear 0..1 = how far the rust runs reach (0.3 a new drum, 0.8 one that stood a season). wrap=False (the heads):
    rust from noise, a ring in the recess."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = _metal(name, PAINT, floor=1.3); N, L = m.node_tree.nodes, m.node_tree.links
    bs = next(n for n in N if n.type == "BSDF_PRINCIPLED"); bs.inputs["Metallic"].default_value = 0.0; bs.inputs["Specular IOR Level"].default_value = 0.12; bs.inputs["Roughness"].default_value = 0.6      # paint over steel: full metal mirrored the dark ground (black body), any shine mirrored the sky (pale wash at 4 m)
    mul = next(n for n in N if n.type == "MIX" and n.blend_type == "MULTIPLY" and not n.inputs[0].is_linked and not n.inputs[6].is_linked)
    # the camera-space band read 0.2 from one camera and 1.0 from the next in the EEVEE viewport (the same drum 2x
    # brighter per view, measured): on the paint the band = 3 hard steps on N.L to the show sun (drawn.py's light)
    for l in list(mul.inputs[7].links): L.remove(l)
    geo = N.new("ShaderNodeNewGeometry"); dv = N.new("ShaderNodeVectorMath"); dv.operation = "DOT_PRODUCT"
    L.new(geo.outputs["Normal"], dv.inputs[0]); dv.inputs[1].default_value = Vector((-0.46, -0.59, 0.67)).normalized()
    st = N.new("ShaderNodeValToRGB"); st.color_ramp.interpolation = "CONSTANT"; e = st.color_ramp.elements
    e[0].color = (0.55, 0.55, 0.55, 1); e[1].position = 0.62; e[1].color = (1, 1, 1, 1); e.new(0.4).color = (0.78, 0.78, 0.78, 1)      # linear
    rr = N.new("ShaderNodeMapRange"); rr.inputs[1].default_value = -0.5; L.new(dv.outputs["Value"], rr.inputs[0]); L.new(rr.outputs[0], st.inputs[0]); L.new(st.outputs[0], mul.inputs[7])
    tc = N.new("ShaderNodeTexCoord")

    def mr(sock, a, b, lo=0.0, hi=1.0, smooth=False):
        n = N.new("ShaderNodeMapRange"); n.inputs[1].default_value, n.inputs[2].default_value, n.inputs[3].default_value, n.inputs[4].default_value = a, b, lo, hi
        if smooth: n.interpolation_type = "SMOOTHSTEP"
        L.new(sock, n.inputs[0]); return n.outputs[0]

    def mix(fac, a, b):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(fac, x.inputs[0])
        for i, c in ((6, a), (7, b)):
            if isinstance(c, str): x.inputs[i].default_value = hx4(c)
            else: L.new(c, x.inputs[i])
        return x.outputs[2]

    def bw(ti):
        b = N.new("ShaderNodeRGBToBW"); L.new(ti.outputs["Color"], b.inputs[0]); return b.outputs[0]
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.2, 2.2, 2.2); L.new(tc.outputs["Object"], mp.inputs["Vector"])      # lint:ok  0.45 m a tile
    ol = _img(N, L, mp.outputs[0], os.path.join(TEX, "metalHD_olive.png")); ol.projection = "BOX"; ol.projection_blend = 0.2
    k = mr(bw(ol), 0.2, 0.6, 0.86, 1.12)                     # the paint drawing modulates the olive (raw paint)
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs[0].default_value = hx4(PAINT)[:3]; L.new(k, sc.inputs["Scale"]); col = sc.outputs[0]
    rs = _img(N, L, mp.outputs[0], os.path.join(TEX, "rustHD.png")); rs.projection = "BOX"; rs.projection_blend = 0.2
    rust_col = mix(mr(bw(rs), 0.15, 0.6), RUST[0], RUST[1])
    if wrap:
        w = _img(N, L, tc.outputs["UV"], WRAP, colour=False); sp = N.new("ShaderNodeSeparateColor"); L.new(w.outputs["Color"], sp.inputs[0])
        col = mix(mr(sp.outputs[0], 0.35, 0.6), col, STENCIL)
        col = mix(mr(sp.outputs[1], 0.4, 0.6), col, BARE)
        col = mix(mr(sp.outputs[2], 1 - wear, 1.05 - wear), col, rust_col)      # runs: wear sets how far down they reach
    else:
        sz = N.new("ShaderNodeVectorMath"); sz.operation = "LENGTH"; xy = N.new("ShaderNodeVectorMath"); xy.operation = "MULTIPLY"
        L.new(tc.outputs["Object"], xy.inputs[0]); xy.inputs[1].default_value = (1, 1, 0); L.new(xy.outputs[0], sz.inputs[0])      # lint:ok  radius on the lid
        ring = mr(sz.outputs["Value"], 0.2, 0.27, smooth=True)
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 5.0; L.new(tc.outputs["Object"], nz.inputs["Vector"])
        f = N.new("ShaderNodeMath"); f.operation = "MULTIPLY_ADD"; L.new(ring, f.inputs[0]); f.inputs[1].default_value = 0.12 + 0.15 * wear; L.new(nz.outputs["Fac"], f.inputs[2])
        col = mix(mr(f.outputs[0], 0.71, 0.74), col, rust_col)
    gr = _img(N, L, mp.outputs[0], os.path.join(TEX, "sandHD.png")); gr.projection = "BOX"; gr.projection_blend = 0.2
    mg = N.new("ShaderNodeMapping"); mg.inputs["Scale"].default_value = (30.0, 30.0, 30.0); L.new(tc.outputs["Object"], mg.inputs["Vector"]); L.new(mg.outputs[0], gr.inputs["Vector"])      # lint:ok  3 cm a tile: grit at the seen size
    g2 = N.new("ShaderNodeVectorMath"); g2.operation = "SCALE"; L.new(col, g2.inputs[0]); L.new(mr(bw(gr), 0.2, 0.6, 0.8, 1.14), g2.inputs["Scale"]); col = g2.outputs[0]
    nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 6.0; nz2.inputs["Detail"].default_value = 4.0; L.new(tc.outputs["Object"], nz2.inputs["Vector"])
    col = mix(mr(nz2.outputs["Fac"], 0.5, 0.58, 0.0, 0.45), col, "#3c3d29")      # blotchy faded paint
    # mud by WORLD down: height above the drum's lowest point = world z - origin z + (1 - |up.z|) * (R + HOOP) (origin on the
    # foot's axis: 0 stood up, the hoop radius lying), so a lying drum gets it on the side on the ground, not on its foot
    gp = N.new("ShaderNodeNewGeometry"); oi = N.new("ShaderNodeObjectInfo"); upv = N.new("ShaderNodeVectorTransform")
    upv.vector_type = "VECTOR"; upv.convert_from = "OBJECT"; upv.convert_to = "WORLD"; upv.inputs["Vector"].default_value = (0, 0, 1)      # lint:ok
    rel = N.new("ShaderNodeVectorMath"); rel.operation = "SUBTRACT"; L.new(gp.outputs["Position"], rel.inputs[0]); L.new(oi.outputs["Location"], rel.inputs[1])
    sz3 = N.new("ShaderNodeSeparateXYZ"); L.new(rel.outputs[0], sz3.inputs[0]); su = N.new("ShaderNodeSeparateXYZ"); L.new(upv.outputs[0], su.inputs[0])
    tilt = N.new("ShaderNodeMath"); tilt.operation = "ABSOLUTE"; L.new(su.outputs["Z"], tilt.inputs[0])
    hgt = N.new("ShaderNodeMath"); hgt.operation = "MULTIPLY_ADD"; L.new(tilt.outputs[0], hgt.inputs[0]); hgt.inputs[1].default_value = -(R + HOOP); hgt.inputs[2].default_value = R + HOOP
    h_ = N.new("ShaderNodeMath"); h_.operation = "ADD"; L.new(sz3.outputs["Z"], h_.inputs[0]); L.new(hgt.outputs[0], h_.inputs[1])
    hk = N.new("ShaderNodeMath"); hk.operation = "MULTIPLY_ADD"; L.new(tilt.outputs[0], hk.inputs[0]); hk.inputs[1].default_value = 0.5; hk.inputs[2].default_value = 0.5
    hs_ = N.new("ShaderNodeMath"); hs_.operation = "MULTIPLY"; L.new(h_.outputs[0], hs_.inputs[0]); L.new(hk.outputs[0], hs_.inputs[1])      # lying: mud reaches 18 cm up (it sank and was rolled), 9 cm stood
    low = N.new("ShaderNodeMath"); low.operation = "MULTIPLY"; L.new(mr(hs_.outputs[0], 0.0, 0.09, 0.9, 0.0, smooth=True), low.inputs[0]); L.new(mr(nz2.outputs["Fac"], 0.35, 0.5), low.inputs[1])
    col = mix(low.outputs[0], col, MUD)      # mud splashed up the foot
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.04; ao.samples = 8
    col = mix(mr(ao.outputs["AO"], 0.4, 1.0, 0.6, 0.0), col, GRIME)      # grime in the hoops, chimes and the head recess
    L.new(col, mul.inputs[6])
    return m


def _profile():
    """(r, z) up the outside: bottom head, chime, body with two hoops, chime, top head. Straight runs cut every 2 cm (dents)."""
    def run(a, b, step=0.02):
        n = max(1, int(abs(b[1] - a[1]) / step)); return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]

    def hoop(z):
        return [(R + HOOP * s, z + dz) for s, dz in ((0.5, -0.011), (0.9, -0.007), (1.0, -0.003), (1.0, 0.003), (0.9, 0.007), (0.5, 0.011))]
    lo = [(0.0, RECESS), (0.18, RECESS), (0.27, RECESS), (R - 0.006, RECESS - 0.003), (R - 0.004, 0.0), (R + CHIME * 0.7, 0.0),
          (R + CHIME, 0.008), (R + CHIME, 0.02), (R + CHIME * 0.4, 0.028), (R, 0.034)]
    p = lo[:]
    for z in (H / 3, 2 * H / 3):
        p += run(p[-1], (R, z - 0.016)); p += hoop(z); p.append((R, z + 0.016))
    p += run(p[-1], (R, H - 0.034))
    p += [(r, H - z) for r, z in reversed(lo)]
    return p


def drum(name, loc=(0, 0, 0), yaw=0.0, lying=False, wear=0.35, dent=None, seed=0):
    """one drum, origin = the middle of its foot (upright) or of its axis on the ground (lying, rests on its hoops).
    yaw turns it (0 = label to -Y). dent = (angle round from the label, height z, depth m) or None; a dented drum also
    gets a crushed top chime. -> [objects] (body first)"""
    rnd = random.Random(seed)
    tag = f"drum_paint_{int(wear * 100)}"
    body = P.lathe(name, _profile(), (0, 0, 0), _paint(tag, wear), seg=96)
    body.data.materials.append(_paint(tag + "_head", wear, wrap=False))
    bm = bmesh.new(); bm.from_mesh(body.data); uv = bm.loops.layers.uv.verify()
    for f in bm.faces:                                      # u round the drum (seam fixed per face), v = height
        us = [(math.atan2(l.vert.co.y, l.vert.co.x) / math.tau) % 1.0 for l in f.loops]
        if max(us) - min(us) > 0.5: us = [u + 1 if u < 0.5 else u for u in us]
        for l, u in zip(f.loops, us): l[uv].uv = (u, l.vert.co.z / H)
        c = f.calc_center_median(); f.material_index = 1 if (c.xy.length < R - 0.004 and abs(f.normal.z) > 0.6) else 0
    if dent:
        a0, z0, depth = dent; a0 = math.radians(a0) - math.pi / 2     # the label faces angle -90 deg
        for v in bm.verts:
            rr = v.co.xy.length
            if rr < R - 0.01: continue
            da = math.atan2(math.sin(math.atan2(v.co.y, v.co.x) - a0), math.cos(math.atan2(v.co.y, v.co.x) - a0)) * R
            f_ = math.exp(-(da * da) / (2 * 0.075 ** 2) - ((v.co.z - z0) ** 2) / (2 * 0.06 ** 2))
            v.co.x -= math.cos(math.atan2(v.co.y, v.co.x)) * depth * f_; v.co.y -= math.sin(math.atan2(v.co.y, v.co.x)) * depth * f_
        for v in bm.verts:                                  # the top chime crushed in where it hit
            if v.co.z > H - 0.05:
                da = math.atan2(math.sin(math.atan2(v.co.y, v.co.x) - a0 - 0.9), math.cos(math.atan2(v.co.y, v.co.x) - a0 - 0.9))
                f_ = math.exp(-da * da / (2 * 0.22 ** 2)) * (v.co.z - (H - 0.05)) / 0.05
                s = 1 - 0.05 * f_; v.co.x *= s; v.co.y *= s; v.co.z -= 0.018 * f_
    bm.to_mesh(body.data); bm.free()
    P.crisp([body], 50)
    cap_m = D.mat("drum_iron", CAP, tex="rustHD", metres=0.04, amt=-0.2, sat=0.9, ao=0.4, ao_col=GRIME, spots=("#5a3822", 30.0, 0.25))      # dull bare steel bungs
    zt = H - RECESS; parts = [body]
    ang = rnd.uniform(0, math.tau)
    for k, (rf, rc, hc, at) in enumerate(((0.038, 0.03, 0.018, ang), (0.025, 0.019, 0.014, ang + math.pi))):
        x, y = 0.2 * math.cos(at), 0.2 * math.sin(at)
        parts.append(P.cyl(name + "_flange", rf, 0.008, (x, y, zt + 0.002), cap_m, seg=24))
        parts.append(P.cyl(name + "_cap", rc, hc, (x, y, zt + 0.006 + hc / 2), cap_m, seg=6, rot=(0, 0, rnd.uniform(0, 1))))
    lines = P.shell([body], LINE, thick=0.006) + P.shell(parts[1:], "#22252a", thick=0.003)
    root = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.3
    for o in parts + lines: o.parent = root
    if lying: root.rotation_euler = (math.pi / 2, 0, yaw); root.location = (loc[0], loc[1], R + HOOP)
    else: root.rotation_euler = (0, 0, yaw); root.location = loc
    return parts + lines + [root]


VIEWS = [  # (name, camera, aim, lens)
    ("close", (-0.25, -1.45, 0.95), (0.0, 0.0, 0.48), 32),           # drum A: label, hoops, chimes, chips, rust runs
    ("top", (0.3, -0.62, 1.5), (0.0, 0.0, 0.82), 40),               # A's lid: bung + vent, rust ring in the recess
    ("in_use", (-1.4, -3.6, 1.35), (0.1, 0.25, 0.4), 26),             # a dump: two upright, one lying on its hoops
    ("damaged", (1.05, -0.75, 0.85), (0.72, 0.3, 0.55), 30)]          # drum B: the dent, the crushed chime, heavy rust


def demo():
    """for show.py: drum A upright (new-ish), drum B upright dented + rusted, drum C on its side in front"""
    out = drum("drum_A", (0, 0, 0), math.radians(4), wear=0.3, seed=1)
    out += drum("drum_B", (0.72, 0.42, 0), math.radians(-28), wear=0.75, dent=(-38, 0.55, 0.035), seed=2)
    out += drum("drum_C", (-0.55, -0.85, 0), math.radians(18), lying=True, wear=0.5, seed=3)
    return out


if __name__ == "__main__" and bpy is None:
    print(make_wrap())
