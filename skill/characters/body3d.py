"""REAL 3D HEAD AND BODY under a drawn card (step 3 of the 2026-11-29 round, films/_iktest/PROGRESS.md). The card stays
upright and faces the lens (stage.actor), so from a high lens a flat head and body were squashed to 56 % of their height,
the back of the head was a flat block of back-hair slices (square corners, a seam), and a turned face slid over a disc.
add() swaps the drawn head disc and body egg (fill + ink ring) for real turned shapes made from the drawing's OWN outline
(the front view matches the drawing exactly), in the hats3d look (flat lit / shade tones lit from the lens, ink hull).

    import body3d
    c = actor(cast.get("farmer"), (0, 0), cam)
    soft.add(c); hats3d.add(c)          # optional, BEFORE body3d.add
    body3d.add(c)                       # -> {"head": True, "body": True, "hair": "band" | "cap" | None, "hidden": n}

How it sits: each shape's FRONT is on the card plane (its middle `depth` x its half width behind it), so the drawn face,
moustache, hair fringe and chest details stay on its front; from above you see the top of a round head and body. The head
turns with the head's softened angle (hats3d.HEAD_YAW), the body with the body's (BODY_YAW), each riding its bone (and the
soft rig's spine). The back of the head is the drawn back-hair colour: a whole cap if the card has front hair, else a band
round the back (a bald man's fringe); the drawn back-hair slices are hidden.
"""
import math
import bpy
from mathutils import Matrix, Vector
import motions as M
import hats3d as H

DEPTH = 0.9      # depth against width (1 = round)
NV = 24


def _outline(card, obs, n=NV):
    """the drawn shape's half width at n+1 heights, bottom to top (card units): (z, r) and its middle x"""
    p = [q for o in obs for q in H._pts(card, o)]
    z0, z1 = min(q.z for q in p), max(q.z for q in p); cx = (min(q.x for q in p) + max(q.x for q in p)) / 2
    out = []
    for j in range(n + 1):
        z = z0 + (z1 - z0) * j / n; band = [abs(q.x - cx) for q in p if abs(q.z - z) <= (z1 - z0) / n]
        out.append((z, max(band) if band else 0.0))
    out[0], out[-1] = (z0, 0.0), (z1, 0.0)                # closed at both ends (a pole)
    return out, cx


def _main_colour(o):
    """the drawn part's everyday colour: a flat_mat's, or the 60th-percentile tone of a shaded shape (hats3d.colour takes
    the brightest point: the body's highlight, a washed-out grey on a 3D body)"""
    m = o.data.materials[0] if o.data.materials else None
    if m and m.name.startswith("flat#"): return m.name[4:11]
    ca = o.data.color_attributes.get("Col")
    if not ca: return H.colour(o)
    cs = sorted((d.color for d in ca.data), key=lambda c: c[0] + c[1] + c[2])
    return H._hexs(H._srgb(cs[int(0.6 * (len(cs) - 1))]))


def _reseat_hat(card, back):
    """step 4: the 3D hat sits ON the 3D head: its middle moved back over the head's middle and its front no longer
    pressed flat (hats3d.FRONT pressed the lens-side half to the card because the head was a flat disc)"""
    pv = bpy.data.objects.get(f"{card.name}.3d_hat")
    if not pv: return False
    for o in [c for c in pv.children if c.type == 'MESH']:
        m = o.modifiers.get("front")
        if m: o.modifiers.remove(m)
    e3 = pv.parent                                       # hats3d._ride's tilt empty: the hat's turning point. Moved back with the hat, so it turns about the head's middle (moving only the mesh swung the helmet off the face side-on)
    e3.matrix_parent_inverse = e3.matrix_parent_inverse @ Matrix.Translation((0.0, back - 0.5 * pv.get("centre", (0, 0, 0))[1], 0.0))      # half of where the drawn hat sat toward the lens is taken back: centred on the card plane the head's back showed behind the brim from above, the full amount set it too far back (the face under the brim)
    for c in e3.constraints:
        if c.type == 'LOCKED_TRACK': c.influence = 0.0      # no tip toward the lens: that was the flat head's cheat; a round head shows its top
    R = max([abs(v.co.x) for o in pv.children if o.type == 'MESH' for v in o.data.vertices] + [1e-3])
    pv.scale[1] = min(DEPTH, (back + 0.04) / R)          # its front edge stops at the face (full depth, the brim reached past the drawn face and hid the head round the eyes from above: the face floated on the chest, bug hunt 2)
    return True


def _shape(card, name, obs, mats, region=None, under=None):
    prof, cx = _outline(card, obs)
    W = max(r for _, r in prof); back = DEPTH * W
    if under:                                            # (head profile, head back): inside the head's heights the body's front stays 1 cm-ish BEHIND the head's front surface (its top showed in front of the chin: the pilot's "beard"; the flat head simply covered it)
        hp, hback = under
        def rh(z):
            for (za, ra), (zb, rb) in zip(hp, hp[1:]):
                if za <= z <= zb: return ra + (rb - ra) * (z - za) / max(1e-9, zb - za)
            return None
        prof = [(z, r if rh(z) is None else min(r, max(0.0, (back - hback + DEPTH * rh(z) - 0.03 - 2 * H.LINE) / DEPTH))) for z, r in prof]
    fn = H._rev(lambda v: (prof[min(NV, round(v * NV))][1], prof[min(NV, round(v * NV))][0]), ry=DEPTH)
    me = H._surf(name, fn, nu=H.SEG, nv=NV, away=(0.0, 0.0, (prof[0][0] + prof[-1][0]) / 2))
    o = H._piece(card, name, me, mats[0], thick=0.0, line=H.LINE)
    o.modifiers.remove(o.modifiers["thick"])
    if region:                                           # faces of the second colour (material slot 2 = the 'inside' slot, unused on a closed shape)
        zc = (prof[0][0] + prof[-1][0]) / 2; zh = (prof[-1][0] - prof[0][0]) / 2
        me.materials[2] = mats[1]
        for f in me.polygons:
            c = f.center; d = Vector((c.x / W, c.y / back, (c.z - zc) / zh))
            if region(d): f.material_index = 2
    o["body3d"] = 1
    centre = (cx, back, (prof[0][0] + prof[-1][0]) / 2)
    for v in me.vertices: v.co.y += back                 # the front on the card plane
    return o, centre


def add(card, head=True, body=True):
    """build the 3D head / body and hide the drawn ones. Call after stage.actor (and soft.add / hats3d.add)."""
    front = H.FRONT; H.FRONT = 1.0                       # hats3d._ride presses a hat's lens-side half flat (FRONT 0.15): on the head and body it squashed both fronts onto the card plane, and the body showed through the chin (the "beard" / chin blob)
    try: return _add(card, head, body)
    finally: H.FRONT = front


def _add(card, head, body):
    M.rig(card); bpy.context.view_layer.update()
    if getattr(card, "body3d", None): return card.body3d
    obs = [o for o in card.coll.all_objects if o.type == 'MESH' and o.parent_type == 'BONE' and not H._tok(o).startswith("3d_")]
    on = lambda bone, tok: [o for o in obs if o.parent_bone == bone and H._tok(o) == tok]
    spines = sorted(b.name for b in card.arm.data.bones if b.name.startswith("spine."))
    out = {"head": False, "body": False, "hair": None, "hidden": 0}; hide = []
    lit_shade = lambda col: H.toon_lens("b3d", col, H._mul(col, 0.82))
    if head and on("head", "head"):
        fill = [o for o in on("head", "head") if (o.name.split(".") + ["", ""])[2] != "ink"]; fill_h = fill
        bh = [o for o in obs if o.parent_bone == "head" and H._tok(o).startswith("backhair")]
        has_front_hair = bool(on("head", "hair"))
        region = None; hair = H.colour(bh[0]) if bh else None
        if hair and has_front_hair:                     # the back and the crown, never under the jaw line (near the bottom pole every point is "half way back": a brown beard)
            def region(d):                               # the hairline slopes from the forehead (0.42 up) to the nape (0.25 down), smoothly round the side (a step there left a square notch, pilot f135)
                n = d.normalized(); u = min(1.0, max(0.0, (n.y + 0.3) / 0.6)); return n.z > 0.42 - 1.07 * u * u * (3 - 2 * u)      # down to the nape at the back (to -0.25 left the lower back of his head bare: bug hunt 2)
            out["hair"] = "cap"
            for o_ in [o_ for o_ in obs if o_.parent_bone == "head" and H._tok(o_).startswith("hair")]:      # the drawn hair is a whole disc BEHIND the face that the flat head covered: its lower half showed as a brown beard. Keep the fringe on top, cut the rest
                pts = H._pts(card, o_); zc = (min(q.z for q in H._pts(card, fill[0])) + max(q.z for q in H._pts(card, fill[0]))) / 2
                low = [q.z < zc - 0.25 * (max(q_.z for q_ in pts) - zc) for q in pts]      # only well under the head's middle (the chin): cutting from the middle up took his whole fringe
                import bmesh
                o_.data = o_.data.copy(); bm = bmesh.new(); bm.from_mesh(o_.data); bm.verts.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(low[v.index] for v in f.verts)], context='FACES'); bm.to_mesh(o_.data); bm.free()
        elif hair:                                       # no front hair = balding: a low fringe round the back, its top edge smooth and rising a little toward the back (bare all round read as "his hair is gone", bug hunt 2; a high band read as a blindfold, a stepped one as a square patch)
            def region(d):
                n = d.normalized(); return n.y > -0.25 and -0.7 < n.z < -0.05 + 0.2 * max(0.0, n.y)
            out["hair"] = "band"
        o, centre = _shape(card, "head3d", fill, (lit_shade(H.colour(fill[0])), lit_shade(hair) if hair else None), region)      # the head: the drawing's LIT skin (its typical tone is the soft lavender shade: faces read grey, step 5 close-up)
        pv = H._join(card, "head3d", [o], (0.0, 0.0, 0.0)); pv.location = centre
        for v in o.data.vertices: v.co -= Vector((0.0, centre[1], centre[2]))      # the mesh is already round its own middle across
        H._ride(card, pv, "head", spines[-1] if spines else "upper", H.HEAD_YAW)
        hide += on("head", "head") + bh; out["head"] = True; out["hat"] = _reseat_hat(card, centre[1])
    if body and on("upper", "body"):
        fill = [o for o in on("upper", "body") if (o.name.split(".") + ["", ""])[2] != "ink"]
        hf = [o_ for o_ in on("head", "head") if (o_.name.split(".") + ["", ""])[2] != "ink"]
        if hf: hp, _ = _outline(card, hf); under = (hp, DEPTH * max(r for _, r in hp))
        else: under = None
        o, centre = _shape(card, "body3d", fill, (lit_shade(_main_colour(fill[0])), None), under=under)
        pv = H._join(card, "body3d", [o], (0.0, 0.0, 0.0)); pv.location = centre
        for v in o.data.vertices: v.co -= Vector((0.0, centre[1], centre[2]))      # the mesh is already round its own middle across
        H._ride(card, pv, "upper", spines[0] if spines else "upper", H.BODY_YAW)
        hide += on("upper", "body"); out["body"] = True
    if out["head"]:                                      # drawn body parts layered BEHIND the flat head (a collar, lapels) went up under it; the 3D head sits behind the card, so they showed on the chin: cut what the head's outline covers
        hp, hcx = _outline(card, fill_h); hy = sum(q.y for o_ in fill_h for q in H._pts(card, o_)) / sum(len(o_.data.vertices) for o_ in fill_h)
        rh = lambda z: next((ra + (rb - ra) * (z - za) / max(1e-9, zb - za) for (za, ra), (zb, rb) in zip(hp, hp[1:]) if za <= z <= zb), None)
        for o_ in [o_ for o_ in obs if o_.parent_bone in ("upper", "front") and o_ not in hide and ".sh_" not in o_.name]:
            pts = H._pts(card, o_)
            if sum(q.y for q in pts) / max(1, len(pts)) <= hy: continue      # in front of the head in the drawing: keep
            inside = [(lambda r: r is not None and abs(q.x - hcx) < r)(rh(q.z)) for q in pts]
            if not any(inside): continue
            import bmesh
            o_.data = o_.data.copy(); bm = bmesh.new(); bm.from_mesh(o_.data); bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(inside[v.index] for v in f.verts)], context='FACES')
            bm.to_mesh(o_.data); bm.free(); out.setdefault("cut", []).append(H._tok(o_))
    for o in hide: o.hide_render = o.hide_viewport = True
    out["hidden"] = len(hide); card.body3d = out
    return out
