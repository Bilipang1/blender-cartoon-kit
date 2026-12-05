"""WORLD PARTS: what a real place is built from (SKILL.md step 5). Ported 2026-11-23 from the street the user judged
"decent enough, a little better out from the toy look" (cartoon-short/out/look_day/street/bs_lib.py + bs_build.py, read
only; the record of that work: cartoon-short/out/look_day/LOOK_RECORD.md). painted() and the mesh helpers are that file's,
unchanged in what they do; board() is its crooked board.

    import parts as P
    P.use(film_folder)                      # where the film's surface pictures are: films/<name>/tex/st/<surface>.png (made by tex.py)
    m = P.mat("floor")                      # the material of a surface named in films/<name>/SURFACES.json
    P.board("plank", (0.2, 3.0, 0.03), (x, y, z), m)      # one crooked board, grain along its long side

Rules these carry (LOOK_RECORD section 4): a thing is built from separate parts, never a box with a picture on it;
edges are a few mm; no two boards the same; wood keeps its grain and has no shine; joins are dark.
"""
import json, math, os, random
import bpy, bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(HERE, "tex")              # the photo sets (ph/<set>/<set>_diff_2k.jpg): their grain is the bump
FILM = None                                 # the film's folder (use())
NEW = []                                    # every object made here since use(): the world's own things
M = {}                                      # the film's materials by surface name
PI = math.pi
WONK = 1.0                                  # how crooked every board is (0 = ruler-straight; the user: "the issue is symmetry, everything is almost perfect")
R = random.uniform
IMG = {}
INK = None                                  # the collection of things that get the thin dark line (use() makes it)
NO_INK = ["blade", "stone", "hill", "yard", "ground_far", "lamp_glass", "air", "motes"]      # far, tiny or see-through things carry no line


import sys
sys.path.append(os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
from cl_lib import hx, hx4          # look skill 2a: every colour is a screen hex through these


def load(f):
    p = os.path.join(FILM, "tex", f) if f.startswith("st/") or not f.startswith("ph/") else os.path.join(PH, f)
    if p not in IMG: IMG[p] = bpy.data.images.load(p)
    return IMG[p]


def use(film_folder, seed=7):
    """start a place of this film: its surface pictures, a fixed seed (the same crooked boards every run)"""
    global FILM, INK; FILM = film_folder; NEW.clear(); M.clear(); IMG.clear(); random.seed(seed)
    INK = bpy.data.collections.new("ink"); bpy.context.scene.collection.children.link(INK)
    for name, s in json.load(open(os.path.join(film_folder, "SURFACES.json"), encoding="utf-8")).items():
        M[name] = painted(name, s["colour"], tex=s.get("tex"), **s.get("mat", {}))      # "mat" = painted()'s own settings for this surface
    return M


def mat(name): return M[name]


def painted(name, hexc, rough=0.85, spec=0.2, var=0.1, ao=0.5, grain=None, coat=0.0, metal=0.0, img=None, emit=0.0, alpha=False,
            tex=None, tile=1.0, bump=0.25, weave=None, wtile=0.45, rot=False, objrand=0.0, grime=0.0, streak=0.0):
    """one colour, never flat and never smooth: brush variation, darker where parts meet (AO), and REAL surface detail:
    tex = a photo set stylized onto this colour (tex/st/<name>.png) with its grain as bump; weave = cloth weave over a picture"""
    m = bpy.data.materials.new(name); nt = m.node_tree; N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec if (metal or spec > 0.3) else spec * 0.4
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    tc = N.new("ShaderNodeTexCoord")
    def tiled(f, t, coord="UV", data=False):
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = [1.0 / t] * 3
        if rot and coord == "UV": mp.inputs["Rotation"].default_value = (0.0, 0.0, 1.5708)  # the photo's planks run the other way
        if objrand and coord == "UV":  # every board takes a different strip of the photo
            oi_ = N.new("ShaderNodeObjectInfo"); cx_ = N.new("ShaderNodeCombineXYZ"); k1 = N.new("ShaderNodeMath"); k1.operation = "MULTIPLY"; k1.inputs[1].default_value = 7.31
            k2 = N.new("ShaderNodeMath"); k2.operation = "MULTIPLY"; k2.inputs[1].default_value = 3.17
            L.new(oi_.outputs["Random"], k1.inputs[0]); L.new(oi_.outputs["Random"], k2.inputs[0]); L.new(k1.outputs[0], cx_.inputs[0]); L.new(k2.outputs[0], cx_.inputs[1]); L.new(cx_.outputs[0], mp.inputs["Location"])
        ti = N.new("ShaderNodeTexImage"); ti.image = load(f)
        if data: ti.image.colorspace_settings.name = "Non-Color"
        L.new(tc.outputs[coord], mp.inputs["Vector"]); L.new(mp.outputs[0], ti.inputs["Vector"]); return ti.outputs["Color"]
    def remap(sock, lo, hi, f0=0.0, f1=1.0):
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = f0; r.inputs["From Max"].default_value = f1
        r.inputs["To Min"].default_value = lo; r.inputs["To Max"].default_value = hi; L.new(sock, r.inputs["Value"]); return r.outputs[0]
    def mul(a, c):
        k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; L.new(a, k.inputs[0]); L.new(c, k.inputs[1]); return k.outputs[0]
    def grey(sock):
        g = N.new("ShaderNodeRGBToBW"); L.new(sock, g.inputs[0]); return g.outputs[0]
    height = None
    if img:
        t = N.new("ShaderNodeTexImage"); t.image = load(img); t.extension = "EXTEND"; src = t.outputs["Color"]
        if alpha: L.new(t.outputs["Alpha"], b.inputs["Alpha"])
    elif tex:
        src = tiled("st/%s.png" % name, tile); height = grey(tiled("ph/%s/%s_diff_2k.jpg" % (tex, tex), tile, data=True))
    else:
        rgb = N.new("ShaderNodeRGB"); rgb.outputs[0].default_value = hx4(hexc); src = rgb.outputs[0]
    if objrand:
        oi3 = N.new("ShaderNodeObjectInfo"); hv = N.new("ShaderNodeHueSaturation"); L.new(src, hv.inputs["Color"])
        f1 = N.new("ShaderNodeMath"); f1.operation = "MULTIPLY"; f1.inputs[1].default_value = 13.7; f1b = N.new("ShaderNodeMath"); f1b.operation = "FRACT"
        L.new(oi3.outputs["Random"], f1.inputs[0]); L.new(f1.outputs[0], f1b.inputs[0])
        L.new(remap(f1b.outputs[0], 0.55, 1.12), hv.inputs["Saturation"]); src = hv.outputs["Color"]
    no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 2.4; no.inputs["Detail"].default_value = 3.0
    L.new(tc.outputs["Object"], no.inputs["Vector"])
    fac = remap(no.outputs[0], 1 - var, 1 + var * 0.6, 0.3, 0.7)
    if objrand:  # each board its own shade, as real weathered boards are
        oi = N.new("ShaderNodeObjectInfo"); fac = mul(fac, remap(oi.outputs["Random"], 1 - objrand * 1.6, 1 + objrand * 0.7))
    if weave:
        height = grey(tiled("ph/%s/%s_diff_2k.jpg" % (weave, weave), wtile, coord="Object", data=True)); fac = mul(fac, remap(height, 0.8, 1.08, 0.05, 0.3))
    if ao < 1:
        a = N.new("ShaderNodeAmbientOcclusion"); a.inputs["Distance"].default_value = 0.22; a.samples = 8
        fac = mul(fac, remap(a.outputs["AO"], ao, 1.0, 0.25, 1.0))
        a2 = N.new("ShaderNodeAmbientOcclusion"); a2.inputs["Distance"].default_value = 0.035; a2.samples = 8
        fac = mul(fac, remap(a2.outputs["AO"], 0.3, 1.0, 0.35, 0.9))
    if grain:
        mp = N.new("ShaderNodeMapping"); sc_ = [34.0, 34.0, 34.0]; sc_["XYZ".index(grain)] = 1.6; mp.inputs["Scale"].default_value = sc_
        g = N.new("ShaderNodeTexNoise"); g.inputs["Scale"].default_value = 1.0; g.inputs["Detail"].default_value = 2.0
        L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs[0], g.inputs["Vector"])
        fac = mul(fac, remap(g.outputs[0], 0.86, 1.06, 0.35, 0.65))
    sca = N.new("ShaderNodeVectorMath"); sca.operation = "SCALE"; L.new(src, sca.inputs[0]); L.new(fac, sca.inputs["Scale"])
    col_out = sca.outputs[0]; G_ = 1.0
    if (grime or streak) and G_ > 0:  # wear with a cause (guide §2): rain runs down a wall, the street's dust is thrown up onto the bottom of everything
        geo = N.new("ShaderNodeNewGeometry"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sp.inputs[0])
        if streak:
            mp2 = N.new("ShaderNodeMapping"); mp2.inputs["Scale"].default_value = (6.5, 6.5, 0.22); L.new(geo.outputs["Position"], mp2.inputs["Vector"])
            ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.0; ns.inputs["Detail"].default_value = 2.0; L.new(mp2.outputs[0], ns.inputs["Vector"])
            sk = N.new("ShaderNodeVectorMath"); sk.operation = "SCALE"; L.new(col_out, sk.inputs[0]); L.new(remap(ns.outputs[0], 1.0, 1.0 - streak * G_, 0.5, 0.72), sk.inputs["Scale"]); col_out = sk.outputs[0]
        if grime:
            up = N.new("ShaderNodeMapRange"); up.interpolation_type = "SMOOTHSTEP"; up.inputs["From Min"].default_value = 0.15; up.inputs["From Max"].default_value = 1.25
            up.inputs["To Min"].default_value = 1.0; up.inputs["To Max"].default_value = 0.0; L.new(sp.outputs["Z"], up.inputs["Value"])
            ng = N.new("ShaderNodeTexNoise"); ng.inputs["Scale"].default_value = 1.4; ng.inputs["Detail"].default_value = 3.0; L.new(geo.outputs["Position"], ng.inputs["Vector"])
            fg = mul(up.outputs[0], remap(ng.outputs[0], 0.35 * grime * G_, grime * G_, 0.3, 0.7))
            mxg = N.new("ShaderNodeMix"); mxg.data_type = "RGBA"; mxg.inputs[7].default_value = hx4("#c2a27a")
            L.new(fg, mxg.inputs[0]); L.new(col_out, mxg.inputs[6]); col_out = mxg.outputs[2]
    L.new(col_out, b.inputs["Base Color"])
    if height is not None and bump:
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump * 0.5; bp.inputs["Distance"].default_value = 0.02
        L.new(height, bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
        L.new(remap(height, rough * 1.12, rough * 0.9, 0.1, 0.6), b.inputs["Roughness"])  # the grain breaks up the shine too
    if not metal and True:  # shine varies across a surface (guide §2): never one even value
        rn = N.new("ShaderNodeTexNoise"); rn.inputs["Scale"].default_value = 1.1; rn.inputs["Detail"].default_value = 2.0; L.new(tc.outputs["Object"], rn.inputs["Vector"])
        cur = b.inputs["Roughness"]
        if cur.links: base_r = cur.links[0].from_socket
        else: vn = N.new("ShaderNodeValue"); vn.outputs[0].default_value = rough; base_r = vn.outputs[0]
        L.new(mul(base_r, remap(rn.outputs[0], 0.72, 1.12, 0.3, 0.7)), cur)
    if emit: L.new(src, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m

def canvas_mat(name, hexc, thru=0.5):
    """tent cloth: stylized linen weave + bump; the night outside comes through it (the room's own cool ambient, no fill light)"""
    m = bpy.data.materials.new(name); nt = m.node_tree; N, L = nt.nodes, nt.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); mix = N.new("ShaderNodeMixShader"); mix.inputs[0].default_value = thru
    d = N.new("ShaderNodeBsdfDiffuse"); t = N.new("ShaderNodeBsdfTranslucent"); tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = [1.0 / 0.55] * 3; L.new(tc.outputs["UV"], mp.inputs["Vector"])
    c = N.new("ShaderNodeTexImage"); c.image = load("st/%s.png" % name); L.new(mp.outputs[0], c.inputs["Vector"])
    hgt = N.new("ShaderNodeTexImage"); hgt.image = load("ph/rough_linen/rough_linen_diff_2k.jpg"); hgt.image.colorspace_settings.name = "Non-Color"; L.new(mp.outputs[0], hgt.inputs["Vector"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.02; L.new(hgt.outputs["Color"], bp.inputs["Height"])
    no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.3; no.inputs["Detail"].default_value = 4.0
    r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = 0.3; r.inputs["From Max"].default_value = 0.7
    r.inputs["To Min"].default_value = 0.88; r.inputs["To Max"].default_value = 1.05
    s = N.new("ShaderNodeVectorMath"); s.operation = "SCALE"
    L.new(tc.outputs["Object"], no.inputs["Vector"]); L.new(no.outputs[0], r.inputs["Value"]); L.new(c.outputs["Color"], s.inputs[0]); L.new(r.outputs[0], s.inputs["Scale"])
    for sh in (d, t): L.new(s.outputs[0], sh.inputs["Color"]); L.new(bp.outputs[0], sh.inputs["Normal"])
    L.new(d.outputs[0], mix.inputs[1]); L.new(t.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs["Surface"])
    return m


def obj(name, data, m, where=None):
    o = bpy.data.objects.new(name, data); (where or bpy.context.scene.collection).objects.link(o); NEW.append(o)
    if INK and name not in NO_INK and not name.startswith("drawn_"): INK.objects.link(o)      # a drawn prop brings its own line (shell(), glass())
    if m: data.materials.append(m)
    return o

BEV = 0.35  # v2 bevels were toy-chunky; real furniture edges are a few mm
def box_uv(bm, long=None):
    """UVs in metres, U along the object's long axis: wood grain follows the plank / pole"""
    bm.normal_update(); uv = bm.loops.layers.uv.verify()
    if long is None:
        ext = [max(v.co[i] for v in bm.verts) - min(v.co[i] for v in bm.verts) for i in range(3)]; long = ext.index(max(ext))
    for f in bm.faces:
        ax = max(range(3), key=lambda i: abs(f.normal[i])); oth = [i for i in range(3) if i != ax]
        ui = long if long in oth else oth[0]; vi = [i for i in oth if i != ui][0]
        for l in f.loops: l[uv].uv = (l.vert.co[ui], l.vert.co[vi])

def rbox(name, size, loc, m, bevel=0.015, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel * BEV, min(size) * 0.45), segments=2, profile=0.5, affect="EDGES")
    for f in bm.faces: f.smooth = True
    box_uv(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = obj(name, me, m); o.location = loc; o.rotation_euler = rot; o.modifiers.new("wn", "WEIGHTED_NORMAL"); return o

def cyl(name, r, depth, loc, m, rot=(0, 0, 0), r2=None, seg=24):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    for f in bm.faces: f.smooth = len(f.verts) == 4
    box_uv(bm, 2)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = obj(name, me, m); o.location = loc; o.rotation_euler = rot; return o

def lathe(name, prof, loc, m, seg=40, scale=(1, 1, 1), rot=(0, 0, 0)):
    """turned shapes (bowls, pots, armour, candlestick): prof = [(radius, height), ...]"""
    bm = bmesh.new(); vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=math.tau, steps=seg, use_merge=True, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces: f.smooth = True
    box_uv(bm, 2)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = obj(name, me, m); o.location = loc; o.scale = scale; o.rotation_euler = rot; return o

def tube(name, pts, r, m, loc=(0, 0, 0)):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True; cu.resolution_u = 10
    o = obj(name, cu, m); o.location = loc; return o

def quad(name, pts, m, uv=True, where=None):
    me = bpy.data.meshes.new(name); me.from_pydata([Vector(p) for p in pts], [], [tuple(range(len(pts)))])
    l = me.uv_layers.new(name="uv")
    if uv and len(pts) == 4:
        for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): l.data[i].uv = c
    else:  # a wall piece: metres across and up, so the weave is the same size as on the roof
        for i, p in enumerate(pts): l.data[i].uv = (p[0] + p[1], p[2])
    return obj(name, me, m, where)

def board(tag, size, loc, m, rot=(0, 0, 0), bev=0.004, flat=False):
    """one board, a little crooked: its ends sit up to about 1.5 cm off and no two are the same size.
    flat=True for thin things lying on each other (glass, a sign's face, a door's panels): tilted one by one they cut through each other"""
    if flat or WONK == 0: return rbox(tag, size, loc, m, bev, rot)
    L_ = max(size); a = WONK * min(0.035, 0.014 / (0.5 * L_))
    sz = tuple(v * (1 + WONK * (R(-0.012, 0.012) if v == L_ else R(-0.05, 0.05))) for v in size)
    return rbox(tag, sz, tuple(c + WONK * R(-0.004, 0.004) for c in loc), m, bev, tuple(r_ + R(-a, a) for r_ in rot))


def planks(tag, m, x0, x1, y0, y1, z, along="y", w=(0.15, 0.24), thick=0.03, gap=0.006):
    """a floor (or a ceiling, a deck) of separate planks filling x0..x1, y0..y1, top face at z; along = the way the planks run"""
    a0, a1, b0, b1 = (x0, x1, y0, y1) if along == "y" else (y0, y1, x0, x1); a = a0
    while a < a1 - 0.03:
        wd = min(R(*w), a1 - a); b = b0
        while b < b1 - 0.05:                # planks are 2.5 to 4.5 m long: their ends meet at different places
            ln = min(R(2.5, 4.5), b1 - b); c = (a + wd / 2, b + ln / 2) if along == "y" else (b + ln / 2, a + wd / 2)
            rbox(tag, (wd - gap, ln - gap, thick) if along == "y" else (ln - gap, wd - gap, thick), (c[0], c[1], z - thick / 2 + R(-0.002, 0.002)), m, 0.003, (0, 0, R(-0.0015, 0.0015))); b += ln      # laid boards lie flat: a floor board tilted like a wall board sticks up at its end
        a += wd


def wall_boards(tag, m, a0, a1, z0, z1, at, face="y", w=(0.16, 0.26), thick=0.022, upright=True, gap=0.004):
    """a wall face of separate boards. face="y": the wall runs along x from a0 to a1 at y=at; face="x": along y at x=at.
    upright boards stand (a saloon's inside); upright=False = lapped boards lying (an outside wall)"""
    if upright:
        a = a0
        while a < a1 - 0.02:
            wd = min(R(*w), a1 - a); size = (wd - gap, thick, z1 - z0) if face == "y" else (thick, wd - gap, z1 - z0)
            loc = (a + wd / 2, at, (z0 + z1) / 2) if face == "y" else (at, a + wd / 2, (z0 + z1) / 2); board(tag, size, loc, m, bev=0.003); a += wd
    else:
        z = z0
        while z < z1 - 0.02:
            h = min(R(*w), z1 - z + 0.02); size = (a1 - a0, thick, h) if face == "y" else (thick, a1 - a0, h)
            loc = ((a0 + a1) / 2, at, z + h / 2) if face == "y" else (at, (a0 + a1) / 2, z + h / 2); board(tag, size, loc, m, rot=((0.06, 0, 0) if face == "y" else (0, 0.06, 0)), bev=0.003); z += h - 0.015


def picture(name, file, w, h, loc, facing=(0, -1, 0), emit=0.0):
    """a flat picture (a notice, a painted sign: tex/<file>) w x h metres, its middle at loc, facing that way. Printed things carry real words."""
    mm = M.get("pic_" + file) or painted("pic_" + file, "#ffffff", img=file, rough=0.9, ao=1.0, var=0.03, emit=emit); M["pic_" + file] = mm
    f = Vector(facing).normalized(); r = f.cross(Vector((0, 0, 1))).normalized(); u = Vector((0, 0, 1)); c = Vector(loc)      # r = the reader's LEFT: the picture's first column goes there, so words read the right way round
    return quad(name, [c + r * w / 2 - u * h / 2, c - r * w / 2 - u * h / 2, c - r * w / 2 + u * h / 2, c + r * w / 2 + u * h / 2], mm)


def lamp_light(name, loc, watts, colour="#ffb45a", radius=0.06):
    """a weak local light where a lamp's flame is (LOOK_RECORD rule 8: a place is lit by what is in it)"""
    d = bpy.data.lights.new(name, "POINT"); d.energy = watts; d.color = hx(colour); d.shadow_soft_size = radius
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.location = loc; NEW.append(o); return o


def window_light(name, loc, size, facing, watts, colour="#dfeaff"):
    """the daylight that comes in through a window or a doorway: a flat light the size of the opening, just inside it,
    turned into the room. It stands where the light really enters, so the room is lit from its openings and not from everywhere"""
    d = bpy.data.lights.new(name, "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = size; d.energy = watts; d.color = hx(colour)
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (-Vector(facing)).to_track_quat("Z", "Y").to_euler(); o.visible_camera = False; NEW.append(o); return o      # an area light shines along its -Z


def hang(objs, handle):
    """real parts take over a stand-in's job: they hang on the thing the shot files already move (a door's hinge, a crank's
    pivot, a padlock or a number that shown() switches). The shot files are not touched."""
    bpy.context.view_layer.update()
    for o in objs: o.parent = handle; o.matrix_parent_inverse = handle.matrix_world.inverted()


def clear_standins(keep=()):
    """the place is built: every stand-in box and its label goes. A stand-in that a shot file moves or switches (keep)
    stays as an empty handle, with no picture of its own."""
    empty = bpy.data.meshes.new("handle"); keep = [o.name for o in keep]
    for name in keep:
        o = bpy.data.objects[name]
        for c in [c.name for c in o.children_recursive if c.name.startswith(("label_", "ph_"))]: bpy.data.objects.remove(bpy.data.objects[c])
        if o.type == "MESH": o.data = empty
    for name in [o.name for o in bpy.data.objects if o.name not in keep and (o.name.startswith(("ph_", "label_")) or o.name in ("ground", "sun"))]:
        if name in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[name])


def daylight(to_sun=(0.75, -0.35, 0.56), sun=5.5, sun_colour="#ffdfae", fill=1.4, sky_seen=2.2, sky_file=None):
    """ONE sun (a lamp) and the sky as the fill. The sky photo's own sun is cut out of the fill, or the place has two suns
    (LOOK_RECORD rule 12). Deep blue sky for the lens, a cooler fill for the shade."""
    sc = bpy.context.scene; d = bpy.data.lights.new("Sun", "SUN"); d.energy = sun; d.color = hx(sun_colour); d.angle = math.radians(2.5)
    o = bpy.data.objects.new("Sun", d); sc.collection.objects.link(o); o.rotation_euler = (-Vector(to_sun).normalized()).to_track_quat("-Z", "Y").to_euler(); NEW.append(o)
    w = bpy.data.worlds.new("day"); sc.world = w; N, L = w.node_tree.nodes, w.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputWorld"); lit = N.new("ShaderNodeBackground"); lit.inputs["Strength"].default_value = fill
    seen = N.new("ShaderNodeBackground"); seen.inputs["Strength"].default_value = sky_seen; lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMixShader")
    sky_file = sky_file or os.path.join(HERE, "hdri", "kloofendal_48d_partly_cloudy_puresky_4k.exr")      # optional: free from polyhaven.com
    if os.path.exists(sky_file):
        env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(sky_file)
        cl = N.new("ShaderNodeVectorMath"); cl.operation = "MINIMUM"; cl.inputs[1].default_value = [4.0] * 3      # linear: the photo's own sun cut out of the fill
        hf = N.new("ShaderNodeHueSaturation"); hf.inputs["Saturation"].default_value = 1.6; hf.inputs["Hue"].default_value = 0.53
        hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 2.0
        L.new(env.outputs["Color"], cl.inputs[0]); L.new(cl.outputs[0], hf.inputs["Color"]); L.new(hf.outputs["Color"], lit.inputs["Color"])
        L.new(env.outputs["Color"], hs.inputs["Color"]); L.new(hs.outputs["Color"], seen.inputs["Color"])
    else:
        print("SKY MISSING: a plain blue is used:", sky_file); lit.inputs["Color"].default_value = hx4("#9cc4ee"); seen.inputs["Color"].default_value = hx4("#3f86d8")
    L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(lit.outputs[0], mx.inputs[1]); L.new(seen.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return o


# THE TIME OF DAY OUTDOORS (DRAFT 2026-11-28/29, not a rule until the user's yes; study: board/light_study/STUDY.md).
# What Rick's refs do and this copies: evening and night keep DAY brightness and change the COLOUR; the frame runs
# through a SPREAD of colours (user 2026-11-29: "never like single color"), the sky in 4 steps measured on the refs
# (evening blue -> violet -> pink -> peach; night navy -> royal blue -> lavender -> mauve); the sun stands behind the
# subject; shade is blue-violet, lit parts warm; night = moonlight + small warm lamps with pools and halos + low mist.
# COMPOSITION (user 2026-11-29): the sun / moon stays OUT of the frame unless the shot is about it (in_frame=True when
# the camera travels toward it or the hero is framed against it): in frame it pulls the eye off the heroes.
TIMES = dict(
    morning=dict(at=(1.25, 0.70), elev=(18, 26), sun=14.0, sun_c="#ffd2a4", soft=1.5,
                 top="#3f7ad0", mid="#8ab4e6", low="#d4c4e2", hor="#ffc8a4", glow="#ffe0b8", glow_k=4.0, glow_amt=0.3, seen_glow=0.35, air_fwd=0.3, disc="#fff6e0", disc_r=2.2,
                 fill=1.0, fill_c="#94b4ec", seen=1.3, cl="#fff2e6", belly="#b4a6d0", air_c="#f2d2c8", air=0.003, tint="#fff0e4", mist="#e8dcec", mist_d=0.01),
    evening=dict(at=(0.85, 0.75), elev=(14, 20), sun=24.0, sun_c="#ffb060", soft=1.5,
                 top="#4a5cb8", mid="#7f5aa6", low="#d07a8e", hor="#f4a072", glow="#ffc070", glow_k=4.0, glow_amt=0.35, disc="#fff2c8", disc_r=2.2,
                 fill=1.0, fill_c="#8c8cf4", seen=1.3, cl="#ffb894", belly="#7a5898", air_c="#f2a0a0", air=0.004, tint="#ffe8dc"),      # lighter (user: the characters always in the spotlight): the hour shows on them only a little
    night=dict(at=(0.80, 0.85), elev=(20, 55), sun=8.0, sun_c="#9eacff", soft=1.0,
               top="#0a1660", mid="#26338f", low="#5a5fae", hor="#9a7aa6", glow="#8c9ce8", glow_k=12.0, glow_amt=0.5, disc="#f4f2ff", disc_r=2.6,
               fill=1.0, fill_c="#8294ec", seen=1.3, cl="#6a76b4", belly="#2a3270", air_c="#9a86c4", air=0.002, tint="#e2e6ff",
               stars=True, lamp_c="#ffa24a", mist="#9ab4e8"),
)
# DAY keeps the film's own sun colour and painted sky (a new day sky came out greyer, 2026-11-29); what it adds is light
# that is NOT the same everywhere (user: "everything looks like same light and brightness"): cloud shadows over the
# field, the near ground in shade (dark near, lit subject, paler far: the refs' depth), the heroes kept in sun.
TIMES["day"] = dict(keep_light=True, cover=0.5, near=0.6, shade=0.5, near_y=0.42, blob=0.02, clear=(1.0, 1.8), sides=(0.55, 0.85), fill_k=1.05, sun_k=2.1,
                   sun_c="#ffe0b4", fill_c="#9cbcff", soft=4.0, grass_lit=0.6)      # r8 (user on r7: shade overpowering, weird glow = burnt dirt bloom, tone flat and same, hard shadows): light shade, warm sun vs blue sky, softer edges, grass in the real light      # day refs (cart 3, roller 47.7, rails 52.1): mid-tones ~0.5, lit ~0.73, even shade fairly light (r5 at 0.38 / 1.55 read too dark)      # fill_k / sun_k: the film's sky fill was so strong every shadow came out pale (gun shadow, cloud shade): less fill, more sun = deep shade, same lit parts
TIMES["day_side"] = dict(TIMES["day"], side=(1.45, 0.55), elev=(30, 40))      # + the sun turned to the side: a lit and a shaded face on every thing

# THE HEROES' SPOTLIGHT, every hour (user 2026-11-29: "the characters should always have the spot light"; refs: each
# person stands in a light pool of their own with a crisp floor shadow, look skill §1/§3): one soft-edged spot per
# person from above, on the lens's side, following the head; colour per hour.
SPOT = dict(morning=("#ffe6c8", 1700), evening=("#ffd0a0", 1700), night=("#ffd9a8", 1300))      # no pool by day (user: "no need of too much in the day time, its just for evening, morning or low light")
LIFT = dict(day=1.12, morning=1.15, evening=1.18, night=1.2)      # the people a bit brighter than the place at every hour (user: "character needs a bit more")


def outdoor_time(name, lamps=(), in_frame=False):
    """sets the outdoor light to one of TIMES. Run after the place, its sky and dress() (it replaces the world shader and
    turns the one Sun into the time's sun or moon). lamps = points of the night's warm lights (lanterns the story can
    have: on posts, by tents); each gets a small glowing body, a halo and a warm pool. in_frame: the sun / moon may show
    (only when the shot is about it); otherwise it is turned just outside the frame on its side."""
    t = TIMES[name]; sc = bpy.context.scene; cam = sc.camera
    sun = next((o for o in sc.objects if o.type == "LIGHT" and o.data.type == "SUN"), None)
    if sun is None or cam is None: return print("NOTE outdoor_time: no sun or camera in", sc.name)
    f0 = sc.frame_current; sc.frame_set((sc.frame_start + sc.frame_end) // 2)
    if t.get("keep_light"):
        to_sun = sun.matrix_world.to_3x3().col[2].normalized()          # a sun shines along -Z
        if t.get("side"):
            d = _lens_dir(sc, cam, *t["side"]); e = math.radians(sum(t["elev"]) / 2); h = Vector((d.x, d.y, 0)).normalized()
            to_sun = (h * math.cos(e) + Vector((0, 0, math.sin(e)))).normalized(); sun.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
        if t.get("fill_k"):
            for n in sc.world.node_tree.nodes:                           # the light the place gets from the sky (not what the lens sees)
                if n.type == "BACKGROUND" and any(l.to_node.type == "MIX_SHADER" and l.to_socket == l.to_node.inputs[1] for l in n.outputs[0].links):
                    n.inputs["Strength"].default_value *= t["fill_k"]
            sun.data.energy *= t["sun_k"]
        if t.get("sun_c"): sun.data.color = hx(t["sun_c"]); sun.data.angle = math.radians(t["soft"])
        if t.get("fill_c"):
            for n in sc.world.node_tree.nodes:
                if n.type == "BACKGROUND" and not n.inputs["Color"].links and any(l.to_node.type == "MIX_SHADER" and l.to_socket == l.to_node.inputs[1] for l in n.outputs[0].links):
                    n.inputs["Color"].default_value = hx4(t["fill_c"])      # the shade's colour: clearly sky blue against the warm sun
        if t.get("grass_lit"):
            for mt in bpy.data.materials:                                  # grass blades were self-lit: the same green in sun and shade
                fl = mt.node_tree.nodes.get("FLOOR") if mt.node_tree else None
                if fl and mt.name.split(".")[0] == "blade": fl.inputs[0].default_value = 1.0 - t["grass_lit"]
        _time_tint("#ffffff", LIFT["day"])
        _clear_sun(sc, cam, to_sun); _day_shade(sc, cam, to_sun, t["cover"], t["near"], t["shade"], t["near_y"], t["blob"], t["clear"], t["sides"])
        sc.frame_set(f0); return print("NOTE outdoor_time", name, "sun", round(math.degrees(math.asin(to_sun.z))), "deg (film light kept)")
    to_sun = _lens_dir(sc, cam, *t["at"])                                 # the spot of the frame (or just outside it) the sun / moon is behind
    e = min(max(math.asin(max(-1.0, min(1.0, to_sun.z))), math.radians(t["elev"][0])), math.radians(t["elev"][1]))
    h = Vector((to_sun.x, to_sun.y, 0)).normalized()
    turn = -1 if t["at"][0] >= 0.5 else 1                                 # turn away from the frame on the sun's own side
    for _ in range(40):
        to_sun = (h * math.cos(e) + Vector((0, 0, math.sin(e)))).normalized()
        if in_frame or not _seen(sc, cam, to_sun): break
        h = Matrix.Rotation(math.radians(4 * turn), 3, "Z") @ h
    sun.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler(); sun.data.energy = t["sun"]; sun.data.color = hx(t["sun_c"]); sun.data.angle = math.radians(t["soft"])
    t = dict(t, show_disc=in_frame)
    _time_sky(t, to_sun); _time_air(t["air_c"]); _time_tint(t["tint"], LIFT[name]); _clear_sun(sc, cam, to_sun); _hero_spots(sc, cam, *SPOT[name])
    heads = [o.matrix_world.translation.copy() for o in sc.objects if o.name.endswith(".head") and o.matrix_world.translation.length > 0.01]
    c = cam.matrix_world.translation.copy(); fw = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))); fw.z = 0; fw.normalize(); side = Vector((-fw.y, fw.x, 0))
    back = max(((p - c).dot(fw) for p in heads), default=6.0) + 3.0      # air starts behind the farthest person (never over the heroes)
    if t.get("air"): air(_box8(c, fw, side, back, back + 220, 120, 0, 40), t["air"], t["air_c"], forward=t.get("air_fwd", 0.55), voxels=64, soft=8.0)      # 0.75 flared white round a sun just outside the frame
    if t.get("mist"): air(_box8(c, fw, side, back, back + 60, 40, 0, 1.6), t.get("mist_d", 0.03), t["mist"], forward=0.4, voxels=64, soft=0.8)
    for i, p in enumerate(lamps): _lantern(f"lamp{i}", Vector(p), t["lamp_c"] if "lamp_c" in t else "#ffa24a")
    sc.frame_set(f0); print("NOTE outdoor_time", name, "sun", round(math.degrees(e)), "deg, lamps", len(lamps))


def _day_shade(sc, cam, to_sun, cover, near, shade, near_y=0.42, blob=0.06, clear=(1.3, 2.3), sides=(0.5, 0.75), H=30.0):      # H 150 m: the sun's 2.5 deg softness blurred 12 m of edge, every patch became one even grey
    """UNEVEN DAYLIGHT: a sheet high above the place that only throws shadow (the lens and the bounce light never see it).
    - cloud shadows: soft blobs (blob = noise scale: 0.06 = ~15 m) over about `cover` of the ground;
    - the near ground in shade: everything nearer the lens than the ground at frame height `near_y`, `near` strong;
    - the heroes in sun: `clear` metres (full sun, then soft) round every person and drawn prop (start, middle, end).
    First try (40 m blobs, near = lower quarter, 2-3.2 m rings) changed nothing visible in s11: too little landed in view.
    shade = the sun let through under a cloud (linear)."""
    dg = bpy.context.evaluated_depsgraph_get(); f0 = sc.frame_current
    c = cam.matrix_world.translation.copy(); fw = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))); fw.z = 0; fw.normalize()
    k = H / max(to_sun.z, 0.1); up = Vector((c.x, c.y, 0)) + to_sun * k; up.z = H      # the sheet's middle: over the lens's ground spot, toward the sun
    proj = lambda g: (Vector((g.x, g.y, 0)) + to_sun * k - up).to_2d()                 # a ground point -> sheet coordinates
    pts = []
    for f in (sc.frame_start, (sc.frame_start + sc.frame_end) // 2, sc.frame_end):
        sc.frame_set(f)
        pts += [o.matrix_world.translation.copy() for o in sc.objects if o.name.endswith(".head") and o.matrix_world.translation.length > 0.01]
        pts += [o.matrix_world.translation.copy() for o in sc.objects if o.name.startswith("drawn") and o.type == "MESH" and o.matrix_world.translation.length > 0.01]
    keep = []
    for p_ in pts:                                                       # one point a metre
        if all((p_.to_2d() - q.to_2d()).length > 1.0 for q in keep): keep.append(p_)
    sc.frame_set((sc.frame_start + sc.frame_end) // 2)
    hit, g, *_ = sc.ray_cast(dg, c, _lens_dir(sc, cam, 0.5, near_y))      # the ground at that height of the frame
    dcut = (g - c).dot(fw) if hit else 4.0
    sc.frame_set(f0)
    me = bpy.data.meshes.new("day_shade"); sz = 1500.0
    me.from_pydata([(-sz, -sz, 0), (sz, -sz, 0), (sz, sz, 0), (-sz, sz, 0)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new("day_shade", me); sc.collection.objects.link(o); o.location = up; NEW.append(o)
    for a in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter"): setattr(o, a, False)
    mt = bpy.data.materials.new("day_shade"); N, L = mt.node_tree.nodes, mt.node_tree.links
    for n in list(N): N.remove(n)
    def m(op, a, b=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def ramp(v, lo, hi):
        r = N.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs["From Min"].default_value = lo; r.inputs["From Max"].default_value = hi; L.new(v, r.inputs["Value"]); return r.outputs[0]
    Q = N.new("ShaderNodeTexCoord").outputs["Object"]
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = blob; nz.inputs["Detail"].default_value = 0.0      # clean big blobs: fine broken patches were smeared to one grey by the soft sun; L.new(Q, nz.inputs["Vector"])
    lo = 0.5 + (0.5 - cover) * 0.35; cloud = ramp(nz.outputs["Fac"], lo - 0.02, lo + 0.02)
    # COMPOSED SHADE (random clouds missed the field in view): the ground at the frame's sides lies under cloud, the
    # middle (the heroes and the field right behind them) in sun, its edge wavy. frac = 0 mid-frame, 1 at the frame edge
    sv_ = Vector((-fw.y, fw.x, 0)); D = up.to_2d() - to_sun.to_2d() * k - c.to_2d()
    tanh = abs((_lens_dir(sc, cam, 1.0, 0.5) - _lens_dir(sc, cam, 0.5, 0.5)).length) / max(_lens_dir(sc, cam, 0.5, 0.5).to_2d().length, 0.1)
    da = N.new("ShaderNodeVectorMath"); da.operation = "DOT_PRODUCT"; da.inputs[1].default_value = (fw.x, fw.y, 0.0); L.new(Q, da.inputs[0])
    dl = N.new("ShaderNodeVectorMath"); dl.operation = "DOT_PRODUCT"; dl.inputs[1].default_value = (sv_.x, sv_.y, 0.0); L.new(Q, dl.inputs[0])
    ahead = m("MAXIMUM", m("ADD", da.outputs["Value"], D.dot(fw.to_2d())), 1.0)
    frac = m("DIVIDE", m("ABSOLUTE", m("ADD", dl.outputs["Value"], D.dot(sv_.to_2d()))), m("MULTIPLY", ahead, tanh))
    wob = N.new("ShaderNodeTexNoise"); wob.inputs["Scale"].default_value = 0.08; wob.inputs["Detail"].default_value = 1.0; L.new(Q, wob.inputs["Vector"])
    side_m = ramp(m("ADD", frac, m("MULTIPLY", m("SUBTRACT", wob.outputs["Fac"], 0.5), 0.5)), *sides)
    cloud = m("MAXIMUM", side_m, m("MULTIPLY", cloud, ramp(ahead, 40.0, 60.0)))      # random patches only on the far land
    dv = N.new("ShaderNodeVectorMath"); dv.operation = "DOT_PRODUCT"; dv.inputs[1].default_value = (fw.x, fw.y, 0.0); L.new(Q, dv.inputs[0])
    off = (up.to_2d() - to_sun.to_2d() * k - c.to_2d()).dot(fw.to_2d())            # sheet point -> its ground point's distance ahead of the lens
    nearm = m("MULTIPLY", m("SUBTRACT", 1.0, ramp(m("ADD", dv.outputs["Value"], off), dcut - 1.5, dcut + 1.5)), near)
    shadow = m("MAXIMUM", cloud, nearm)
    dmin = None
    for p_ in keep:                                                      # distance to the nearest hero spot
        sv = N.new("ShaderNodeVectorMath"); sv.operation = "DISTANCE"; L.new(Q, sv.inputs[0]); q = proj(p_); sv.inputs[1].default_value = (q.x, q.y, 0.0)
        dmin = sv.outputs["Value"] if dmin is None else m("MINIMUM", dmin, sv.outputs["Value"])
    if dmin is not None: shadow = m("MULTIPLY", shadow, ramp(dmin, *clear))
    col = N.new("ShaderNodeMix"); col.data_type = "RGBA"; L.new(shadow, col.inputs["Factor"]); col.inputs["A"].default_value = (1, 1, 1, 1); col.inputs["B"].default_value = (shade, shade, shade, 1)  # linear: the sun let through
    tr = N.new("ShaderNodeBsdfTransparent"); L.new(col.outputs["Result"], tr.inputs["Color"]); L.new(tr.outputs[0], N.new("ShaderNodeOutputMaterial").inputs["Surface"])
    me.materials.append(mt); print("NOTE outdoor_time day shade: hero spots", len(keep), "near cut", round(dcut, 1), "m")


def _hero_spots(sc, cam, colour, watts, up=4.5, toward=1.0, cone=24.0):
    """one spot per person, nearly overhead (`up` m above the head, `toward` m to the lens's side), aimed at the head: a
    tight soft pool (~1.3 m) on the ground round the feet, following the head through the shot. The people's drawings
    ignore scene light (they keep their own colours), so the pool IS the spotlight; a wide low spot (r9a) only spilled
    light over the whole near ground."""
    cw = (cam.matrix_world.to_3x3() @ Vector((0, 0, 1))); cw.z = 0; cw = cw.normalized() if cw.length > 1e-3 else Vector((0, -1, 0))   # toward the lens
    heads = [o for o in sc.objects if o.name.endswith(".head") and o.matrix_world.translation.length > 0.01]
    for h in heads:
        d = bpy.data.lights.new("spot_" + h.name, "SPOT"); d.energy = watts; d.color = hx(colour); d.spot_size = math.radians(cone); d.spot_blend = 0.7; d.shadow_soft_size = 0.08
        o = bpy.data.objects.new("spot_" + h.name, d); sc.collection.objects.link(o); NEW.append(o)
        o.location = tuple(cw * toward + Vector((0, 0, up)))
        cl = o.constraints.new("COPY_LOCATION"); cl.target = h; cl.use_offset = True      # rides with the head, the offset kept
        tr = o.constraints.new("TRACK_TO"); tr.target = h; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    print("NOTE outdoor_time hero spots", len(heads), colour, watts)


def _seen(sc, cam, d, margin=0.3):
    """is the direction d (the sun) inside the frame at the shot's start, middle or end?"""
    from bpy_extras.object_utils import world_to_camera_view
    f0 = sc.frame_current; hit = False
    for f in (sc.frame_start, (sc.frame_start + sc.frame_end) // 2, sc.frame_end):
        sc.frame_set(f); v = world_to_camera_view(sc, cam, cam.matrix_world.translation + d * 1000.0)
        hit |= v.z > 0 and -margin < v.x < 1 + margin and -margin < v.y < 1 + margin
    sc.frame_set(f0); return hit


def _clear_sun(sc, cam, to_sun):
    """a low sun behind the subject lands behind the trees: a tree between the sun and what the lens sees in its lower
    half (the people, the prop, the ground they stand on) throws no shadow (barrel rule: no tree shade over the heroes).
    Trees that shade only the far land keep their long shadows."""
    dg = bpy.context.evaluated_depsgraph_get(); c = cam.matrix_world.translation; off = set()
    for i in range(9):
        for j in range(8):
            d = _lens_dir(sc, cam, 0.05 + i * 0.1125, 0.03 + j * 0.07)
            hit, p, nrm, _, o, _ = sc.ray_cast(dg, c, d)
            if not hit: continue
            for _k in range(3):                                         # through up to 3 things toward the sun
                hit2, p2, _, _, o2, _ = sc.ray_cast(dg, p + nrm * 0.02 + to_sun * 0.05, to_sun)
                if not hit2: break
                if any(k in o2.name.lower() for k in ("tree", "nat ", "nat_", "bush", "leaf", "canopy")): off.add(o2.name); p = p2; nrm = to_sun
                else: break
    for n in off: bpy.data.objects[n].visible_shadow = False
    print("NOTE outdoor_time trees without shadow on the subject", len(off))


def _box8(c, fw, side, d0, d1, w, z0, z1):
    """eight corners for air(): four at the near end, the matching four at the far end"""
    return [tuple(c + fw * d + side * s + Vector((0, 0, z - c.z))) for d in (d0, d1) for (s, z) in ((-w, z0), (w, z0), (-w, z1), (w, z1))]


def _lens_dir(sc, cam, x, y):
    """the world direction through the spot (x, y) of the frame (0..1, from the bottom left)"""
    fr = cam.data.view_frame(scene=sc)                                   # top-right, bottom-right, bottom-left, top-left (camera space)
    tr, br, bl, tl = fr; p = bl + (br - bl) * x + (tl - bl) * y
    return (cam.matrix_world.to_3x3() @ p).normalized()


def _time_sky(t, to_sun):
    """one painted sky: top -> middle -> horizon gradient, a glow round the sun / moon and its disc, cartoon clouds that
    take the glow, stars at night. Light rays see the same sky (without the disc) at `fill`: the shade gets the sky's
    violet from above and the warm horizon from the sun's side."""
    w = bpy.data.worlds.new("time"); bpy.context.scene.world = w; N, L = w.node_tree.nodes, w.node_tree.links
    for n in list(N): N.remove(n)
    def m(op, a, b=None, clamp=False):
        n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def mix(f, a, b, blend="MIX"):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = blend; L.new(f, x.inputs["Factor"]) if not isinstance(f, (int, float)) else None
        if isinstance(f, (int, float)): x.inputs["Factor"].default_value = f
        for k, v in (("A", a), ("B", b)):
            if isinstance(v, str): x.inputs[k].default_value = hx4(v)
            else: L.new(v, x.inputs[k])
        return x.outputs["Result"]
    tc = N.new("ShaderNodeTexCoord"); D = tc.outputs["Generated"]; sep = N.new("ShaderNodeSeparateXYZ"); L.new(D, sep.inputs[0]); z = sep.outputs["Z"]
    grad = N.new("ShaderNodeValToRGB"); el = grad.color_ramp.elements
    el[0].position, el[0].color = 0.0, hx4(t["hor"]); el[1].position, el[1].color = 1.0, hx4(t["top"])
    el.new(0.14).color = hx4(t["low"]); el.new(0.40).color = hx4(t["mid"])      # the refs' 4 steps, horizon -> top
    L.new(m("POWER", m("MAXIMUM", z, 0.0), 0.5), grad.inputs["Fac"])
    dv = N.new("ShaderNodeVectorMath"); dv.operation = "DOT_PRODUCT"; dv.inputs[1].default_value = to_sun; L.new(D, dv.inputs[0]); cs = dv.outputs["Value"]
    k = m("ADD", m("MAXIMUM", z, 0.0), 0.12)                              # clouds on a flat sky plane: direction / height
    cu = N.new("ShaderNodeCombineXYZ"); L.new(m("DIVIDE", sep.outputs["X"], k), cu.inputs["X"]); L.new(m("DIVIDE", sep.outputs["Y"], k), cu.inputs["Y"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.55; nz.inputs["Detail"].default_value = 5.0; nz.inputs["Roughness"].default_value = 0.55
    L.new(cu.outputs[0], nz.inputs["Vector"])
    cut = N.new("ShaderNodeMapRange"); cut.interpolation_type = "SMOOTHSTEP"; cut.inputs["From Min"].default_value = 0.57; cut.inputs["From Max"].default_value = 0.63
    L.new(nz.outputs["Fac"], cut.inputs["Value"])
    fade = N.new("ShaderNodeMapRange"); fade.inputs["From Min"].default_value = 0.03; fade.inputs["From Max"].default_value = 0.22; L.new(z, fade.inputs["Value"])
    belly = N.new("ShaderNodeMapRange"); belly.inputs["From Min"].default_value = 0.57; belly.inputs["From Max"].default_value = 0.72; L.new(nz.outputs["Fac"], belly.inputs["Value"])
    def paint(amt):
        """the sky's colour with the sun-side glow at `amt` (the scene's light and the lens may get different amounts)"""
        glow = m("MULTIPLY", m("POWER", m("MAXIMUM", cs, 0.0), t["glow_k"]), amt)     # a broad warm side of the sky toward the sun (a colour shift, not a hot spot)
        sky = mix(glow, grad.outputs["Color"], t["glow"])
        cloud_c = mix(m("MINIMUM", m("MULTIPLY", glow, 2.0), 1.0), mix(belly.outputs["Result"], t["belly"], t["cl"]), t["glow"])     # clouds near the sun catch its colour
        sky = mix(m("MULTIPLY", cut.outputs["Result"], fade.outputs["Result"]), sky, cloud_c)
        if t.get("stars"):
            vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 260.0; L.new(D, vo.inputs["Vector"])
            star = m("MULTIPLY", m("LESS_THAN", vo.outputs["Distance"], 0.05), m("MULTIPLY", m("GREATER_THAN", vo.outputs["Color"], 0.7), fade.outputs["Result"]))
            sky = mix(m("MULTIPLY", star, m("SUBTRACT", 1.0, cut.outputs["Result"])), sky, "#e8eeff")
        return sky
    lit_sky = paint(t["glow_amt"])                                        # the light the place gets: unchanged
    sky = paint(t["glow_amt"] * t.get("seen_glow", 1.0))                  # what the lens sees: the glow can be dimmed (user 2026-11-29: "dim that light but keep the source light the same")
    if t.get("show_disc"): sky = mix(m("GREATER_THAN", cs, math.cos(math.radians(t["disc_r"]))), sky, t["disc"])     # the disc only for the lens, only when the shot is about it
    lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMixShader"); out = N.new("ShaderNodeOutputWorld")
    lit = N.new("ShaderNodeBackground"); L.new(mix(0.85, lit_sky, t["fill_c"]), lit.inputs["Color"]); lit.inputs["Strength"].default_value = t["fill"]      # shade = a CLEAN blue-violet (refs' shadow hue 250-310); the raw sky made brown dirt maroon
    seen = N.new("ShaderNodeBackground"); L.new(sky, seen.inputs["Color"]); seen.inputs["Strength"].default_value = t["seen"]
    L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(lit.outputs[0], mx.inputs[1]); L.new(seen.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])


def _time_air(colour):
    """the far air takes the time's colour: distance haze in materials (a Mix whose factor comes from the lens distance)
    and the air volumes already in the place"""
    for mt in bpy.data.materials:
        if not mt.node_tree: continue
        for n in mt.node_tree.nodes:
            if n.type == "MIX" and n.data_type == "RGBA" and n.inputs[0].links:
                src = n.inputs[0].links[0].from_node
                if src.type == "MAP_RANGE" and src.inputs["Value"].links and src.inputs["Value"].links[0].from_node.type == "CAMERA" and not n.inputs[7].links:
                    n.inputs[7].default_value = hx4(colour)
            if mt.name.startswith("air") and n.type in ("VOLUME_SCATTER", "EMISSION"): n.inputs["Color"].default_value = hx4(colour)


def _time_tint(colour, lift=1.0):
    """the people and the drawn props show their own colours (FLOOR emission): the time tints that colour a little, like
    the refs' white heads going pink at sunset and blue at night"""
    for mt in bpy.data.materials:
        if not (mt.node_tree and mt.node_tree.nodes.get("FLOOR")): continue
        N, L = mt.node_tree.nodes, mt.node_tree.links
        for e in [n for n in N if n.type == "EMISSION"]:
            src = e.inputs["Color"].links[0].from_socket if e.inputs["Color"].links else None
            x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs["Factor"].default_value = 1.0; x.inputs["B"].default_value = tuple(v * lift for v in hx4(colour)[:3]) + (1.0,)
            if src: L.new(src, x.inputs["A"])
            else: x.inputs["A"].default_value = e.inputs["Color"].default_value[:]
            L.new(x.outputs["Result"], e.inputs["Color"])


def _lantern(name, p, colour):
    """a small warm lamp: a glowing body, a halo in the air round it and a warm pool on what is near"""
    lamp_light(name, p, 150, colour, radius=0.05)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=p, segments=16, ring_count=8); o = bpy.context.object; o.name = name + "_glow"; NEW.append(o)
    mt = bpy.data.materials.new(name + "_glow"); mt.use_nodes = True; N = mt.node_tree.nodes; N.clear()
    e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = hx4("#ffe2a8"); e.inputs["Strength"].default_value = 12.0
    mt.node_tree.links.new(e.outputs[0], N.new("ShaderNodeOutputMaterial").inputs["Surface"]); o.data.materials.append(mt); mt.cycles.emission_sampling = "NONE"
    if INK and o.name in INK.objects: INK.objects.unlink(o)
    a = air((tuple(p), 0.9), 0.02, colour, voxels=48, glow=5.0, soft=0.9, fall=3.0); a.visible_shadow = False


def air(shape, density, colour="#fff1dc", forward=0.55, voxels=128, glow=0.0, soft=0.3, fall=1.0):
    """AIR YOU CAN SEE, only where the light is. shape = two corners of a box, or eight corner points (four at one end,
    the matching four at the other): the slanted shaft a window throws to the floor. Inside it there is thin dust, so
    the sun stands in the room as a shaft; outside it the picture stays clean.
    Never one box of dust over the whole room: it lies over the picture as a grey veil (tried 2026-11-23, and the same
    on the street test). density: a shaft about 0.06; a haze over far land about 0.001.
    A LAMP'S HALO: shape = (flame, radius), soft = that radius, fall = 3, glow about 5, and the returned object's
    visible_shadow = False (with its shadow on, a dark square was drawn on the wall where the ball's box met it).
    It is a Blender VOLUME object filled from a hidden shape, not a mesh: the line drawing (Freestyle) takes every mesh
    for a solid wall, so a mesh box of air hid every line behind it."""
    me = bpy.data.meshes.new("air_shape"); bm = bmesh.new()
    if len(shape) == 2 and isinstance(shape[1], (int, float)):      # (centre, radius): a ball, the glow round a lamp. Give soft = the radius, so it fades from the flame out to nothing
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=shape[1]); bmesh.ops.translate(bm, verts=bm.verts[:], vec=Vector(shape[0]))
    else:
        if len(shape) == 2: lo, hi = shape; shape = [(x, y, z) for z in (lo[2], hi[2]) for y in (lo[1], hi[1]) for x in (lo[0], hi[0])]
        me.from_pydata([tuple(q) for q in shape], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()      # every face outward, or inside and outside are mixed up
    src = bpy.data.objects.new("air_shape", me); bpy.context.scene.collection.objects.link(src); src.hide_render = True; src.display_type = "WIRE"
    m = bpy.data.materials.new("air"); N, L = m.node_tree.nodes, m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); v = N.new("ShaderNodeVolumeScatter"); v.inputs["Color"].default_value = hx4(colour); v.inputs["Anisotropy"].default_value = forward
    info = N.new("ShaderNodeVolumeInfo")      # the shader must READ the volume's own density, or Cycles finds nothing to draw in a volume object
    dens = info.outputs["Density"]
    if fall != 1.0: pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = fall; L.new(dens, pw.inputs[0]); dens = pw.outputs[0]      # a glow: strong at the middle, a long faint tail
    def times(k): mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = k; L.new(dens, mm.inputs[0]); return mm.outputs[0]
    L.new(times(density), v.inputs["Density"])
    if glow:                                # the shaft's own soft light. Dust thick enough to show a shaft by the sun alone also eats the sun before it reaches the floor
        e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = hx4(colour); L.new(times(glow), e.inputs["Strength"])
        ad = N.new("ShaderNodeAddShader"); L.new(v.outputs[0], ad.inputs[0]); L.new(e.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs["Volume"])
    else: L.new(v.outputs[0], out.inputs["Volume"])
    vd = bpy.data.volumes.new("air"); o = bpy.data.objects.new("air", vd); bpy.context.scene.collection.objects.link(o); vd.materials.append(m)
    md = o.modifiers.new("fill", "MESH_TO_VOLUME"); md.object = src; md.density = 1.0; md.resolution_mode = "VOXEL_AMOUNT"; md.voxel_amount = voxels
    md.interior_band_width = soft           # the air thins out over this many metres at the shape's edge: a shaft with a soft edge, not a block
    NEW.extend((src, o)); return o


def motes(points, small=0.006, big=0.014, colour="#fff3d0", glow=2.5):
    """DUST MOTES: one tiny bright speck at each point (give the points where the sun really is: inside a shaft). One mesh
    for all of them; no shadow, no line."""
    # (air(): learned the hard way, 2026-11-23. A volume object shows NOTHING in Cycles unless its material reads the
    #  volume's own density (Volume Info); a hard 0 / 1 cut of that density shows the voxels as steps.)
    V, F = [], []
    for (x, y, z) in points:
        r = R(small, big); k = len(V)
        V += [(x + r, y, z), (x - r, y, z), (x, y + r, z), (x, y - r, z), (x, y, z + r), (x, y, z - r)]
        F += [(k + a, k + b, k + c) for a, b, c in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5))]
    me = bpy.data.meshes.new("motes"); me.from_pydata(V, [], F)
    o = obj("motes", me, painted("motes", colour, emit=glow, ao=1.0, var=0.0)); o.visible_shadow = False; return o


# ---- DRAWN PROPS: the things a person holds or works (board/BREAKDOWN.md section 6: measured on the references).
# A volume is a real 3D thing in two flat tones with a hard border, one pale streak, and a line that is part of the WORLD
# (a dark shell just outside it), so the line gets thinner with distance by itself. Name every part "drawn_...": it then
# gets no Freestyle line on top. HEAD = the width of a head here; a prop's line is 2 % of it (references: 1.5 to 3 %).
HEAD = 0.56
LINE = 0.02 * HEAD


def _dot(N, L, a, b):
    d = N.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"
    for i, v in enumerate((a, b)):
        if isinstance(v, (tuple, list)): d.inputs[i].default_value = v
        else: L.new(v, d.inputs[i])
    return d.outputs["Value"]


def _step(N, L, sock, edge, more=True):
    m = N.new("ShaderNodeMath"); m.operation = "GREATER_THAN" if more else "LESS_THAN"; L.new(sock, m.inputs[0]); m.inputs[1].default_value = edge; return m.outputs[0]


def _unit(v): k = sum(c * c for c in v) ** 0.5; return tuple(c / k for c in v)


def _streak(N, L, geo, to_light, tight):
    """a hard streak where the surface faces half way between the light and the lens: one straight stroke along a round thing"""
    h = N.new("ShaderNodeVectorMath"); h.operation = "ADD"; h.inputs[0].default_value = to_light; L.new(geo.outputs["Incoming"], h.inputs[1])
    fl = N.new("ShaderNodeVectorMath"); fl.operation = "MULTIPLY"; fl.inputs[1].default_value = (1, 1, 0); L.new(h.outputs[0], fl.inputs[0])      # flat on the ground plane: with the height in it the streak was a round dot  # lint:ok
    n = N.new("ShaderNodeVectorMath"); n.operation = "NORMALIZE"; L.new(fl.outputs[0], n.inputs[0])
    nf = N.new("ShaderNodeVectorMath"); nf.operation = "MULTIPLY"; nf.inputs[1].default_value = (1, 1, 0); L.new(geo.outputs["Normal"], nf.inputs[0])      # the surface's own lean is left out too: on a bell's flared side (20 degrees off upright) there was no streak at all  # lint:ok
    nn = N.new("ShaderNodeVectorMath"); nn.operation = "NORMALIZE"; L.new(nf.outputs[0], nn.inputs[0])
    up = N.new("ShaderNodeMath"); up.operation = "ABSOLUTE"; L.new(_dot(N, L, geo.outputs["Normal"], (0, 0, 1)), up.inputs[0])      # lint:ok
    both = N.new("ShaderNodeMath"); both.operation = "MULTIPLY"; L.new(_step(N, L, _dot(N, L, nn.outputs[0], n.outputs[0]), tight), both.inputs[0]); L.new(_step(N, L, up.outputs[0], 0.8, more=False), both.inputs[1])      # not on a flat top or bottom
    return both.outputs[0]


def toon(name, lit, shade, to_light=(0.82, -0.30, 0.49), streak=None, split=-0.15, tight=0.985, mid=None, split2=None, soft=0.1):
    """a flat-tone material: `lit` where the surface faces the light, `shade` where it does not (a hard border), and one
    pale streak (colour `streak`, or none). Like the people it shows its OWN colours whatever the room's light is (the
    same "FLOOR" switch as a person's card): lit by the room it got soft gradients and a slanted shadow across it.
    mid = a third tone between the two (from `split` up to `split2`). soft = how much each tone still turns toward
    the light inside itself: measured on the references one tone spreads 8 to 15 levels (piggy bank, mug, anvil,
    bell); dead flat (soft 0) reads as a sticker."""
    m = bpy.data.materials.new(name); nt = m.node_tree; N, L = nt.nodes, nt.links; m.cycles.emission_sampling = "NONE"      # it glows a little to show its own colours, but it is not one of the room's lamps: counted as a lamp it changed the grain of EVERY frame of the place it stood in (Bell test round 10)
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); geo = N.new("ShaderNodeNewGeometry"); to_light = _unit(to_light)
    nl = _dot(N, L, geo.outputs["Normal"], to_light)
    col = N.new("ShaderNodeMixRGB"); col.inputs[1].default_value = hx4(shade); col.inputs[2].default_value = hx4(mid or lit); L.new(_step(N, L, nl, split), col.inputs[0]); c = col.outputs[0]
    if mid:
        c3 = N.new("ShaderNodeMixRGB"); L.new(c, c3.inputs[1]); c3.inputs[2].default_value = hx4(lit); L.new(_step(N, L, nl, split + 0.45 if split2 is None else split2), c3.inputs[0]); c = c3.outputs[0]
    if soft:
        k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; L.new(nl, k.inputs[0]); k.inputs[1].default_value = soft; k.inputs[2].default_value = 1.0
        sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(c, sc.inputs[0]); L.new(k.outputs[0], sc.inputs["Scale"]); c = sc.outputs[0]
    if streak:
        c2 = N.new("ShaderNodeMixRGB"); L.new(c, c2.inputs[1]); c2.inputs[2].default_value = hx4(streak); L.new(_streak(N, L, geo, to_light, tight), c2.inputs[0]); c = c2.outputs[0]
    d = N.new("ShaderNodeBsdfDiffuse"); e = N.new("ShaderNodeEmission"); mx = N.new("ShaderNodeMixShader"); mx.name = "FLOOR"; mx.inputs[0].default_value = 1.0
    L.new(c, d.inputs["Color"]); L.new(c, e.inputs["Color"]); L.new(d.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m


MEADOW = dict(      # root, tip, patch-light, patch-deep (screen hex). Samurai refs K f960 / f1290: dark root, pale tip, patches
    green=("#2f5824", "#c9dd7c", "#9cc85a", "#4f8a34"),
    gold=("#6a4b1f", "#ecd283", "#d9b45e", "#9c7432"),
    dry=("#5d4a2a", "#d8c08a", "#c8ad74", "#8a7044"))


def meadow(pts, kind="green", tall=(0.16, 0.42), per=(9, 15), sway=0.035, name="blade"):
    """a field of drawn grass (user 2026-11-29 "better grass"; refs: Samurai K f900-1290, study_2026-11-29/samurai_new
    STUDY.md section 4): thin tapered blades that curve over, packed so no floor shows, mixed heights and directions, each
    dark at the root and pale at the tip, the field in lighter / deeper patches, and a slow sway. pts = [(x, y, size)]
    clump centres (the film chooses where: what its lenses see, not on dirt). One mesh, no ink, casts no shadow.
    The old tufts (one-colour triangles 6-15 cm, floor showing between) read as "sparse clumps on a flat green floor"."""
    rnd = random.Random(len(pts) * 7 + 3); V, F, H = [], [], []
    for (x, y, s_) in pts:
        for _ in range(rnd.randint(*per)):
            a = rnd.uniform(0, 2 * math.pi); h = rnd.uniform(*tall) * s_ * (0.55 + 0.45 * rnd.random()); w = rnd.uniform(0.006, 0.012) * s_ * 1.6
            lean = rnd.uniform(0.15, 0.7); ox, oy = x + rnd.gauss(0, 0.05) * s_, y + rnd.gauss(0, 0.05) * s_
            ca, sa = math.cos(a), math.sin(a); k = len(V); seg = 4
            for i in range(seg + 1):
                t = i / seg; ww = w * (1 - t) ** 0.8; bend = lean * h * t * t          # tapers to a point, curves over more toward the tip
                cx, cy, cz = ox + ca * bend, oy + sa * bend, h * t * (1 - 0.25 * lean * t)
                if i < seg: V += [(cx - sa * ww, cy + ca * ww, cz), (cx + sa * ww, cy - ca * ww, cz)]; H += [t, t]
                else: V.append((cx, cy, cz)); H.append(1.0)
            for i in range(seg - 1): b = k + 2 * i; F.append((b, b + 1, b + 3, b + 2))
            b = k + 2 * (seg - 1); F.append((b, b + 1, b + 2))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F)
    at = me.attributes.new("h", "FLOAT", "POINT"); at.data.foreach_set("value", H)
    root, tip, pl, pd = [hx4(c) for c in MEADOW[kind]]
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    ha = N.new("ShaderNodeAttribute"); ha.attribute_name = "h"
    tc, nz = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.09; nz.inputs["Detail"].default_value = 1.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    patch = N.new("ShaderNodeMixRGB"); patch.inputs[1].default_value = pd; patch.inputs[2].default_value = pl
    pr = N.new("ShaderNodeMapRange"); pr.inputs["From Min"].default_value = 0.38; pr.inputs["From Max"].default_value = 0.62
    L.new(nz.outputs["Fac"], pr.inputs["Value"]); L.new(pr.outputs[0], patch.inputs[0])            # where in the field: lighter or deeper patch
    up = N.new("ShaderNodeMixRGB"); up.inputs[1].default_value = root; L.new(patch.outputs[0], up.inputs[2])
    hp = N.new("ShaderNodeMath"); hp.operation = "POWER"; hp.inputs[1].default_value = 0.7; L.new(ha.outputs["Fac"], hp.inputs[0]); L.new(hp.outputs[0], up.inputs[0])
    top = N.new("ShaderNodeMixRGB"); L.new(up.outputs[0], top.inputs[1]); top.inputs[2].default_value = tip
    tt = N.new("ShaderNodeMapRange"); tt.inputs["From Min"].default_value = 0.7; L.new(ha.outputs["Fac"], tt.inputs["Value"]); L.new(tt.outputs[0], top.inputs[0])      # the last third goes pale
    c = top.outputs[0]
    d, e, mx, out = N.new("ShaderNodeBsdfDiffuse"), N.new("ShaderNodeEmission"), N.new("ShaderNodeMixShader"), N.new("ShaderNodeOutputMaterial")
    mx.name = "FLOOR"; mx.inputs[0].default_value = 1.0      # same switch as toon(): 1 = its own colours; outdoor_time("day") lets the sun / shade in
    L.new(c, d.inputs["Color"]); L.new(c, e.inputs["Color"]); L.new(d.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    me.materials.append(m); o = obj(name, me, m); o.visible_shadow = False
    if INK and o.name in INK.objects: INK.objects.unlink(o)
    if sway: _sway(o, sway)
    print("NOTE meadow", kind, "clumps", len(pts), "blades faces", len(F)); return o


def _sway(o, amp, speed=1.3):
    """the field moves (refs K f901-1002): each blade's top swings in a slow wave that runs across the field; roots stay."""
    ng = bpy.data.node_groups.new("sway", "GeometryNodeTree"); ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); N, L = ng.nodes, ng.links
    gi, go, sp = N.new("NodeGroupInput"), N.new("NodeGroupOutput"), N.new("GeometryNodeSetPosition")
    pos, t, h = N.new("GeometryNodeInputPosition"), N.new("GeometryNodeInputSceneTime"), N.new("GeometryNodeInputNamedAttribute")
    h.data_type = "FLOAT"; h.inputs["Name"].default_value = "h"
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(pos.outputs[0], sep.inputs[0])
    def m(op, a, b):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    wave = m("ADD", m("MULTIPLY", t.outputs["Seconds"], speed), m("ADD", m("MULTIPLY", sep.outputs["X"], 0.35), m("MULTIPLY", sep.outputs["Y"], 0.22)))
    k = m("MULTIPLY", m("MULTIPLY", h.outputs[0], h.outputs[0]), amp)
    off = N.new("ShaderNodeCombineXYZ"); L.new(m("MULTIPLY", m("SINE", wave, 0), k), off.inputs["X"]); L.new(m("MULTIPLY", m("SINE", m("MULTIPLY", wave, 0.8), 0), m("MULTIPLY", k, 0.6)), off.inputs["Y"])
    L.new(gi.outputs[0], sp.inputs["Geometry"]); L.new(off.outputs[0], sp.inputs["Offset"]); L.new(sp.outputs[0], go.inputs[0])
    o.modifiers.new("sway", "NODES").node_group = ng


def glass(name, tint="#e6f0f4", line="#8ea3b6", stroke="#ffffff", to_light=(0.82, -0.30, 0.49), edge=0.34, tight=0.996, glow=1.0, reach=(0.3, 0.86)):
    """drawn glass (the dome over the button, Button 40.6; the salt shakers, Mine 5.2): see-through with a faint tint, a
    PALE line where the surface turns away from the lens (a cool grey-blue: a near-white line vanished in front of a
    white head; the dome's own line measures `#5b4968`), and a white stroke. No bending of what is behind it: real
    glass showed as a grey cup. Build the thing as ONE skin with no wall thickness (an inner wall doubles every line). edge = how far in the line reaches (0.42 = about LINE on a thing 0.2 m wide). The line is
    drawn on upright walls only: a flat bottom or rim seen edge-on went wholly white (give a rim its own thin ring)."""
    m = bpy.data.materials.new(name); nt = m.node_tree; N, L = nt.nodes, nt.links; m.cycles.emission_sampling = "NONE"
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); geo = N.new("ShaderNodeNewGeometry"); to_light = _unit(to_light)
    face = N.new("ShaderNodeMath"); face.operation = "ABSOLUTE"; L.new(_dot(N, L, geo.outputs["Normal"], geo.outputs["Incoming"]), face.inputs[0])
    up = N.new("ShaderNodeMath"); up.operation = "ABSOLUTE"; L.new(_dot(N, L, geo.outputs["Normal"], (0, 0, 1)), up.inputs[0])      # lint:ok
    wall = N.new("ShaderNodeMath"); wall.operation = "MULTIPLY"; L.new(_step(N, L, face.outputs[0], edge, more=False), wall.inputs[0]); L.new(_step(N, L, up.outputs[0], 0.5, more=False), wall.inputs[1])
    front = N.new("ShaderNodeMath"); front.operation = "SUBTRACT"; front.inputs[0].default_value = 1.0; L.new(geo.outputs["Backfacing"], front.inputs[1])      # the streak on the near wall only: the far wall, seen from inside, drew a second one
    tc = N.new("ShaderNodeTexCoord"); zz = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], zz.inputs[0])      # the streak is a stroke with two ends (the dome's, Button 40.6), not a bar from top to bottom
    st = N.new("ShaderNodeMath"); st.operation = "MULTIPLY"; L.new(_streak(N, L, geo, to_light, tight), st.inputs[0]); L.new(front.outputs[0], st.inputs[1])
    for edge_, more in ((reach[0], True), (reach[1], False)):
        k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; L.new(st.outputs[0], k.inputs[0]); L.new(_step(N, L, zz.outputs["Z"], edge_, more=more), k.inputs[1]); st = k
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L.new(wall.outputs[0], mx.inputs[0]); L.new(st.outputs[0], mx.inputs[1])
    t = N.new("ShaderNodeBsdfTransparent"); t.inputs["Color"].default_value = hx4(tint); e = N.new("ShaderNodeEmission"); e.inputs["Strength"].default_value = glow
    lc = N.new("ShaderNodeMixRGB"); lc.inputs[1].default_value = hx4(line); lc.inputs[2].default_value = hx4(stroke); L.new(st.outputs[0], lc.inputs[0]); L.new(lc.outputs[0], e.inputs["Color"])
    mix = N.new("ShaderNodeMixShader"); mix.name = "FLOOR"; L.new(mx.outputs[0], mix.inputs[0]); L.new(t.outputs[0], mix.inputs[1]); L.new(e.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs["Surface"])
    return m


def crisp(objs, angle=35):
    """hard corners on a turned or smooth prop: where two faces meet at more than `angle` degrees the shading breaks.
    Without it a wall's shading leans toward its bottom and its rim: the flat tones split on a slant and the streak
    shrank to a dot. -> objs"""
    for o in objs: o.data.set_sharp_from_angle(angle=math.radians(angle))
    return objs


def shell(objs, colour, thick=LINE):
    """THE LINE ROUND A DRAWN PROP: a copy of each part pushed out by `thick` metres and turned inside out, in the line's
    colour; only its far side is drawn, so it shows as a rim round the part. It is real size in the world: near the
    lens it is bold, far away it is a hair (Freestyle's line stayed as thick far away as near: lamps went black).
    colour = a very dark shade of the part's own colour, never black. -> the shells (parent them with the parts)"""
    m = bpy.data.materials.new("drawn_line"); nt = m.node_tree; N, L = nt.nodes, nt.links; m.cycles.emission_sampling = "NONE"
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); geo = N.new("ShaderNodeNewGeometry"); t = N.new("ShaderNodeBsdfTransparent"); e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = hx4(colour)
    mix = N.new("ShaderNodeMixShader"); L.new(geo.outputs["Backfacing"], mix.inputs[0]); L.new(e.outputs[0], mix.inputs[1]); L.new(t.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs["Surface"])
    m2 = m.copy(); m2.cycles.emission_sampling = "NONE"; n2 = m2.node_tree; mx2 = next(n for n in n2.nodes if n.type == "MIX_SHADER"); a_, b_ = mx2.inputs[1].links[0].from_socket, mx2.inputs[2].links[0].from_socket
    n2.links.new(b_, mx2.inputs[1]); n2.links.new(a_, mx2.inputs[2])      # for a tube: the copy is a fatter tube, NOT turned inside out, so its far side is the back-facing one
    made = []
    for o in objs:
        if o.type == "CURVE":
            cu = o.data.copy(); cu.bevel_depth += thick; cu.materials.clear(); s = obj("drawn_line", cu, m2); s.location, s.rotation_euler, s.scale = o.location, o.rotation_euler, o.scale
            s.visible_shadow = s.visible_diffuse = s.visible_glossy = False; made.append(s); continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
        for v in bm.verts: v.co += v.normal * (thick / max(abs(o.scale[0]), 1e-6))
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); me = bpy.data.meshes.new("drawn_line"); bm.to_mesh(me); bm.free()
        s = obj("drawn_line", me, m); s.location, s.rotation_euler, s.scale = o.location, o.rotation_euler, o.scale
        s.visible_shadow = s.visible_diffuse = s.visible_glossy = False; made.append(s)
    return made


def ink(thick=0.7, colour="#3a2218"):
    """THE LINE ROUND THINGS (the animated look): in the references with drawn interiors (Mirror, Bell, Burglar, Window)
    every object and every plank edge carries a thin dark line, much thinner than a person's. Blender's own line
    drawing (Freestyle) draws it on the things gathered in INK: outlines, open edges and sharp folds. thick 1 = one
    pixel on a frame 480 high (it grows with the frame). The people keep their own drawn line and get none."""
    sc = bpy.context.scene; sc.render.use_freestyle = True; sc.render.line_thickness_mode = "RELATIVE"
    fs = bpy.context.view_layer.freestyle_settings; fs.crease_angle = math.radians(140)
    for ls in list(fs.linesets): fs.linesets.remove(ls)
    ls = fs.linesets.new("ink"); ls.select_silhouette = ls.select_border = ls.select_crease = True
    ls.select_by_collection = True; ls.collection = INK; ls.collection_negation = "INCLUSIVE"
    ls.linestyle.color = hx(colour); ls.linestyle.thickness = thick


INK_HEAVY = ("blade", "nat ")      # grass blades + nature-pack trees: no line of their own, tens of thousands of faces each


def fast_ink(sc=None):
    """THE INK WITHOUT THE WAIT (2026-11-28, cannon s10 on blender.farm: 330 s a frame, 1.6 s without lines). Freestyle runs
    on the CPU only and checks every edge against EVERY face in view, so grass blades and nature trees made it crawl while
    the GPU sat idle. The picture renders on its own layer with no Freestyle; the same ink lineset renders on a second layer
    ('ink_lines') that leaves those heavy no-line meshes out, as a Freestyle pass laid over the picture in the compositor.
    Same lines (99.98 % of pixels equal on s10; the only change: a line behind a tree may show through its leaves).
    Places with nothing heavy are left exactly as they are. Run after ink(); safe to run twice."""
    sc = sc or bpy.context.scene; main = sc.view_layers[0]; fs = main.freestyle_settings
    if not sc.render.use_freestyle or not fs.linesets or sc.view_layers.get("ink_lines"): return
    ink_ = {o.name for l in fs.linesets if l.select_by_collection and l.collection for o in l.collection.all_objects}
    heavy = [o for o in sc.objects if o.type == "MESH" and not o.hide_render and o.name not in ink_ and o.name.startswith(INK_HEAVY) and len(o.data.polygons) >= 3000]
    if not heavy: return
    col = bpy.data.collections.new("noink_heavy"); sc.collection.children.link(col)
    for o in heavy:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    lines = sc.view_layers.new("ink_lines"); lines.layer_collection.children[col.name].exclude = True; lfs = lines.freestyle_settings
    for k in ("mode", "crease_angle", "use_smoothness", "use_view_map_cache"): setattr(lfs, k, getattr(fs, k))
    lfs.use_culling = True; lfs.as_render_pass = True
    for l in list(lfs.linesets): lfs.linesets.remove(l)
    for src in fs.linesets:
        dst = lfs.linesets.new(src.name)
        for p in src.bl_rna.properties:
            if p.is_readonly or p.identifier in ("rna_type", "name"): continue
            try: setattr(dst, p.identifier, getattr(src, p.identifier))
            except (AttributeError, TypeError): pass
    main.use_freestyle = False; lines.use_freestyle = True
    lines.samples = 1; lines.material_override = bpy.data.materials.get("fastink_flat") or bpy.data.materials.new("fastink_flat")      # its picture is thrown away
    ng = sc.compositing_node_group
    assert ng is None or not len(ng.nodes), "fast_ink: the scene already has a compositor; lay the ink_lines Freestyle pass over it by hand"
    ng = bpy.data.node_groups.new("FastInk " + sc.name, "CompositorNodeTree"); ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    r1, r2 = ng.nodes.new("CompositorNodeRLayers"), ng.nodes.new("CompositorNodeRLayers"); r1.scene = r2.scene = sc; r1.layer = main.name; r2.layer = lines.name
    ov, out = ng.nodes.new("CompositorNodeAlphaOver"), ng.nodes.new("NodeGroupOutput")
    ng.links.new(r1.outputs["Image"], ov.inputs["Background"]); ng.links.new(r2.outputs["Freestyle"], ov.inputs["Foreground"]); ng.links.new(ov.outputs[0], out.inputs[0])
    sc.compositing_node_group = ng; sc.render.use_compositing = True
    try: sc.render.compositor_device = "GPU"
    except (AttributeError, TypeError): pass
    print("NOTE fast_ink", sc.name, len(heavy), "heavy meshes out of the line layer")


def _set_in(node, names, v):
    """a node value that is an input socket in Blender 5.x (a property before): set whichever name exists."""
    for k in names:
        if k in node.inputs: node.inputs[k].default_value = v; return
    raise KeyError(f"{node.bl_idname}: none of {names} in {[i.name for i in node.inputs]}")


def _flat_ink_material():
    """the ink pass's one material: glows R = 1 / distance to the lens, G = 1 on INK things (pass index 7). A colour
    is smoothed at edges by the render's pixel filter; the Depth and Object Index passes are not (one sample a pixel),
    and lines drawn from them came out as stair steps and dashes (user 2026-11-29: "jagged gpu ink lines")."""
    m = bpy.data.materials.get("gpuink_flat") or bpy.data.materials.new("gpuink_flat")
    m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear()
    cam, oi, comb = N.new("ShaderNodeCameraData"), N.new("ShaderNodeObjectInfo"), N.new("ShaderNodeCombineColor")
    inv = N.new("ShaderNodeMath"); inv.operation = "DIVIDE"; inv.inputs[0].default_value = 1.0
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; mx.inputs[1].default_value = 1e-3
    L.new(cam.outputs["View Distance"], mx.inputs[0]); L.new(mx.outputs[0], inv.inputs[1]); L.new(inv.outputs[0], comb.inputs["Red"])
    eq = N.new("ShaderNodeMath"); eq.operation = "COMPARE"; eq.inputs[1].default_value = 7.0; eq.inputs[2].default_value = 0.5
    L.new(oi.outputs["Object Index"], eq.inputs[0]); L.new(eq.outputs[0], comb.inputs["Green"])
    em, out = N.new("ShaderNodeEmission"), N.new("ShaderNodeOutputMaterial")
    L.new(comb.outputs[0], em.inputs["Color"]); L.new(em.outputs[0], out.inputs["Surface"])
    return m


def gpu_ink(sc=None, td=0.04, tn=1.8):
    """THE INK ON THE GPU (2026-11-28, the DEFAULT since the user approved it; WORLD_INK_GPU=0 = Freestyle): no Freestyle at all.
    A quick flat pass ('ink_passes': 16 samples, one flat glowing material = 1/distance + which things get ink, smoothed at
    the edges; no grass blades / nature trees) + its normal pass; the GPU compositor draws the ink where depth jumps (outlines: the NEARER side only, 1 px, like a
    silhouette) or the surface folds sharply (normal change ~40 deg = Freestyle's 140 deg crease), on INK things only
    (pass index 7, so never on people), hidden where the real picture has something nearer (trees, grass, smoke).
    td / tn = outline / fold thresholds (td 0.1 on the old hard depth; 0.04 on the smoothed one, s11 f40 2026-11-29). Run after ink()."""
    sc = sc or bpy.context.scene; main = sc.view_layers[0]; fs = main.freestyle_settings
    if not sc.render.use_freestyle or not fs.linesets or sc.view_layers.get("ink_passes"): return
    lset = fs.linesets[0]; inkc = lset.collection if lset.select_by_collection else None
    if inkc is None: return print("NOTE gpu_ink: no ink collection in", sc.name)
    colr = tuple(lset.linestyle.color)
    for o in sc.objects: o.pass_index = 0
    for o in inkc.all_objects: o.pass_index = 7
    def see_through(o):         # volumes (fire, smoke, haze) and transparent puffs (steam): solid in the flat pass = box/cloud outlines (user 2026-11-28)
        if any(c.hide_render for c in o.users_collection): return False      # moving it to noink_heavy would show a hidden thing
        for s in o.material_slots:
            nt = s.material and s.material.node_tree
            if nt and any(n.type == "BSDF_TRANSPARENT" or (n.type == "OUTPUT_MATERIAL" and n.inputs["Volume"].is_linked) for n in nt.nodes): return True
    for o in sc.objects:
        if o.type == "MESH" and see_through(o): o.pass_index = 0
    heavy = [o for o in sc.objects if o.type == "MESH" and ((o.name not in inkc.all_objects and o.name.startswith(INK_HEAVY)) or see_through(o))]
    col = bpy.data.collections.new("noink_heavy"); sc.collection.children.link(col)
    for o in heavy:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    sc.render.use_freestyle = False; main.use_freestyle = False; main.use_pass_z = True
    lp = sc.view_layers.new("ink_passes"); lp.layer_collection.children[col.name].exclude = True; lp.use_freestyle = False
    lp.use_pass_z = lp.use_pass_normal = True; lp.samples = 16; lp.cycles.use_denoising = False; lp.use_sky = False      # passes only: no denoise, no sky (black = far)
    main.cycles.use_pass_volume_direct = True      # where smoke / haze stands in front: no line behind it (volumes write no depth)
    lp.material_override = _flat_ink_material()
    ng = sc.compositing_node_group
    assert ng is None or not len(ng.nodes), "gpu_ink: the scene already has a compositor"
    ng = bpy.data.node_groups.new("GpuInk " + sc.name, "CompositorNodeTree"); ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N, L = ng.nodes, ng.links
    def math(op, a, b=None, clamp=False):
        m = N.new("ShaderNodeMath"); m.operation = op; m.use_clamp = clamp
        for k, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[k].default_value = v
            else: L.new(v, m.inputs[k])
        return m.outputs[0]
    def filt(kind, src):
        f = N.new("CompositorNodeFilter"); f.inputs["Type"].default_value = kind; L.new(src, f.inputs["Image"]); return f.outputs[0]
    rm, ri = N.new("CompositorNodeRLayers"), N.new("CompositorNodeRLayers"); rm.scene = ri.scene = sc; rm.layer = main.name; ri.layer = lp.name
    sepi = N.new("CompositorNodeSeparateColor"); L.new(ri.outputs["Image"], sepi.inputs["Image"])      # the flat material: R = 1 / distance, G = ink thing, both smoothed at the edges
    inv = sepi.outputs["Red"]
    lap = filt("Laplace", inv)
    rel = math("DIVIDE", math("MAXIMUM", lap, 0.0), math("MAXIMUM", inv, 1e-4))                   # nearer side of a depth jump
    dedge = math("DIVIDE", math("SUBTRACT", rel, td), td, clamp=True)
    sep = N.new("CompositorNodeSeparateColor"); L.new(filt("Sobel", ri.outputs["Normal"]), sep.inputs["Image"])
    ne = math("DIVIDE", math("ADD", math("ADD", sep.outputs["Red"], sep.outputs["Green"]), sep.outputs["Blue"]), 3.0)
    nedge = math("DIVIDE", math("SUBTRACT", ne, tn), tn, clamp=True)
    far = N.new("CompositorNodeDilateErode"); L.new(rm.outputs["Depth"], far.inputs[0]); _set_in(far, ("Size", "Distance"), 1)      # the farthest depth round each pixel: the raw depth speckled holes into every line edge (dashes)
    vis = math("GREATER_THAN", far.outputs[0], math("MULTIPLY", ri.outputs["Depth"], 0.98))    # nothing nearer in the real picture
    sv = N.new("CompositorNodeSeparateColor"); L.new(rm.outputs["Volume Direct"], sv.inputs["Image"])
    clear = math("SUBTRACT", 1.0, math("MULTIPLY", math("ADD", math("ADD", sv.outputs["Red"], sv.outputs["Green"]), sv.outputs["Blue"]), 1.0), clamp=True)
    line = math("MULTIPLY", math("MULTIPLY", math("MULTIPLY", math("MAXIMUM", dedge, nedge), sepi.outputs["Green"]), vis), clear, clamp=True)
    aa = N.new("CompositorNodeAntiAliasing"); L.new(line, aa.inputs["Image"]); line = aa.outputs["Image"]
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; L.new(line, mix.inputs["Factor"]); L.new(rm.outputs["Image"], mix.inputs[6])
    mix.inputs[7].default_value = (colr[0], colr[1], colr[2], 1.0)
    out = N.new("NodeGroupOutput"); L.new(mix.outputs[2], out.inputs[0])
    sc.compositing_node_group = ng; sc.render.use_compositing = True
    try: sc.render.compositor_device = "GPU"
    except (AttributeError, TypeError): pass
    print("NOTE gpu_ink", sc.name, "ink things", len(inkc.all_objects), "heavy out of the passes", len(heavy))


def stills(folder, tag, frames, scale=40, samples=64, exposure=-0.5):
    """small check frames of the built place through the shot's own camera (Cycles, Standard view: the street's settings).
    The people show their own drawn colours whatever the light (LOOK_RECORD rule 7). -> the files written"""
    sc = bpy.context.scene
    if os.environ.get("WORLD_ENGINE", "").upper() == "EEVEE":     # test switch (2026-11-25): EEVEE instead of Cycles, same look settings below
        for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try: sc.render.engine = eng; break
            except TypeError: pass
        ee = sc.eevee; ee.taa_render_samples = max(16, samples)
        for k, v in (("use_volumetric_shadows", True), ("volumetric_tile_size", "4"), ("use_shadows", True), ("use_raytracing", True)):
            try: setattr(ee, k, v)
            except (AttributeError, TypeError): pass
    else:
        sc.render.engine = "CYCLES"
    cy = sc.cycles; cy.samples = samples; cy.use_denoising = True; cy.denoising_use_gpu = True      # 2026-11-28: the denoiser ran on the CPU every frame
    cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.sample_clamp_indirect = 4.0; cy.volume_bounces = 1
    try:                                    # the graphics card, if Blender can use it (a fresh Blender forgets it: set every time)
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
        for dv in pr.devices: dv.use = dv.type == "OPTIX"
        if any(dv.use for dv in pr.devices): cy.device = "GPU"
    except Exception as e: print("no graphics card for Cycles:", e)
    vs = sc.view_settings; vs.view_transform = "Standard"; vs.look = "None"; vs.exposure = exposure
    if INK and os.environ.get("WORLD_INK", "1") != "0": ink(float(os.environ.get("WORLD_INK", "1")) * 0.45); gpu_ink() if os.environ.get("WORLD_INK_GPU", "1") != "0" else fast_ink()      # GPU ink = default (user approved 2026-11-28); WORLD_INK_GPU=0 = old Freestyle path      # thinner and browner than the people's line: at 0.6 and near-black the floor was a net of lines. fast_ink: grass + trees out of the CPU line work
    for m in bpy.data.materials:            # stage.actor(): the people's own colours are lifted against the view's exposure
        if m.node_tree and m.node_tree.nodes.get("FLOOR"):
            for e in m.node_tree.nodes:
                if e.type == "EMISSION": e.inputs["Strength"].default_value = 2 ** (-exposure)
    sc.render.resolution_percentage = scale; sc.render.image_settings.file_format = "PNG"; os.makedirs(folder, exist_ok=True); out = []
    if os.environ.get("WORLD_BORDER"):      # only a part of the frame, x0,y0,x1,y1 in pixels of the full 1080 x 1920 frame (y from the top): one prop at full size beside its reference crop, without a full-size frame
        x0, y0, x1, y1 = [float(v) for v in os.environ["WORLD_BORDER"].split(",")]; sc.render.use_border = sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = x0 / 1080, x1 / 1080, 1 - y1 / 1920, 1 - y0 / 1920; tag += "_part"
    for f in frames:
        sc.frame_set(f); sc.render.filepath = os.path.join(folder, f"{tag}_f{f:03d}.png"); bpy.ops.render.render(write_still=True); out.append(sc.render.filepath)
    return out
