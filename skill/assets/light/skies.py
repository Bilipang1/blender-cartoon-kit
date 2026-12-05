"""STEP 3b: THE SKY LIBRARY (user 2026-12-04: "we need more sky variations like maybe 20? with details or non details").
20 painted skies, each a world one of the 6 light presets takes (presets.apply(light, ..., sky=name)). DETAILED skies
draw their clouds: a lit side toward the sun, a shaded belly away from it (the noise sampled again a step toward the
sun: more cloud there = this point is in its shade), a darker drawn rim just inside the edge. PLAIN skies are the
4-step gradient + a glow + soft shapes. Built in the world shader: shows in the EEVEE viewport (painted gradient checked
2026-12-04).
  kind: cumulus | towering | cirrus | mackerel | bands | overcast | smoke | none
  over: values that replace the light preset's own for this sky (a storm is darker than plain overcast)."""
import math
import bpy
from mathutils import Vector
import presets as PR
from presets import _math, _ramp, _mixc
from cl_lib import hx4

SKIES = dict(
    clear_deep=dict(light="clear", detail=False, sky=("#3a62a8", "#5a8cc8", "#9cbedf", "#d6e4ee"), kind="none"),
    clear_hazy=dict(light="clear", detail=False, sky=("#4a7cc4", "#7ea6d8", "#b4cce6", "#e6eef2"), kind="none", over=dict(haze="#c8d8ea", haze_d=(10, 50, 0.6))),
    few_cumulus=dict(light="clear", detail=True, kind="cumulus", cover=0.24, scale=0.9, cl="#ffffff", belly="#aebcdc"),
    broken_cumulus=dict(light="broken", detail=True, kind="cumulus", cover=0.5, scale=0.8, cl="#ffffff", belly="#94a4c4"),
    towering=dict(light="broken", detail=True, kind="towering", cover=0.42, scale=0.55, cl="#ffffff", belly="#8c9cc0", low=0.3),
    cirrus=dict(light="clear", detail=True, kind="cirrus", cover=0.88, scale=0.9, distort=1.2, patch=(0.35, 0.32, 0.55), cl="#f4f8ff", belly="#c4d2ec"),
    mackerel=dict(light="clear", detail=True, kind="mackerel", cover=0.5, scale=7.0, soft=0.05, patch=(0.4, 0.42, 0.62), cl="#ffffff", belly="#a8b6d6"),
    overcast_flat=dict(light="overcast", detail=False, kind="overcast", cover=0.98, scale=0.9, cl="#c4c8d0", belly="#9aa2b0"),
    overcast_breaks=dict(light="overcast", detail=True, kind="cumulus", cover=0.78, scale=0.7, cl="#d6dae0", belly="#8a92a2",
                         sky=("#3e6cb8", "#6a92cc", "#a8bed8", "#d4dce4"), over=dict(sun=1.6, soft=8.0)),
    storm=dict(light="overcast", detail=True, kind="towering", cover=0.88, soft=0.08, scale=0.55, cl="#6a7282", belly="#2e3440", low=0.2,
               sky=("#2a3040", "#3c4454", "#5c6676", "#a6a8a0"), over=dict(sun=0.45, fill=0.34, fill_c="#8a98c0", seen=0.9, haze="#5c6474", haze_d=(10, 50, 0.5), edge_k=0.6)),
    rain_grey=dict(light="overcast", detail=True, kind="overcast", cover=0.95, scale=0.9, cl="#8a909a", belly="#5a606a", rain=True,
                   sky=("#5a606c", "#6c7480", "#868e98", "#b0b4b8"), over=dict(sun=0.5, fill=0.42, haze="#8a929c", haze_d=(8, 40, 0.6))),
    golden_clear=dict(light="golden", detail=False, kind="none"),
    golden_clouds=dict(light="golden", detail=True, kind="cumulus", cover=0.38, scale=0.9, cl="#ffd8a0", belly="#a6809a"),
    sunset_bands=dict(light="evening", detail=True, kind="bands", cover=0.78, scale=0.8, soft=0.05, band=True, cl="#ffb070", belly="#8a5a96",
                      sky=("#3c46a8", "#7a50a0", "#e0708a", "#ffa060")),
    dusk_pink=dict(light="evening", detail=False, kind="none", sky=("#3a3c96", "#8a5aa8", "#e08aa0", "#f6b28a")),
    blue_hour=dict(light="night", detail=False, kind="none", sky=("#22388a", "#4662b4", "#8a96cc", "#d0a8b8"),
                   over=dict(sun=2.2, fill=0.75, sun_c="#b8c4ff", glow="#c4a8d0", glow_amt=0.3)),
    moonlit_clouds=dict(light="night", detail=True, kind="cumulus", cover=0.4, scale=0.9, cl="#a8b2e6", belly="#242c64", stars=True),
    starry_clear=dict(light="night", detail=False, kind="none", stars=True, sky=("#081250", "#1c2a80", "#4a54a0", "#8a74a0")),
    misty_morning=dict(light="golden", detail=False, kind="none", sky=("#8aa2c8", "#aebed6", "#d6d0d4", "#efd8c4"),
                       over=dict(soft=8.0, sun=2.2, haze="#d8d2d0", haze_d=(4, 30, 0.5), glow="#ffe0b8", glow_amt=0.5, edge_k=0.7, shade=("#8a86b8", 0.3))),      # haze 0.75 white bleached the gun + tent like a glitch
    battle_smoke=dict(light="golden", detail=True, kind="smoke", cover=0.38, scale=0.7, cl="#a89a8c", belly="#4e463e", low=0.55, soft=0.06,
                      sky=("#5a5c6a", "#7c7676", "#a08a78", "#c8a888"), over=dict(sun=2.2, sun_c="#ffc890", haze="#a8968a", haze_d=(8, 45, 0.6), glow="#ffb878")),
)


def light_of(name):
    """the light preset this sky takes, with the sky's own overrides"""
    s = SKIES[name]; p = dict(PR.PRESETS[s["light"]]); p.update(s.get("over", {}))
    for k in ("sky", "cl", "belly", "stars"):
        if k in s: p[k] = s[k]
    return p


def build(name, p, to_sun):
    """the world for sky `name` lit by preset values p"""
    s = SKIES[name]
    w = bpy.data.worlds.get(PR.TAG) or bpy.data.worlds.new(PR.TAG); w.use_nodes = True; bpy.context.scene.world = w
    N, L = w.node_tree.nodes, w.node_tree.links
    for n in list(N): N.remove(n)
    D = N.new("ShaderNodeTexCoord").outputs["Generated"]; sep = N.new("ShaderNodeSeparateXYZ"); L.new(D, sep.inputs[0]); z = sep.outputs["Z"]
    grad = N.new("ShaderNodeValToRGB"); el = grad.color_ramp.elements; top, mid, low, hor = p["sky"]
    el[0].position, el[0].color = 0.0, hx4(hor); el[1].position, el[1].color = 1.0, hx4(top); el.new(0.14).color = hx4(low); el.new(0.40).color = hx4(mid)
    L.new(_math(N, L, "POWER", _math(N, L, "MAXIMUM", z, 0.0), 0.5), grad.inputs["Fac"])
    dv = N.new("ShaderNodeVectorMath"); dv.operation = "DOT_PRODUCT"; dv.inputs[1].default_value = to_sun; L.new(D, dv.inputs[0])
    glow = _math(N, L, "MULTIPLY", _math(N, L, "POWER", _math(N, L, "MAXIMUM", dv.outputs["Value"], 0.0), 4.0), p["glow_amt"])
    sky = _mixc(N, L, glow, grad.outputs["Color"], p["glow"])
    fade = _ramp(N, L, z, 0.02, 0.2)
    lowband = _math(N, L, "SUBTRACT", 1.0, _ramp(N, L, z, 0.0, 0.45))                # 1 at the horizon -> 0 up high
    kind = s.get("kind", "none")
    if kind != "none":
        k = _math(N, L, "ADD", _math(N, L, "MAXIMUM", z, 0.0), 0.12)                  # a flat cloud plane: direction / height
        u = N.new("ShaderNodeCombineXYZ"); L.new(_math(N, L, "DIVIDE", sep.outputs["X"], k), u.inputs["X"]); L.new(_math(N, L, "DIVIDE", sep.outputs["Y"], k), u.inputs["Y"])
        sun2 = Vector((to_sun[0], to_sun[1], 0.0)); sun2 = sun2.normalized() if sun2.length > 1e-3 else Vector((1, 0, 0))
        stretch = {"cirrus": (0.22, 3.2, 1), "bands": (0.3, 1.5, 1)}.get(kind, (1, 1, 1))      # bands 0.12 = ruled pinstripes
        ulow = N.new("ShaderNodeVectorMath"); ulow.operation = "SCALE"; ulow.inputs["Scale"].default_value = 1.07; L.new(u.outputs[0], ulow.inputs[0])      # a step lower in the sky
        def dens(off, uin=None):
            mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch; mp.inputs["Location"].default_value = tuple(sun2 * off)
            mp.inputs["Rotation"].default_value = (0, 0, 0.6); L.new(uin or u.outputs[0], mp.inputs["Vector"])
            if kind == "mackerel":      # irregular puffy cells in patches (round cells on a clean grid read as stickers)
                wn = N.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = s["scale"] * 0.4; wn.inputs["Detail"].default_value = 2.0; L.new(mp.outputs[0], wn.inputs["Vector"])
                wc = N.new("ShaderNodeVectorMath"); wc.operation = "MULTIPLY_ADD"; L.new(wn.outputs["Color"], wc.inputs[0]); wc.inputs[1].default_value = (0.35, 0.35, 0.35); L.new(mp.outputs[0], wc.inputs[2])      # lint:ok  warp
                vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = s["scale"]; vo.inputs["Randomness"].default_value = 1.0; L.new(wc.outputs[0], vo.inputs["Vector"])
                cell = _math(N, L, "SUBTRACT", 1.0, _math(N, L, "MULTIPLY", vo.outputs["Distance"], 1.2), True)
                fine = N.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = s["scale"] * 1.5; fine.inputs["Detail"].default_value = 3.0; L.new(mp.outputs[0], fine.inputs["Vector"])
                v = _math(N, L, "ADD", _math(N, L, "MULTIPLY", cell, 0.75), _math(N, L, "MULTIPLY", fine.outputs["Fac"], 0.35))
            else:
                nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = s["scale"]; nz.inputs["Detail"].default_value = 2.5 if s.get("detail") else 1.5      # round drawn puffs (5 = fractal photo edges)
                nz.inputs["Roughness"].default_value = 0.5; nz.inputs["Distortion"].default_value = s.get("distort", 0.0); L.new(mp.outputs[0], nz.inputs["Vector"]); v = nz.outputs["Fac"]
            if s.get("patch"):      # the cloud only in a few patches of the sky, clear between (cirrus, mackerel)
                pn = N.new("ShaderNodeTexNoise"); pn.inputs["Scale"].default_value = s["patch"][0]; pn.inputs["Detail"].default_value = 1.0; L.new(uin or u.outputs[0], pn.inputs["Vector"])
                v = _math(N, L, "MULTIPLY", v, _ramp(N, L, pn.outputs["Fac"], s["patch"][1], s["patch"][2]))
            if s.get("band"):      # only low over the horizon (sunset bands)
                v = _math(N, L, "MULTIPLY", v, _math(N, L, "ADD", _math(N, L, "MULTIPLY", lowband, 0.4), 0.8))
            if kind in ("cumulus", "towering", "smoke"):      # round puffs on the edge (refs' drawn cumulus: scalloped, not a noise smear)
                vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = s["scale"] * 2.5; L.new(mp.outputs[0], vo.inputs["Vector"])
                puff = _math(N, L, "SUBTRACT", 1.0, _math(N, L, "MULTIPLY", vo.outputs["Distance"], 1.5), True)
                v = _math(N, L, "ADD", _math(N, L, "MULTIPLY", v, 0.9), _math(N, L, "MULTIPLY", puff, 0.12))      # 0.3 = a sky of bubbles
            if s.get("low"): v = _math(N, L, "ADD", v, _math(N, L, "MULTIPLY", lowband, s["low"]))      # cloud banks that build toward the horizon
            return v
        lo = 0.5 + (0.5 - s["cover"]) * 0.45 - (0.12 if s.get("patch") else 0.0)      # a patch mask lowers the mean
        e = s.get("soft", {"cirrus": 0.12, "overcast": 0.2, "smoke": 0.1}.get(kind, 0.03))          # edge softness: hard drawn edges for cumulus
        n0 = dens(0.0); cut = _ramp(N, L, n0, lo - e, lo + e)
        shade = _ramp(N, L, _math(N, L, "SUBTRACT", dens(0.05), n0), 0.0, 0.04)        # more cloud toward the sun = this side is in shade
        bottom = _ramp(N, L, _math(N, L, "SUBTRACT", n0, dens(0.0, ulow.outputs[0])), 0.0, 0.05)      # less cloud just below = the flat underside (grey-blue belly)
        shade = _math(N, L, "MAXIMUM", shade, bottom)
        belly = _math(N, L, "MAXIMUM", shade, _math(N, L, "MULTIPLY", _ramp(N, L, n0, lo + 0.18, lo + e), 0.6))      # thin edges lighter, deep middles darker
        cc = _mixc(N, L, belly, s["cl"], s["belly"])
        cc = _mixc(N, L, _math(N, L, "MINIMUM", _math(N, L, "MULTIPLY", glow, 2.0), 1.0), cc, p["glow"])           # clouds near the sun take its colour
        if s.get("detail") and kind in ("cumulus", "towering", "mackerel", "bands", "smoke"):
            rim = _math(N, L, "MULTIPLY", cut, _math(N, L, "SUBTRACT", 1.0, _ramp(N, L, n0, lo + e, lo + e + 0.025)))  # a drawn line just inside the edge
            cc = _mixc(N, L, _math(N, L, "MULTIPLY", rim, 0.45), cc, s["belly"])
        alpha = {"cirrus": 0.7, "smoke": 0.85}.get(kind, 1.0)
        sky = _mixc(N, L, _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", cut, fade), alpha), sky, cc)
    if s.get("rain"):      # thin slanted streaks under the cloud
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (120.0, 4.0, 1.0); mp.inputs["Rotation"].default_value = (0, 0, 0.15); L.new(D, mp.inputs["Vector"])
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0; nz.inputs["Detail"].default_value = 0.0; L.new(mp.outputs[0], nz.inputs["Vector"])
        sky = _mixc(N, L, _math(N, L, "MULTIPLY", _math(N, L, "MULTIPLY", _ramp(N, L, nz.outputs["Fac"], 0.64, 0.67), 0.12), lowband), sky, "#9aa0aa")      # faint, only low (bright full-height lines read as glass)
    if s.get("stars") or p.get("stars"):
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 150.0; L.new(D, vo.inputs["Vector"])
        star = _math(N, L, "MULTIPLY", _math(N, L, "LESS_THAN", vo.outputs["Distance"], 0.09), _math(N, L, "MULTIPLY", _math(N, L, "GREATER_THAN", vo.outputs["Color"], 0.7), fade))
        sky = _mixc(N, L, star, sky, "#e8eeff")
    lp = N.new("ShaderNodeLightPath"); mx = N.new("ShaderNodeMixShader"); out = N.new("ShaderNodeOutputWorld")
    lit = N.new("ShaderNodeBackground"); L.new(_mixc(N, L, 0.85, sky, p["fill_c"]), lit.inputs["Color"]); lit.inputs["Strength"].default_value = p["fill"]
    seen = N.new("ShaderNodeBackground"); L.new(sky, seen.inputs["Color"]); seen.inputs["Strength"].default_value = p["seen"]
    L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(lit.outputs[0], mx.inputs[1]); L.new(seen.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return w
