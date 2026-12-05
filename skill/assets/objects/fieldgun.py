"""OBJECT: BRITISH QF 18-POUNDER FIELD GUN, Mk II gun on the Mk I carriage (the field gun of 1914-18). HERO prop (main
prop rule, look skill 2d): built from real-world knowledge; the drawing follows the refs' cannons (Pirate "they fired"
14 s, Wobbly 62 s, our Rodman cannon 52 s: crops in fieldgun/ref/): a long heavy barrel in 3 flat tones with a dark
line of its own colour, wooden wheels, everything big and simple with a few clear marks.

WHAT A REAL 18-POUNDER IS (the feature list this file builds; the gun fires along local +y, gunner's right = +x):
  - TRUE SIZE: barrel 2.30 m, calibre 84 mm, bore 1.02 m up; wheels 1.42 m (4 ft 8 in) on a 1.58 m track; box trail
    3 m back from the axle; ~1.3 t in action. A man (1.75 m) stands a head above the shield.
  PARTS (12 told apart, each its own line):
   1 BARREL: turned steel, a fat BREECH RING (r 130 mm) at the back, the jacket tapering to the chase, a slight swell
     at the muzzle, the BORE dark at the mouth; stamped on top of the breech ring "18 PR Mk II" / "No 4721 1916"
   2 BREECH: the SCREW BLOCK on the rear face (dark oily steel, no marks: radial marks read as a clock), CARRIER hinged on the
     right (hinge pin), the LEVER swung back with its worn knob
   3 BUFFER / RECUPERATOR: the long cylinder ABOVE the barrel (r 70 mm, 1.6 m), a front cap with a brass filler plug,
     two cradle GUIDE blocks binding it to the barrel
   4 CRADLE + SADDLE: the trough under the barrel, the saddle over the axle the cradle rocks on (trunnion pin), the
     ELEVATING screw down to the trail
   5 HANDWHEELS: traverse on the left, elevation on the right: a rim, 4 spokes, a crank knob, each on its gear box
   6 DIAL SIGHT: on a post on the left: a brass dial ring with tick marks, the sight body, the telescope with a dark
     rubber eye cup; it looks through the SIGHT HOLE in the shield
   7 GUN SHIELD: a flat 3 mm steel plate (built 8 mm for the line) with chamfered top corners, the gun notch in the
     middle, the sight hole on the left, angle-iron stiffeners on the back, a rivet row round the front, two stays to
     the axle; the LOWER FLAP hung on its hinge under the axle
   8 BOX TRAIL: a riveted steel box tapering from 0.40 m at the axle to 0.22 m at the end and sloping to the ground,
     a BRASS SERIAL PLATE on its left side ("QF 18 PR  CARRIAGE Mk I" / "No 2911")
   9 TRAIL END: the SPADE dug into the ground, the TRAIL EYE (the ring the limber hooks), the wooden HANDSPIKE in its
     two brackets sticking out back
  10 WHEELS (x2): 12 oval wooden spokes, a 6-piece felloe, the iron TYRE, the steel nave with a BRASS hub cap
  11 AXLE: the axletree through both naves
  SURFACES + TONES (drawn.mat, 3 flat tones on N.L to the show sun, metallic 0: PAINTED metal, RESOURCE_PACK):
    service olive-khaki paint, DARK and grey so it reads as heavy painted steel (the Vickers' blue-grey steel read toy);
    edges chipped to bare steel (a face-corner "chip" attribute on the bevel strips x noise); khaki-painted wooden
    wheels with the grain showing; black iron tyres; worn bare steel on the breech face, lever, handwheel rims;
    brass hub caps, dial ring, filler plug, serial plate; walnut handspike
  WEAR + DIRT, and why: chips on every bevelled edge (knocked about on the march and in the pit); mud all round the
    tyres and caked on the low half of the wheels (it rolled through the mud); the trail end and spade caked (dug into
    the ground every time it is laid); grime in the creases (AO)
  NO PLASTIC (user 2026-12-04, the v1 olive read smooth + even): faded flat olive with brush marks and noise grain only (no metalHD*: its panel grid reads as seams), faded patches, grime in the recesses (AO) and round the bolts, thin bare-steel
    wear on the bevelled edges only, rust stains running down from the shield + trail rivets, caked mud lumps on the
    tyres and the spade; brass tarnished, worn steel dark (the pale handwheels read white plastic).
  LINE: a dark shell of each part's own colour (paint #20230f, wood #2b2414, iron #141618, brass #4a3210, worn steel
    #2a2a26, handspike #2e1a0e), 3 mm on the big parts, 1.5 mm on the small ones"""
import importlib, math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "..", "world")); sys.path.insert(0, os.path.join(HERE, "..", "tex_pack"))
import parts as P
import drawn as D; importlib.reload(D)
import vickers as V                                 # reuse its rod / turn / text / mesh helpers (read only)
import shell as SH; importlib.reload(SH)           # the wear layers: _over / _noise / _grain
from cl_lib import hx, hx4

BZ = 1.02                                          # bore height
WX, WR, AZ = 0.79, 0.712, 0.712                    # wheel centre x, wheel radius, axle height
STENCIL = r"C:\Windows\Fonts\STENCIL.TTF"
PAINT = ("#676a50", "#585c45", "#50533f")      # greyer + darker: #6d7048 came out #6a6a39 (toy); shade #35382b came out #292a1b, near black on the shield front
WHEEL = ("#5f584b", "#4b453b", "#39342c")      # weathered grey-brown wood: #78704f still came out light yellow-tan in sun (round 2)
IRON = ("#504f4b", "#42413e", "#343331")      # v1 #5a5d60 read clean blue-grey
WORN = ("#6c6a64", "#57554f", "#3e3d39")      # v1 #b5b3a8 read white plastic on the handwheels
BRASS = ("#a98d55", "#82693f", "#4f402a")      # tarnished; v1 #e6b84e = candy
RIVET = ("#75765e", "#55574a", "#383a2e")      # lit catch on the dome: #595b46 sank into the shield
RUST, GRIME = "#6a3d22", "#2e2a1e"
MUDL = ("#6a5036", "#523d29", "#38291b"); L_MUD = "#24190f"
WOOD = ("#8f5d38", "#6f4529", "#472a1a")
DARK = ("#2c2d24", "#25261e", "#1e1f19")      # v1 shade #141510 hit pure black in the bore
BARE, MUD = "#9c9d95", "#6b4428"      # mud #5a4128 sank into the olive shade (measured, a faint smear)
L_PAINT, L_WOOD, L_IRON, L_BRASS, L_WORN, L_SPIKE = "#20230f", "#2b2414", "#141618", "#4a3210", "#2a2a26", "#2e1a0e"


def _chip(m, colour="#7a7b74", cover=0.32, scale=70.0):      # BARE at 0.5 read as a pale dashed outline on every edge
    """splice bare-steel chips into a drawn.mat: where the face-corner attribute "chip" is 1 (bevel strips) x noise
    patches, the colour turns to bare steel, shaded by the drawn tone's brightness"""
    N, L = m.node_tree.nodes, m.node_tree.links
    if "CHIP" in N: return m
    hs = next(n for n in N if n.type == "HUE_SAT"); src = hs.inputs["Color"].links[0].from_socket
    ramp = next(n for n in N if n.type == "VALTORGB"); lit = ramp.color_ramp.elements[-1].color
    lum = lit[0] * 0.3 + lit[1] * 0.59 + lit[2] * 0.11
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "chip"; at.name = "CHIP"
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 6.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    pr = N.new("ShaderNodeMapRange"); pr.inputs["From Min"].default_value = 1 - cover; pr.inputs["From Max"].default_value = 1 - cover + 0.03
    L.new(nz.outputs["Fac"], pr.inputs["Value"])
    fac = N.new("ShaderNodeMath"); fac.operation = "MULTIPLY"; L.new(at.outputs["Fac"], fac.inputs[0]); L.new(pr.outputs["Result"], fac.inputs[1])
    bw = N.new("ShaderNodeRGBToBW"); L.new(ramp.outputs["Color"], bw.inputs[0])
    k = N.new("ShaderNodeMath"); k.operation = "DIVIDE"; L.new(bw.outputs[0], k.inputs[0]); k.inputs[1].default_value = lum
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs[0].default_value = hx(colour); L.new(k.outputs[0], sc.inputs["Scale"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(fac.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[6]); L.new(sc.outputs[0], mx.inputs[7])
    L.new(mx.outputs[2], hs.inputs["Color"])
    return m


def _dirt_fix(m):
    """drawn.mat writes the dirt fade as a SMOOTHSTEP map range with From Min > From Max: EEVEE's smoothstep gives 0
    there (no mud showed at all); the same fade written the right way round"""
    for n in m.node_tree.nodes:
        if n.type == "MAP_RANGE" and n.interpolation_type == "SMOOTHSTEP" and n.inputs["From Min"].default_value > n.inputs["From Max"].default_value:
            a, b = n.inputs["From Min"].default_value, n.inputs["From Max"].default_value
            n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = b, a
            n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = 1.0, 0.0
    return m


def _edges(objs, axis=0.93):
    """mark the bevel strips (faces whose normal is no axis) as chip = 1 on the face corners"""
    for o in objs:
        me = o.data; a = me.attributes.get("chip") or me.attributes.new("chip", "FLOAT", "CORNER")
        vals = [0.0] * len(me.loops)
        for p in me.polygons:
            if max(abs(c) for c in p.normal) < axis:
                for li in p.loop_indices: vals[li] = 1.0
        a.data.foreach_set("value", vals)
    return objs


def _olive(name, **kw):
    """faded flat olive paint (no tex: metalHD_olive's panel grid read as seams, lead 2026-12-04; was metres 5, its seams too far apart to read as
    tiles), faded paler patches, dark grime patches, brush marks across z, fine tooth; AO grime in the recesses"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = D.mat(name, PAINT, ao=0.85, ao_dist=0.2, ao_col="#2a281d", sat=1.0, **kw)
    SH._over(m, SH._noise(m, 1.6, 0.5, 0.1, strength=0.85), "#7e7d64")      # BIG faded patches: read from 5 m (round 2: small ones averaged out)
    SH._over(m, SH._noise(m, 2.1, 0.5, 0.08, strength=0.9), "#38372a")        # big weathered-dark patches
    SH._over(m, SH._noise(m, 6.0, 0.36, 0.2, strength=0.6), GRIME)           # grime + handling smudges
    SH._over(m, SH._noise(m, 2.6, 0.4, 0.05, (11, 11, 0.3), strength=0.7), "#3a3627")      # rain streaks running down
    _top(m, "#928c72", 0.75)                                                 # dust settled on the tops
    return SH._grain(SH._grain(m, 18.0, 0.1, (1, 1, 6)), 220.0, 0.06)


def _top(m, colour, s=0.7):
    """DUST ON THE TOPS: faces turned up (geometry normal z > 0.55) go `colour` in broken patches"""
    N, L = m.node_tree.nodes, m.node_tree.links
    g = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Normal"], sp.inputs[0])
    r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.55, 0.8
    r.inputs["To Max"].default_value = s; L.new(sp.outputs["Z"], r.inputs["Value"])
    return SH._over(m, D._m(N, L, "MULTIPLY", r.outputs["Result"], SH._noise(m, 3.5, 0.75, 0.25)), colour)


def _splash(m, colour, z0, z1, scale=9.0):
    """MUD SPLASH, hard-edged: patches that cover more toward object z0 and none above z1 (a smooth fade read as paint)"""
    N, L = m.node_tree.nodes, m.node_tree.links
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    zr = N.new("ShaderNodeMapRange"); zr.inputs["From Min"].default_value, zr.inputs["From Max"].default_value = z0, z1
    zr.inputs["To Min"].default_value, zr.inputs["To Max"].default_value = 0.55, -0.6; L.new(sp.outputs["Z"], zr.inputs["Value"])
    nz = SH._noise(m, scale, 0.5, 0.0); nz.node.inputs["From Min"].default_value, nz.node.inputs["From Max"].default_value = 0.0, 1.0
    h = N.new("ShaderNodeMapRange"); h.inputs["From Min"].default_value, h.inputs["From Max"].default_value = 0.62, 0.64
    L.new(D._m(N, L, "ADD", nz, zr.outputs["Result"]), h.inputs["Value"])
    return SH._over(m, h.outputs["Result"], colour)


def _grimy(m, g=0.06, grime=0.3):
    SH._over(m, SH._noise(m, 8.0, grime, 0.15, strength=0.5), GRIME); return SH._grain(m, 150.0, g)


def _mats():
    def get(name, make):
        return bpy.data.materials.get(name) or make()
    return {k: _dirt_fix(m) for k, m in dict(
        paint=_chip(_olive("fieldgun_paint")),
        trail=_chip(_splash(_olive("fieldgun_trail"), "#4e3622", 0.06, 0.42)),
        shield=_chip(_olive("fieldgun_shield")),
        rivet=get("fieldgun_rivet", lambda: _grimy(D.mat("fieldgun_rivet", RIVET, spots=(RUST, 5.0, 0.42), ao=0.8, sat=1.0))),
        spade=get("fieldgun_spade", lambda: _grimy(D.mat("fieldgun_spade", PAINT, dirt=(MUD, 0.0, 0.16, 0.9), ao=0.5, sat=1.0), 0.08, 0.4)),
        wheel=_chip(_grimy(D.mat("fieldgun_wheel", WHEEL, tex="timberHD", metres=0.35, amt=0.3, dirt=(MUD, -0.65, 0.05, 0.6), ao=0.45, sat=0.85,
                                 layers=[("#6a6556", 3.0, 0.4, 0.1)]), 0.1, 0.35), "#7a7062", 0.32),      # grey sun-bleached patches; chips = bare grey wood
        tyre=get("fieldgun_tyre", lambda: _grimy(SH._grain(D.mat("fieldgun_tyre", IRON, dirt=(MUD, -2.0, -3.0, 0.38), spots=("#55392a", 9.0, 0.32), ao=0.4, sat=1.0), 120.0, 0.12), 0.1, 0.42)),      # pitting as noise: metalHD = panel grid
        worn=get("fieldgun_worn", lambda: _grimy(D.mat("fieldgun_worn", WORN, soft=0.18, ao=0.5, spots=("#5a4a38", 20.0, 0.3), sat=1.0), 0.08, 0.4)),
        dark=D.mat("fieldgun_dark", DARK, soft=0.04, sat=1.0),
        breech=get("fieldgun_breech", lambda: _grimy(D.mat("fieldgun_breech", ("#605e56", "#4f4d46", "#3d3c36"), soft=0.1, ao=0.6, sat=0.9,
                                                           spots=[("#47443a", 7.0, 0.4), ("#55524a", 22.0, 0.35)]), 0.1, 0.3)),      # dark oily steel; near-black spots read as a hole
        rivring=D.mat("fieldgun_rivring", ("#403e2d", "#363425", "#2d2b20"), soft=0.0, sat=1.0),
        brass=get("fieldgun_brass", lambda: _grimy(D.mat("fieldgun_brass", BRASS, soft=0.2, spots=("#55462b", 8.0, 0.45), ao=0.5, sat=1.0), 0.08, 0.4)),
        mud=get("fieldgun_mud", lambda: SH._grain(D.mat("fieldgun_mud", MUDL, tex="dirtHD", metres=0.3, amt=0.3, ao=0.5, sat=1.0), 90.0, 0.12)),
        spike=D.mat("fieldgun_spike", WOOD, tex="timberHD", metres=0.25, amt=0.25, along="Y", ao=0.3, sat=1.0),
        stamp=D.mat("fieldgun_stamp", ("#e3d6ae", "#cfc196", "#a0946e"), sat=1.0)).items()}


def _runs(name, pts, box, px=420, seed=5, p=0.6):
    """RUST RUNNING FROM BOLTS: a grey mask image (1 = rust) over box = (u0, u1, v0, v1) in metres; from each picked
    bolt (u, v) a stain runs straight down, thinning and fading, with a small halo round the bolt"""
    import numpy as np, random
    u0, u1, v0, v1 = box; W, H = int((u1 - u0) * px), int((v1 - v0) * px); a = np.zeros((H, W), np.float32); rnd = random.Random(seed)
    xs = np.arange(W, dtype=np.float32)
    for u, v in pts:
        cx, cy = (u - u0) * px, (v - v0) * px
        yy, xx = np.ogrid[:H, :W]; a = np.maximum(a, 0.55 * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * (0.007 * px) ** 2)))
        if rnd.random() > p: continue
        ln = rnd.uniform(0.04, 0.24) * px; w = rnd.uniform(0.003, 0.008) * px; dr = rnd.uniform(-0.3, 0.3)
        for j in range(int(ln)):
            y = int(cy) - j
            if y < 0: break
            t = j / ln; x = cx + dr * j * 0.08 + math.sin(j * 0.21) * 0.6
            a[y] = np.maximum(a[y], (1 - t) ** 1.2 * 0.85 * np.exp(-((xs - x) ** 2) / (2 * (w * (1 - 0.5 * t)) ** 2)))
    img = bpy.data.images.get(name) or bpy.data.images.new(name, W, H, alpha=False)
    if tuple(img.size) != (W, H): img.scale(W, H)
    img.colorspace_settings.name = "Non-Color"
    rgba = np.repeat(a.astype(np.float32).reshape(-1, 1), 4, 1); rgba[:, 3] = 1.0; img.pixels.foreach_set(rgba.ravel()); img.pack()
    return img


def _rust_runs(m, img, ua, va, box, na, front):
    """splice the runs mask into material m: u = object coord axis ua, v = axis va (0 x, 1 y, 2 z), only on faces whose
    object-space normal axis na points `front` (+1 / -1; 0 = either way)"""
    N, L = m.node_tree.nodes, m.node_tree.links
    if "RUNS" in N: return m
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); cb = N.new("ShaderNodeCombineXYZ")
    for i, (ax, lo, hi) in enumerate(((ua, box[0], box[1]), (va, box[2], box[3]))):
        r = N.new("ShaderNodeMapRange"); r.clamp = False; r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = lo, hi
        L.new(sp.outputs[ax], r.inputs["Value"]); L.new(r.outputs["Result"], cb.inputs[i])
    ti = N.new("ShaderNodeTexImage"); ti.name = "RUNS"; ti.image = img; ti.extension = "CLIP"; ti.interpolation = "Linear"; L.new(cb.outputs[0], ti.inputs["Vector"])
    sn = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Normal"], sn.inputs[0])
    nv = sn.outputs[na]
    if front == 0: nv = D._m(N, L, "ABSOLUTE", nv)
    elif front < 0: nv = D._m(N, L, "MULTIPLY", nv, -1.0)
    mask = D._m(N, L, "MULTIPLY", ti.outputs["Color"], D._m(N, L, "GREATER_THAN", nv, 0.5))
    return SH._over(m, mask, RUST)


def _lumps(name, pts, m, seed=0, flat=0.42):
    """CAKED MUD: squashed lumpy blobs stuck on a surface; pts = [(pos, normal, size)]"""
    import random
    rnd = random.Random(seed); bm = bmesh.new()
    for p, n, sz in pts:
        q = Vector(n).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(rnd.uniform(0, math.tau), 4, "Z")
        got = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0, matrix=Matrix.Translation(p) @ q @ Matrix.Diagonal((sz * rnd.uniform(0.8, 1.4), sz * rnd.uniform(0.7, 1.1), sz * flat, 1)))
        for v in got["verts"]: v.co += (v.co - Vector(p)) * rnd.uniform(-0.22, 0.22)
    return V._mesh(name, bm, m)


def _tbox(name, y0, y1, w0, w1, b0, t0, b1, t1, m, bev=0.05):      # bev in the unit cube: ~13 mm on the trail after the taper
    """a box tapering from y0 (width w0, bottom b0, top t0) to y1 (w1, b1, t1): the box trail"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=2, profile=0.5, affect="EDGES")
    for v in bm.verts:
        t = v.co.y + 0.5; w = w0 + (w1 - w0) * t; b = b0 + (b1 - b0) * t; tp = t0 + (t1 - t0) * t
        v.co = Vector((v.co.x * w, y0 + (y1 - y0) * t, b + (v.co.z + 0.5) * (tp - b)))
    return V._mesh(name, bm, m)


def _place(o, at, rx=0.0, rz=0.0, slope=0.0):
    """a flat thing (text, plate in XY) stood up: rx about x, then rz about z, then a slope about x"""
    o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(slope, 4, "X") @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(rx, 4, "X")
    return o


def _rivets(name, pts, m, r=0.0055, ring=None):
    """domed rivet heads: pts = [(pos, normal)]; ring = a material: + a flat grime ring round each head (one object)"""
    bm = bmesh.new()
    for p, n in pts:
        q = Vector(n).to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=4, radius=r, matrix=Matrix.Translation(p) @ q @ Matrix.Diagonal((1, 1, 0.5, 1)))
        if ring: bmesh.ops.create_circle(bm, cap_ends=True, segments=12, radius=r * 1.9, matrix=Matrix.Translation(Vector(p) - Vector(n) * 0.0003) @ q)
    o = V._mesh(name, bm, m)
    if ring:
        o.data.materials.append(ring)
        for f in o.data.polygons: f.material_index = int(len(f.vertices) == 12)
    return o


def _axial(o, side):
    """turn a lathe part (axis z) so its axis runs along x (+x outward for side +1), the rotation baked into the mesh"""
    o.data.transform(Matrix.Rotation(side * math.pi / 2, 4, "Y")); o.rotation_euler = (0, 0, 0); return o


def _wheel(name, side, M):
    """one wheel at x = side * WX: -> (wood, iron, steel, brass) lists"""
    c = (side * WX, 0.0, AZ)
    tyre = _axial(P.lathe(name + "_tyre", [(0.655, -0.038), (WR, -0.038), (WR, 0.038), (0.655, 0.038), (0.655, -0.038)], c, M["tyre"], seg=64), side)
    felloe = _axial(P.lathe(name + "_felloe", [(0.585, -0.034), (0.657, -0.034), (0.657, 0.034), (0.585, 0.034), (0.585, -0.034)], c, M["wheel"], seg=64), side)
    nave = _axial(P.lathe(name + "_nave", [(0.05, -0.17), (0.08, -0.17), (0.09, -0.12), (0.115, -0.075), (0.125, -0.045), (0.125, 0.045),
                                           (0.105, 0.075), (0.085, 0.10), (0.075, 0.15), (0.0, 0.15)], c, M["paint"], seg=32), side)
    cap = _axial(P.lathe(name + "_cap", [(0.0, 0.148), (0.068, 0.148), (0.068, 0.168), (0.05, 0.186), (0.0, 0.19)], c, M["brass"], seg=24), side)
    P.crisp([tyre, felloe, nave, cap], 40)
    bm = bmesh.new()
    for k in range(12):
        a = k / 12 * math.tau + 0.13; u = Vector((math.cos(a), math.sin(a), 0)); t = Vector((-math.sin(a), math.cos(a), 0))
        r0, r1 = 0.10, 0.60; rot = Matrix((t, (0, 0, 1), u)).transposed().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=1.0, radius2=0.72, depth=r1 - r0,
                              matrix=Matrix.Translation(u * (r0 + r1) / 2) @ rot @ Matrix.Diagonal((0.022, 0.03, 1, 1)))
    bm.transform(Matrix.Rotation(side * math.pi / 2, 4, "Y"))
    spokes = V._mesh(name + "_spokes", bm, M["wheel"]); spokes.location = c
    jb = bmesh.new()                                   # felloe joints: a bolt each side of the 6 joins
    for k in range(6):
        a = k / 6 * math.tau; p = Vector((0, 0.62 * math.cos(a), 0.62 * math.sin(a)))
        bmesh.ops.create_cone(jb, cap_ends=True, segments=6, radius1=0.011, radius2=0.011, depth=0.08, matrix=Matrix.Translation(p) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    bolts = V._mesh(name + "_bolts", jb, M["tyre"]); bolts.location = c
    return [felloe, spokes], [tyre, bolts], [nave], [cap]


def _handwheel(name, at, M):
    """a handwheel facing x at `at`: rim + 4 spokes + crank knob, on a short shaft -> [wheel, knob]"""
    x, y, z = at; s = 1 if x > 0 else -1; bm = bmesh.new()
    for k in range(28):
        a0, a1 = k / 28 * math.tau, (k + 1) / 28 * math.tau
        V._rod(bm, (x, y + 0.095 * math.cos(a0), z + 0.095 * math.sin(a0)), (x, y + 0.095 * math.cos(a1), z + 0.095 * math.sin(a1)), 0.009, seg=8)
    for k in range(4):
        a = k / 4 * math.tau + 0.3; V._rod(bm, (x, y, z), (x, y + 0.095 * math.cos(a), z + 0.095 * math.sin(a)), 0.006, seg=6)
    V._rod(bm, (x - s * 0.06, y, z), (x + s * 0.012, y, z), 0.016, seg=12)
    w = V._mesh(name, bm, M["worn"])
    a = 0.9; kp = (x, y + 0.095 * math.cos(a), z + 0.095 * math.sin(a))
    knob = V.rod(name + "_knob", kp, (x + s * 0.07, kp[1], kp[2]), 0.013, M["worn"], seg=10)
    return [w, knob]


def fieldgun(name, loc=(0, 0, 0), yaw=0.0):
    """the gun in action, origin = the ground under the middle of the axle, firing along local +y. -> [root, parts...]"""
    M = _mats(); big, small, wood, iron, worn, brass, dark, spike, text = [], [], [], [], [], [], [], [], []
    S = M["paint"]
    # 1 barrel (lathe along +y from the breech face at y -0.80)
    bar = V.turn(name + "_barrel", [(0.0, 0.0), (0.125, 0.0), (0.13, 0.01), (0.13, 0.24), (0.112, 0.26), (0.108, 0.70), (0.095, 0.76),
                                    (0.085, 1.40), (0.078, 2.20), (0.087, 2.235), (0.087, 2.29), (0.08, 2.30), (0.042, 2.30), (0.042, 2.0), (0.0, 2.0)], -0.80, BZ, S, seg=48)
    big.append(bar)
    dark.append(P.cyl(name + "_bore", 0.0415, 0.01, (0, 1.44, BZ), M["dark"], rot=(math.pi / 2, 0, 0), seg=24))      # the bore went olive-shade inside: a dark plug 6 cm in
    for body, yy in (("18 PR  Mk II", -0.70), ("No 4721  1916", -0.63)):
        text.append(_place(V._text(name + "_stamp", body, 0.026, M["dark"]), (0, yy, BZ + 0.1305), rz=math.pi / 2 + math.pi))
    # 2 breech
    worn.append(P.cyl(name + "_screw", 0.078, 0.02, (0, -0.806, BZ), M["breech"], rot=(math.pi / 2, 0, 0), seg=32))      # dark oily: the 4 radial thread marks + pale steel read as a clock face (round 2)
    small += [V.rod(name + "_hinge", (0.115, -0.82, BZ - 0.08), (0.115, -0.82, BZ + 0.08), 0.015, S, seg=12),
              P.rbox(name + "_carrier", (0.10, 0.022, 0.10), (0.075, -0.825, BZ), S, 0.02)]
    worn += [V.rod(name + "_lever", (0.11, -0.835, BZ + 0.02), (0.20, -1.0, BZ - 0.07), 0.012, M["worn"], seg=10),
             V.rod(name + "_lever_knob", (0.20, -1.0, BZ - 0.07), (0.215, -1.03, BZ - 0.085), 0.022, M["worn"], seg=12)]
    # 3 buffer above the barrel
    UZ = BZ + 0.175
    big.append(V.turn(name + "_buffer", [(0.0, 0.0), (0.065, 0.0), (0.07, 0.01), (0.07, 1.56), (0.077, 1.565), (0.077, 1.62), (0.06, 1.635), (0.0, 1.635)], -0.62, UZ, S, seg=32))
    brass.append(P.cyl(name + "_plug", 0.02, 0.018, (0, 0.95, UZ + 0.08), M["brass"], seg=8))
    small += [P.rbox(name + "_guide", (0.25, 0.09, 0.42), (0, y, BZ + 0.06), S, 0.03) for y in (-0.45, 0.02)]
    # 4 cradle, saddle, trunnion, elevating screw
    big += [P.rbox(name + "_cradle", (0.22, 0.78, 0.11), (0, -0.27, BZ - 0.14), S, 0.03),
            P.rbox(name + "_saddle", (0.32, 0.44, 0.22), (0, -0.05, 0.80), S, 0.03)]
    small.append(V.rod(name + "_trunnion", (-0.185, -0.02, 0.87), (0.185, -0.02, 0.87), 0.035, S, seg=16))
    small += [V.rod(name + "_elev", (0, -0.60, 0.62), (0, -0.60, 0.86), 0.032, S, seg=14)]
    worn.append(V.rod(name + "_elev_screw", (0, -0.60, 0.80), (0, -0.60, 0.92), 0.018, M["worn"], seg=10))
    # 5 handwheels on their gear boxes: traverse left, elevation right
    for s in (-1, 1):
        small.append(P.rbox(name + "_gearbox", (0.15, 0.10, 0.12), (s * 0.18, -0.50, 0.92), S, 0.03))
        worn += _handwheel(name + "_handwheel", (s * 0.30, -0.50, 0.92), M)
    # 6 dial sight on the left
    SX, SY, SZ = -0.24, -0.30, 1.33
    small += [V.rod(name + "_sight_post", (SX, SY, 0.95), (SX, SY, SZ - 0.06), 0.016, S, seg=10),
              P.cyl(name + "_sight_body", 0.038, 0.075, (SX, SY, SZ - 0.005), S, seg=20),
              V.rod(name + "_scope", (SX, SY - 0.12, SZ + 0.03), (SX, SY + 0.10, SZ + 0.03), 0.019, S, seg=14)]
    brass.append(P.cyl(name + "_dial", 0.052, 0.022, (SX, SY, SZ - 0.045), M["brass"], seg=40))
    tb = bmesh.new()
    for k in range(32):
        a = k / 32 * math.tau; ln = 0.012 if k % 4 == 0 else 0.006
        V._rod(tb, (SX + 0.0525 * math.cos(a), SY + 0.0525 * math.sin(a), SZ - 0.034), (SX + 0.0525 * math.cos(a), SY + 0.0525 * math.sin(a), SZ - 0.034 - ln), 0.0011, seg=4)
    dark += [V._mesh(name + "_ticks", tb, M["dark"]), V.rod(name + "_eyecup", (SX, SY - 0.15, SZ + 0.03), (SX, SY - 0.118, SZ + 0.03), 0.022, M["dark"], seg=14)]
    # 7 shield: one plate with the gun notch, the sight hole cut through it
    SHY = 0.24; out_ = [(-0.66, 0.80), (-0.66, 1.48), (-0.57, 1.58), (-0.16, 1.58), (-0.16, 0.90), (0.16, 0.90), (0.16, 1.58), (0.57, 1.58), (0.66, 1.48), (0.66, 0.80)]
    bm = bmesh.new(); vs = [bm.verts.new((x, SHY - 0.004, z)) for x, z in out_]; f = bm.faces.new(vs[::-1])
    ex = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0.008, 0), verts=[v for v in ex["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.006, segments=1, affect="EDGES")
    shield = V._mesh(name + "_shield", bm, M["shield"])
    cut = P.rbox(name + "_cut", (0.10, 0.1, 0.075), (SX, SHY, SZ + 0.03), S, 0.0)
    bo = shield.modifiers.new("hole", "BOOLEAN"); bo.object = cut; bo.solver = "EXACT"
    me = bpy.data.meshes.new_from_object(shield.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    shield.modifiers.clear(); shield.data = me; bpy.data.objects.remove(cut, do_unlink=True)
    for p in me.polygons: p.use_smooth = False
    big.append(shield)
    small.append(P.rbox(name + "_shutter", (0.12, 0.006, 0.10), (SX - 0.135, SHY + 0.009, SZ + 0.03), S, 0.01))
    for (x0, z0), (x1, z1) in zip(out_[:4] + out_[5:], out_[1:5] + out_[6:]):      # angle-iron stiffeners on the back, not across the notch bottom
        a, b = Vector((x0, SHY - 0.016, z0)), Vector((x1, SHY - 0.016, z1)); d = (b - a)
        small.append(P.rbox(name + "_angle", (d.length, 0.024, 0.035), (a + b) / 2, S, 0.01, rot=(0, -math.atan2(d.z, d.x), 0)))
    rp = []
    for (x0, z0), (x1, z1) in zip(out_, out_[1:]):
        a, b = Vector((x0, 0, z0)), Vector((x1, 0, z1)); d = b - a; n = max(1, int(d.length / 0.09))
        inward = Vector((d.z, 0, -d.x)).normalized() * 0.022      # (-d.z, d.x) pointed out: rivets sat on air above the top edge
        for i in range(n):
            p = a + d * ((i + 0.5) / n) + inward; rp.append(((p.x, SHY + 0.005, p.z), (0, 1, 0)))
    small += [P.rbox(name + "_flap", (1.20, 0.008, 0.40), (0, 0.26, 0.565), S, 0.01),
              V.rod(name + "_flap_hinge", (-0.6, 0.27, 0.77), (0.6, 0.27, 0.77), 0.011, S, seg=10)]
    for x in (-0.6 + i * 0.15 for i in range(9)): rp.append(((x, 0.2655, 0.72), (0, 1, 0)))
    for s in (-1, 1): small.append(V.rod(name + "_stay", (s * 0.45, SHY - 0.02, 1.05), (s * 0.45, 0.03, AZ + 0.03), 0.014, S, seg=8))
    # 8 box trail + serial plate
    def tr(y):                                     # half width, bottom, top of the trail at y
        t = (0.10 - y) / 3.05; return (0.40 + (0.22 - 0.40) * t) / 2, 0.60 + (0.06 - 0.60) * t, 0.86 + (0.26 - 0.86) * t
    trail = _tbox(name + "_trail", 0.10, -2.95, 0.40, 0.22, 0.60, 0.86, 0.06, 0.26, M["trail"]); big.append(trail)
    y = -1.25; hw, b, tp = tr(y)
    slope = math.atan(((0.86 + 0.60) / 2 - (0.26 + 0.06) / 2) / 3.05)
    plate = _place(P.rbox(name + "_plate", (0.20, 0.085, 0.004), (0, 0, 0), M["brass"], 0.006), (-hw - 0.004, y, (b + tp) / 2), math.pi / 2, -math.pi / 2, slope)
    brass.append(plate)
    for body, dz, sz in (("QF 18 PR  CARRIAGE Mk I", 0.017, 0.016), ("No 2911", -0.018, 0.018)):
        text.append(_place(V._text(name + "_serial", body, sz, M["dark"]), (-hw - 0.0065, y, (b + tp) / 2 + dz), math.pi / 2, -math.pi / 2, slope))
    for k in range(25):                            # rivet rows along the trail's side plates, top and bottom
        yy = 0.02 - k * 0.12
        if yy < -2.9: break
        hw, b, tp = tr(yy)
        for s in (-1, 1):
            if s < 0 and -1.38 < yy < -1.12: continue      # behind the serial plate
            rp += [((s * (hw + 0.001), yy, tp - 0.025), (s, 0, 0)), ((s * (hw + 0.001), yy, b + 0.025), (s, 0, 0))]
            rp.append(((s * (hw - 0.03), yy, tp + 0.001), (0, 0, 1)))
    # 9 trail end: spade, trail eye, handspike
    spade = P.rbox(name + "_spade", (0.50, 0.022, 0.36), (0, -2.80, -0.03), M["spade"], 0.012, rot=(math.radians(-18), 0, 0)); big.append(spade)      # face to the rear, half in the ground
    small += [P.rbox(name + "_spade_rib", (0.02, 0.09, 0.16), (s * 0.13, -2.74, 0.04), M["spade"], 0.008, rot=(math.radians(-18), 0, 0)) for s in (-1, 1)]      # gussets on the gun side
    eye = P.lathe(name + "_eye", [(0.045, -0.02), (0.08, -0.02), (0.08, 0.02), (0.045, 0.02), (0.045, -0.02)], (0, -3.03, 0.16), M["paint"], seg=24)
    small += [eye, P.rbox(name + "_eye_neck", (0.10, 0.08, 0.05), (0, -2.96, 0.16), S, 0.015)]
    spike.append(V.rod(name + "_handspike", (0, -2.45, 0.335), (0, -3.75, 0.40), 0.032, M["spike"], seg=14, r2=0.024))
    for yy in (-2.55, -2.88):
        hw, b, tp = tr(yy); small.append(P.rbox(name + "_spike_bracket", (0.10, 0.04, 0.09), (0, yy, tp + 0.03), S, 0.015))
    iron.append(V.rod(name + "_ferrule", (0, -3.70, 0.397), (0, -3.77, 0.401), 0.026, M["tyre"], seg=14))
    # 10 + 11 wheels, axle
    for s in (-1, 1):
        w_, i_, n_, c_ = _wheel(name + ("_wR" if s > 0 else "_wL"), s, M); wood += w_; iron += i_; small += n_; brass += c_
    small.append(V.rod(name + "_axle", (-0.66, 0, AZ), (0.66, 0, AZ), 0.045, S, seg=16))
    rv = _rivets(name + "_rivets", rp, M["rivet"], ring=M["rivring"]); small.append(rv)
    front = [(p[0], p[2]) for p, n in rp if n == (0, 1, 0) and p[1] > SHY]      # shield-front rivets (the flap's sit at y 0.2655 too)
    _rust_runs(M["shield"], _runs(name + "_runs_shield", [q for q in front if q[1] > 0.78], (-0.7, 0.7, 0.75, 1.62)), 0, 2, (-0.7, 0.7, 0.75, 1.62), 1, 1)
    side = [(p[1], p[2]) for p, n in rp if n[0] > 0.5]
    _rust_runs(M["trail"], _runs(name + "_runs_trail", side, (-3.0, 0.15, 0.0, 0.95), seed=9, p=0.45), 1, 2, (-3.0, 0.15, 0.0, 0.95), 0, 0)
    import random; rnd = random.Random(4); mud = []
    for s_ in (-1, 1):                                  # caked on the tread and the outer face, low on the wheel, not at the ground contact
        cx = s_ * WX; pts = []
        for _ in range(16):
            a = rnd.choice((-1, 1)) * rnd.uniform(0.3, 1.5); pts.append(((cx + rnd.uniform(-0.03, 0.03), math.sin(a) * (WR + 0.003), AZ - math.cos(a) * (WR + 0.003)), (0, math.sin(a), -math.cos(a)), rnd.uniform(0.018, 0.04)))
        for _ in range(12):
            a = rnd.uniform(-1.3, 1.3); r_ = rnd.uniform(0.6, 0.7); pts.append(((cx + s_ * 0.039, math.sin(a) * r_, AZ - math.cos(a) * r_), (s_, 0, 0), rnd.uniform(0.015, 0.035)))
        mud.append(_lumps(name + ("_mudR" if s_ > 0 else "_mudL"), pts, M["mud"], seed=s_ + 2))
    Rs = Matrix.Rotation(math.radians(-18), 4, "X"); pts = []
    for _ in range(40):                                 # on the spade's rear face round the ground line: small flat cakes
        lp = Vector((rnd.uniform(-0.23, 0.23), -0.012, rnd.uniform(0.02, 0.17))); wp = Vector((0, -2.80, -0.03)) + Rs @ lp
        if wp.z > 0.005: pts.append((wp, tuple(Rs @ Vector((0, -1, 0))), rnd.uniform(0.01, 0.024)))
    mud.append(_lumps(name + "_mudSpade", pts, M["mud"], seed=7, flat=0.3))
    pts = []
    for _ in range(70):                                 # caked on the trail end's sides + top where it was dragged and dug in
        yy = -2.95 + rnd.random() ** 1.6 * 0.75; hw, b, tp = tr(yy)
        if rnd.random() < 0.8:
            s_ = rnd.choice((-1, 1)); pts.append(((s_ * (hw + 0.002), yy, b + rnd.random() ** 1.8 * (tp - b)), (s_, 0, 0), rnd.uniform(0.01, 0.026)))
        else: pts.append(((rnd.uniform(-hw + 0.02, hw - 0.02), yy, tp + 0.002), (0, 0, 1), rnd.uniform(0.01, 0.02)))
    mud.append(_lumps(name + "_mudTrail", pts, M["mud"], seed=11, flat=0.32))
    _edges([o for o in big + small if "wn" in o.modifiers or o in (trail, shield)])      # bevelled boxes only: every face of a turned part is "no axis"
    lines = (P.shell(big, L_PAINT, thick=0.003) + P.shell(small, L_PAINT, thick=0.0015) + P.shell(wood, L_WOOD, thick=0.0025)
             + P.shell(iron, L_IRON, thick=0.0025) + P.shell(worn, L_WORN, thick=0.0015) + P.shell(brass, L_BRASS, thick=0.0015)
             + P.shell(spike, L_SPIKE, thick=0.002) + P.shell(mud, L_MUD, thick=0.0015))
    allp = big + small + wood + iron + worn + brass + dark + spike + text + mud + lines
    root = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(root); root.empty_display_size = 0.5
    for o in allp: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, yaw)
    return [root] + allp


OWN_GROUND = True       # demo() digs the gun pit: floor, earth walls, spoil bank, grass round it (show.py drops its dirt plane)

VIEWS = [  # (name, camera, aim, lens)   the gun at the origin, firing +y
    ("close", (-1.45, -2.75, 1.85), (-0.05, -0.45, 0.98), 32),            # breech, lever, dial sight, both handwheels, the shield's back
    ("in_use", (3.4, -5.2, 2.9), (-0.2, -0.4, 0.5), 24),             # the gun pit: sandbags, rounds, spent cases, crate
    ("profile", (9.5, -1.1, 1.2), (0.0, -1.1, 0.75), 32),            # side from the right: the whole gun, wheel, trail, spade
    ("worn", (1.75, -4.1, 0.95), (0.25, -2.3, 0.3), 28),             # trail end mud, spade, handspike, the right wheel's mud
    ("front", (-1.6, 4.6, 2.1), (0.0, 0.3, 0.95), 30)]                # shield face: rivets, sight hole, notch, muzzle, flap


PIT_D = 0.35                                       # the pit floor is the gun's ground (z 0); the grass round it is PIT_D up


def _pit(TM):
    """THE GUN PIT (demo only): a dug floor PIT_D below the grass (ellipse 3.0 x 4.05 m round y -0.6), sloping earth
    walls up to the rim, a lumpy spoil bank thrown out round it (low on the right so the profile view sees the wheels)"""
    import random
    rnd = random.Random(8); n = 72; cy = -0.6
    ring = lambda rx, ry, z: [Vector((rx * math.cos(t), cy + ry * math.sin(t), z(t) if callable(z) else z)) for t in (k / n * math.tau for k in range(n))]
    def band(name, rings, m):
        bm = bmesh.new(); vs = [[bm.verts.new(p) for p in r] for r in rings]
        for r0, r1 in zip(vs, vs[1:]):
            for k in range(n): bm.faces.new((r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        for f in bm.faces:
            if f.normal.z < 0: f.normal_flip()
        return V._mesh(name, bm, m)
    dirt = TM.hand("fieldgun_pitdirt", "dirtHD", 1.4); spoil = TM.hand("fieldgun_spoil", "dirtHD", 0.9)      # mudHD's stones read as big blue-grey blobs
    floor = P.cyl("fieldgun_pit", 3.0, 0.01, (0, cy, 0.0), dirt, seg=n); floor.scale = (1.0, 1.35, 1.0)
    jit = [rnd.uniform(-0.04, 0.04) for _ in range(n)]
    wall = band("fieldgun_pitwall", [ring(3.0, 4.05, 0.004), ring(3.2, 4.25, lambda t: 0.16 + jit[int(round(t / math.tau * n)) % n]), ring(3.45, 4.5, PIT_D)], spoil)
    hump = lambda t: PIT_D + (0.10 if math.cos(t) > 0.35 else 0.32) * (0.75 + 0.25 * math.sin(5 * t + 1.3)) + jit[int(round(t / math.tau * n)) % n]
    bank = band("fieldgun_spoilbank", [ring(3.45, 4.5, PIT_D), ring(3.85, 4.9, hump), ring(4.4, 5.45, PIT_D - 0.01)], spoil)
    bm = bmesh.new(); far = 200.0; inner = ring(4.4, 5.45, PIT_D - 0.01); outer = ring(far, far, PIT_D - 0.01)      # grass with the pit cut out
    vi = [bm.verts.new(p) for p in inner]; vo = [bm.verts.new(p) for p in outer]
    for k in range(n): bm.faces.new((vi[k], vo[k], vo[(k + 1) % n], vi[(k + 1) % n]))
    for f in bm.faces:
        if f.normal.z < 0: f.normal_flip()
    grass = V._mesh("fieldgun_grass", bm, TM.hand("fieldgun_grass", "grassHD", 1.6))
    lumps = _lumps("fieldgun_clods", [(Vector((r * math.cos(t), cy + r * 1.24 * math.sin(t), PIT_D + 0.01)), (0, 0, 1), rnd.uniform(0.05, 0.12))
                                       for t, r in ((rnd.uniform(0, math.tau), rnd.uniform(4.4, 4.9)) for _ in range(60)) if math.cos(t) < 0.35],      # thrown past the bank
                   spoil, seed=3, flat=0.5)
    return [floor, wall, bank, grass, lumps]


def demo():
    """for show.py: grass, a dug pit floor, a sandbag wall in front, the gun in it; rounds
    standing by an open ammo crate on the left, the spent cases kicked into a pile behind them"""
    import texmat as TM; importlib.reload(TM)
    SB = importlib.import_module("sandbag"); SH = importlib.import_module("shell"); importlib.reload(SH); C = importlib.import_module("crate")
    out = []
    out += _pit(TM)
    out += SB.wall("fgsb", -2.0, 2.0, 2.55, courses=6, z0=0.0, seed=21, earth=True, torn=1, grass=True, marked=0.15)      # parapet ~0.7 m: the barrel (bore 1.02) clears it
    out += fieldgun("fieldgun_A", (0, 0, 0), 0.0)
    out += C.crate("fieldgun_crate", (-1.35, -1.05, 0), math.radians(78), lid=0.12)
    for i, yw in enumerate((10, -25, 40, 0, -15)):
        out += SH.round_(f"fg_rnd{i}", (-1.05 + i * 0.115, -1.55, 0), math.radians(yw))
    out += SH.pile("fg_spent", (-1.25, -2.25), n=14, spread=0.38)
    return out
