"""TERRAIN 10: HEDGES, DRY-STONE WALLS, FENCES + ROADSIDE POLES (step 5, the world kit; overnight run 2026-12-05, the
raised bar: the first sheet at the refs' level). The bounds of a farmed place on the ground of pieces 1-9: what runs along
the field edges (g["terrain"]["fields"], piece 6) and along the road (g["terrain"]["roads"], piece 4).
    import bounds as BD
    g = ...                                                   # pieces 1-9 first (fields, roads, trees, water, rocks)
    E = BD.edges(g, mix=dict(hedge=.46, wall=.1, fence=.12, open=.32), seed=10, force=[((x, y), "wall"), ...])
    BD.road_fences(g, runs=[(road, side_m, s0, s1), ...], gates=[(road, side, s, open)])  -> fence runs along a road
    BD.poles(g, road=0, side=-6.5, spacing=31.0, s0=12.0, s1=None)                        -> pole spots (+ the wires)
    BD.build(g, season, lenses=[(x, y), ...], edges=E, fence_runs=..., pole_spots=...)    -> every object of this piece
    BD.demo(season)                                           -> piece 9's demo place (rocks_place.demo) + this piece
  APPROVED objects it PLACES and never edits: objects/fence.py (post(), rail(): its posts, rails, nails, line and
  materials, compiled once), objects/rocks.py (rock(): the wall stones are its stones, squashed to slabs, + its line).
  Everything many is INSTANCED (Geometry Nodes Instance on Points from a few prototypes): hedge segments, posts, rails,
  wall segments, poles. Writes g["terrain"]["bounds"] (json runs: kind, pts) for the pieces after it.

FEATURE LIST (refs: terrain/ref/FEATURES_hedges_walls_fences.md, frames terrain/ref/hedges_walls_fences/; NO ref for a
dry-stone wall, a hedgerow along every field edge from a low lens, a winter fence on open fields, spring blossom:
knowledge in the house style, said plainly):
  [1] HEDGE (Czech 7 free-grown bushes; knowledge for the field-edge hedgerow): a living band 1.5-2 m tall, 1.6-1.9 m wide,
      of lumpy leaf masses in the house leaf look (trees.py's masses + leaf sprigs + crown_mat: lit pale top / sun side,
      dark blue-green under and in), an UNEVEN TOP (masses of their own heights, per-segment height), GAPS (a field
      gate, a missing bush, a tree trunk), woody stems in the gaps at the foot, the odd HEDGEROW TREE standing out of it
      (piece 7's oak / lime), a soft dark SHADE LINE along its foot (both sides), grass tufts packed at its foot near a lens.
  [2] HEDGE SEASONS: summer deep green (Czech 7); autumn mixed brown / gold / olive with red BERRIES on the sprig tips;
      winter BARE: a dark grey-purple twig mass with bristling twigs out of its outline and SNOW on top (lawn 17.3: snow
      caps on the hedge tops); spring fresh light green + white BLOSSOM (hawthorn: knowledge).
  [3] DRY-STONE WALL (knowledge, no ref: the approved rocks.py stone, squashed to flat slabs): ~1.2 m with its coping,
      BATTERED (0.75 m at the foot, 0.45 m under the coping), two faces of flat stones in rough courses (running bond,
      each stone its own size and tilt), dark joints (the hearting between the faces), a COPING row of UPRIGHT stones
      leaning one way, moss on the tops / shade side / joints (rocks.py's own), earth dark at the foot, a STILE (through
      stones jutting out as steps) or a GAP (a field entrance), winter a soft SNOW PAD along the top.
  [4] FENCE (Czech 3 / 7: dark post-and-2/3-rail fences both road sides, 1-2 m back from the verge): the APPROVED
      post-and-rail fence (fence.post / fence.rail, its look and its damage: a leaning post now and then, a missing
      rail), posts every ~2.4 m following the ground (rails pitched post to post), GATES at field entrances (5 bars +
      a brace, one standing open where the field path leaves the road), winter a snow line on the rails + post tops.
  [5] POLES (Czech 3 / 38, Mirror 14): telegraph poles ~8 m along ONE side of the road ~31 m apart, a slight lean, one
      cross-arm with 4 insulators, 4 WIRES SAGGING between them (thin: they fade out with distance like the refs).
  [6] FAR: from the high lens the hedges read as DARK strokes / dotted bands along the field edges (FEATURES: jar 46.5,
      Cart 43.5), walls as thin pale-grey lines, fences vanish to a dashed hair (as in the refs); near = full geometry
      (sprigs, stones, nails), far = the same prototypes simpler (LOD 1: masses only, the wall as its core + coping):
      one hand-over at NEAR m from the ground lenses.
  [7] KEEP-OFFS: never on the road bed + verge, the stream channel + bank, the pond, under the people, through a tree
      trunk (piece 7 + the piece-2 forest points) or a rock (piece 9's placements); a field edge that runs along the
      road is the road fence's (one boundary, not two).
MEASURED 2026-12-05 (show_terrain.py's build half + own grab loop, preset "clear" as-is, grabs bounds_ours/; WORLD-HAZE
DIAGNOSTIC bounds_ours/diag_world/ = haze 60-700 m 0.6, edge_k 0.9 in memory only; two new lenses: "bounds" = the hedge close,
"wall" = the dry-stone wall close; richness LC / ED as grass.py at our grab's pixel scale; sheet hedges_check.jpg):
  hedge close summer #234e39 / #507c46 / #7ea163 vs Czech 7 #193223 / #4e7541 / #7d9f51, LC/ED 49/43 vs 47/48 (r1 one sprig a
  vertex + light mass: ED -31 % -> two sprigs + the mass under the leaves darker); autumn r1 one orange beech wall -> olive /
  brown / gold; winter r1 black masses on "legs" (the trees' twig tones on solid masses) -> grey-brown twig mass down to the
  ground + a twig lace + snow cap (snow_th 0.56); wall r1 = small stones floating in a brown hearting -> stones x1.3 packed edge
  to edge; fences + poles (stage) 61/46 vs Czech 3 33/30 (ours busier: piece 5's meadow behind); high field edges 17/13 vs jar
  46.5 19/26 (ink). Counts (summer): 896 field edges (408 hedge / 82 wall / 116 fence / 290 open), 4701 hedge segments (74
  LOD 0) from 6 protos, 1155 wall segments from 5, 1680 posts + 4415 rails from 7 approved-fence protos, 3 gates (objects),
  20 poles + 1 wire mesh, ~52 hedgerow trees (piece 7's plant()). Regressions vs rocks_ours: earlier boxes identical; changed
  pixels 1.8-6.7 % = this piece's objects. look_check 60 flags / 24 stills (piece 9: 69 / 26), same kinds. Memory peak 10.8 GB,
  full build ~80 s (one season a call), bounds-only rebuild ~40 s, grabs <= 40 s; no crash.
FIX ROUND (lead, 3 offs): (1) wall = LEVEL courses of flat slabs 2-4x longer than tall (rocks.py stones squashed, never tilted),
the batter stepped per course, thin joints, through-stones, a cover band under the upright coping, chalk family; the wall lens
looks north (its face takes the light): face (summer diag) #2c2119 / #938564 / #aaa57f, winter lit #b9ac94 vs cliff #433a26 /
#ad9f85 / #b8ab92; (2) the bare winter hedge near = trees.py's twig look as a lace on stems (bd_twig grey-brown), see-through,
snow lying on the top twig ends + caught lower (LOD 1 far keeps the masses); (3) poles(avoid=): no pole in the stage lens's
people cone (16 deg), the wires span the gap. Regressions: stage changed px 2.3-3.7 %; look_check 62 / 24, same kinds.
LEFT (said plainly): the stile (3 through-stones) hardly reads in the wall lens; the winter hedge is a smooth mass under a
twig lace (no bare-hedge ref); far LOD 1 hedges lumpier than jar 46.5's clean bands; the fence keeps the approved silver-grey
wood (Czech 3's is near-black); poles only from the stage north (s0 12 put a span 3 m past the wide lens); the as-is haze
washes far hedges pale + lavender shade (END light pass)."""
import importlib, json, math, os, random, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Euler, noise as MN

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "terrain")
for p_ in (HERE, os.path.join(HERE, "..", "objects"), os.path.join(HERE, "..", "..", "world"), os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")):
    if p_ not in sys.path: sys.path.insert(0, p_)
import seasons
import parts as P
import fence as FE      # APPROVED (objects/fence.py): import and call, never edit
import rocks as RK      # APPROVED (objects/rocks.py): import and call, never edit
import trees as TR
import rocks_place as RP
from cl_lib import hx4

TAG = "tg_bd10"
MIX = dict(hedge=0.46, wall=0.1, fence=0.12, open=0.32)
NEAR = 38.0           # m from the nearest ground lens: LOD 0 (sprigs, stones) inside, LOD 1 past it
TUFT_D = 26.0         # m: grass tufts / leaves at the feet only this near a ground lens
HEDGE_STEP = 2.5      # m between hedge segment centres (a segment is ~3 m: they overlap)
WALL_SEG = 2.4        # m: one wall segment prototype
FENCE_OFF = 4.3       # m from the road centre: bed ~1.7 + verge 1.3 + 1.3 back (Czech 3: 1-2 m back from the verge)
POLE = dict(h=8.2, arm=7.55, ins=(-0.72, -0.36, 0.36, 0.72), r=(0.135, 0.095), sag=0.013)
OLD_TO_LIGHT = TR.OLD_TO_LIGHT


def _smooth(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- shared bits
def _coll(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c


def _own(o, coll):
    for c in list(o.users_collection): c.objects.unlink(o)
    coll.objects.link(o); o[TAG] = 1; o.location = (0.0, 0.0, -300.0); o.rotation_euler = (0.0, 0.0, 0.0); o.scale = (1.0, 1.0, 1.0)
    return o


def _join(objs, name, coll, keep_xform=False):
    """objects -> ONE prototype mesh (their materials merged), transforms baked (keep_xform=False: each object's own
    matrix into the mesh), the temps removed"""
    bm = bmesh.new(); mats = []
    for o in objs:
        me = o.data.copy()
        if not keep_xform: me.transform(o.matrix_basis)
        idx = []
        for m in me.materials:
            m = next((q for q in mats if q.name.split(".")[0] == m.name.split(".")[0] and m.name.startswith("drawn_line")), m)      # P.shell makes a line material per call: one per prototype
            if m not in mats: mats.append(m)
            idx.append(mats.index(m))
        n0 = len(bm.faces); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]: f.material_index = idx[f.material_index] if idx else 0
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for o in objs: bpy.data.objects.remove(o, do_unlink=True)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return _own(o, coll)


def _inst(name, coll, pts, kind, sv, rot, cl=None, cs=None, shadow=True):
    """Instance on Points: proto `kind` (index in coll), scale sv, Euler rot (XYZ) per point (+ crown colours cl / cs)"""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in pts], [], [])
    me.attributes.new("kind", "INT", "POINT").data.foreach_set("value", [int(k) for k in kind])
    me.attributes.new("sv", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(sv, np.float32).ravel())
    me.attributes.new("rot", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(rot, np.float32).ravel())
    for nm, v in (("cl", cl), ("cs", cs)):
        if v is not None: me.attributes.new(nm, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.asarray(v, np.float32).ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o[TAG] = 1; o.visible_shadow = shadow
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links; gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = coll; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    io = N.new("GeometryNodeInstanceOnPoints"); io.inputs["Pick Instance"].default_value = True
    def nat(nm, typ):
        a = N.new("GeometryNodeInputNamedAttribute"); a.data_type = typ; a.inputs["Name"].default_value = nm; return a.outputs["Attribute"]
    er = N.new("FunctionNodeEulerToRotation"); L.new(nat("rot", "FLOAT_VECTOR"), er.inputs[0])
    L.new(gi.outputs[0], io.inputs["Points"]); L.new(ci.outputs[0], io.inputs["Instance"]); L.new(nat("kind", "INT"), io.inputs["Instance Index"])
    L.new(er.outputs[0], io.inputs["Rotation"]); L.new(nat("sv", "FLOAT_VECTOR"), io.inputs["Scale"]); L.new(io.outputs[0], go.inputs[0])
    o.modifiers.new("bounds", "NODES").node_group = ng
    return o


def _snow_strip(bm, length, w, h, z, axis="Z", seed=0, n=10):
    """a soft snow ridge (half-ellipse section, wavy) along local `axis` from 0 to length at height z (Y up for Z rails)"""
    rings = []
    for i in range(n + 1):
        t = i / n; k = 0.75 + 0.25 * math.sin(math.pi * t) ** 0.5 + 0.12 * MN.noise(Vector((t * 4.0, seed, 0.3)))
        ring = []
        for j in range(7):
            a = math.pi * j / 6; u, v = math.cos(a) * w * 0.5, math.sin(a) * h * k
            ring.append(bm.verts.new((u, z + v, t * length) if axis == "Z" else (t * length, u, z + v)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(6): bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]) if axis == "Z" else (a[j], a[j + 1], b[j + 1], b[j]))


# ---------------------------------------------------------------- prototypes
def _fence_protos(season, s, coll):
    """the APPROVED post (4 seeds) + rail (3 seeds, with its nails + line; local Z = along the rail) as prototypes;
    winter: a snow line on each rail top + a cap on each post top. -> (post indices, rail indices)"""
    snow = TR.snow_mat(f"tg_bd10_snow_f_{season}", s) if s.get("bd_snow") else None
    out_p, out_r, i = [], [], 0
    for k in range(4):
        o = FE.post(f"bd10p_post{k}", (0.0, 0.0, 0.0), (0.0, 0.0), seed=11 + k)
        parts = [o] + P.shell([o], FE.LINE, thick=0.004)
        if snow:
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=5, radius=0.085, matrix=Matrix.Translation((0, 0, FE.H - 0.03)) @ Matrix.Diagonal((1.0, 1.0, 0.55, 1.0)))
            me = bpy.data.meshes.new("bd10_cap"); bm.to_mesh(me); bm.free(); me.materials.append(snow); parts.append(bpy.data.objects.new("bd10_cap", me))
        _join(parts, f"bd10p_{i:02d}_post", coll, keep_xform=True); out_p.append(i); i += 1
    for k in range(3):
        r, n = FE.rail(f"bd10p_rail{k}", (0.0, 0.0, 0.0), (0.0, 0.0, FE.BAY), seed=21 + k)      # along +Z: identity turn, the grain runs along it
        r.rotation_euler = n.rotation_euler = (0.0, 0.0, 0.0)
        parts = [r, n] + P.shell([r], FE.LINE, thick=0.004)
        if snow:
            bm = bmesh.new(); _snow_strip(bm, FE.BAY, 0.075, 0.035, 0.045, "Z", seed=k); me = bpy.data.meshes.new("bd10_rs"); bm.to_mesh(me); bm.free()
            me.materials.append(snow); parts.append(bpy.data.objects.new("bd10_rs", me))
        _join(parts, f"bd10p_{i:02d}_rail", coll, keep_xform=True); out_r.append(i); i += 1
    return out_p, out_r


def _pole_proto(season, s, coll):
    """a telegraph pole: a tapered 10-sided log ~8 m, a cross-arm + 2 braces, 4 insulators; drawn wood (drawn.mat, the
    fence's own recipe in the pole's darker creosote tones), its line"""
    import drawn as D
    lit, mid, sh = s["bd_pole"]
    wood = D.mat(f"tg_bd10_pole_{season}", (lit, mid, sh), tex="timberHD", metres=0.9, amt=0.3, along="Z", dirt=("#3a2e22", 0.0, 0.5, 0.8), ao=0.5, ao_col="#1e1812", sat=1.0)
    ins = P.toon(f"tg_bd10_ins_{season}", "#e8e2d4", "#8c8a86", to_light=OLD_TO_LIGHT, split=-0.1, soft=0.1)
    bm = bmesh.new(); H = POLE["h"]
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=POLE["r"][0], radius2=POLE["r"][1], depth=H + 0.6, matrix=Matrix.Translation((0, 0, (H - 0.6) / 2)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0.13, POLE["arm"])) @ Matrix.Diagonal((1.85, 0.1, 0.12, 1.0)))      # the cross-arm, across the line, on the pole's face
    for sx in (-1, 1):      # braces from the arm to the pole
        a, b = Vector((sx * 0.55, 0.12, POLE["arm"] - 0.05)), Vector((0.0, 0.12, POLE["arm"] - 0.75)); d = b - a
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((a + b) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((0.035, 0.05, d.length, 1.0)))
    for f in bm.faces: f.smooth = False
    me = bpy.data.meshes.new("bd10_pole"); bm.to_mesh(me); bm.free(); me.materials.append(wood); po = bpy.data.objects.new("bd10_pole", me); bpy.context.scene.collection.objects.link(po)
    bi = bmesh.new()
    for x in POLE["ins"]:
        bmesh.ops.create_cone(bi, cap_ends=True, segments=8, radius1=0.045, radius2=0.03, depth=0.13, matrix=Matrix.Translation((x, 0.13, POLE["arm"] + 0.12)))
    mi = bpy.data.meshes.new("bd10_ins"); bi.to_mesh(mi); bi.free(); mi.materials.append(ins); io_ = bpy.data.objects.new("bd10_ins", mi); bpy.context.scene.collection.objects.link(io_)
    parts = [po, io_] + P.shell([po], "#221c16", thick=0.012)
    return _join(parts, "bd10p_pole", coll, keep_xform=True)


def _stone(size_xyz, seed, fam, at, rot=(0.0, 0.0, 0.0)):
    """one APPROVED rocks.rock() stone squashed to a slab of size_xyz (m), its line with it -> [objects]"""
    sx, sy, sz = size_xyz; objs = RK.rock(0.3, seed=seed, kind="broken", grass=False, name="bd10_st")
    r = objs[0]; co = np.empty(len(r.data.vertices) * 3); r.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    lo, hi = co.min(0), co.max(0); c = (lo + hi) / 2; ext = np.maximum(hi - lo, 1e-4)
    M = Matrix.Translation(at) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((sx / ext[0], sy / ext[1], sz / ext[2], 1.0)) @ Matrix.Translation(Vector(-c))
    if r.data.materials and not r.data.materials[0].name.endswith(fam):      # one stone family per wall (rocks.py picks at random)
        r.data.materials[0] = RK._mat(RK._klass(0.3), fam)
    for o in objs: o.matrix_basis = M
    return objs


def _wall_proto(name, coll, seed, lod, season, s, fam="chalk", stile=False):
    """one 2.4 m segment of dry-stone wall along local X (centred), foot at z 0: two battered faces of flat stones in
    courses + the dark hearting + a coping of upright stones (+ stile steps) (+ winter snow pad). LOD 1 = the hearting +
    a few big stones + the coping as slabs (far: a 1.2 m wall is a few pixels)"""
    rnd = random.Random(seed); L2 = WALL_SEG / 2 + 0.04; W0, Wt, Hw = 0.78, 0.46, 0.92
    half = lambda z: (W0 - (W0 - Wt) * z / Hw) / 2
    parts = []
    core = P.toon(f"tg_bd10_heart_{season}", "#5a5246", "#302a24", to_light=OLD_TO_LIGHT, split=-0.1, soft=0.05)      # the joints = the hearting behind the face stones (fix round: lighter, they are thin now)
    bm = bmesh.new(); vs = []
    for x in (-L2, L2):
        for z, sd in ((0.0, -1), (0.0, 1), (Hw, 1), (Hw, -1)): vs.append(bm.verts.new((x, sd * (half(z) - 0.05), z - (0.1 if z == 0 else 0.0))))
    for q in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)): bm.faces.new([vs[i] for i in q])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("bd10_core"); bm.to_mesh(me); bm.free(); me.materials.append(core); co_ = bpy.data.objects.new("bd10_core", me); bpy.context.scene.collection.objects.link(co_); parts.append(co_)
    # FIX ROUND (lead: "a dark rubble heap, no rows"): LEVEL courses of flat slabs 2-4x longer than tall, each course stepped in
    # (the batter) instead of every stone tilted, joints a few mm (the hull covers ~65 % of its box: x1.28 / z1.3; x1.1 left wide brown joints), a through-
    # stone now and then, a cover band of long flat stones under the coping
    cs = (rnd.uniform(0.11, 0.16) for _ in range(99))
    if lod == 0:
        for sd in (-1, 1):
            z = 0.0; k = 0
            while z < Hw - 0.06:
                h = next(cs) * (1.3 if k == 0 else 1.0); x = -L2 - (rnd.uniform(0.08, 0.26) if k % 2 else 0.02)
                while x < L2 + 0.08:
                    ln = min(4.0 * h, max(2.0 * h, rnd.uniform(0.26, 0.56))); dp = rnd.uniform(0.24, 0.34); zc = z + h / 2; face = half(zc)
                    through = sd == -1 and k in (2, 4) and rnd.random() < 0.2
                    yc = 0.0 if through else sd * (face - dp / 2 + 0.012)
                    if through: dp = 2 * face + 0.2      # a through-stone: across the wall, jutting a little both sides
                    parts += _stone((ln * 1.28, dp, h * 1.3), rnd.randrange(10 ** 6), fam, (x + ln / 2, yc, zc), (rnd.uniform(-0.02, 0.02), rnd.uniform(-0.025, 0.025), rnd.uniform(-0.03, 0.03)))
                    x += ln + rnd.uniform(0.004, 0.018)
                z += h + 0.003; k += 1
        if stile:      # step stile: 3 long through-stones jutting out both sides as steps
            for zz, xx in ((0.3, -0.25), (0.6, 0.05), (0.9, 0.35)):
                parts += _stone((0.34, W0 + 0.75, 0.12), rnd.randrange(10 ** 6), fam, (xx, 0.0, zz), (0.0, rnd.uniform(-0.03, 0.03), rnd.uniform(-0.04, 0.04)))
    else:      # far: 4 long courses a side (a few px: the rows still read as lines)
        for sd in (-1, 1):
            for zc in (0.13, 0.36, 0.58, 0.8):
                for x0 in (-0.85, 0.0, 0.85):
                    parts += _stone((0.9, 0.22, 0.24), rnd.randrange(10 ** 6), fam, (x0 + (0.3 if zc in (0.36, 0.8) else 0.0), sd * (half(zc) - 0.09), zc))
    x = -L2
    while x < L2:      # the cover band: long flat stones across the top
        ln = rnd.uniform(0.45, 0.8); parts += _stone((ln * 1.05, Wt + 0.08, 0.075), rnd.randrange(10 ** 6), fam, (x + ln / 2, 0.0, Hw + 0.035)); x += ln + 0.01
    x = -L2 + 0.05; lean = rnd.choice((-1, 1)) * 0.16; Hc = Hw + 0.07      # the coping: upright stones on edge, leaning one way
    while x < L2:
        t = rnd.uniform(0.11, 0.18) if lod == 0 else 0.34; hh = rnd.uniform(0.24, 0.32)      # r1 0.09-0.15 packed tight: the rock AO turned the whole coping near-black
        parts += _stone((t, Wt + 0.04, hh), rnd.randrange(10 ** 6), fam, (x + t / 2, rnd.uniform(-0.015, 0.015), Hc + hh * 0.45), (0.0, lean + rnd.uniform(-0.05, 0.05), rnd.uniform(-0.04, 0.04)))
        x += t + (rnd.uniform(0.015, 0.04) if lod == 0 else 0.0)
    if s.get("bd_snow"):      # winter: a soft snow pad along the coping
        bm = bmesh.new(); _snow_strip(bm, 2 * L2 + 0.1, Wt + 0.2, 0.16, Hc + 0.22, "X", seed=seed); bmesh.ops.translate(bm, verts=bm.verts[:], vec=(-L2 - 0.05, 0.0, 0.0))
        me = bpy.data.meshes.new("bd10_ws"); bm.to_mesh(me); bm.free(); me.materials.append(TR.snow_mat(f"tg_bd10_snow_w_{season}", s))
        so = bpy.data.objects.new("bd10_ws", me); bpy.context.scene.collection.objects.link(so); parts.append(so)
    return _join(parts, name, coll)


_OCT = ([Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))],      # a berry / floret: an octahedron (a few px)
        [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])


def _bare_lace(B, rnd, seed):
    """FIX ROUND (lead: "a smooth purple-brown blob"): the bare winter hedge near = trees.py's winter twig look: stems from
    the ground (bark), branches, twigs, twiglets (twig material, piece 7's lace), see-through; snow lying on the highest
    twig ends and caught lower in the lace (soft flattened lumps, the snow material)"""
    tops = []
    for i in range(13):
        x = -1.45 + 2.9 * (i + rnd.random()) / 13; y = rnd.uniform(-0.28, 0.28)
        st, sr, sd_ = TR._limb(rnd, Vector((x, y, -0.15)), Vector((rnd.uniform(-0.22, 0.22), rnd.uniform(-0.3, 0.3), 1.0)), rnd.uniform(1.25, 1.75), 0.021, 0.008, bend=0.2, segs=4)      # r2 0.032: a row of saplings
        TR._tube(B, st, sr, 5, 1, 1.0)
        for k in range(6):
            t = rnd.uniform(0.2, 0.95); seg = min(len(st) - 2, int(t * (len(st) - 1))); p0 = st[seg].lerp(st[seg + 1], 0.5)
            p1, r1, d1 = TR._limb(rnd, p0, TR._tilt(sd_, math.radians(rnd.uniform(28, 65)), rnd.uniform(0, 6.28)), rnd.uniform(0.4, 0.85), 0.014, 0.006, bend=0.3, segs=3)
            TR._tube(B, p1, r1, 3, 3, 2.0)
            for _ in range(9):
                q0 = p1[0].lerp(p1[-1], rnd.uniform(0.3, 1.0))
                p2, r2, d2 = TR._limb(rnd, q0, TR._tilt(d1, math.radians(rnd.uniform(25, 60)), rnd.uniform(0, 6.28)), rnd.uniform(0.16, 0.36), 0.007, 0.003, bend=0.35, segs=2)
                TR._tube(B, p2, r2, 3, 3, 3.0); tops.append(p2[-1])
                if rnd.random() < 0.5:
                    p3, r3, _ = TR._limb(rnd, p2[-1], TR._tilt(d2, math.radians(rnd.uniform(25, 55)), rnd.uniform(0, 6.28)), rnd.uniform(0.08, 0.16), 0.004, 0.0025, bend=0.3, segs=1)
                    TR._tube(B, p3, r3, 3, 3, 4.0)
    tops.sort(key=lambda p: -p.z)
    for j, p in enumerate(tops[:44]):      # snow lying on top (r2 0.09-0.17 sat on the tips: cotton balls)
        TR._blob(B, p + Vector((0.0, 0.0, -0.06)), rnd.uniform(0.06, 0.12), 1, 2, p - Vector((0.0, 0.0, 1.0)), seed=seed * 3.1 + j, squash=0.34, bv=0.5, keep=0.85)
    for j, p in enumerate(rnd.sample(tops[44:], min(22, max(0, len(tops) - 44)))):      # caught lower in the twigs
        TR._blob(B, p, rnd.uniform(0.04, 0.08), 1, 2, p - Vector((0.0, 0.0, 1.0)), seed=seed * 5.7 + j, squash=0.5, bv=0.5, keep=0.85)


def _hedge_proto(name, coll, seed, lod, season, s, mats):
    """one ~3 m hedge segment along local X (centred), foot at z 0: lumpy leaf masses of their own heights (trees.py's
    masses, normals blended toward the hedge's own axis), leaf sprigs over the outside (LOD 0), woody stems at the foot;
    autumn berries / spring blossom on sprig tips; winter = a bare twig mass with bristling twigs (snow by crown_mat)"""
    rnd = random.Random(seed); B = TR._B(); bare = bool(s.get("tree_bare")); dots = s.get("bd_dots")
    n = 8 if lod == 0 else 5
    if bare and lod == 0: _bare_lace(B, rnd, seed); n = 0      # fix round: near, the bare hedge is a twig lace (the masses stay for the far LOD 1)
    for j, x in enumerate(np.linspace(-1.35, 1.35, n)):
        x += rnd.uniform(-0.12, 0.12); r = rnd.uniform(0.5, 0.72) * (0.88 if bare else 1.0)
        cs = [Vector((x, rnd.uniform(-0.16, 0.16), rnd.uniform(0.45, 0.62) if bare else rnd.uniform(0.55, 0.85)))]      # bare: down to the ground (r1 masses on 'legs')
        if rnd.random() < 0.55: cs.append(cs[0] + Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.12, 0.12), r * rnd.uniform(0.55, 0.85))))      # the uneven top: a mass riding up
        for q_, c in enumerate(cs):
            rr = r * (0.72 if q_ else 1.0); cc = Vector((c.x, 0.0, 0.35))
            pts = TR._blob(B, c, rr, 2 if lod == 0 else 1, 0, cc, seed=seed * 7.3 + j * 3.1 + q_, squash=0.86, bv=0.4 + 0.2 * rnd.random(), keep=0.22)      # keep 0.22: the normals mostly the hedge's own (one lit top / shade side, no line round every mass: Czech 7 = one mottled band)
            if lod: continue
            for (co, nrm, q, ao) in pts:
                if ao < 0.3: continue
                if bare:      # bristling twigs out of the outline (the bare hedge's lace)
                    if q.z < -0.6 or rnd.random() > 0.7: continue      # r1 0.3 on the top only: a smooth purple mass under the snow; the lace over it all = the twig texture
                    d = (q + Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0.3))).normalized()
                    tp, tr_, _ = TR._limb(rnd, co - q * 0.1, d, rnd.uniform(0.16, 0.42), 0.009, 0.003, bend=0.4, segs=2)
                    TR._tube(B, tp, tr_, 3, 3, 3.0); continue
                for _ in range(2):      # two sprigs a vertex: Czech 7's dense fine leaf mottling (one: ED -22 %)
                    if rnd.random() > 0.9: continue
                    tg = q.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))).normalized()
                    dd = (q * rnd.uniform(0.35, 0.75) + tg + Vector((0.0, 0.0, -0.2))).normalized(); L_ = 0.28 * rnd.uniform(0.75, 1.25)
                    TR._sprig(B, rnd, co - q * 0.04 - dd * (L_ * 0.2), dd, nrm, L_, 0.085, 0.056, 7, 0, rnd.random(), ao)      # the fine leaf mottling (Czech 7)
                    if dots and rnd.random() < dots[2] * 0.5 and q.z > -0.3:      # berries (autumn) / blossom (spring) on the tip
                        tip = co - q * 0.04 + dd * (L_ * 0.85); vs_, fs_ = _OCT
                        for _ in range(rnd.randint(3, 5)):
                            p0 = tip + Vector((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), rnd.uniform(-0.03, 0.04))); b0 = len(B.V); rb = rnd.uniform(0.022, 0.034)
                            for v in vs_: B.v(p0 + v * rb, v, ao=1.0, bv=0.5, lv=3.0)
                            for f in fs_: B.f([b0 + i for i in f], 4)
    for _ in range(4 if (lod == 0 and not bare) else 0):      # woody stems at the foot (seen in the gaps)
        x = rnd.uniform(-1.2, 1.2); y = rnd.uniform(-0.2, 0.2)
        tp, tr_, _ = TR._limb(rnd, Vector((x, y, -0.15)), Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), 1.0)), 0.9, 0.045, 0.02, bend=0.2, segs=3)
        TR._tube(B, tp, tr_, 5, 1, 1.0)
    if not bare:      # the mass under the leaves darker (ao: x~0.75 in crown_mat): Czech 7's dark gaps between the leaf marks (r1 ED 33 vs 48)
        B.A["ao"] = [a * 0.3 if l == 2.0 else a for a, l in zip(B.A["ao"], B.A["lv"])]
    me = bpy.data.meshes.new(name); me.from_pydata(B.V, [], B.F)
    me.polygons.foreach_set("material_index", B.M)
    for nm, vals in B.A.items(): me.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", np.asarray(vals, np.float32))
    me.polygons.foreach_set("use_smooth", [True] * len(B.F)); me.normals_split_custom_set_from_vertices(B.NR)
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return _own(o, coll)


# ---------------------------------------------------------------- where the bounds run
def _roads(g):
    return [dict(xy=np.array([r["x"], r["y"]]).T, kind=r["kind"]) for r in json.loads(g["terrain"].get("roads") or "[]")]


def edges(g, mix=None, seed=10, force=(), road_skip=7.5, min_len=6.0):
    """every field edge once (two fields sharing it = one boundary), the ones along a road dropped (the road fence's),
    each given a kind: hedge / wall / fence / open (weighted mix; an edge carrying 2+ trees = a hedgerow; force =
    [((x, y), kind)]: the edge nearest (x, y) gets kind). -> [dict(a, b, kind, gap)]"""
    mix = dict(mix or MIX); rnd = random.Random(seed); t = g["terrain"]
    fl = json.loads(t.get("fields") or "[]"); roads = [r for r in _roads(g) if r["kind"] in ("road", "track")]
    trees = np.array([[q["x"], q["y"]] for q in json.loads(t.get("trees") or "[]")]) if t.get("trees") else np.zeros((0, 2))
    E, seen = [], {}
    for f in fl:
        p = f["pts"]
        for j in range(len(p)):
            a, b = np.array(p[j], float), np.array(p[(j + 1) % len(p)], float); ln = float(np.hypot(*(b - a)))
            if ln < min_len: continue
            key = (round((a[0] + b[0]) / 4), round((a[1] + b[1]) / 4))
            if any(abs(ln - E[i]["len"]) < 3 for i in seen.get(key, ())): continue
            m = (a + b) / 2; X = np.array([a[0], m[0], b[0]]); Y = np.array([a[1], m[1], b[1]])
            if any(TR._seg_d(X, Y, r["xy"]).max() < road_skip for r in roads): continue      # runs along the road: one boundary, the road fence
            seen.setdefault(key, []).append(len(E)); E.append(dict(a=a.tolist(), b=b.tolist(), len=ln))
    kinds, w = list(mix), [mix[k] for k in mix]
    for e in E:
        k = rnd.choices(kinds, w)[0]
        if len(trees):
            d = TR._seg_d(trees[:, 0], trees[:, 1], np.array([e["a"], e["b"]]))
            if (d < 1.6).sum() >= 2: k = "hedge"      # a tree line on the edge: a hedgerow
        e["kind"] = k; e["gap"] = rnd.uniform(0.15, 0.85) if (rnd.random() < 0.35 and e["len"] > 25) else None      # a field entrance somewhere along it
        e["stile"] = 0.5 if (k == "wall" and e["len"] > 18 and rnd.random() < 0.5) else None
    for fo in force:
        (fx, fy), k = fo[:2]
        if not E: break
        d = [float(TR._seg_d(np.array([fx]), np.array([fy]), np.array([e["a"], e["b"]]))[0]) for e in E]; i = int(np.argmin(d))
        if d[i] < 4.0:
            E[i]["kind"] = k; E[i]["gap"] = None      # a film's own boundary: whole (gaps only where it says)
            if len(fo) > 2: E[i]["stile"] = fo[2]
    print("BOUNDS edges", len(E), {k: sum(e["kind"] == k for e in E) for k in kinds})
    return E


def _walk(pts, step, s0=0.0, s1=None):
    """points every `step` m along a polyline from s0 to s1 -> [(x, y, dirx, diry, s)]"""
    P_ = [np.array(p[:2], float) for p in pts]; seg = [(a, b, float(np.hypot(*(b - a)))) for a, b in zip(P_, P_[1:])]
    run = sum(q[2] for q in seg); s1 = run if s1 is None else min(s1, run); out = []; s = s0
    while s <= s1 + 1e-6:
        acc = 0.0
        for a, b, ln in seg:
            if acc + ln >= s - 1e-9:
                tt = (s - acc) / max(ln, 1e-9); p = a + (b - a) * tt; d = (b - a) / max(ln, 1e-9); out.append((p[0], p[1], d[0], d[1], s)); break
            acc += ln
        s += step
    return out


def _offset(pts, side):
    """a polyline `side` m to its left (negative = right)"""
    P_ = np.array([p[:2] for p in pts], float); out = []
    for i in range(len(P_)):
        d = P_[min(i + 1, len(P_) - 1)] - P_[max(i - 1, 0)]; d /= max(np.hypot(*d), 1e-9); out.append((P_[i] + side * np.array([-d[1], d[0]])).tolist())
    return out


class _Keep:
    """the keep-offs: rocks_place._keep_mask (road bed + verge, stream, pond, people, trunks, forest points, inside
    fields) + piece 9's rocks + the lens spots"""
    def __init__(s, g, lenses, clear=1.2):
        s.g, s.lenses, s.clear = g, list(lenses), clear; RP._KC.clear()
        ro = bpy.context.scene.objects.get("tg_rocks9"); s.R = np.zeros((0, 3))
        if ro is not None and len(ro.data.vertices):
            n = len(ro.data.vertices); co = np.empty(n * 3); ro.data.vertices.foreach_get("co", co); sv = np.empty(n * 3); ro.data.attributes["sv"].data.foreach_get("vector", sv)
            kd = np.empty(n, np.int32); ro.data.attributes["kind"].data.foreach_get("value", kd)
            size = np.array([RP.PROTOS[k][1] for k in kd]) * np.maximum(sv.reshape(-1, 3)[:, 0], sv.reshape(-1, 3)[:, 1]) * 0.5
            s.R = np.c_[co.reshape(-1, 3)[:, :2], size]; s.R = s.R[s.R[:, 2] > 0.08]

    def ok(s, X, Y, R, fields=True):
        X, Y = np.atleast_1d(np.asarray(X, float)), np.atleast_1d(np.asarray(Y, float)); R = np.broadcast_to(np.asarray(R, float), X.shape)
        if fields: m = RP._keep_mask(s.g, X, Y, R)
        else:
            K = RP._keep_cache(s.g); m = np.ones(len(X), bool)
            for xy, w in K["roads"]: m &= TR._seg_d(X, Y, xy) > w + R
        for rx, ry, rr in s.R: m &= np.hypot(X - rx, Y - ry) > rr + R
        for lx, ly in s.lenses: m &= np.hypot(X - lx, Y - ly) > s.clear + R
        return m


def _lens_d(lenses, X, Y):
    return np.min([np.hypot(np.asarray(X) - lx, np.asarray(Y) - ly) for lx, ly in lenses], axis=0) if lenses else np.full(np.shape(X), 1e9)


def road_fences(g, runs, gates=()):
    """fence runs along a road of g: runs = [(road, side m (+ left / - right of its way), s0, s1)] -> [polyline], gates =
    [(road, side, s, open)] -> [(x, y, dirx, diry, open)] (a gap with a 5-bar gate across it)"""
    rl = json.loads(g["terrain"].get("roads") or "[]"); out, gl = [], []
    for ri, side, s0, s1 in runs:
        r = rl[ri]; ln = _offset(list(zip(r["x"], r["y"])), side)
        out.append([(p[0], p[1]) for p in _walk(ln, 1.0, s0, s1)])
    for ri, side, s_, op in gates:
        r = rl[ri]; ln = _offset(list(zip(r["x"], r["y"])), side); w = _walk(ln, 1.0, s_, s_)[0]; gl.append((w[0], w[1], w[2], w[3], op))
    return out, gl


def poles(g, road=0, side=-6.5, spacing=31.0, s0=12.0, s1=None, keep=None, avoid=()):
    """telegraph pole spots along a road, `side` m off its centre, ~spacing apart (a spot that falls on a keep-off moves
    up to 6 m along; avoid = [(cam x, cam y, aim x, aim y, half deg)]: no pole inside that cone of a lens: it is skipped and
    the wires span it) -> [(x, y, yaw)]"""
    r = json.loads(g["terrain"].get("roads") or "[]")[road]; ln = _offset(list(zip(r["x"], r["y"])), side); out = []
    def hidden(x, y):
        for cx, cy, ax, ay, hd in avoid:
            a = math.degrees(math.atan2(x - cx, y - cy) - math.atan2(ax - cx, ay - cy)); a = (a + 180.0) % 360.0 - 180.0
            if abs(a) < hd: return True
        return False
    for x, y, dx, dy, s in _walk(ln, spacing, s0, s1):
        if hidden(x, y): continue      # fix round: the pole stood between the stage people's heads (a tangent)
        for ds in (0.0, 3.0, -3.0, 6.0, -6.0):
            w = _walk(ln, 1.0, max(0.0, s + ds), s + ds)
            if not w: continue
            x2, y2 = w[0][0], w[0][1]
            if keep is None or keep.ok([x2], [y2], 0.45)[0]: out.append((x2, y2, math.atan2(dy, dx) + math.pi / 2)); break
    return out


# ---------------------------------------------------------------- build
def _gate(name, x, y, dx, dy, z, op, width=3.0):
    """a 5-bar field gate across a gap (the APPROVED post + rail, placed as real objects: a few per place), hinge post at
    (x, y) - dir * w/2; open = the leaf swung 75 deg into the field"""
    d = Vector((dx, dy, 0.0)).normalized(); hinge = Vector((x, y, z)) - d * (width / 2); latch = hinge + d * width
    yaw = math.atan2(d.y, d.x)
    objs = [FE.post(name + "_h", tuple(hinge), seed=3), FE.post(name + "_l", tuple(latch), seed=5)]
    for o in objs: o.rotation_euler = (0.0, 0.0, yaw); o.scale = (1.25, 1.25, 1.0)
    ang = math.radians(75.0) if op else 0.0; lv = Vector((math.cos(yaw + ang), math.sin(yaw + ang), 0.0)); L_ = width - 0.25; h0 = hinge + lv * 0.12
    for k, hz in enumerate((0.28, 0.5, 0.72, 0.94, 1.14)):
        objs += FE.rail(f"{name}_b{k}", tuple(h0 + Vector((0, 0, hz))), tuple(h0 + lv * L_ + Vector((0, 0, hz))), seed=40 + k)
    objs += FE.rail(name + "_br", tuple(h0 + Vector((0, 0, 0.3))), tuple(h0 + lv * L_ * 0.92 + Vector((0, 0, 1.1))), seed=47)      # the brace
    objs += FE.rail(name + "_st", tuple(h0 + lv * 0.02 + Vector((0, 0, 0.2))), tuple(h0 + lv * 0.02 + Vector((0, 0, 1.22))), seed=48)      # the gate's own stile at the hinge
    wood = [o for o in objs if not o.name.endswith("_nails")]
    objs += P.shell(wood, FE.LINE, thick=0.004)
    for o in objs: o[TAG] = 1
    return objs


def build(g, season=None, lenses=(), edge_list=None, fence_runs=(), gates=(), pole_spots=(), view_lenses=(), hedge_trees=True, seed=10):
    """this piece on the ground g (pieces 1-9 there). lenses = ground (x, y) of the lenses (LOD + tufts); view_lenses =
    3D lenses for piece 7's tree LOD. -> objects"""
    import grass as GR
    season = season or g["terrain"]["season"]; s = seasons.SEASONS[season]; rnd = random.Random(seed); G = RP._Ground(g)
    sc = bpy.context.scene; out = []; keep = _Keep(g, lenses)
    E = edge_list if edge_list is not None else edges(g, seed=seed)
    runs = []      # (kind, polyline [(x, y)], gap s or None)
    for e in E:
        if e["kind"] != "open": runs.append((e["kind"], [tuple(e["a"]), tuple(e["b"])], e.get("gap"), e.get("stile")))
    # HEDGEROW TREES first (the hedge then keeps off their trunks): the odd oak / lime standing out of a hedge
    if hedge_trees:
        T = []
        for kind, pl, gap, _ in runs:
            if kind != "hedge": continue
            a, b = np.array(pl[0]), np.array(pl[1]); ln = float(np.hypot(*(b - a)))
            for _ in range(int(ln / 90.0 + rnd.random() * 0.7)):
                tt = rnd.uniform(0.15, 0.85); p = a + (b - a) * tt
                if _lens_d(lenses, [p[0]], [p[1]])[0] < 14.0: continue
                T += TR.single(p[0], p[1], rnd.choice(("oak", "oak", "lime")), rnd.uniform(0.6, 0.95), rot=rnd.uniform(0, 6.28))
        if T:
            t = g["terrain"]; before = json.loads(t.get("trees") or "[]")
            made = TR.plant(g, T, season=season, lenses=list(view_lenses) or [(lx, ly, 2.0) for lx, ly in lenses], keep_off=GR.FEET, seed=seed, name="tg_trees10", pools=60.0, litter=30.0)
            new = json.loads(t.get("trees") or "[]")
            for q in new: q["bd10"] = 1
            t["trees"] = json.dumps(before + new); RP._KC.clear()
            for o in made: o[TAG] = 1
            out += made
    keep = _Keep(g, lenses)
    # ---- HEDGES
    hcol = _coll(f"{TAG}_hedge"); dots = s.get("bd_dots")
    snow = s.get("tree_snow") if s.get("bd_snow") else None
    mats = [TR.crown_mat(f"tg_bd10_hedge_{season}", snow=snow, snow_th=0.56),      # r1 0.42: white tops over half the hedge (lawn 17.3: a cap)
            TR.bark_mat(f"tg_bd10_stem_{season}", "oak", s), TR.twig_mat(f"tg_bd10_twig_{season}", dict(s, tree_twig=s.get("bd_twig") or s["tree_twig"]))]      # fix round: the lace grey-brown (the trees' twig tones went black on a hedge)
    mats.insert(2, TR.snow_mat(f"tg_bd10_snow_h_{season}", s) if s.get("bd_snow") else mats[2])      # slot 2: the bare lace's snow lumps
    mats.append(P.toon(f"tg_bd10_dots_{season}", dots[0], dots[1], to_light=OLD_TO_LIGHT, split=-0.1, soft=0.12) if dots else mats[3])
    NV = 3; [_hedge_proto(f"bd10h_{i:02d}", hcol, 100 + i, 0 if i < NV else 1, season, s, mats) for i in range(2 * NV)]
    HP, HK, HS, HR, CL, CS, shade_runs, feet = [], [], [], [], [], [], [], []
    pal = s["bd_hedge"]
    for kind, pl, gap, _ in runs:
        if kind != "hedge": continue
        a, b = np.array(pl[0]), np.array(pl[1]); ln = float(np.hypot(*(b - a))); d = (b - a) / ln
        c1 = pal[rnd.randrange(len(pal))]; c2 = pal[rnd.randrange(len(pal))]
        ts = np.arange(0.8, ln - 0.8, HEDGE_STEP); X, Y = a[0] + d[0] * ts, a[1] + d[1] * ts
        ok = keep.ok(X, Y, 0.85)
        if gap is not None: ok &= np.abs(ts - gap * ln) > 2.4
        ok &= np.array([rnd.random() > 0.035 for _ in ts])      # a missing bush now and then
        cur = []
        for t_, x, y, k in zip(ts, X, Y, ok):
            if not k:
                if len(cur) > 1: shade_runs.append(cur)
                cur = []; continue
            flip = rnd.random() < 0.5; dd = -d if flip else d; yaw = math.atan2(dd[1], dd[0])
            z0 = G.z([x - dd[0] * 1.2, x, x + dd[0] * 1.2], [y - dd[1] * 1.2, y, y + dd[1] * 1.2]); pitch = math.atan2(float(z0[2] - z0[0]), 2.4)
            ld = float(_lens_d(lenses, [x], [y])[0]); lod = 0 if ld < NEAR else 1
            HP.append((x, y, float(z0.min()) - 0.06)); HK.append(rnd.randrange(NV) + (0 if lod == 0 else NV))
            HS.append((rnd.uniform(0.92, 1.08), rnd.uniform(0.85, 1.1), rnd.uniform(0.8, 1.28))); HR.append((0.0, -max(-0.26, min(0.26, pitch)), yaw))
            c = c1 if rnd.random() < 0.8 else c2; vk = rnd.uniform(0.92, 1.07)
            CL.append(tuple(v * vk for v in hx4(c[0])[:3]) + (1.0,)); CS.append(tuple(v * vk for v in hx4(c[1])[:3]) + (1.0,))
            cur.append((x, y)); feet.append((x, y, d[0], d[1], 0.95, ld))
        if len(cur) > 1: shade_runs.append(cur)
    if HP: out.append(_inst("tg_bounds10_hedges", hcol, HP, HK, HS, HR, CL, CS))
    # the soft dark shade line along the hedge foot (both sides), the ground's own shade colour (piece 7's pool look)
    if shade_runs:
        V, F, PK = [], [], []
        us = (-2.0, -1.3, -0.7, 0.0, 0.7, 1.3, 2.0); pk = (0.0, 0.55, 1.0, 1.0, 1.0, 0.55, 0.0)
        for run in shade_runs:
            ps = np.array(run); n = len(ps)
            for i in range(n):
                dv = ps[min(i + 1, n - 1)] - ps[max(i - 1, 0)]; dv /= max(np.hypot(*dv), 1e-9); nx, ny = -dv[1], dv[0]
                x0, y0 = ps[i] - dv * (1.4 if i == 0 else 0.0) + dv * (1.4 if i == n - 1 else 0.0)
                X = x0 + nx * np.array(us); Y = y0 + ny * np.array(us); Z = G.z(X, Y) + 0.05 + 0.0007 * np.maximum(0.0, np.hypot(X, Y) - 25.0)
                k0 = len(V); V += list(zip(X, Y, Z)); PK += [p * (0.6 if i in (0, n - 1) else 1.0) for p in pk]
                if i: F += [(k0 - 7 + j, k0 + j, k0 + j + 1, k0 - 7 + j + 1) for j in range(6)]
        me = bpy.data.meshes.new("tg_bounds10_shade"); me.from_pydata(V, [], F)
        for f in me.polygons: f.use_smooth = True
        me.attributes.new("pk", "FLOAT", "POINT").data.foreach_set("value", np.asarray(PK, np.float32))
        me.materials.append(TR.pool_mat(f"tg_bd10_shade_{season}", dict(s, tree_pool=(s["tree_pool"][0], s["tree_pool"][1] * 0.9))))
        so = bpy.data.objects.new("tg_bounds10_shade", me); sc.collection.objects.link(so); so.visible_shadow = False; so[TAG] = 1; out.append(so)
    # ---- DRY-STONE WALLS
    wcol = _coll(f"{TAG}_wall"); fam = "chalk"      # fix round: the cliff's family (rocks.py chalk, lit #b8ab92-ish)
    for i in range(5): _wall_proto(f"bd10w_{i:02d}", wcol, 300 + i, 0 if i < 3 else 1, season, s, fam, stile=(i == 2))
    WP, WK, WS, WR = [], [], [], []
    for kind, pl, gap, stile in runs:
        if kind != "wall": continue
        a, b = np.array(pl[0]), np.array(pl[1]); ln = float(np.hypot(*(b - a))); d = (b - a) / ln
        ts = np.arange(0.9, ln - 0.9, WALL_SEG - 0.05); X, Y = a[0] + d[0] * ts, a[1] + d[1] * ts
        ok = keep.ok(X, Y, 0.55)
        if gap is not None: ok &= np.abs(ts - gap * ln) > 2.2
        if stile is not None and len(ts) and isinstance(stile, (tuple, list)): st_i = int(np.argmin(np.hypot(X - stile[0], Y - stile[1])))      # the stile nearest a spot
        else: st_i = int(np.argmin(np.abs(ts - ln * stile))) if stile and len(ts) else -1
        for i, (t_, x, y, k) in enumerate(zip(ts, X, Y, ok)):
            if not k: continue
            flip = rnd.random() < 0.5; dd = -d if flip else d; yaw = math.atan2(dd[1], dd[0])
            z0 = G.z([x - dd[0] * 1.2, x, x + dd[0] * 1.2], [y - dd[1] * 1.2, y, y + dd[1] * 1.2]); pitch = math.atan2(float(z0[2] - z0[0]), 2.4)
            ld = float(_lens_d(lenses, [x], [y])[0])
            WP.append((x, y, float(z0.mean()) - 0.08)); WK.append((2 if i == st_i else rnd.randrange(2)) if ld < NEAR * 1.6 else 3 + rnd.randrange(2))
            WS.append((1.0, rnd.uniform(0.95, 1.05), rnd.uniform(0.93, 1.08))); WR.append((0.0, -max(-0.3, min(0.3, pitch)), yaw))
            feet.append((x, y, d[0], d[1], 0.5, ld))
    if WP: out.append(_inst("tg_bounds10_walls", wcol, WP, WK, WS, WR))
    # ---- FENCES (field edges + road runs): the approved post + rail as instances; gates as placed objects
    fcol = _coll(f"{TAG}_fence"); pk_, rk_ = _fence_protos(season, s, fcol)
    FP, FK, FS, FR, RP_, RK_, RS_, RR_ = [], [], [], [], [], [], [], []
    lines = [(pl, gap) for kind, pl, gap, _ in runs if kind == "fence"] + [(pl, None) for pl in fence_runs]
    gate_list = list(gates); gaps = [(q[0], q[1]) for q in gates]
    for pl, gap in lines:
        pl = [(p[0], p[1]) for p in pl]
        if len(pl) == 2:
            a, b = np.array(pl[0]), np.array(pl[1]); ln = float(np.hypot(*(b - a)))
            if gap is not None and ln > 8:      # a field entrance in the edge: a gate near a lens, a plain gap far off
                d = (b - a) / ln; gp = a + d * gap * ln; gaps.append((gp[0], gp[1]))
                if _lens_d(lenses, [gp[0]], [gp[1]])[0] < 120.0: gate_list.append((gp[0], gp[1], d[0], d[1], False))
        W = _walk(pl, FE.BAY, 0.6, None)
        posts = []
        for x, y, dx, dy, s_ in W:
            x += rnd.uniform(-0.05, 0.05); y += rnd.uniform(-0.05, 0.05)
            bad = not keep.ok([x], [y], 0.25)[0] or any(math.hypot(x - gx, y - gy) < 1.75 for gx, gy in gaps)
            posts.append(None if bad else (x, y, dx, dy))
        Ms = []
        for p in posts:
            if p is None: Ms.append(None); continue
            x, y, dx, dy = p; z = float(G.z([x], [y])[0]); yaw = math.atan2(dy, dx)
            tilt = (math.radians(8), math.radians(-9)) if rnd.random() < 0.03 else (rnd.uniform(-0.025, 0.025), rnd.uniform(-0.025, 0.025))
            e = Euler((-tilt[0], tilt[1], yaw), "XYZ"); M = Matrix.Translation((x, y, z)) @ e.to_matrix().to_4x4(); Ms.append(M)
            FP.append((x, y, z)); FK.append(pk_[rnd.randrange(len(pk_))]); FS.append((1.0, 1.0, rnd.uniform(0.95, 1.04))); FR.append(tuple(e))
            feet.append((x, y, dx, dy, 0.15, float(_lens_d(lenses, [x], [y])[0])))
        for i in range(len(Ms) - 1):
            if Ms[i] is None or Ms[i + 1] is None: continue
            first = i == 0 or Ms[i - 1] is None; last = i + 1 == len(Ms) - 1 or Ms[i + 2] is None
            for k, h in enumerate(FE.RAILS):
                if rnd.random() < 0.02: continue      # a missing rail (the approved fence's broken bay)
                h += rnd.uniform(-0.03, 0.03)
                a = Ms[i] @ Vector((-0.09 if first else 0.004, -(0.062 + 0.036), h)); b = Ms[i + 1] @ Vector((0.09 if last else -0.004, -(0.062 + 0.036), h))
                q = (b - a).to_track_quat("Z", "Y"); RP_.append(tuple(a)); RK_.append(rk_[rnd.randrange(len(rk_))]); RS_.append((1.0, 1.0, (b - a).length / FE.BAY)); RR_.append(tuple(q.to_euler("XYZ")))
    if FP: out.append(_inst("tg_bounds10_posts", fcol, FP, FK, FS, FR))
    if RP_: out.append(_inst("tg_bounds10_rails", fcol, RP_, RK_, RS_, RR_))
    for i, (x, y, dx, dy, op) in enumerate(gate_list):
        if not keep.ok([x], [y], 0.3)[0]: continue
        out += _gate(f"tg_bounds10_gate{i}", x, y, dx, dy, float(G.z([x], [y])[0]), op)
    # ---- POLES + WIRES
    if pole_spots:
        pcol = _coll(f"{TAG}_pole"); _pole_proto(season, s, pcol)
        PP, PS, PR_, tops = [], [], [], []
        for x, y, yaw in pole_spots:
            z = float(G.z([x], [y])[0]); lean = (rnd.uniform(-0.02, 0.02), rnd.uniform(-0.02, 0.02))
            e = Euler((lean[0], lean[1], yaw), "XYZ"); M = Matrix.Translation((x, y, z)) @ e.to_matrix().to_4x4()
            PP.append((x, y, z)); PS.append((1.0, 1.0, rnd.uniform(0.96, 1.04))); PR_.append(tuple(e)); tops.append([M @ Vector((xi, 0.13, POLE["arm"] + 0.2)) for xi in POLE["ins"]])
        out.append(_inst("tg_bounds10_poles", pcol, PP, [0] * len(PP), PS, PR_))
        bm = bmesh.new()
        for t0, t1 in zip(tops, tops[1:]):
            for a, b in zip(t0, t1):
                L_ = (b - a).length
                if L_ > 72: continue      # a skipped pole leaves a ~62 m span
                sag = POLE["sag"] * L_; ring_prev = None
                for k in range(17):
                    u = k / 16; p = a.lerp(b, u) - Vector((0, 0, sag * 4 * u * (1 - u))); dv = (b - a).normalized()
                    s1_ = dv.cross(Vector((0, 0, 1))).normalized(); s2_ = dv.cross(s1_).normalized(); rw = 0.016
                    ring = [bm.verts.new(p + (s1_ * math.cos(j * math.pi / 2) + s2_ * math.sin(j * math.pi / 2)) * rw) for j in range(4)]
                    if ring_prev:
                        for j in range(4): bm.faces.new((ring_prev[j], ring_prev[(j + 1) % 4], ring[(j + 1) % 4], ring[j]))
                    ring_prev = ring
        me = bpy.data.meshes.new("tg_bounds10_wires"); bm.to_mesh(me); bm.free()
        me.materials.append(P.toon(f"tg_bd10_wire_{season}", s["bd_wire"], s["bd_wire"], to_light=OLD_TO_LIGHT, soft=0.0))
        wo = bpy.data.objects.new("tg_bounds10_wires", me); sc.collection.objects.link(wo); wo[TAG] = 1; wo.visible_shadow = False; out.append(wo)
    # ---- the feet: grass tufts packed round posts / wall / hedge feet near a lens (rocks.py's way), autumn leaves under hedges
    if s.get("blades") and s.get("tuft_k", 1.0) > 0.1:
        tp = []
        for x, y, dx, dy, w, ld in feet:
            if ld > TUFT_D: continue
            nx, ny = -dy, dx
            for _ in range(3 if w < 0.3 else 5):
                sd = rnd.choice((-1, 1)); a_ = rnd.uniform(-1.2, 1.2) if w > 0.3 else rnd.uniform(-0.12, 0.12); o_ = sd * (w + rnd.uniform(-0.08, 0.25))
                tp.append((x + nx * o_ + dx * a_, y + ny * o_ + dy * a_, rnd.uniform(0.55, 0.95)))
        if tp:
            okk = keep.ok([p[0] for p in tp], [p[1] for p in tp], 0.03); tp = [p for p, k in zip(tp, okk) if k]
        if tp:
            gr = P.meadow(tp, kind=s["blades"], tall=(0.14, 0.36), sway=0, name="tg_bounds10_tufts")
            for c in gr.users_collection: c.objects.unlink(gr)
            sc.collection.objects.link(gr); gr[TAG] = 1
            n = len(gr.data.vertices); co = np.empty(n * 3); gr.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
            co[:, 2] += G.z(co[:, 0], co[:, 1]) + 0.01; gr.data.vertices.foreach_set("co", co.ravel()); gr.data.update(); out.append(gr)
    if s.get("leaves") and s.get("leaf_k", 0.0) > 0:
        import roads as RD
        lp = []
        for x, y, dx, dy, w, ld in feet:
            if ld > TUFT_D or w < 0.9: continue
            for _ in range(10):
                o_ = rnd.choice((-1, 1)) * rnd.uniform(0.7, 1.6); a_ = rnd.uniform(-1.3, 1.3); px, py = x - dy * o_ + dx * a_, y + dx * o_ + dy * a_
                lp.append((px, py, float(G.z([px], [py])[0]) + 0.04))
        if lp: lv = RD._leaves("tg_bounds10_leaves", lp, s["leaves"], rnd); lv[TAG] = 1; out.append(lv)
    g["terrain"]["bounds"] = json.dumps([dict(kind=k, pts=[list(map(float, p)) for p in pl]) for k, pl, _, _ in runs] + [dict(kind="road_fence", pts=[list(map(float, p)) for p in pl]) for pl in fence_runs] + ([dict(kind="poles", pts=[[float(p[0]), float(p[1])] for p in pole_spots])] if pole_spots else []))
    print("BOUNDS10", season, "hedge segs", len(HP), "lod0", sum(k < 3 for k in HK), "wall segs", len(WP), "posts", len(FP), "rails", len(RP_), "gates", len(gate_list), "poles", len(pole_spots), "feet", len(feet))
    return out


# ---------------------------------------------------------------- the demo place (on pieces 1-9)
# The road gets the Czech 3 / 7 look: a post-and-rail fence both sides ~4.3 m off its centre south of the stage (the near
# field's road edge = its fence, a gate into it) and from past the field path round the bend behind the heads, the path's
# gate standing open; telegraph poles along its east / north side. The field edges: hedges (+ the hedgerow trees and
# piece 7's tree lines), a few dry-stone walls, fences, open margins. Two close lenses in the 6 m lane east of the near
# field: BOUNDS = the hedge on the near field's east edge running away; WALL = the dry-stone wall + stile on the pasture's
# west edge (each lens gets piece 5's meadow in front of it through piece 8's water._bank_meadow).
ROAD_RUNS = [(0, 4.3, 3.0, 62.0), (0, -4.3, 3.0, 62.0), (0, 4.3, 72.0, 140.0), (0, -4.3, 74.0, 140.0)]      # (road, side, s0, s1): + = west / south of the way
ROAD_GATES = [(0, -4.3, 56.0, False), (0, -4.3, 76.0, True)]      # the near field's gate; the field path's gate, open
FORCE = [      # NB the patchwork differs a little per season (piece 6): a spot, never an edge index
          ((27.0, -10.0), "hedge"), ((34.0, 14.0), "wall"), ((34.0, -24.0), "wall", (34.0, -25.0)), ((15.0, 3.0), "fence")]      # (spot, kind[, stile at])
BOUNDS_CAM, BOUNDS_AIM, BOUNDS_H = (29.9, -6.5), (27.6, -15.5, 0.6), 1.3      # the hedge close (Czech 7)
WALL_CAM, WALL_AIM, WALL_H = (31.2, -31.0), (34.0, -21.5, 0.5), 1.4               # the dry-stone wall + its stile close (knowledge); fix round: looking north, its face takes the light
VIEWS = None; VIEW_FOCUS = {}


def _views(g):
    import field_ground as FG
    base = [v for v in (RP.VIEWS or []) if v[0] not in ("bounds", "wall")]
    return base + [("bounds", (BOUNDS_CAM[0], BOUNDS_CAM[1], FG.z_at(g, *BOUNDS_CAM) + BOUNDS_H), BOUNDS_AIM, 22),
                   ("wall", (WALL_CAM[0], WALL_CAM[1], FG.z_at(g, *WALL_CAM) + WALL_H), WALL_AIM, 22)], dict(RP.VIEW_FOCUS, bounds=(28.5, -12.0, 0.0), wall=(33.5, -24.0, 0.0))


def build_demo(g, season):
    global VIEWS, VIEW_FOCUS
    VIEWS, VIEW_FOCUS = _views(g)
    lenses = [tuple(v[1][:2]) for v in VIEWS if v[0] not in ("valley", "high")]
    keep = _Keep(g, lenses)
    E = edges(g, seed=10, force=FORCE)
    runs, gates = road_fences(g, ROAD_RUNS, ROAD_GATES)
    spots = poles(g, road=0, side=-6.8, spacing=31.0, s0=74.0, s1=760.0, keep=keep, avoid=[(0.35, -4.6, 0.05, 0.15, 16.0)])      # the stage people + margin      # from the stage north (s0 12: the span past the wide lens slashed its sky 3 m off)
    made = build(g, season, lenses=lenses, edge_list=E, fence_runs=runs, gates=gates, pole_spots=spots, view_lenses=[tuple(v[1]) for v in VIEWS if v[0] != "high"])
    import water as WA      # the lane's meadow in front of the bounds lens (the demo's meadow blades stop ~30 m out): piece 8's helper
    mb = WA._bank_meadow(g, season, BOUNDS_CAM, BOUNDS_AIM, "tg_meadow_b10") + WA._bank_meadow(g, season, WALL_CAM, WALL_AIM, "tg_meadow_b10w")
    for o in mb: o[TAG] = 1
    return made + mb


def demo(season="summer"):
    """for show_terrain.py: piece 9's demo place (rocks_place.demo) + the hedges, walls, fences and poles"""
    importlib.reload(RP)
    objs = RP.demo(season); g = objs[0]
    return objs + build_demo(g, season)


def rebuild(season=None):
    """iteration helper: drop this piece's objects / collections / materials (pieces 1-9 untouched; g['terrain']['trees']
    back to the list before it), build again"""
    sc = bpy.context.scene; g = sc.objects["tg_field"]; t = g["terrain"]
    for o in [o for o in bpy.data.objects if o.get(TAG) or o.name.startswith(("tg_bounds10", "tg_trees10", "bd10", "tg_meadow_b10"))]: bpy.data.objects.remove(o, do_unlink=True)
    for c in [c for c in bpy.data.collections if c.name.startswith((TAG, "tg_trees10", "tg_meadow_b10"))]:
        for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    for ng in [n for n in bpy.data.node_groups if n.name.startswith(("tg_bounds10", "tg_trees10"))]: bpy.data.node_groups.remove(ng)
    tr = json.loads(t.get("trees") or "[]"); t["trees"] = json.dumps([x for x in tr if not x.get("bd10")])
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    for m in [m for m in bpy.data.materials if m.name.startswith(("tg_bd10", "fence_", "bd10")) and m.users == 0]: bpy.data.materials.remove(m)
    return build_demo(g, season or t["season"])
