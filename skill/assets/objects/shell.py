"""OBJECT: WW1 ARTILLERY SHELL + SHELL CASING PILE (British QF 18-pounder, the field gun of 1914-18). No ref video has
one: built from real knowledge in the house style; the round metal is drawn like the refs' ordnance (flat tones, one
pale streak, a dark line of its own colour).

WHAT A REAL 18-POUNDER ROUND IS (the feature list this file builds):
  - FIXED ROUND: case + projectile in one piece, ~0.55 m long, ~11 kg: one man carries one in his arms, the gunners
    stand them in a row by the gun or in their boxes; after firing the empty case is thrown out of the breech and kicked
    onto a pile beside the gun (a busy gun fired hundreds a day: piles of them).
  - 1 CARTRIDGE CASE: drawn brass, 84 x 295R (295 mm long), a slight taper (r 46.5 mm at the base to 43.5 at the mouth),
    a thin wall, a RIM round the base (r 50 mm, 6 mm thick: the extractor pulls it by this)
  - 2 PRIMER: a brass cap (r 10.5 mm) in the middle of the base; on a fired case it is struck (a dimple)
  - 3 PROJECTILE (HE): steel, 83.8 mm (3.3 in) calibre, a straight body, a round ogive up to the fuze, seated 40 mm
    into the case mouth (the mouth is crimped on it)
  - 4 DRIVING BAND: a copper ring 22 mm wide just above the case mouth (r +1.5 mm: it bites the rifling)
  - 5 PAINT + BANDS: HE body painted buff yellow; a GREEN band = amatol filling, a RED ring under the fuze = filled
    (the British colour code of the war); stencilled in black: 18 PR and the War Department broad arrow
  - 6 FUZE: a brass nose fuze screwed into the nose: a collar with two key holes, a cone, a domed cap
  - TONES (2-3 each, NO PLASTIC rule 2026-12-04: the candy-yellow v1 read as toy bullets): brass tarnished #b6914f /
    #8b6c3e / #56422a with darker brown-gold patches, finger marks and a THIN BROKEN streak (bare brass only; drawn tones
    by N.L, not toon_metal: its camera-space band changes brightness per camera, measured on the drum); copper dull, no
    streak; buff paint faded #a6935f / #877649 / #574b2f with brush grain, chips, handling grime; green / red faded.
  - SPENT CASES: an empty mouth (dark inside), the primer struck, SOOT at the mouth (black, patchy, fading down the case:
    the burnt charge blows back round the projectile), some DENTED at the mouth (thrown out hot, kicked, trodden on),
    a few squashed oval; tarnish spots. Dull: a fired case is not polished.
  - PILE: spent cases tumbled at the foot of the gun position: a bottom layer lying on the ground (each lies on its rim
    and its mouth, so it slopes ~1 deg), more resting on top (no two cases pass through each other: capsule test), one
    standing on its base.
  - WEAR on the projectile: paint chips on the band edges and the nose (knocks on the way up the line); mud low.
  - LINE: a very dark shade of each part's own colour, 1.8 mm on a case (~2 % of its width), 1.2 mm on the fuze.
`python shell.py` (system python + PIL) re-makes shell/wrap.png (R stencil, G chips) the projectile paint reads."""
import math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
WRAP = os.path.join(HERE, "shell", "wrap.png")
CL_, RIM, RIM_T, RB, RM, WALL = 0.295, 0.050, 0.006, 0.0465, 0.0435, 0.0015     # case: length, rim r, rim thick, body r base / mouth, wall
RP, HP, SEAT = 0.0419, 0.307, 0.040              # projectile radius, length (with fuze), how deep it sits in the case
BRASS = ("#b6914f", "#8b6c3e", "#56422a"); STREAK = "#dcc184"; SPENT = ("#94764a", "#745b36", "#463622")      # v1 #f7b843 sat 1.15 = candy toy bullets
COPPER = ("#8c6449", "#6d4c36", "#443020"); PAINT = ("#a6935f", "#877649", "#574b2f")      # copper: #f09470 read pink-salmon as a flat drawn tone
GREEN = ("#55633f", "#44502f", "#2c351f"); RED = ("#8a3e30", "#6e3025", "#482019")
TARNISH, FINGER, GRIME = "#5c492d", "#584833", "#5e5038"      # brass tarnish patches, finger marks on the brass, handling grime on the paint
STENCIL = "#2a2418"; BARE = "#6a6660"; SOOT = "#3b2b1c"; INSIDE = ("#523c22", "#45321c", "#36271a")      # lifted: #2e2114 + #24180b went pure black in shade (AgX MHC)
LINE_B, LINE_P = "#3d2a0e", "#3a2e10"
PX = 4000                                          # wrap px per metre
WRAP_W, WRAP_H = int(math.tau * RP * PX), int(HP * PX)


def make_wrap(seed=6):
    """R = stencil letters (black), G = paint chips. u = round the shell (u 0.75 faces -Y), v = z / HP"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    rnd = random.Random(seed); W, Hh = WRAP_W, WRAP_H
    row = lambda z: int((1 - z / HP) * Hh); cx = int(0.75 * W)
    st = Image.new("L", (W, Hh), 0); d = ImageDraw.Draw(st); f = lambda s: ImageFont.truetype("C:/Windows/Fonts/STENCIL.TTF", s)

    def text(t, size, z):
        fn = f(size); bb = d.textbbox((0, 0), t, font=fn); d.text((cx - (bb[2] - bb[0]) // 2 - bb[0], row(z) - (bb[3] - bb[1]) // 2 - bb[1]), t, font=fn, fill=255)
    text("18 PR", 74, 0.103)
    ay = row(0.082); d.line((cx, ay - 30, cx, ay + 30), fill=255, width=11)      # the broad arrow: shaft + two barbs
    d.line((cx, ay - 34, cx - 24, ay - 4), fill=255, width=10); d.line((cx, ay - 34, cx + 24, ay - 4), fill=255, width=10)
    a = np.asarray(st, dtype=np.float32) / 255
    nz = np.asarray(Image.effect_noise((W // 6, Hh // 6), 60).resize((W, Hh), Image.BICUBIC), dtype=np.float32) / 255
    a *= (nz > 0.16)
    ch = Image.new("L", (W, Hh), 0); dc = ImageDraw.Draw(ch)
    for z0, z1, n in ((0.064, 0.072, 70), (0.034, 0.040, 50), (0.20, 0.245, 70), (0.07, 0.2, 60), (0.0, 0.008, 40)):      # band edges, nose, body, base edge
        for _ in range(n):
            x, y = rnd.uniform(0, W), row(rnd.uniform(z0, z1)); rx, ry = rnd.uniform(3, 12), rnd.uniform(2, 7)
            dc.polygon([(x + rx * math.cos(t) * rnd.uniform(0.6, 1.2), y + ry * math.sin(t) * rnd.uniform(0.6, 1.2)) for t in [i * math.tau / 9 for i in range(9)]], fill=255)
    for _ in range(45):                                  # scratches: knocks against crates and other rounds
        x, y = rnd.uniform(0, W), row(rnd.uniform(0.07, 0.21)); an = rnd.uniform(-0.5, 0.5); ln = rnd.uniform(15, 70)
        dc.line((x, y, x + ln * math.cos(an), y + ln * math.sin(an)), fill=255, width=rnd.choice((1, 2, 2, 3)))
    img = np.stack([a, np.asarray(ch, dtype=np.float32) / 255, np.zeros_like(a)], -1)
    os.makedirs(os.path.dirname(WRAP), exist_ok=True); Image.fromarray((img * 255).astype(np.uint8)).save(WRAP)
    return WRAP


try:
    import bpy, bmesh
    from mathutils import Vector
except ImportError:
    bpy = None

if bpy:
    sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
    sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
    import parts as P
    import drawn as D
    from cl_lib import hx, hx4


def _over(m, fac, colour):
    """WEAR LAYER: `colour` over a drawn.mat where fac is 1 (spliced in front of its HUE_SAT), shaded by the drawn tone's
    own light so it turns with N.L like the paint it sits on. Shared by fieldgun.py (rust runs, grime, faded patches)."""
    N, L = m.node_tree.nodes, m.node_tree.links
    hs = next(n for n in N if n.type == "HUE_SAT"); src = hs.inputs["Color"].links[0].from_socket
    ramp = next(n for n in N if n.type == "VALTORGB"); lit = ramp.color_ramp.elements[-1].color
    bw = N.new("ShaderNodeRGBToBW"); L.new(ramp.outputs["Color"], bw.inputs[0])
    k = N.new("ShaderNodeMath"); k.operation = "DIVIDE"; L.new(bw.outputs[0], k.inputs[0]); k.inputs[1].default_value = lit[0] * 0.3 + lit[1] * 0.59 + lit[2] * 0.11
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs[0].default_value = hx(colour); L.new(k.outputs[0], sc.inputs["Scale"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(fac, mx.inputs[0]); L.new(src, mx.inputs[6]); L.new(sc.outputs[0], mx.inputs[7])
    L.new(mx.outputs[2], hs.inputs["Color"])
    return m


def _noise(m, scale, cover, sharp=0.05, stretch=(1, 1, 1), detail=4.0, strength=1.0):
    """a patch mask 0..1 on object coords (as drawn.mat's patches): `cover` higher = more area, `stretch` squeezes the
    noise per axis (5 on z = long thin marks across z), `strength` = the mask's top value"""
    N, L = m.node_tree.nodes, m.node_tree.links
    tc = N.new("ShaderNodeTexCoord"); oi = N.new("ShaderNodeObjectInfo")
    v = N.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY_ADD"; L.new(tc.outputs["Object"], v.inputs[0]); v.inputs[1].default_value = stretch; L.new(oi.outputs["Random"], v.inputs[2])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail; L.new(v.outputs[0], nz.inputs["Vector"])
    p = N.new("ShaderNodeMapRange"); p.inputs["From Min"].default_value = 1 - cover; p.inputs["From Max"].default_value = 1 - cover + sharp
    p.inputs["To Max"].default_value = strength; L.new(nz.outputs["Fac"], p.inputs["Value"])
    return p.outputs["Result"]


def _grain(m, scale, amt, stretch=(1, 1, 1), detail=8.0):
    """surface grain (paint brush marks, pitting) as a value layer over EVERYTHING in front of HUE_SAT: x (1 -+ amt)"""
    N, L = m.node_tree.nodes, m.node_tree.links
    hs = next(n for n in N if n.type == "HUE_SAT"); src = hs.inputs["Color"].links[0].from_socket
    g = _noise(m, scale, 0.5, 0.0, stretch, detail); r = g.node      # sharp 0 -> rebuilt as a soft ramp below
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.3, 0.7
    r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 1 - amt, 1 + amt
    sc = m.node_tree.nodes.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(src, sc.inputs[0]); L.new(g, sc.inputs["Scale"])
    L.new(sc.outputs[0], hs.inputs["Color"])
    return m


def _streaked(name, tones, streak=STREAK, tight=0.996, broken=0.45, stretch=(1.6, 1.6, 0.3), **kw):
    """drawn tones (drawn.mat) + ONE THIN BROKEN pale streak along bare round metal (parts' streak x a noise mask: a
    full-length clean streak read as a toy, NO PLASTIC rule 5)"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = D.mat(name, tones, sat=1.0, **kw); N, L = m.node_tree.nodes, m.node_tree.links
    hs = next(n for n in N if n.type == "HUE_SAT"); geo = next(n for n in N if n.type == "NEW_GEOMETRY")
    src = hs.inputs["Color"].links[0].from_socket
    st = N.new("ShaderNodeMath"); st.operation = "MULTIPLY"; L.new(P._streak(N, L, geo, tuple(Vector(D.TO_LIGHT).normalized()), tight), st.inputs[0])
    L.new(_noise(m, 14.0, broken, 0.04, stretch), st.inputs[1])      # lint:ok  noise stretch, no colour
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(st.outputs[0], mx.inputs[0])
    L.new(src, mx.inputs[6]); mx.inputs[7].default_value = hx4(streak); L.new(mx.outputs[2], hs.inputs["Color"])
    return m


def _brass(name, tones, streak=STREAK, broken=0.5, tarnish=0.45, fingers=0.45, grain=0.08, **kw):
    """tarnished brass: darker brown-gold patches, finger marks, pitting grain, the thin broken streak"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = _streaked(name, tones, streak, broken=broken, **kw)
    _over(m, _noise(m, 6.0, tarnish, 0.22, detail=6.0, strength=0.8), TARNISH)
    _over(m, _noise(m, 16.0, tarnish * 0.6, 0.08, detail=3.0, strength=0.6), "#463820")      # small dark oxide spots
    if fingers: _over(m, _noise(m, 30.0, fingers, 0.07, (1, 1, 0.45), strength=0.55), FINGER)
    return _grain(m, 140.0, grain)


def _paint(name):
    """buff HE paint: drawn tones, the wrap's stencil + chips go in on the tone (they shade with it), mud low"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = D.mat(name, PAINT, sat=1.0, dirt=("#4e3a26", 0.0, 0.06, 0.6), ao=0.3); N, L = m.node_tree.nodes, m.node_tree.links
    ramp = next(n for n in N if n.type == "VALTORGB")
    sc = next(n for n in N if n.type == "VECT_MATH" and n.operation == "SCALE" and n.inputs[0].is_linked and n.inputs[0].links[0].from_node == ramp)
    lit = hx(PAINT[0]); tc = N.new("ShaderNodeTexCoord")
    ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(WRAP, check_existing=True); ti.image.colorspace_settings.name = "Non-Color"
    L.new(tc.outputs["UV"], ti.inputs["Vector"]); sp = N.new("ShaderNodeSeparateColor"); L.new(ti.outputs["Color"], sp.inputs[0])

    def tone(hexc):
        t = N.new("ShaderNodeVectorMath"); t.operation = "MULTIPLY"; L.new(ramp.outputs["Color"], t.inputs[0])
        t.inputs[1].default_value = tuple(c / l for c, l in zip(hx(hexc), lit)); return t.outputs[0]

    def mix(fac, a, b):
        r = N.new("ShaderNodeMapRange"); r.inputs[1].default_value, r.inputs[2].default_value = 0.35, 0.6; L.new(fac, r.inputs[0])
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(r.outputs[0], x.inputs[0]); L.new(a, x.inputs[6]); L.new(b, x.inputs[7]); return x.outputs[2]
    col = mix(sp.outputs[0], ramp.outputs["Color"], tone(STENCIL)); col = mix(sp.outputs[1], col, tone(BARE))
    L.new(col, sc.inputs[0])
    _over(m, _noise(m, 5.0, 0.42, 0.3, strength=0.55), GRIME)      # handling grime: hands + boxes, soft patches
    _over(m, _noise(m, 3.0, 0.3, 0.25, strength=0.35), "#c4b88f")     # paint faded paler in patches
    return _grain(_grain(m, 26.0, 0.07, (1, 1, 5)), 160.0, 0.05)      # brush marks round the body + fine paint tooth


def _mats():
    def flat(name, tones, g=0.06, **kw):
        m = bpy.data.materials.get(name)
        return m or _grain(D.mat(name, tones, sat=1.0, **kw), 120.0, g)
    fresh = bpy.data.materials.get("shell_spent") is None
    M = dict(brass=_brass("shell_brass", BRASS, broken=0.5, stretch=(1.6, 1.6, 3.0)),      # lint:ok  short broken dashes: a full-height streak read as a toy
                spent=_brass("shell_spent", SPENT, streak="#bfa678", broken=0.28, tarnish=0.54, fingers=0.5, grain=0.1,
                             dirt=(SOOT, CL_ - 0.02, CL_ - 0.11, 0.8)),
                inside=D.mat("shell_inside", INSIDE, sat=1.0),
                copper=flat("shell_copper", COPPER, 0.08, spots=("#4f3a2a", 14.0, 0.3), ao=0.4),
                paint=_paint("shell_paint"),
                green=flat("shell_green", GREEN), red=flat("shell_red", RED),
                fuze=_brass("shell_fuze", BRASS, tight=0.992, broken=0.4, tarnish=0.55, fingers=0.0))
    if fresh: _over(M["spent"], _soot(M["spent"]), "#5a4229")      # soot on top of the tarnish; _over scales it by the shade tone, a darker hex went pure black on the shade side (dirt= sat under it and read faint)
    return M


def _soot(m, reach=0.065):
    """burnt powder at a spent case's mouth: full black down to a ragged, hard edge `reach` m below the mouth"""
    N, L = m.node_tree.nodes, m.node_tree.links
    tc = N.new("ShaderNodeTexCoord"); sz = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sz.inputs[0])
    rag = N.new("ShaderNodeMath"); rag.operation = "MULTIPLY_ADD"; L.new(_noise(m, 9.0, 0.5, 0.5, (1, 1, 0.5)), rag.inputs[0])      # lint:ok
    rag.inputs[1].default_value = 0.045; L.new(sz.outputs["Z"], rag.inputs[2])
    r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = CL_ - reach; r.inputs["From Max"].default_value = CL_ - reach + 0.004
    r.inputs["To Max"].default_value = 0.92; L.new(rag.outputs[0], r.inputs["Value"])
    return r.outputs["Result"]


def _case_mesh(name, M, spent=False, dent=None, oval=0.0, seed=0):
    """the case: lathe (r, z) up the outside, over the lip, down the inside. Inner faces = the dark inside. dent =
    (angle deg, depth m) pushed in at the mouth; oval = how far the mouth is squashed (0..0.15)."""
    def run(a, b, step=0.012):
        n = max(1, int(abs(b[1] - a[1]) / step)); return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    p = [(0.0, 0.0015), (0.012, 0.0015), (RIM - 0.002, 0.0), (RIM, 0.0015), (RIM, RIM_T - 0.0015), (RIM - 0.002, RIM_T), (RB, RIM_T), (RB, RIM_T + 0.004)]
    p += run(p[-1], (RM, CL_ - 0.002)); p += [(RM - 0.0004, CL_), (RM - WALL, CL_)]
    p += run(p[-1], (RB - WALL, 0.02)); p.append((0.0, 0.02))
    o = P.lathe(name, p, (0, 0, 0), M["spent" if spent else "brass"], seg=48); o.data.materials.append(M["inside"])
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    for f in bm.faces:
        c = f.calc_center_median(); rr = RB - (RB - RM) * c.z / CL_
        f.material_index = 1 if (c.z > 0.019 and c.xy.length < rr - WALL * 0.5 and c.z < CL_ - 0.0005) else 0
    if dent or oval:
        for v in bm.verts:
            if v.co.z < 0.15: continue
            k = (v.co.z - 0.15) / (CL_ - 0.15); a = math.atan2(v.co.y, v.co.x)
            v.co.x *= 1 - oval * k ** 1.5; v.co.y *= 1 + oval * 0.6 * k ** 1.5
            if dent:
                a0 = math.radians(dent[0]); da = math.atan2(math.sin(a - a0), math.cos(a - a0)) * RM
                f_ = math.exp(-da * da / (2 * 0.018 ** 2) - (v.co.z - CL_) ** 2 / (2 * 0.035 ** 2)); v.co.x -= math.cos(a) * dent[1] * f_; v.co.y -= math.sin(a) * dent[1] * f_
    bm.to_mesh(o.data); bm.free(); P.crisp([o], 50)
    prim = P.cyl(name + "_primer", 0.0105, 0.0016, (0, 0, 0.0011), M["fuze"], seg=24)
    parts = [o, prim]
    if spent: parts.append(P.cyl(name + "_strike", 0.003, 0.0006, (0, 0, 0.0002), M["inside"], seg=12))      # the firing pin's dimple
    return parts


def _projectile(name, M):
    """steel body (buff paint) + copper driving band + green band + red ring, wrap UV (u round, v = z / HP); the brass
    fuze is its own lathe. origin = the projectile's base."""
    p = [(0.0, 0.0), (RP - 0.003, 0.0), (RP, 0.004)]
    p += [(RP, z) for z in (0.02, 0.040)] + [(RP + 0.0015, 0.0415), (RP + 0.0015, 0.0625), (RP, 0.064)]
    p += [(RP, z) for z in (0.08, 0.10, 0.12, 0.13, 0.14, 0.16, 0.17)]
    for i in range(1, 13):
        t = i / 12 * math.pi / 2; p.append((0.022 + (RP - 0.022) * math.cos(t), 0.17 + 0.072 * math.sin(t)))
    p.append((0.0, 0.242))
    o = P.lathe(name, p, (0, 0, 0), M["paint"], seg=48)
    for k in ("copper", "green", "red"): o.data.materials.append(M[k])
    bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        us = [(math.atan2(l.vert.co.y, l.vert.co.x) / math.tau) % 1.0 for l in f.loops]
        if max(us) - min(us) > 0.5: us = [u + 1 if u < 0.5 else u for u in us]
        for l, u in zip(f.loops, us): l[uv].uv = (u, l.vert.co.z / HP)
        z = f.calc_center_median().z
        f.material_index = 1 if 0.0405 < z < 0.064 else 2 if 0.125 < z < 0.145 else 3 if 0.222 < z < 0.234 else 0
    bm.to_mesh(o.data); bm.free(); P.crisp([o], 40)
    fz = [(0.0, 0.2405), (0.0215, 0.2405), (0.0215, 0.252), (0.0195, 0.254), (0.0185, 0.262), (0.0125, 0.293), (0.0105, 0.298), (0.006, 0.303), (0.0, HP)]
    fuze = P.lathe(name + "_fuze", fz, (0, 0, 0), M["fuze"], seg=40); P.crisp([fuze], 40)
    holes = [P.cyl(name + "_key", 0.0028, 0.004, (0.0198 * c, 0.0198 * s, 0.247), M["inside"], rot=(math.pi / 2, 0, math.atan2(s, c) + math.pi / 2), seg=12)
             for c, s in ((0.0, -1.0), (0.0, 1.0))]      # the two key holes in the collar, one faces the lens
    return [o, fuze] + holes


def _root(name, parts, lines, loc, rot):
    r = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(r); r.empty_display_size = 0.1
    for o in parts + lines: o.parent = r
    r.rotation_euler = rot; r.location = loc
    return parts + lines + [r]


def round_(name, loc=(0, 0, 0), yaw=0.0):
    """one complete round standing on its base (origin = the middle of the base); yaw 0 = stencil to -Y"""
    M = _mats(); case = _case_mesh(name, M); pr = _projectile(name + "_proj", M)
    for o in pr: o.location.z += CL_ - SEAT
    lines = P.shell(case[:1] + pr[:1], LINE_B, thick=0.0018) + P.shell(pr[1:2], LINE_B, thick=0.0012)
    return _root(name, case + pr, lines, loc, (0, 0, yaw))


def case(name, loc=(0, 0, 0), yaw=0.0, lying=True, pitch=0.0, dent=None, oval=0.0, seed=0):
    """one spent case. lying: origin = the middle of the base at axis height, the axis along local -Y after the turn,
    sloping down to the mouth (it lies on rim + mouth); pitch adds a lean (rad, + = mouth up). Upright: origin = base."""
    M = _mats(); parts = _case_mesh(name, M, spent=True, dent=dent, oval=oval, seed=seed)
    lines = P.shell(parts[:1], LINE_B, thick=0.0018)
    rot = (math.pi / 2 + math.asin((RIM - RM) / CL_) - pitch, 0, yaw) if lying else (0, 0, yaw)
    return _root(name, parts, lines, loc, rot)


def _segdist(p1, q1, p2, q2):
    """closest distance between segments p1q1 and p2q2"""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2; a, e, f = d1.dot(d1), d2.dot(d2), d2.dot(r); c, b = d1.dot(r), d1.dot(d2); den = a * e - b * b
    s = min(max((b * f - c * e) / den, 0.0), 1.0) if den > 1e-9 else 0.0
    t = (b * s + f) / e
    if t < 0: t, s = 0.0, min(max(-c / a, 0.0), 1.0)
    elif t > 1: t, s = 1.0, min(max((b - c) / a, 0.0), 1.0)
    return ((p1 + d1 * s) - (p2 + d2 * t)).length


def _axis(loc, yaw, pitch):
    """base + mouth centres of a lying case (as case() turns it)"""
    th = math.pi / 2 + math.asin((RIM - RM) / CL_) - pitch
    d = Vector((0, -math.sin(th), math.cos(th))); d.rotate(__import__("mathutils").Euler((0, 0, yaw)))
    b = Vector(loc); return b, b + d * CL_


def pile(name, centre=(0, 0), n=16, spread=0.36, seed=3, avoid=()):
    """spent cases tumbled in a heap: each dropped at a random spot + turn, lowered until it touches the ground or a case
    already there (capsule test, r 0.05), so none pass through another. -> objects"""
    rnd = random.Random(seed); placed, out = list(avoid), []; n += len(placed)
    for i in range(n * 6):
        if len(placed) >= n: break
        rr = spread * math.sqrt(rnd.random()) * (1 if len(placed) < n * 0.6 else 0.55); a = rnd.uniform(0, math.tau)
        x, y, yaw = centre[0] + rr * math.cos(a), centre[1] + rr * math.sin(a), rnd.uniform(0, math.tau)
        pitch = 0.0; z = RIM
        hit = lambda z_, pt: any(_segdist(*_axis((x, y, z_), yaw, pt), *ax) < 0.101 for ax in placed)
        if hit(RIM, 0.0):
            pitch = rnd.uniform(-0.22, 0.22); z = 0.42
            while z > RIM and not hit(z - 0.004, pitch): z -= 0.004
            if z >= 0.41: continue
            b, m = _axis((x, y, z), yaw, pitch)
            if min(b.z, m.z) < RM: continue          # the low end would go into the ground
        dent = (rnd.uniform(0, 360), rnd.uniform(0.006, 0.016)) if rnd.random() < 0.4 else None
        oval = rnd.uniform(0.04, 0.12) if rnd.random() < 0.25 else 0.0
        out += case(f"{name}_{len(placed) - len(avoid)}", (x, y, z), yaw, pitch=pitch, dent=dent, oval=oval, seed=i)
        placed.append(_axis((x, y, z), yaw, pitch))
    return out


VIEWS = [  # (name, camera, aim, lens)
    ("close", (-0.22, -0.95, 0.42), (0.0, 0.0, 0.33), 40),            # round A: stencil, bands, driving band, fuze, rim
    ("in_use", (-0.25, -2.6, 1.25), (0.55, 0.15, 0.2), 28),           # a row of rounds by the crate + the pile of spent cases
    ("damaged", (1.2, -0.55, 0.42), (1.02, 0.05, 0.08), 34),          # the pile close: dented, blackened mouths, struck primers
    ("base", (1.55, -0.2, 0.18), (1.25, 0.12, 0.06), 34)]             # case bases: rims + primers


def demo():
    """for show.py: a row of 5 rounds (A first), an S.A.A. crate behind, the pile to the right, one spent case standing"""
    import importlib, crate as C; importlib.reload(C)
    out = []
    for i, yw in enumerate((4, -20, 35, 10, -40)): out += round_(f"rnd_{'A' if i == 0 else i}", (i * 0.115, 0, 0), math.radians(yw))
    out += C.crate("shell_crate", (0.25, 0.42, 0), math.radians(6))
    up = (Vector((0.72, -0.18, 0.0)), Vector((0.72, -0.18, CL_)))      # the standing case: the pile keeps clear of it
    out += case("spent_up", up[0], math.radians(30), lying=False, dent=(200, 0.012))
    out += pile("spent", (1.05, 0.15), n=16, avoid=[up])
    return out


if __name__ == "__main__" and bpy is None:
    print(make_wrap())
