"""THE PACK TEXTURES IN BLENDER. hand(name, tex, metres) = a material from tex_pack/png/<tex>.png, tiled by WORLD size
(box projection on object coordinates: no UVs needed, the same size on every object), darker where parts meet (AO),
matte (blender-cartoon-look 2: rough >= 0.55, spec <= 0.4). Colours stay the painter's own (retint in painters.ts)."""
import os, bpy
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "tex_pack")


def hand(name, tex, metres=1.0, rough=0.85, spec=0.25, ao=0.55, metal=0.0, rot=0.0, face=None):
    """face=(w, h) metres: the picture fits ONE face of that size through the object's own UVs (a crate side with its
    stencil whole); otherwise it tiles by world size (box projection)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec; b.inputs["Metallic"].default_value = metal
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0 / face[0], 1.0 / face[1], 1.0) if face else [1.0 / metres] * 3
    mp.inputs["Rotation"].default_value = (0, 0, rot)
    ti = N.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.join(HERE, "png", tex + ".png"), check_existing=True)
    if not face: ti.projection = "BOX"; ti.projection_blend = 0.15
    L.new(tc.outputs["UV" if face else "Object"], mp.inputs["Vector"]); L.new(mp.outputs[0], ti.inputs["Vector"])
    col = ti.outputs["Color"]
    if ao < 1:
        a = N.new("ShaderNodeAmbientOcclusion"); a.inputs["Distance"].default_value = 0.25; a.samples = 8
        r_ = N.new("ShaderNodeMapRange"); r_.inputs["To Min"].default_value = ao; L.new(a.outputs["AO"], r_.inputs["Value"])
        mx = N.new("ShaderNodeVectorMath"); mx.operation = "SCALE"; L.new(col, mx.inputs[0]); L.new(r_.outputs[0], mx.inputs["Scale"]); col = mx.outputs[0]
    L.new(col, b.inputs["Base Color"])
    return m


def face_uv(o):
    """every face of o gets the WHOLE picture once (0..1 over the face, upright: its up = world +Z, or +Y on a top face),
    so a crate side shows its stencil whole and never mirrored."""
    import bmesh
    from mathutils import Vector
    bm = bmesh.new(); bm.from_mesh(o.data); uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; up = Vector((0, 0, 1)) if abs(n.z) < 0.7 else Vector((0, 1, 0))
        right = up.cross(n).normalized(); up = n.cross(right).normalized()
        us = [l.vert.co.dot(right) for l in f.loops]; vs = [l.vert.co.dot(up) for l in f.loops]
        u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
        for l, u, v in zip(f.loops, us, vs): l[uv].uv = ((u - u0) / max(u1 - u0, 1e-6), (v - v0) / max(v1 - v0, 1e-6))
    bm.to_mesh(o.data); bm.free()
