"""OBJECT: TREE STUMP (the shell-blasted trees of the Western Front: Ypres, Somme, Passchendaele woods; plus a plain
saw-cut stump of the farm country behind the line).
Ref: no ref video has a stump; the wood drawing (pale log ends, dark bark, flat tones, a dark line) follows the Samurai
camp's firewood stack and the Cart's timbers (stump/ref/). Shape from real-world knowledge (WW1 photos of Delville
Wood, Sanctuary Wood, Château Wood).

WHAT A REAL ONE IS (the feature list this file builds):
  - TRUNK: 0.4-0.6 m across, never a round cylinder: lobed (2-3 slow bulges), leaning a little, VERTICAL FISSURES cut
    in the bark as real grooves (12-16 round it, wavy, uneven depth), fading out into the root flare
  - ROOT FLARE + ROOTS: the trunk swells ~35 % at the ground and more toward each root (buttresses); 3-5 roots run out
    0.3-0.8 m, humped over the ground and diving back into it (never resting on top, never floating), tapering
  - BLASTED TOP (kind "blasted", 0.5-2.5 m): the trunk snapped at 35-55 % of the height; the break is a jagged crown
    of raw wood; ONE TALL SHARD (an arc of the trunk wall, bark outside, raw wood inside, narrowing to a spear at the
    full height, jagged edges) + a shorter one opposite; 12-18 SPLINTERS: real tapering slivers (triangle section,
    bent, leaning out) round the rim and in the shattered core
  - STRIPPED BARK: 3-5 patches where the blast tore the bark off: raw pale wood, sunk 1 cm under the bark (a real lip)
  - FALLEN LIMB: a broken branch lying beside it (1-1.8 m, sunk a quarter into the ground), splintered at the break,
    two snapped side stubs, raw wood at the breaks
  - SAWN (kind "sawn", 0.3-0.6 m): the same trunk and roots, cut flat (a slight tilt), the RING FACE = logEndHD drawn
    whole on the cap (rings, pith, a drying crack, the bark rim on the edge), no limb
  - COLOURS: bark dark grey-brown, 3 flat tones on N.L, barkHD as raw paint (its fissure lines); raw wood pale cream,
    timberHD grain along the splinters; mud low on the trunk foot (splash, ~18 cm), patchy
  - GRASS: drawn tufts packed round the foot and along the roots (parts.meadow)
  - LINE: a dark own-colour shell (bark 4 mm on trunk + limb; the splinters carry the same shell: they stay apart)
DRAWN LOOK: drawn.mat (3 tones, own colours, AgX pre-compensated); cap = logEndHD on UVs through the same FLOOR switch.
USE: stump(height, kind="blasted"|"sawn", seed, at, grass, limb) -> [objects]."""
import importlib, math, os, random, sys
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
import parts as P
import drawn as D; importlib.reload(D)

BARK = ("#7a6e60", "#5c5248", "#3d3630")      # dark grey-brown (lit, mid, shade)
RAW = ("#d8c39a", "#bca174", "#8c6a44")       # raw wood, weathered: v1 #f2ddae read as clean cream plastic
MUD = "#3e3226"
LINE, LINE_RAW = "#261e17", "#4a3c29"


def _bark(name="stump_bark", along="X"):
    return D.mat(name, BARK, tex="barkHD", metres=0.3, amt=0.4, along=along, grain=[("plasterHD", 0.8, 0.12)], dirt=(MUD, 0.0, 0.3, 0.9),
                 layers=[("#6a6a58", 2.5, 0.35, 0.2)], ao=0.7, ao_col="#1e1812", ao_dist=0.05, sat=0.95)      # deeper bark grain, lichen-grey patches, damp low


def _raw():
    return D.mat("stump_raw", RAW, tex="timberHD", metres=0.2, amt=0.35, along="Z", grain=[("plasterHD", 0.6, 0.12)], dirt=(MUD, 0.0, 0.25, 0.8),
                 layers=[("#c4ab80", 2.0, 0.45, 0.2)], ao=0.7, ao_col="#4a3420", ao_dist=0.03, sat=1.0)      # splinter grooves dark, greyed, damp low


def _cap():
    """the saw face: logEndHD drawn whole on the cap's UVs, own colours (FLOOR switch as drawn.mat)"""
    m = bpy.data.materials.get("stump_cap")
    if m: return m
    m = bpy.data.materials.new("stump_cap"); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); ti = N.new("ShaderNodeTexImage")
    ti.image = bpy.data.images.load(os.path.join(D.TEX, "logEndHD.png"), check_existing=True)
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.1; L.new(ti.outputs["Color"], hs.inputs["Color"])
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.12; L.new(hs.outputs["Color"], em.inputs["Color"])
    di = N.new("ShaderNodeBsdfDiffuse"); L.new(hs.outputs["Color"], di.inputs["Color"])
    fl = N.new("ShaderNodeMixShader"); fl.name = "FLOOR"; fl.inputs[0].default_value = 1.0
    L.new(di.outputs[0], fl.inputs[1]); L.new(em.outputs[0], fl.inputs[2]); L.new(fl.outputs[0], out.inputs["Surface"])
    return m


def _loft(bm, rings, mats=None, tip=None, cap0=True, mat0=0):
    """rings of points (same count, CCW) joined into a tube; mats(j) = material of column j; tip = a point closing the
    last ring (a spear); cap0 = close the first ring flat"""
    rv = [[bm.verts.new(p) for p in r] for r in rings]; n = len(rings[0])
    for a, b in zip(rv, rv[1:]):
        for j in range(n): bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])).material_index = mats(j) if mats else mat0
    if tip is not None:
        t = bm.verts.new(tip); last = rv[-1]
        for j in range(n): bm.faces.new((last[j], last[(j + 1) % n], t)).material_index = mats(j) if mats else mat0
    if cap0: bm.faces.new(rv[0][::-1]).material_index = mat0
    return rv


class _Trunk:
    def __init__(self, R, rnd):
        self.R = R; self.ph = [rnd.uniform(0, 6.28) for _ in range(5)]; n = rnd.randint(3, 5)
        self.roots = [2 * math.pi * i / n + rnd.uniform(-0.35, 0.35) + self.ph[4] for i in range(n)]
        self.lean = (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05))

    def r(self, th, z):
        R, ph = self.R, self.ph
        r = R * (1 + 0.06 * math.sin(2 * th + ph[0]) + 0.04 * math.sin(3 * th + ph[1]))
        f = math.exp(-max(z, 0.0) / 0.22)
        r *= 1 + 0.35 * f + 0.45 * f * sum(max(0.0, math.cos(th - a)) ** 6 for a in self.roots)
        g = max(0.0, math.cos(14 * th + 0.5 * math.sin(z * 3.5 + ph[2]) + ph[3])) ** 6
        return r - 0.017 * g * (0.55 + 0.45 * math.sin(5 * th + ph[2])) * (1 - 0.7 * f)      # fissures, fading into the flare

    def p(self, th, z, k=1.0):
        r = self.r(th, z) * k
        return Vector((r * math.cos(th) + self.lean[0] * z, r * math.sin(th) + self.lean[1] * z, z))


SEG = 112


def _trunk(bm, T, top, rnd, uvl, sawn):
    zs = [-0.14, 0.0, 0.03, 0.07, 0.12, 0.18, 0.26, 0.35]
    z = 0.45
    while z < top - 0.05: zs.append(z); z += 0.045      # fine rings: torn-bark edges stay ragged, not stair-steps
    zs = [q for q in zs if q < top - 0.06]
    ths = [2 * math.pi * j / SEG for j in range(SEG)]
    rv = _loft(bm, [[T.p(th, q) for th in ths] for q in zs])
    if sawn:          # flat cut, a little tilted; rings toward the pith carry the picture's UVs
        tilt = rnd.uniform(-0.04, 0.04); c0 = Vector((T.lean[0] * top, T.lean[1] * top, top))
        rim = [T.p(th, top) for th in ths]; rim = [Vector((v.x, v.y, top + tilt * (v.x - c0.x) / T.R)) for v in rim]
        side = _loft(bm, [[T.p(th, zs[-1]) for th in ths], rim], cap0=False)
        rings = [(side[-1], 1.0)] + [([bm.verts.new(c0 + (v - c0) * k) for v in rim], k) for k in (0.93, 0.62, 0.3)]
        c = bm.verts.new(c0)

        def uv(f, ks):
            for lp, (j, kk) in zip(f.loops, ks):
                a = ths[j] if j is not None else 0.0
                lp[uvl].uv = (0.5 + 0.485 * kk * math.cos(a), 0.5 + 0.485 * kk * math.sin(a))
        for (ra, ka), (rb, kb) in zip(rings, rings[1:]):
            for j in range(SEG):
                j1 = (j + 1) % SEG; f = bm.faces.new((ra[j], ra[j1], rb[j1], rb[j])); f.material_index = 2
                uv(f, [(j, ka), (j1, ka), (j1, kb), (j, kb)])
        last, kl = rings[-1]
        for j in range(SEG):
            j1 = (j + 1) % SEG; f = bm.faces.new((last[j], last[j1], c)); f.material_index = 2
            uv(f, [(j, kl), (j1, kl), (None, 0.0)])
        return
    # blasted: a jagged crown of raw wood, the core shattered lower
    crown = [T.p(th, top + (rnd.uniform(0.03, 0.12) if j % 2 else rnd.uniform(0.0, 0.035)), 0.97) for j, th in enumerate(ths)]
    q = [rnd.uniform(0, 6.28) for _ in range(3)]      # smooth humps inside the rim: per-vertex jags there made the line poke through as dark slivers
    mid = [T.p(th, top + 0.02 + 0.025 * math.sin(3 * th + q[0]) + 0.015 * math.sin(7 * th + q[1]), 0.68) for th in ths]
    core = [T.p(th, top + 0.01 + 0.02 * math.sin(2 * th + q[2]), 0.33) for th in ths]
    side = _loft(bm, [[T.p(th, zs[-1]) for th in ths], crown], cap0=False)
    ring = side[-1]
    for nxt_pts in (mid, core):
        nxt = [bm.verts.new(p) for p in nxt_pts]
        for j in range(SEG): bm.faces.new((ring[j], ring[(j + 1) % SEG], nxt[(j + 1) % SEG], nxt[j])).material_index = 1
        ring = nxt
    c = bm.verts.new(T.p(0, top + 0.01, 0.0))      # a shallow core: a deep pit read as a black hole
    for j in range(SEG): bm.faces.new((ring[j], ring[(j + 1) % SEG], c)).material_index = 1


def _strip(bm, T, top, rnd, n):
    """bark torn off in patches: raw wood sunk 1 cm under the bark lip"""
    pats = [(rnd.uniform(0, 6.28), rnd.uniform(0.3, max(0.35, top - 0.1)), rnd.uniform(0.05, 0.1), rnd.uniform(0.15, 0.35)) for _ in range(n)]      # bark peels in tall strips
    def near(f, lim):
        c = f.calc_center_median(); th = math.atan2(c.y, c.x)
        return any((((th - a + math.pi) % (2 * math.pi) - math.pi) * T.R / w) ** 2 + ((c.z - zc) / h) ** 2 < lim for a, zc, w, h in pats)
    cand = [f for f in bm.faces if f.material_index == 0 and len(f.verts) == 4 and abs(f.normal.z) <= 0.5 and near(f, 3.0)]
    if cand:      # finer faces round the patches: whole coarse faces made the torn edge blocky
        bmesh.ops.subdivide_edges(bm, edges=list({e for f in cand for e in f.edges}), cuts=4, use_grid_fill=True)
    sel = []
    for f in bm.faces:
        if f.material_index != 0 or len(f.verts) != 4: continue
        c = f.calc_center_median(); th = math.atan2(c.y, c.x); zz = c.z
        if zz < 0.22 or zz > top - 0.03 or abs(f.normal.z) > 0.5: continue
        for a, zc, w, h in pats:
            da = (th - a + math.pi) % (2 * math.pi) - math.pi
            wob = 1 + 0.35 * math.sin(zz * 40 + a * 7) + 0.3 * math.sin(th * 17 + zz * 11 + a)      # torn edge, never a rectangle (no per-face noise: that reads as pixels)
            if (da * T.R / w) ** 2 + ((zz - zc) / h) ** 2 < wob: sel.append(f); break
    for f in sel: f.material_index = 1
    ss = set(sel); bnd = list({v for f in sel for v in f.verts if any(g not in ss for g in v.link_faces)})
    for _ in range(12):      # round the staircase border of the selected faces into a torn curve
        if bnd: bmesh.ops.smooth_vert(bm, verts=bnd, factor=0.6, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    if sel: bmesh.ops.inset_region(bm, faces=sel, thickness=0.004, depth=-0.011, use_even_offset=True)


def _shard(bm, T, th_s, z0, z1, rnd):
    """an arc of the trunk wall standing up past the break: bark outside, raw wood in, jagged, ending in a spear"""
    a0, n, rings = rnd.uniform(0.5, 0.8), 11, []
    for i in range(n):
        t = i / n; z = z0 + (z1 - z0) * t
        a = a0 * (1 - t) ** 0.85 * (rnd.uniform(0.75, 1.2) if i else 1.0); c = th_s + 0.12 * math.sin(t * 3.0)
        outv = [T.p(c - a + 2 * a * k / 6, z, 1 - 0.12 * t) for k in range(7)]
        th_ = T.R * 0.36 * (1 - 0.55 * t) + 0.012; push = Vector((math.cos(c), math.sin(c), 0)) * (0.05 * t * t)
        inv = [v - Vector((math.cos(c - a + 2 * a * k / 6), math.sin(c - a + 2 * a * k / 6), 0)) * th_ for k, v in enumerate(outv)][::-1]
        rings.append([v + push for v in outv + inv])
    tipc = th_s + 0.12 * math.sin(3.0)
    tip = T.p(tipc, z1, 0.82) + Vector((math.cos(tipc), math.sin(tipc), 0)) * 0.05
    _loft(bm, rings, mats=lambda j: 0 if j < 6 else 1, tip=tip, mat0=1)


def _spear(bm, base, out, L, w, rnd):
    """one splinter: a bent tapering sliver of triangle section, leaning out"""
    lean = rnd.uniform(0.05, 0.4); up = (Vector((0, 0, 1)) + out * math.tan(lean)).normalized()
    tan = up.cross(out).normalized(); rad = tan.cross(up).normalized()
    sec = [(-w / 2, 0.0), (w / 2, 0.0), (rnd.uniform(-0.2, 0.2) * w, w * rnd.uniform(0.35, 0.6))]
    rings = []
    for i, s in enumerate((1.0, 0.8, 0.55, 0.3)):
        t = i / 4; o = base + up * (L * t) + out * (0.25 * L * t * t * lean) + tan * rnd.uniform(-0.004, 0.004)
        rings.append([o + tan * (x * s) + rad * (y * s) for x, y in sec])
    _loft(bm, rings, tip=base + up * L + out * (0.25 * L * lean) + tan * rnd.uniform(-0.01, 0.01), mat0=1)


def _root(bm, T, a, rnd):
    Lr = rnd.uniform(0.3, 0.8) * T.R / 0.25; r0 = 0.06 * T.R / 0.25; side = rnd.uniform(-0.25, 0.25)
    rings = []
    for i in range(11):
        t = i / 10; d = T.R * 0.55 + Lr * t; aa = a + side * t * t
        rr = r0 * (1 - 0.7 * t) + 0.012; zc = rr * 0.35 - 0.16 * t ** 3 + 0.05 * (1 - t) ** 2
        c = Vector((d * math.cos(aa), d * math.sin(aa), zc)); out = Vector((math.cos(aa), math.sin(aa), 0)); upv = Vector((0, 0, 1)); s = out.cross(upv)
        rings.append([c + s * (rr * math.cos(2 * math.pi * k / 10)) + upv * (rr * 0.8 * math.sin(2 * math.pi * k / 10)) for k in range(10)])
    _loft(bm, rings, tip=sum(rings[-1], Vector()) / 10 + Vector((math.cos(a), math.sin(a), -0.5)) * 0.06)


def _limb(rnd, L, r, name):
    """a broken branch lying along local x: splintered break at x=0, tapering end, two snapped stubs"""
    bm = bmesh.new(); n = 12; rings = []
    for i in range(9):
        t = i / 8; x = L * t; rr = r * (1 - 0.45 * t); wob = Vector((0, rnd.uniform(-0.01, 0.01), rnd.uniform(-0.008, 0.008)))
        ring = [Vector((x, rr * math.cos(2 * math.pi * k / n), rr * math.sin(2 * math.pi * k / n))) + wob for k in range(n)]
        if i == 0: ring = [v + Vector((-rnd.uniform(0.04, 0.14) if k % 2 else -rnd.uniform(0, 0.03), 0, 0)) for k, v in enumerate(ring)]
        rings.append(ring)
    rv = _loft(bm, rings, cap0=False, tip=Vector((L + 0.03, 0, 0)))
    c = bm.verts.new(Vector((-0.05, rnd.uniform(-0.01, 0.01), 0)))      # torn grain sticks out of the break
    for k in range(n): bm.faces.new((rv[0][(k + 1) % n], rv[0][k], c)).material_index = 1      # the raw break
    for x in (rnd.uniform(0.25, 0.45) * L, rnd.uniform(0.55, 0.75) * L):
        a = rnd.uniform(0.6, 2.5); d = Vector((rnd.uniform(0.2, 0.5), math.cos(a), math.sin(a))).normalized()
        rr = r * (1 - 0.45 * x / L); sr = rr * 0.42; s1 = d.cross(Vector((1, 0, 0))).normalized(); s2 = d.cross(s1)
        base = Vector((x, 0, 0)); ln = rnd.uniform(0.12, 0.25)
        rings = [[base + d * (ln * t) + s1 * (sr * (1 - 0.2 * t) * math.cos(2 * math.pi * k / 8)) + s2 * (sr * (1 - 0.2 * t) * math.sin(2 * math.pi * k / 8)) for k in range(8)] for t in (0.0, 0.5, 1.0)]
        rs = _loft(bm, rings, cap0=False)
        top = rs[-1]; cc = bm.verts.new(base + d * (ln + 0.02))
        for k in range(8): bm.faces.new((top[k], top[(k + 1) % 8], cc)).material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = P.obj(name, me, _bark("stump_bark_limb", along="Z")); me.materials.append(_raw())
    for p in me.polygons: p.use_smooth = False
    return o


def stump(height=1.6, kind="blasted", seed=0, at=(0.0, 0.0, 0.0), grass=True, limb=None, limb_dir=None, name="stump"):
    """a shattered (kind "blasted", height 0.5-2.5 m) or saw-cut (kind "sawn", 0.3-0.6 m) stump, origin at the ground,
    0.4-0.6 m across. limb None = a fallen limb beside a blasted one; limb_dir = its side (radians, None = random). -> [trunk, limb?, lines, grass?]"""
    rnd = random.Random(seed); R = rnd.uniform(0.2, 0.28); T = _Trunk(R, rnd); sawn = kind == "sawn"
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    top = height if sawn else max(0.32, height * rnd.uniform(0.35, 0.5)) if height > 0.75 else height * 0.8
    _trunk(bm, T, top, rnd, uvl, sawn)
    if not sawn: _strip(bm, T, top, rnd, rnd.randint(3, 5))
    for a in T.roots: _root(bm, T, a, rnd)
    shard_a = rnd.uniform(0, 6.28)
    if not sawn:
        if height > top + 0.15:
            _shard(bm, T, shard_a, top - 0.1, height, rnd)
            _shard(bm, T, shard_a + math.pi + rnd.uniform(-0.6, 0.6), top - 0.1, top + (height - top) * rnd.uniform(0.3, 0.45), rnd)
        for i in range(rnd.randint(12, 18)):
            a = rnd.uniform(0, 6.28); fr = rnd.uniform(0.3, 0.95)
            if fr > 0.55 and abs((a - shard_a + math.pi) % (2 * math.pi) - math.pi) < 0.8: continue
            base = T.p(a, top - 0.04, fr); out = Vector((math.cos(a), math.sin(a), 0))
            _spear(bm, base, out, rnd.uniform(0.08, 0.36) * (0.5 + 0.7 * fr), rnd.uniform(0.018, 0.05), rnd)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = P.obj(name, me, _bark()); me.materials.append(_raw()); me.materials.append(_cap())
    o.location = at; o.rotation_euler.z = rnd.uniform(0, 6.28)
    out = [o]
    if limb if limb is not None else not sawn:
        L = rnd.uniform(1.0, 1.7); lr = rnd.uniform(0.06, 0.09); a = rnd.uniform(0, 6.28) if limb_dir is None else limb_dir
        lo = _limb(rnd, L, lr, name + "_limb"); d = R + 0.45
        lo.location = (at[0] + d * math.cos(a), at[1] + d * math.sin(a), at[2] + lr * 0.72)
        lo.rotation_euler = (rnd.uniform(-0.1, 0.1), rnd.uniform(-0.04, 0.02), a + rnd.uniform(-0.9, 0.9)); out.append(lo)
    out += P.shell(out, LINE, thick=0.004)
    if grass:
        pts = []
        for i in range(int(18 + R * 40)):
            b = 2 * math.pi * i / int(18 + R * 40) + rnd.uniform(-0.15, 0.15); rr = T.r(b - o.rotation_euler.z, 0.0) * rnd.uniform(1.05, 1.5)
            pts.append((at[0] + rr * math.cos(b), at[1] + rr * math.sin(b), rnd.uniform(0.5, 0.85)))
        for a in T.roots:
            for k in range(3):
                d = T.R * 1.2 + rnd.uniform(0.1, 0.6); b = a + o.rotation_euler.z + rnd.uniform(-0.4, 0.4)
                pts.append((at[0] + d * math.cos(b), at[1] + d * math.sin(b), rnd.uniform(0.4, 0.7)))
        out.append(P.meadow(pts, "green", sway=0, name=name + "_grass"))
    return out


VIEWS = [  # (name, camera, aim, lens)   sun from -x -y: the cameras stand on the lit side
    ("close", (-1.25, -1.75, 2.05), (0.0, 0.0, 1.15), 32),          # the splintered top: shard, splinters, crown, stripped bark
    ("in_use", (-4.6, -7.0, 1.7), (0.4, 1.2, 0.8), 24),             # three stumps in torn ground at a man's eye
    ("sawn", (3.05, -3.2, 1.25), (3.6, -2.3, 0.32), 32),          # the saw-cut ring face
    ("limb", (-0.3, -1.95, 0.8), (0.65, 0.0, 0.15), 30)]            # the fallen limb + roots at the hero's foot            # the saw-cut ring face
OWN_GROUND = False      # show.py's dirt plane = the torn earth


def demo():
    """for show.py: the hero blasted stump at the origin (with its limb), two more in torn ground behind, a sawn stump at
    the right; grass in patches with bare dirt between, a few stones"""
    import rocks as RK; importlib.reload(RK)
    out = stump(1.9, "blasted", seed=4, limb_dir=0.0, name="stump_hero")      # limb off to the right: never into the close lens
    out += stump(2.4, "blasted", seed=11, at=(-2.2, 3.4, 0), name="stump_tall")
    out += stump(0.85, "blasted", seed=7, at=(2.1, 2.6, 0), limb=False, name="stump_low")
    out += stump(0.42, "sawn", seed=3, at=(3.6, -2.3, 0), name="stump_sawn")
    out += RK.scatter((-3.0, -1.0, 4.0, 5.0), 22, seed=9, grass=False, name="stump_stones")
    rnd = random.Random(5); pts = []
    for gx in range(-35, 35):
        for gy in range(-12, 45):
            p = (gx * 0.18 + rnd.uniform(-0.07, 0.07), gy * 0.18 + rnd.uniform(-0.07, 0.07))
            if math.sin(p[0] * 1.3 + 0.7) * math.cos(p[1] * 1.1) + 0.35 * math.sin(p[0] * 3.1 + p[1] * 2.3) < 0.05: continue      # torn: bare earth between the patches
            if any((p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 < 0.4 ** 2 for c in ((0, 0), (-2.2, 3.4), (2.1, 2.6), (3.6, -2.3))): continue
            pts.append((p[0], p[1], rnd.uniform(0.45, 0.8)))
    out.append(P.meadow(pts, "green", tall=(0.12, 0.3), sway=0, name="stump_field_grass"))
    return out
