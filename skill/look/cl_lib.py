# Shared helpers for every Blender look script (blender-cartoon-look §2a, §2b). Import, never copy:
#   import sys, os; sys.path.append(os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look")); from cl_lib import *
# Colours are written as screen hex and converted here, once. Blender colour sockets take LINEAR values: a screen-looking
# tuple typed straight in renders far paler (sniper r7: brass (1.0, 0.66, 0.2) showed #ffd47c butter, copper #f3a276 salmon).
import random

def lin(r, g, b):
    """screen (sRGB 0..1) -> linear, per channel"""
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in (r, g, b))

def hx(h):
    """'#rrggbb' -> linear RGB tuple: THE way to write a colour in a Blender script"""
    h = h.lstrip("#"); return lin(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))

def hx4(h):
    """'#rrggbb' -> linear RGBA (for .default_value / ColorRamp element colours)"""
    return (*hx(h), 1.0)


def _ramp(N, bands, soft=0.012):
    """bands [(t_end, factor 0..1)] over t 0..1 -> hard steps softened by +-soft (a grey multiply factor)"""
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; r.color_ramp.interpolation = 'LINEAR'
    pts, prev = [], 0.0
    for i, (t, f) in enumerate(bands):
        a = prev + (soft if i else 0.0); b = t - (soft if i < len(bands) - 1 else 0.0)
        g = lin(f, f, f); pts += [(a, g), (b, g)]; prev = t
    while len(e) < len(pts): e.new(0.5)
    for el, (p, g) in zip(e, pts): el.position = min(max(p, 0.0), 1.0); el.color = (*g, 1.0)
    return r

# band factors across the lens-facing side, left silhouette (t 0) -> right (t 1). Sniper r9, matched to the ref round.
BANDS_BRASS = [(0.12, 0.69), (0.34, 0.93), (0.50, 1.0), (0.60, 0.88), (0.72, 0.37), (0.90, 0.80), (1.0, 0.39)]
BANDS_SOFT = [(0.16, 0.71), (0.38, 0.93), (0.50, 1.0), (0.70, 0.73), (1.0, 0.43)]

def toon_metal(mat, base_hex, bands=BANDS_BRASS, rough=0.16, rim_hex="#fff1c4", floor=0.35, axis="X",
               rim_cos=(0.26, 0.32), dark_cos=(0.40, 0.48)):
    """§2b cartoon metal (sniper r9, approved 2026-11-20). Replaces the material's nodes:
    real metal (Principled metallic, `rough`) whose base = base colour x hard-step band factor across the object
    (camera-space normal `axis`: 'X' = vertical stripes for upright objects, 'Y' for lying ones), plus an emission floor
    of that banded colour (the metal never mirrors a dark set to black), a dark line inside the silhouette and a thin
    `rim_hex` rim on it (both from |N.I|, the surface facing the eye).
    Known failures: all-emission colour = flat orange plastic (r9 try 1); rough 0.05 mirrors the dark rifle = black case."""
    nt = mat.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    geo = N.new("ShaderNodeNewGeometry"); vt = N.new("ShaderNodeVectorTransform")
    vt.vector_type = 'NORMAL'; vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'; L.new(geo.outputs["Normal"], vt.inputs[0])
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(vt.outputs[0], sp.inputs[0])
    tx = N.new("ShaderNodeMapRange"); tx.inputs[1].default_value = -1; tx.inputs[2].default_value = 1; L.new(sp.outputs[axis], tx.inputs[0])
    band = _ramp(N, bands); L.new(tx.outputs[0], band.inputs[0])
    mul = N.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
    mul.inputs[6].default_value = hx4(base_hex); L.new(band.outputs[0], mul.inputs[7])
    dot = N.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'; L.new(geo.outputs["Normal"], dot.inputs[0]); L.new(geo.outputs["Incoming"], dot.inputs[1])
    cosv = N.new("ShaderNodeMath"); cosv.operation = 'ABSOLUTE'; L.new(dot.outputs["Value"], cosv.inputs[0])
    def below(lo, hi):  # 1 where |N.I| < lo, 0 above hi
        m = N.new("ShaderNodeMapRange"); m.interpolation_type = 'SMOOTHSTEP'; L.new(cosv.outputs[0], m.inputs[0])
        m.inputs[1].default_value, m.inputs[2].default_value, m.inputs[3].default_value, m.inputs[4].default_value = lo, hi, 1, 0
        return m.outputs[0]
    dk = N.new("ShaderNodeMix"); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; L.new(below(*dark_cos), dk.inputs[0])
    L.new(mul.outputs[2], dk.inputs[6]); dk.inputs[7].default_value = (0.28, 0.2, 0.14, 1)  # linear multiply factor, not a colour
    bs = N.new("ShaderNodeBsdfPrincipled"); bs.inputs["Metallic"].default_value = 1.0; bs.inputs["Roughness"].default_value = rough
    L.new(dk.outputs[2], bs.inputs["Base Color"])
    fl = N.new("ShaderNodeEmission"); L.new(dk.outputs[2], fl.inputs[0]); fl.inputs[1].default_value = floor
    ad = N.new("ShaderNodeAddShader"); L.new(bs.outputs[0], ad.inputs[0]); L.new(fl.outputs[0], ad.inputs[1])
    em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = hx4(rim_hex); em.inputs[1].default_value = 1.6
    mx = N.new("ShaderNodeMixShader"); L.new(below(*rim_cos), mx.inputs[0]); L.new(ad.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])
    return mat


def glints(obj, cam, n=8, r=(0.00015, 0.0003), strength=1.4, seed=9):
    """tiny white glints / snow dust on the faces of `obj` that look at `cam` (sniper r9: ~10 dots on a round).
    Radius in metres: scale `r` to the prop (a 7.62 round = 0.15-0.3 mm). Returns the new objects."""
    import bpy, bmesh
    rnd = random.Random(seed); Mw = obj.matrix_world; N3 = Mw.to_3x3().inverted().transposed()
    faces = [p for p in obj.data.polygons if (N3 @ p.normal).normalized().dot((cam.location - Mw @ p.center).normalized()) > 0.5]
    if not faces: return []
    m = bpy.data.materials.get("M_Glint")
    if not m:
        m = bpy.data.materials.new("M_Glint"); m.use_nodes = True; nn = m.node_tree.nodes; nn.clear()
        e = nn.new("ShaderNodeEmission"); e.inputs[0].default_value = hx4("#fff8f0"); e.inputs[1].default_value = strength
        o = nn.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0], o.inputs[0])
    made = []
    for i in range(n):
        p = rnd.choice(faces); rr = rnd.uniform(*r)
        me = bpy.data.meshes.new("glint"); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rr); bm.to_mesh(me); bm.free()
        g = bpy.data.objects.new("glint_%s_%d" % (obj.name, i), me); obj.users_collection[0].objects.link(g); me.materials.append(m)
        g.location = Mw @ p.center + (N3 @ p.normal).normalized() * rr * 0.3; made.append(g)
    return made
