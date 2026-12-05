"""SHARED DRAWN MATERIAL for the pack objects (batch 1 on): the sandbag's recipe made general, so each object file only
says its tones. 3 flat tones on N.L with hard borders, each turning a little (soft), a drawn texture from tex_pack/png
used as RAW PAINT only (its light/dark modulates the tones: grain, ridges), dirt low on the part (mud splash, wet foot),
creases darker (AO), own colours (emission, AgX MHC pre-compensated), the same FLOOR switch as parts.toon.
    m = D.mat("duck_wood", ("#c9a674", "#a5824f", "#6e5233"), tex="timberHD", metres=0.6, dirt=("#4a3524", 0.0, 0.08))"""
import math, os, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))
from cl_lib import hx4

TO_LIGHT = (-0.46, -0.59, 0.67)          # = show.py's sun: drawn tones and real shadows agree (as trench.py)
TEX = os.path.join(HERE, "..", "tex_pack", "png")
_STATS = {}


def _m(N, L, op, a, b=None, c=None):
    m = N.new("ShaderNodeMath"); m.operation = op
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): m.inputs[i].default_value = x
        else: L.new(x, m.inputs[i])
    return m.outputs[0]


def _lum_range(img):
    """mean +- 2 sd of the picture's grey: the texture's own range maps to 1 -+ amt (so no texture shifts the tones)"""
    if img.name in _STATS: return _STATS[img.name]
    import numpy as np
    px = np.empty(len(img.pixels), dtype=np.float32); img.pixels.foreach_get(px); px = px.reshape(-1, 4)[::7]
    if not img.is_float: px = np.where(px <= 0.04045, px / 12.92, ((px + 0.055) / 1.055) ** 2.4)      # .pixels are the sRGB bytes; the shader sees linear (else every value clamps to one tone)
    g = px[:, 0] * 0.3 + px[:, 1] * 0.59 + px[:, 2] * 0.11; r = (float(g.mean() - 2 * g.std()), float(g.mean() + 2 * g.std()))
    _STATS[img.name] = r; return r


def mat(name, tones, tex=None, metres=0.6, amt=0.22, along="X", soft=0.12, dirt=None, ao=0.0, sat=1.1, gain=1.12,
        to_light=TO_LIGHT, split=(0.34, 0.62), spots=None, layers=None, edges=None, grain=(), edge=None,
        ao_col="#1a120c", ao_dist=0.06):
    """tones = (lit, mid, shade) hex. tex = tex_pack name (box projected on object coords, `metres` a tile, grain
    along local `along` axis X or Z, each object its own random offset). dirt = (hex, z_full, z_none, cover): the
    colour full at object z_full fading out by z_none, patchy. ao = crease darkening 0..1. spots = (hex, scale, cover):
    patches of another colour (rust on iron, chipped paint). layers = [(hex, scale, cover, sharp[, z_full, z_none])]:
    the LIT tone becomes hex in noise patches (cover 1 = everywhere), optionally only toward object z_full (faded
    crown, oiled hand patches, darker underside); the tones keep their N.L banding. edges = (hex, width, cover): thin
    worn lines along a box's edges + corners (Generated coords, width a fraction of the box), broken by noise.
    spots may also be a list of (hex, scale, cover). grain = [(tex, metres, amt)]: extra faint value layers (pitting,
    scratches at the seen size). edge = (hex, width, cover): bare wear as a thin broken rim where a ROUND part turns
    away (Layer Weight facing > 1 - width; boxes use `edges`), hard-edged. ao_col / ao_dist: the grime colour + reach of `ao` (seams, round fittings)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.cycles.emission_sampling = "NONE"; N, L = m.node_tree.nodes, m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); geo = N.new("ShaderNodeNewGeometry"); tc = N.new("ShaderNodeTexCoord")
    tl = Vector(to_light).normalized(); dv = N.new("ShaderNodeVectorMath"); dv.operation = "DOT_PRODUCT"
    L.new(geo.outputs["Normal"], dv.inputs[0]); dv.inputs[1].default_value = tl; nl = dv.outputs["Value"]
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"; er = ramp.color_ramp.elements
    er[0].position, er[0].color = 0.0, hx4(tones[2]); er[1].position, er[1].color = split[1], hx4(tones[0]); er.new(split[0]).color = hx4(tones[1])
    f = N.new("ShaderNodeMapRange"); f.inputs["From Min"].default_value = -0.5; f.inputs["From Max"].default_value = 1.0
    L.new(nl, f.inputs["Value"]); L.new(f.outputs["Result"], ramp.inputs["Fac"])
    k = _m(N, L, "MULTIPLY_ADD", nl, soft, 1.0 - soft * 0.5)
    oi = N.new("ShaderNodeObjectInfo")
    vec = N.new("ShaderNodeVectorMath"); vec.operation = "MULTIPLY_ADD"; L.new(tc.outputs["Object"], vec.inputs[0])
    vec.inputs[1].default_value = (1, 1, 1); L.new(oi.outputs["Random"], vec.inputs[2])      # each object its own patch of the picture
    v = vec.outputs[0]
    for i, (t_, me_, am_) in enumerate(([(tex, metres, amt)] if tex else []) + list(grain)):
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = [1.0 / me_] * 3
        if along == "Z": mp.inputs["Rotation"].default_value = (0, math.pi / 2, 0)      # posts: the grain runs up
        if along == "Y": mp.inputs["Rotation"].default_value = (0, 0, math.pi / 2)
        if i: mp.inputs["Location"].default_value = (0.37 * i, 0.61 * i, 0.23 * i)      # lint:ok  extra layers off the first's tile
        L.new(v, mp.inputs["Vector"]); ti = N.new("ShaderNodeTexImage"); ti.projection = "BOX"; ti.projection_blend = 0.2
        ti.image = bpy.data.images.load(os.path.join(TEX, t_ + ".png"), check_existing=True); L.new(mp.outputs[0], ti.inputs["Vector"])
        lo, hi = _lum_range(ti.image); bw = N.new("ShaderNodeRGBToBW"); L.new(ti.outputs["Color"], bw.inputs[0])
        r_ = N.new("ShaderNodeMapRange"); r_.inputs["From Min"].default_value = lo; r_.inputs["From Max"].default_value = hi
        r_.inputs["To Min"].default_value = 1 - am_; r_.inputs["To Max"].default_value = 1 + am_; L.new(bw.outputs[0], r_.inputs["Value"])
        k = _m(N, L, "MULTIPLY", k, r_.outputs["Result"])
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; L.new(ramp.outputs["Color"], sc.inputs[0]); L.new(k, sc.inputs["Scale"]); col = sc.outputs[0]

    def patches(scale, cover, sharp=0.06):
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 4.0; L.new(v, nz.inputs["Vector"])
        p = N.new("ShaderNodeMapRange"); p.inputs["From Min"].default_value = 1 - cover; p.inputs["From Max"].default_value = 1 - cover + sharp
        L.new(nz.outputs["Fac"], p.inputs["Value"]); return p.outputs["Result"]

    def mix(fac, c2):
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(fac, mx.inputs[0]); L.new(col, mx.inputs[6])
        if isinstance(c2, str): mx.inputs[7].default_value = hx4(c2)
        else: L.new(c2, mx.inputs[7])
        return mx.outputs[2]
    for s_ in ([spots] if spots and isinstance(spots[0], str) else (spots or [])):
        sp = N.new("ShaderNodeVectorMath"); sp.operation = "SCALE"; sp.inputs[0].default_value = hx4(s_[0])[:3]; L.new(k, sp.inputs["Scale"])
        col = mix(patches(s_[1], s_[2], 0.015), sp.outputs[0])      # a hard edge: a soft one read as a burn smudge
    if edge:      # AO "inside" gave nothing in the EEVEE viewport: the round parts' worn edge = a thin rim where the surface turns away
        lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
        e_ = N.new("ShaderNodeMapRange"); e_.inputs["From Min"].default_value = 1 - edge[1]; e_.inputs["From Max"].default_value = 1 - edge[1] * 0.8
        L.new(lw.outputs["Facing"], e_.inputs["Value"])
        ec = N.new("ShaderNodeVectorMath"); ec.operation = "SCALE"; ec.inputs[0].default_value = hx4(edge[0])[:3]; L.new(k, ec.inputs["Scale"])
        col = mix(_m(N, L, "MULTIPLY", e_.outputs["Result"], patches(38.0, edge[2], 0.02)), ec.outputs[0])
    lit0 = hx4(tones[0])[:3]
    for ly in layers or ():
        tn = N.new("ShaderNodeVectorMath"); tn.operation = "MULTIPLY"; L.new(col, tn.inputs[0])
        tn.inputs[1].default_value = [c / max(l, 1e-4) for c, l in zip(hx4(ly[0])[:3], lit0)]      # linear: lit tone -> hex, same banding
        fac = patches(ly[1], ly[2], ly[3])
        if len(ly) > 5:
            zr = N.new("ShaderNodeMapRange"); zr.inputs["From Min"].default_value, zr.inputs["From Max"].default_value = sorted((ly[4], ly[5]))
            if ly[4] < ly[5]: zr.inputs["To Min"].default_value, zr.inputs["To Max"].default_value = 1.0, 0.0
            sz2 = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sz2.inputs[0]); L.new(sz2.outputs["Z"], zr.inputs["Value"])
            fac = _m(N, L, "MULTIPLY", fac, zr.outputs["Result"])
        col = mix(fac, tn.outputs[0])
    if edges:
        sg = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sg.inputs[0]); a = []
        for i in range(3):
            g = sg.outputs[i]; d = _m(N, L, "MINIMUM", g, _m(N, L, "SUBTRACT", 1.0, g))
            er_ = N.new("ShaderNodeMapRange"); er_.inputs["From Min"].default_value = edges[1] * 0.5; er_.inputs["From Max"].default_value = edges[1]
            er_.inputs["To Min"].default_value, er_.inputs["To Max"].default_value = 1.0, 0.0; L.new(d, er_.inputs["Value"]); a.append(er_.outputs["Result"])
        e = _m(N, L, "MAXIMUM", _m(N, L, "MULTIPLY", a[0], a[1]), _m(N, L, "MAXIMUM", _m(N, L, "MULTIPLY", a[1], a[2]), _m(N, L, "MULTIPLY", a[0], a[2])))
        ec = N.new("ShaderNodeVectorMath"); ec.operation = "SCALE"; ec.inputs[0].default_value = hx4(edges[0])[:3]; L.new(k, ec.inputs["Scale"])
        col = mix(_m(N, L, "MULTIPLY", e, patches(23.0, edges[2], 0.04)), ec.outputs[0])
    if dirt:
        low = N.new("ShaderNodeMapRange"); low.interpolation_type = "SMOOTHSTEP"      # From Min must be < From Max: EEVEE's smoothstep gave 0 the other way round (no mud showed, fieldgun/bunk 2026-12-04)
        low.inputs["From Min"].default_value, low.inputs["From Max"].default_value = sorted((dirt[1], dirt[2]))
        if dirt[1] > dirt[2]: low.inputs["To Min"].default_value, low.inputs["To Max"].default_value = 0.0, 1.0
        else: low.inputs["To Min"].default_value, low.inputs["To Max"].default_value = 1.0, 0.0
        sz = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sz.inputs[0]); L.new(sz.outputs["Z"], low.inputs["Value"])
        d_ = _m(N, L, "MULTIPLY", low.outputs["Result"], patches(7.0, dirt[3] if len(dirt) > 3 else 0.7, 0.18))
        col = mix(_m(N, L, "MINIMUM", d_, 0.9), dirt[0])
    if ao:
        a = N.new("ShaderNodeAmbientOcclusion"); a.inputs["Distance"].default_value = ao_dist; a.samples = 8
        col = mix(_m(N, L, "MULTIPLY", _m(N, L, "SUBTRACT", 1.0, a.outputs["AO"]), ao), ao_col)
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; L.new(col, hs.inputs["Color"])
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = gain; L.new(hs.outputs["Color"], em.inputs["Color"])
    di = N.new("ShaderNodeBsdfDiffuse"); L.new(hs.outputs["Color"], di.inputs["Color"])
    fl = N.new("ShaderNodeMixShader"); fl.name = "FLOOR"; fl.inputs[0].default_value = 1.0
    L.new(di.outputs[0], fl.inputs[1]); L.new(em.outputs[0], fl.inputs[2]); L.new(fl.outputs[0], out.inputs["Surface"])
    return m
