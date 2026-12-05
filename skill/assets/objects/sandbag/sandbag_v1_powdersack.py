"""OBJECT: SANDBAG + SANDBAG WALL (resource pack, object-first; user 2026-12-04).

REFERENCE: no sandbag in the 31 reference videos. Nearest = the POWDER sack, "Levels of Pirate Cannonballs" 27.2-29.6 s
(frames + zoom in objects/sandbag/ref/). Measured there:
  - body: ONE soft gradient across the volume (not hard bands): lit #f4d59a, mid #d6a55c, shade #9a6f31, the shade on
    the side away from the light, a wide smooth turn between them
  - weave: a faint diamond crosshatch over the whole cloth, cell ~4 % of the sack's width, a few % darker
  - neck: pinched, tied with a twisted cord ring (darker ochre dashes), a scalloped cloth tuft above the tie
  - line: thin, dark brown (#4a2e16 family), never black; ~1.5-2 % of the sack's width
  - a printed word on it (POWDER); a sandbag gets none (WW1 hessian bags were plain), a story bag may (`word`)
FEATURE LIST FOR OUR SANDBAG (real WW1 bag: hessian, ~0.6 x 0.3 m flat, filled ~0.15 m):
  - shape: a filled pillow, flat on the bottom where it sits, fuller in the middle, ONE end pinched and tied (cord ring
    + a short tuft folded over), the other end sewn square (a seam line); never a bevelled box (v2-v5: "white bricks")
  - surface: the sack's soft 3-tone gradient from the scene's light side + the diamond weave; khaki-hessian tones,
    3 tone sets so neighbours in a wall differ (cloth from different batches)
  - wear (where and why): darker damp/earth band along the bottom (it sits on wet ground and earth fills the gaps),
    a lighter sun-bleached top on the top row
  - line: a dark-brown shell, 1.5 % of the bag's length
  - in a wall: stretcher bond, each bag squashed by the ones above (lower rows flatter), turned a few degrees, ties
    alternating to the outside, rows set back a little as they rise (a real revetment leans in)."""
import math, os, random, sys
import bpy, bmesh
from mathutils import Vector

SK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects"), "..", ".."))
sys.path.insert(0, os.path.join(SK, "world"))
import parts as P
from cl_lib import hx4

TONES = [  # (lit, mid, shade): the ref sack's own three (Pirate 29.0) and two batches either side of it
    ("#f4d59a", "#d6a55c", "#9a6f31"),
    ("#ecc98a", "#c9944e", "#8c612b"),
    ("#f6dca8", "#dcb06a", "#a37938")]
LINE = "#4a2e16"
TO_LIGHT = (0.85, -0.3, 0.42)      # from the side: tops go mid, the light side lit, the far side shade (v2 lit every top face = one flat tone)


AGX_SAT, AGX_GAIN = 1.2, 1.15      # AgX Medium High Contrast turned the ref's lit #f4d59a into #c5b295 (dull, grey): pre-compensate


def cloth_mat(name, lit, mid, shade, to_light=TO_LIGHT, weave=0.02, cell=0.022):
    """the ref sack's look: one SOFT gradient (lit -> mid -> shade by how the surface faces the light, smooth turns) shown
    as its own colours (emission, like the people and the drawn props), times a faint diamond weave, darker low down."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt = m.node_tree; N, L = nt.nodes, nt.links; m.cycles.emission_sampling = "NONE"
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); geo = N.new("ShaderNodeNewGeometry")
    # dot(normal, light) from plain Math nodes: a VectorMath DOT output made in a fresh tree was not linkable yet (dropped silently)
    lv = Vector(to_light).normalized(); ns = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], ns.inputs[0])
    acc = None
    for ax, k in zip("XYZ", lv):
        m_ = N.new("ShaderNodeMath"); m_.operation = "MULTIPLY_ADD"; L.new(ns.outputs[ax], m_.inputs[0]); m_.inputs[1].default_value = k
        if acc is None: m_.inputs[2].default_value = 0.0
        else: L.new(acc, m_.inputs[2])
        acc = m_.outputs[0]
    fac = N.new("ShaderNodeMapRange"); fac.inputs[1].default_value = -0.25; fac.inputs[2].default_value = 0.95
    L.new(acc, fac.inputs["Value"])      # (v1 -0.6..0.9 lit nearly every top face; v2-v4 this link sat behind a comment: one flat tone)
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "EASE"; er = ramp.color_ramp.elements
    er[0].position, er[0].color = 0.0, hx4(shade); er[1].position, er[1].color = 1.0, hx4(lit); e = er.new(0.5); e.color = hx4(mid)
    L.new(fac.outputs[0], ramp.inputs[0]); col = ramp.outputs[0]
    # diamond weave: thin lines where frac((u + v) / cell) or frac((u - v) / cell) is near 0, on object coords
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    def line(sign):
        a = N.new("ShaderNodeMath"); a.operation = "ADD" if sign > 0 else "SUBTRACT"; L.new(sp.outputs["X"], a.inputs[0]); L.new(sp.outputs["Z"], a.inputs[1])
        b = N.new("ShaderNodeMath"); b.operation = "ADD"; L.new(a.outputs[0], b.inputs[0]); L.new(sp.outputs["Y"], b.inputs[1])
        c = N.new("ShaderNodeMath"); c.operation = "PINGPONG"; c.inputs[1].default_value = cell / 2; L.new(b.outputs[0], c.inputs[0])
        s = N.new("ShaderNodeMath"); s.operation = "LESS_THAN"; s.inputs[1].default_value = cell * 0.09; L.new(c.outputs[0], s.inputs[0]); return s.outputs[0]
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L.new(line(1), mx.inputs[0]); L.new(line(-1), mx.inputs[1])
    wv = N.new("ShaderNodeMapRange"); wv.inputs[3].default_value = 1.0; wv.inputs[4].default_value = 1.0 - weave * 4; L.new(mx.outputs[0], wv.inputs[0])
    # damp, earthy bottom: darker below z_local -0.03 (bags sit on wet ground)
    low = N.new("ShaderNodeMapRange"); low.interpolation_type = "SMOOTHSTEP"; low.inputs[1].default_value = -0.07; low.inputs[2].default_value = 0.0
    low.inputs[3].default_value = 0.72; low.inputs[4].default_value = 1.0; L.new(sp.outputs["Z"], low.inputs[0])
    k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; L.new(wv.outputs[0], k.inputs[0]); L.new(low.outputs[0], k.inputs[1])
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(col, sc.inputs[0]); L.new(k.outputs[0], sc.inputs["Scale"])
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = AGX_SAT; L.new(sc.outputs[0], hs.inputs["Color"])
    dif = N.new("ShaderNodeBsdfDiffuse"); em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = AGX_GAIN
    mix = N.new("ShaderNodeMixShader"); mix.name = "FLOOR"; mix.inputs[0].default_value = 1.0
    L.new(hs.outputs[0], dif.inputs["Color"]); L.new(hs.outputs[0], em.inputs["Color"]); L.new(dif.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs["Surface"])
    return m


def _cord_mat():
    m = bpy.data.materials.get("sandbag_cord")
    if m: return m
    m = P.toon("sandbag_cord", "#c99550", "#7a5226", mid="#a5753a"); m.name = "sandbag_cord"
    # twisted cord: dark dashes round the ring (the ref's darker ochre dashes)
    nt = m.node_tree; N, L = nt.nodes, nt.links; out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_node
    return m


def bag(name, size=(0.56, 0.32, 0.2), tone=0, seed=0, squash=1.0, tie=1):
    """one sandbag: a filled pillow, flat bottom, ONE end pinched and tied (cord ring + tuft), the other sewn square.
    origin = the middle of its bottom. tie = +1 / -1: which end (along x) is tied."""
    rnd = random.Random(seed); lx, ly, lz = size; lz *= squash
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=14, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        x = math.copysign(abs(x) ** 0.55, x); y = math.copysign(abs(y) ** 0.7, y)            # a pillow: squarer in plan than a sphere
        z = z * (0.55 + 0.45 * (1 - abs(x) ** 4))                                               # thinner towards both ends
        if z < 0: z *= 0.55                                                                     # flat where it sits
        pinch = max(0.0, x * tie - 0.55) / 0.45                                                 # the tied end gathers to the neck
        y *= 1 - 0.75 * pinch ** 1.5; z *= 1 - 0.6 * pinch ** 1.5
        x *= 1 + rnd.uniform(-0.03, 0.03); y *= 1 + 0.04 * math.sin(3 * x + seed)
        v.co = Vector((x * lx / 2, y * ly / 2, z * lz * 0.62 + lz * 0.34))                    # v1 (z * lz / 2) came out 0.1 m: loaves, not stuffed sacks
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    for f in me.polygons: f.use_smooth = True
    me.materials.append(cloth_mat(f"sandbag_cloth{tone}", *TONES[tone % len(TONES)]))
    # the tie: a cord ring round the neck + a short folded tuft past it; joined into the bag (one object, one line)
    nx = tie * lx / 2 * 0.86; nz = lz * 0.3
    bpy.ops.mesh.primitive_torus_add(major_radius=ly * 0.11, minor_radius=0.011, major_segments=20, minor_segments=6, location=(nx, 0, nz), rotation=(0, math.pi / 2, 0))
    cord = bpy.context.active_object; cord.data.materials.append(_cord_mat())
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=ly * 0.16, radius2=ly * 0.05, depth=lx * 0.1, location=(nx + tie * lx * 0.06, 0, nz + 0.01), rotation=(0, tie * math.pi / 2, 0))
    tuft = bpy.context.active_object; tuft.scale = (1, 0.55, 1); tuft.data.materials.append(me.materials[0])
    for f in tuft.data.polygons: f.use_smooth = True
    bpy.ops.object.select_all(action="DESELECT")
    for x_ in (cord, tuft, o): x_.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True); bpy.ops.object.join()
    for s_ in P.shell([o], LINE, thick=0.006): s_.parent = o
    return o


def wall(prefix, x0, x1, y, rows=4, z0=0.0, seed=1, size=(0.56, 0.32, 0.2)):
    """a sandbag wall from x0 to x1 at y: stretcher bond, lower rows flatter (the weight above), each bag turned a few
    degrees, ties alternating, each row set back 3 cm (a revetment leans in). -> the bags"""
    rnd = random.Random(seed); out = []; z = z0
    for r in range(rows):
        sq = 1.0 - 0.07 * (rows - 1 - r); x = x0 + (r % 2) * size[0] * 0.5 + rnd.uniform(-0.04, 0.04)
        while x + size[0] * 0.4 < x1:
            b = bag(f"{prefix}_{r}_{len(out)}", size, tone=rnd.randrange(3), seed=rnd.randrange(9999), squash=sq * rnd.uniform(0.92, 1.05), tie=rnd.choice((1, -1)))
            b.location = (x + size[0] / 2, y + r * 0.03 + rnd.uniform(-0.02, 0.02), z); b.rotation_euler.z = math.radians(rnd.uniform(-5, 5))
            out.append(b); x += size[0] * rnd.uniform(0.94, 1.0)
        z += size[2] * sq * 0.86
    return out


VIEWS = [  # (name, camera, aim, lens): the ref's close framing of one sack, then the wall in use
    ("close", (0.55, -0.75, 0.42), (0.0, 0.0, 0.08), 40),
    ("wall", (2.6, -3.0, 1.3), (0.0, 1.0, 0.35), 30),
    ("wall_low", (-0.6, -1.6, 0.35), (0.6, 1.0, 0.3), 26)]


def demo():
    """for show.py: one bag alone in front, a 4-row wall behind it"""
    b = bag("sandbag_demo", tone=0, seed=3, tie=1); b.location = (0, 0, 0); b.rotation_euler.z = math.radians(-12)
    return [b] + wall("sbw", -1.6, 2.2, 1.0, rows=4, seed=4)
