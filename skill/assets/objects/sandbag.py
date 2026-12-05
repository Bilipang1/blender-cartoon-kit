"""OBJECT: SANDBAG + SANDBAG WALL, v2 FROM SCRATCH (user 2026-12-04: "make the sandbags from scratch with your knowledge").
v1 (shaped on the Pirate POWDER sack) is kept as sandbag/sandbag_v1_powdersack.py.

WHAT A REAL WW1 SANDBAG IS (the feature list this file builds):
  - hessian (jute) cloth, ~84 x 36 cm empty; filled 3/4 with earth it is ~50 x 25 x 13 cm and ~25 kg
  - a RECTANGULAR CUSHION, not a round sack: in a wall each bag is beaten flat with a shovel, so top and bottom are flat,
    the four sides bulge a little, and the four corners stick out as thin "ears"
  - the mouth is folded under (or choked with its sewn-in string); a stitched seam runs along one long side
  - coarse PLAIN weave (a square grid, never diamonds); pale tan when new, grey-brown when weathered; wrinkles run in
    from the corner ears; mud and damp darken it LOW and in the creases, the top stays the palest (sun, rain-washed)
  - in a wall: courses alternate stretchers (long side out) and headers (end out), each course stepped back (the wall
    leans in ~1 in 4), earth packed in the gaps (dark between bags), folded mouths turned inward
DRAWN LOOK (our house style, blender-cartoon-look 2d): 3 flat tones with hard borders turning a little inside (soft),
own colours (emission, pre-compensated for AgX), a dark-brown shell line ~1.2 % of the bag's length, the weave and
the stitches drawn faint, crease shading from the real wrinkled geometry."""
import math, os, random, sys
import bpy, bmesh
from mathutils import Vector

SK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects"), "..", ".."))
sys.path.insert(0, os.path.join(SK, "world"))
import parts as P
from cl_lib import hx4

SIZE = (0.50, 0.25, 0.13)                       # filled WW1 bag, metres
TONES = [  # (lit, mid, shade) hessian: new tan, weathered, grey-brown old
    ("#dcc697", "#b59c6c", "#7c6845"),
    ("#cdb689", "#a68e60", "#715e3e"),
    ("#c4b392", "#9d8c6c", "#6a5c45")]
MUD = "#4a3826"
LINE = "#3b2a19"
TO_LIGHT = (0.62, -0.45, 0.64)
AGX_SAT, AGX_GAIN = 1.15, 1.12                  # AgX MHC dulls self-lit colours: measured on the v1 sack (#f4d59a -> #c5b295)


def _dot(N, L, sock, v):
    """dot(sock, v) with plain Math nodes"""
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(sock, sp.inputs[0]); acc = None
    for ax, k in zip("XYZ", Vector(v).normalized()):
        m = N.new("ShaderNodeMath"); m.operation = "MULTIPLY_ADD"; L.new(sp.outputs[ax], m.inputs[0]); m.inputs[1].default_value = k
        if acc is None: m.inputs[2].default_value = 0.0
        else: L.new(acc, m.inputs[2])
        acc = m.outputs[0]
    return acc


def _math(N, L, op, a, b=None, c=None):
    m = N.new("ShaderNodeMath"); m.operation = op
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): m.inputs[i].default_value = x
        else: L.new(x, m.inputs[i])
    return m.outputs[0]


def hessian(name, lit, mid, shade, size=SIZE, seed=0, stencil=False):
    """3 hard tones + soft turn, plain-weave grid, stitched seam on one long top edge, mud low + in creases (AO), own colours"""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); N, L = m.node_tree.nodes, m.node_tree.links; m.cycles.emission_sampling = "NONE"
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); geo = N.new("ShaderNodeNewGeometry"); tc = N.new("ShaderNodeTexCoord")
    nl = _dot(N, L, geo.outputs["Normal"], TO_LIGHT)
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"; er = ramp.color_ramp.elements
    er[0].position, er[0].color = 0.0, hx4(shade); er[1].position, er[1].color = 0.62, hx4(lit); er.new(0.34).color = hx4(mid)
    f = N.new("ShaderNodeMapRange"); f.inputs["From Min"].default_value = -0.5; f.inputs["From Max"].default_value = 1.0
    L.new(nl, f.inputs["Value"]); L.new(f.outputs["Result"], ramp.inputs["Fac"])
    k = _math(N, L, "MULTIPLY_ADD", nl, 0.12, 0.94)                                     # each tone still turns a little
    # plain weave: a faint square grid on the bag's own surface (object coords, ~9 mm threads)
    ob = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], ob.inputs[0])
    def threads(axis):
        return _math(N, L, "LESS_THAN", _math(N, L, "PINGPONG", ob.outputs[axis], 0.0045), 0.0007)
    grid = _math(N, L, "MAXIMUM", _math(N, L, "MAXIMUM", threads("X"), threads("Y")), threads("Z"))
    k = _math(N, L, "MULTIPLY", k, _math(N, L, "MULTIPLY_ADD", grid, -0.07, 1.0))
    # stitched seam: dashes along one long top edge (local y near +W/2, upper half)
    edge = _math(N, L, "GREATER_THAN", ob.outputs["Y"], size[1] * 0.40)
    upper = _math(N, L, "GREATER_THAN", ob.outputs["Z"], size[2] * 0.45)
    dash = _math(N, L, "LESS_THAN", _math(N, L, "PINGPONG", ob.outputs["X"], 0.012), 0.006)
    stitch = _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", edge, upper), dash)
    k = _math(N, L, "MULTIPLY", k, _math(N, L, "MULTIPLY_ADD", stitch, -0.3, 1.0))
    if stencil:   # the War Department mark (W broad-arrow D), faded black paint on the top face
        mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (0.5, 0.5, 0); mp.inputs["Scale"].default_value = (1 / (size[0] * 0.62), 1 / (size[0] * 0.31), 1)      # checked on a close crop: reads W-arrow-D the right way up
        L.new(tc.outputs["Object"], mp.inputs["Vector"]); ti = N.new("ShaderNodeTexImage"); ti.extension = "CLIP"
        ti.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects"), "sandbag", "stencil_wd.png"), check_existing=True)
        L.new(mp.outputs[0], ti.inputs["Vector"])
        top = _math(N, L, "GREATER_THAN", ob.outputs["Z"], size[2] * 0.7)
        k = _math(N, L, "MULTIPLY", k, _math(N, L, "MULTIPLY_ADD", _math(N, L, "MULTIPLY", ti.outputs["Alpha"], top), -0.62, 1.0))
        # and on the long side (local -y): in a wall that is the face the lens sees (user 2026-12-04: it only read from above)
        cx = N.new("ShaderNodeCombineXYZ"); L.new(ob.outputs["X"], cx.inputs["X"]); L.new(ob.outputs["Z"], cx.inputs["Y"])
        mp2 = N.new("ShaderNodeMapping"); mp2.inputs["Location"].default_value = (0.5, 0.5 - size[2] * 0.5 / (size[2] * 0.62), 0)
        mp2.inputs["Scale"].default_value = (1 / (size[0] * 0.66), 1 / (size[2] * 0.62), 1); L.new(cx.outputs[0], mp2.inputs["Vector"])
        ti2 = N.new("ShaderNodeTexImage"); ti2.extension = "CLIP"; ti2.image = ti.image; L.new(mp2.outputs[0], ti2.inputs["Vector"])
        side = _math(N, L, "LESS_THAN", ob.outputs["Y"], -size[1] * 0.3)
        k = _math(N, L, "MULTIPLY", k, _math(N, L, "MULTIPLY_ADD", _math(N, L, "MULTIPLY", ti2.outputs["Alpha"], side), -0.62, 1.0))
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(ramp.outputs["Color"], sc.inputs[0]); L.new(k, sc.inputs["Scale"]); col = sc.outputs[0]
    # mud: low on the bag (wet ground, earth packed between bags) and in the creases (ambient occlusion), patchy
    low = N.new("ShaderNodeMapRange"); low.interpolation_type = "SMOOTHSTEP"; low.inputs["From Min"].default_value = size[2] * 0.6
    low.inputs["From Max"].default_value = size[2] * 0.05; L.new(ob.outputs["Z"], low.inputs["Value"])
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.05; ao.samples = 8
    crease = _math(N, L, "SUBTRACT", 1.0, ao.outputs["AO"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0 + seed % 5; nz.inputs["Detail"].default_value = 3.0; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    patch = N.new("ShaderNodeMapRange"); patch.inputs["From Min"].default_value = 0.36; patch.inputs["From Max"].default_value = 0.52; L.new(nz.outputs["Fac"], patch.inputs["Value"])
    mud_f = _math(N, L, "MINIMUM", _math(N, L, "ADD", _math(N, L, "MULTIPLY", low.outputs["Result"], patch.outputs["Result"]), _math(N, L, "MULTIPLY", crease, 2.4)), 0.92)      # v2 mud barely read: stronger, higher
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mud_f, mx.inputs[0]); L.new(col, mx.inputs[6]); mx.inputs[7].default_value = hx4(MUD); col = mx.outputs[2]
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = AGX_SAT; L.new(col, hs.inputs["Color"])
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = AGX_GAIN; L.new(hs.outputs["Color"], em.inputs["Color"])
    dif = N.new("ShaderNodeBsdfDiffuse"); L.new(hs.outputs["Color"], dif.inputs["Color"])
    mix = N.new("ShaderNodeMixShader"); mix.name = "FLOOR"; mix.inputs[0].default_value = 1.0
    L.new(dif.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs["Surface"])
    return m


def bag_mesh(name, size=SIZE, seed=0, beaten=1.0, mouth=1):
    """the cushion, built in [-1, 1]^3 then sized: flat top/bottom (beaten 0..1), bulging sides, thin corner ears, a
    folded-under mouth at one end (mouth = +1 / -1 along x), wrinkles running in from the ears. origin = bottom middle."""
    rnd = random.Random(seed); lx, ly, lz = size
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=7, use_grid_fill=True)
    creases = [(c, rnd.uniform(0.25, 0.6), rnd.uniform(-0.25, 0.25)) for c in ((1, 1), (1, -1), (-1, 1), (-1, -1)) for _ in range(2)]
    for v in bm.verts:
        x, y, z = v.co
        ax, ay = abs(x), abs(y)
        ear = max(0.0, (ax - 0.62) / 0.38) * max(0.0, (ay - 0.55) / 0.45)              # 0 inside, 1 at a corner
        z *= 1.0 - 0.75 * ear ** 0.8                                                     # corners go thin
        x *= 1.0 + 0.06 * ear; y *= 1.0 + 0.08 * ear                                     # and poke out
        y *= 1.0 + 0.10 * (1 - ax ** 2) * (1 - z ** 2) * (1 - 0.5 * beaten)              # long sides bulge
        x *= 1.0 + 0.05 * (1 - ay ** 2) * (1 - z ** 2)                                   # ends bulge a little
        z *= 1.0 - 0.32 * ay ** 3                                                        # long edges round over
        if z > 0: z = z * (1.0 - 0.18 * beaten) + 0.32 * (1 - ax ** 2) * (1 - ay ** 2) * (1 - beaten)   # beaten flat on top; a loose bag stays plump (user: 'too flat')
        else: z *= 0.9                                                                   # flat where it sits
        if x * mouth > 0.78:                                                             # the mouth folded under: a step down
            t = (x * mouth - 0.78) / 0.22
            if z > 0: z -= 0.22 * t
            x -= mouth * 0.05 * t
        for (cx, cy), reach, bend in creases:                                            # wrinkles from the ears inward
            dx, dy = x - cx, y - cy
            along = -(dx * cx + dy * cy) / 1.41
            if 0 < along < reach and z > 0:
                off = abs(dx * cy - dy * cx) / 1.41 + bend * along * 0.3
                if abs(off) < 0.05: z -= 0.05 * (1 - abs(off) / 0.05) * (1 - along / reach)
        v.co = Vector((x * lx / 2, y * ly / 2, (z + 1.0) * lz / 2 * (0.98 + 0.35 * (1 - beaten))))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    return me


def bag(name, size=SIZE, tone=None, seed=0, beaten=1.0, mouth=1, line=True, stencil=False):
    """one sandbag object (+ its shell line as a child). origin = middle of its bottom."""
    rnd = random.Random(seed); tone = rnd.randrange(len(TONES)) if tone is None else tone
    o = bpy.data.objects.new(name, bag_mesh(name, size, seed, beaten, mouth)); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(hessian(f"sandbag2_t{tone}_{seed % 4}{'_wd' if stencil else ''}", *TONES[tone], size=size, seed=seed % 4, stencil=stencil))
    sd = o.modifiers.new("smooth", "SUBSURF"); sd.levels = sd.render_levels = 1
    if line:
        for s in P.shell([o], LINE, thick=size[0] * 0.012): s.parent = o
    return o


def wall(prefix, x0, x1, y, courses=5, z0=0.0, seed=1, size=SIZE, batter=0.25, earth=True, slump=1.0, torn=2, grass=True, marked=0.2):
    """a revetment from x0 to x1, its face at y (toward -y): courses alternate stretchers (long side out) and headers
    (end out), each course stepped back by batter x its height, mouths turned inward, earth packed behind and in the
    gaps. A wall that has stood a while (user 2026-12-04 "too neat"): the upper courses sag in the middle (slump), every
    bag sits a little tilted, `torn` bags are split and dented with their earth spilled down the face to a heap at the
    foot, grass grows along the top, `marked` share of bags carry the W-arrow-D stencil. -> list of objects"""
    rnd = random.Random(seed); out = []; z = z0; back = 0.0; lx, ly, lz = size; span = x1 - x0; tops = []
    for c in range(courses):
        header = c % 2 == 1; beaten = rnd.uniform(0.75, 1.0)
        pitch = (ly if header else lx) * 0.97; x = x0 + (pitch * 0.5 if c % 4 >= 2 else 0) + rnd.uniform(-0.03, 0.03)
        depth = lx if header else ly
        while x + pitch * 0.5 < x1:
            u = (x + pitch / 2 - x0) / span
            sag = slump * 0.045 * math.sin(math.pi * u) * (c / max(1, courses - 1)) ** 1.3       # higher courses sag more
            b = bag(f"{prefix}_{c}_{len(out)}", size, seed=rnd.randrange(99999), beaten=beaten, mouth=1, stencil=rnd.random() < marked)
            b.rotation_euler = (math.radians(rnd.uniform(-3, 3) * slump), math.radians(rnd.uniform(-4, 4) * slump), (math.pi / 2 if header else 0) + math.radians(rnd.uniform(-5, 5)))
            b.location = (x + pitch / 2, y + back + depth / 2 + rnd.uniform(-0.02, 0.02), z - sag + rnd.uniform(-0.008, 0.012))
            b.scale = (1, 1, rnd.uniform(0.9, 1.05)); out.append(b); x += pitch
            if c == courses - 1: tops.append(b)
        z += lz * 0.88; back += lz * batter
    face_bags = [o for o in out if o.location.z > z0 + lz]
    dark = bpy.data.materials.get("sandbag2_gash") or P.toon("sandbag2_gash", "#3a2a1a", "#22180e")
    spill = bpy.data.materials.get("sandbag2_spill") or P.toon("sandbag2_spill", "#9a7a52", "#5a4430", mid="#7a5e3e")      # lighter than the packed earth: fresh, dry soil
    dg = bpy.context.evaluated_depsgraph_get()
    for b in rnd.sample(face_bags, min(torn, len(face_bags))):        # torn bags: a split ON THE FACE, earth pouring out of it
        b.scale.z *= 0.85; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        fx = b.location.x + rnd.uniform(-0.05, 0.05); fz = b.location.z + lz * 0.2      # into the face (0.42 / 0.3 landed on the rounded top edge)
        hit, hp, hn, _, ho, _ = bpy.context.scene.ray_cast(dg, Vector((fx, y - 2.0, fz)), Vector((0, 1, 0)))   # the bag's real face
        if not hit or (ho != b and ho.parent != b): continue      # the outline shell (a child) is hit first
        fy = hp.y - 0.004
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1.0, location=(fx, fy, fz))
        g = bpy.context.active_object; g.name = b.name + "_split"; g.scale = (0.08, 0.008, 0.022); g.data.materials.append(dark)
        g.rotation_euler = (hn.to_track_quat("-Y", "Z").to_euler()); g.rotation_euler.rotate_axis("Y", math.radians(rnd.uniform(-12, 12)))   # lies IN the face
        for sgn in (-1, 1):                                               # two frayed hessian flaps peeled back at the lips
            bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.03, depth=0.002, location=(fx + sgn * 0.045, fy - 0.004, fz + sgn * 0.018), rotation=(math.pi / 2, 0, 0))
            fl = bpy.context.active_object; fl.name = b.name + "_flap"; fl.scale = (1.6, 1, 1); fl.rotation_euler.y = math.radians(30 * sgn); fl.data.materials.append(b.data.materials[0])
            for l in P.shell([fl], LINE, thick=0.003): out.append(l)
            out.append(fl)
        # the spill, as earth behaves (a stream read as a rope, beads as a chain): it BULGES out of the split, lands in
        # small piles on the ledges of the bags below, and heaps at the foot
        spill2 = bpy.data.materials.get("sandbag2_spill_dk") or P.toon("sandbag2_spill_dk", "#8a6c48", "#6a5236", soft=0.25)
        clodm = bpy.data.materials.get("sandbag2_clod") or P.toon("sandbag2_clod", "#9a7a52", "#7a5e40", soft=0.25)      # clods: low-contrast soil (hard dark bands read as rocks)
        def clod(at, r, tag):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=at)
            d_ = bpy.context.active_object; d_.name = b.name + tag; d_.scale = (rnd.uniform(0.9, 1.3), rnd.uniform(0.8, 1.1), rnd.uniform(0.6, 0.9))
            for v in d_.data.vertices: v.co *= 1 + 0.22 * math.sin(13 * v.co.x + 9 * v.co.y + 7 * v.co.z + rnd.random() * 6)
            for f in d_.data.polygons: f.use_smooth = True                 # flat-shaded facets read as dark patches
            d_.data.materials.append(rnd.choice((clodm, spill2))); out.append(d_); return d_
        def lump(at, r, sx=1.0, sz=0.6, tag="_dirt"):                     # a pile = a cluster of clods, never one smooth oval (read as a coin)
            first = None
            for i in range(rnd.randint(4, 6)):
                a_ = rnd.uniform(0, 6.28); d_ = r * rnd.uniform(0.0, 0.9)
                c = clod((at[0] + math.cos(a_) * d_ * sx, at[1] + math.sin(a_) * d_ * 0.6, at[2] + r * 0.35 * (1 - d_ / r)), r * rnd.uniform(0.35, 0.6), tag)
                first = first or c
            return first
        piles = [lump((fx, fy - 0.01, fz - 0.005), 0.035, 1.4, 0.8, "_bulge")]
        px, py, pz = fx, fy - 0.03, fz - 0.03
        for _ in range(4):                                                # fall straight down in front of the face; pile on each ledge
            o_ = Vector((px, py, pz))
            for _k in range(12):                                          # pass through outline shells (inside-out: their normal points down)
                ok, hp2, hn2, _, ho2, _ = bpy.context.scene.ray_cast(dg, o_, Vector((0, 0, -1)))
                if ok and (ho2.name.startswith("drawn_line") or ho2.name.endswith(("_bulge", "_ledge", "_split", "_flap"))): o_ = hp2 - Vector((0, 0, 0.002)); continue   # only bag tops count
                break
            if not ok or hp2.z < z0 + 0.03 or hn2.z < 0.4: break
            piles.append(lump((px + rnd.uniform(-0.02, 0.02), hp2.y, hp2.z + 0.004), rnd.uniform(0.03, 0.045), 1.5, 0.45, "_ledge"))
            pz = hp2.z - 0.02; py = hp2.y - 0.06                          # tumble off the ledge's front edge
        pour = piles[0]
        for i in range(5):                                                # a few crumbs bounced off to the sides
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd.uniform(0.008, 0.015), location=(fx + rnd.uniform(-0.12, 0.12), fy - rnd.uniform(0.05, 0.25), z0 + 0.008))
            cr = bpy.context.active_object; cr.name = b.name + "_crumb"; cr.data.materials.append(spill); out.append(cr)
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.15, radius2=0.05, depth=0.09, location=(fx, fy - 0.13, z0 + 0.04))
        heap = bpy.context.active_object; heap.name = b.name + "_spill"; heap.scale = (1.25, 0.85, 1.0)
        sm_ = heap.modifiers.new("round", "SUBSURF"); sm_.levels = sm_.render_levels = 2      # a soft mound (16 sides read as a faceted rock)
        for v in heap.data.vertices: v.co.xy *= 1 + 0.12 * math.sin(5 * math.atan2(v.co.y, v.co.x))
        for f in heap.data.polygons: f.use_smooth = True
        heap.data.materials.append(spill)
        for i in range(9):                                                 # clods on the mound and rolled off it
            a_ = rnd.uniform(0, 6.28); d_ = rnd.uniform(0.02, 0.24); hz = max(0.0, 0.1 * (1 - d_ / 0.2))
            piles.append(clod((fx + math.cos(a_) * d_ * 1.2, fy - 0.14 + math.sin(a_) * d_ * 0.8, z0 + hz + 0.01), rnd.uniform(0.018, 0.035), "_heapclod"))
        for l in P.shell([g, heap], "#2a1e12", thick=0.004): out.append(l)
        # clods carry no outline: at their size every ring read as a hole or a rock
        out += [g, heap]
    if earth:                                                            # earth packed in the gaps + behind: dark between the bags
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        e = bpy.context.active_object; e.name = prefix + "_earth"
        hgt = z - z0 - lz * 0.55                                       # stops under the top course's crown (it showed as a dark band above the wall)
        e.scale = (x1 - x0 - 0.3, lx * 0.9, hgt); e.location = ((x0 + x1) / 2,      # inset: it poked out past the end bags
         y + back * 0.5 + lx * 0.5, z0 + hgt / 2 - 0.01)
        e.rotation_euler.x = -math.atan(batter * 0.8)
        em = bpy.data.materials.get("sandbag2_earth") or P.toon("sandbag2_earth", "#6a5238", "#46351f", mid="#57432c"); e.data.materials.append(em); out.append(e)      # packed soil, not a void (#4a3a28 read as empty gaps)
    if grass and hasattr(P, "meadow"):                                   # grass along the top, thickest at the back edge
        pts = [(rnd.uniform(x0, x1), y + back + rnd.uniform(0.05, lx * 0.8), rnd.uniform(0.5, 0.9)) for _ in range(int(span * 26))]
        g = P.meadow(pts, kind="green", tall=(0.08, 0.22)); g.location.z = z - lz * 0.2; out.append(g)
    return out


VIEWS = [  # (name, camera, aim, lens)
    ("close", (0.42, -0.62, 0.36), (0.0, 0.0, 0.07), 40),
    ("wall", (2.2, -2.6, 1.1), (0.2, 1.0, 0.4), 30),
    ("wall_front", (0.3, -1.9, 0.55), (0.3, 1.0, 0.45), 32)]
TORN_VIEW = True      # show.py also frames each torn bag


def demo():
    """for show.py: one bag alone in front, a 5-course revetment behind"""
    b = bag("sandbag_demo", tone=0, seed=7, beaten=0.0, mouth=1, stencil=True); b.rotation_euler.z = math.radians(-20)
    return [b] + wall("sbw", -1.4, 2.0, 0.8, courses=5, seed=5)
