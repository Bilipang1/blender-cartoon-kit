"""THE CAMERA TEST = ONE REFERENCE MOVE REBUILT, on stand-ins: Cart ("How One Cart Stopped an Entire Army") frames 52-122
(1.73-4.07 s). One move with no cut: close on the drilled board at the foot of the fort wall, whip up the wall, over
the gate house, dive down the hill, land in front of the marching army and back away ahead of it.

    blender -b --factory-startup --python ref_cart.py        (writes out/ref_cart.mp4 + .blend, about half a minute)
    bash compare.sh                                          (the reference above, ours below, frame for frame)

Our frame f = reference frame f + 52. Every knot of the move was read off one reference frame. The world is true-size
shapes in plain colours with a coarse grain (so speed can be seen): it is a camera test, not a look.
"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path += [HERE, os.path.join(HERE, "..", "stage")]
from stage import *
from camera import *
import camera

N = 70                                                        # our last frame (reference frame 122)
TAN, FAR = math.tan(math.radians(12)), 260.0                  # the fort stands on a hill: outside the wall the ground falls 12 degrees, out to y = FAR
def H(x, y): return 0.0 if y <= 12 else -TAN * (min(y, FAR) - 12)      # the ground's height
GATE, U = (4.25, 12.0), (-0.269, 0.963)                       # the road leaves the gate and bears left
ACROSS = (U[1], -U[0])                                        # to the road's right, seen walking out
def road(s, off=0.0, h=0.0):                                  # the point s metres down the road, off metres to its right, h above the ground
    x, y = GATE[0] + U[0] * s + ACROSS[0] * off, GATE[1] + U[1] * s + ACROSS[1] * off
    return (x, y, H(x, y) + h)


def paint(ob, colour, colour2=None, kind=None, scale=1.0):
    """a plain colour, or two shades in a coarse pattern so a move can be seen against it (bricks / patches)"""
    name = f"cart {colour} {kind} {scale}"; m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs["Roughness"].default_value = 0.9
        b.inputs["Base Color"].default_value = T.hx4(colour)
        if kind:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            if kind == "bricks":
                sx = nt.nodes.new("ShaderNodeSeparateXYZ"); ad = nt.nodes.new("ShaderNodeMath"); cx = nt.nodes.new("ShaderNodeCombineXYZ"); t = nt.nodes.new("ShaderNodeTexBrick")
                nt.links.new(tc.outputs["Object"], sx.inputs[0]); nt.links.new(sx.outputs["X"], ad.inputs[0]); nt.links.new(sx.outputs["Y"], ad.inputs[1])
                nt.links.new(ad.outputs[0], cx.inputs["X"]); nt.links.new(sx.outputs["Z"], cx.inputs["Y"]); nt.links.new(cx.outputs[0], t.inputs["Vector"])
                t.inputs["Color1"].default_value, t.inputs["Color2"].default_value, t.inputs["Mortar"].default_value = T.hx4(colour), T.hx4(colour2), T.hx4("#5d5a55")
                t.inputs["Scale"].default_value = scale; t.inputs["Mortar Size"].default_value = 0.012; nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
            else:
                t = nt.nodes.new("ShaderNodeTexNoise"); r = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
                t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 2.0
                r.color_ramp.interpolation = 'CONSTANT'; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color, r.color_ramp.elements[1].position = T.hx4(colour), T.hx4(colour2), 0.5
                nt.links.new(t.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    ob.data.materials.clear(); ob.data.materials.append(m); return ob


def box(name, size, at, colour, turn=0.0, **k): ob = stand_in(name, size, at, label=False); ob.rotation_euler.z = math.radians(turn); return paint(ob, colour, **k)
def wall(name, size, at): return box(name, size, at, "#a39f95", colour2="#8f8b82", kind="bricks", scale=0.55)


def land(name, pts, colour, lift=0.0, **k):
    """a flat piece of ground through points (x, y), laid on the hill"""
    me = bpy.data.meshes.new(name); me.from_pydata([(x, y, H(x, y) + lift) for x, y in pts], [], [list(range(len(pts)))])
    ob = bpy.data.objects.new("ph_" + name, me); bpy.context.scene.collection.objects.link(ob); return paint(ob, colour, **k)


def round_(name, radius, height, at, colour, **k):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=height, location=(at[0], at[1], at[2] + height / 2)); ob = bpy.context.object; ob.name = "ph_" + name
    return paint(ob, colour, **k)


GRASS = dict(colour="#62b23c", colour2="#3f8a2a", kind="patches", scale=1.1); DIRT = dict(colour="#86633f", colour2="#5f432b", kind="patches", scale=1.6)
new_stage(frames=N, sky="#5b97e6"); bpy.data.objects.remove(bpy.data.objects["ground"])
bpy.data.objects["sun"].rotation_euler = Vector((-0.3, 0.55, -0.78)).to_track_quat('-Z', 'Y').to_euler()      # from behind the lens, a little from the right: the walls we face are lit
# ---- the ground: flat inside the fort, a 12 degree hillside outside, then the valley
land("inside", [(-900, -900), (900, -900), (900, 12), (-900, 12)], **GRASS); land("hillside", [(-900, 12), (900, 12), (900, FAR), (-900, FAR)], **GRASS)
land("valley", [(-1500, FAR), (1500, FAR), (1500, 2500), (-1500, 2500)], colour="#57a637")
land("courtyard", [(-4, -22), (40, -22), (40, 10), (-4, 10)], lift=0.02, **DIRT)
S1 = (FAR - 12) / U[1]
land("road", [road(0, -2.5)[:2], road(0, 2.5)[:2], road(S1, 2.5)[:2], road(S1, -2.5)[:2]], lift=0.03, **DIRT)
land("road far", [road(S1, -2.5)[:2], road(S1, 2.5)[:2], road(S1 + 500, 2.5)[:2], road(S1 + 500, -2.5)[:2]], lift=0.03, colour="#7d5c3d")
for i, (x, y, w, d, c) in enumerate([(-190, 330, 70, 50, "#d8c860"), (-60, 350, 80, 55, "#8fcf5a"), (-140, 420, 60, 60, "#b9d36a"), (40, 440, 75, 50, "#d8c860"), (-250, 470, 80, 60, "#8fcf5a"),
                                     (-40, 520, 65, 50, "#cfc66a"), (-170, 560, 70, 40, "#8fcf5a"), (110, 560, 70, 55, "#b9d36a"), (-300, 640, 90, 60, "#d8c860"), (0, 660, 80, 60, "#8fcf5a")]):
    land(f"field {i}", [(x - w / 2, y - d / 2), (x + w / 2, y - d / 2), (x + w / 2, y + d / 2), (x - w / 2, y + d / 2)], c, lift=0.05)
for i, (x, w, h) in enumerate([(-700, 420, 70), (-300, 380, 95), (80, 400, 80), (480, 420, 90), (860, 380, 75)]): box(f"hill {i}", (w, 160, h), (x, 1100, H(0, FAR)), "#3f9a3a")
for i, (x, w, h) in enumerate([(-520, 260, 190), (-140, 300, 240), (260, 260, 200), (640, 280, 170)]): box(f"mountain {i}", (w, 120, h), (x, 1500, H(0, FAR)), "#8d9299")
# ---- the fort: the wall runs along x, its inner face at y = 10; the gate is the opening x 2.5 .. 6
wall("wall left", (8.5, 2, 8), (-1.75, 11)); wall("wall right", (34, 2, 8), (23, 11)); wall("gate top", (3.5, 2, 3), (4.25, 11, 5)); wall("side wall", (2, 32, 8), (-5, -4))
wall("buttress", (3, 3, 10), (10.5, 8.5)); wall("parapet in", (46, 0.3, 1), (17, 10.15, 8)); wall("parapet out", (46, 0.3, 1), (17, 11.85, 8))
round_("bastion", 2.9, 9.0, (4.25, 13.6, 5.0), "#a39f95", colour2="#8f8b82", kind="bricks", scale=0.55)       # the gate house's round front, over the arch
box("gate house", (5.4, 4.0, 2.8), (4.25, 11.6, 9.0), "#9c2f33")
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=4.8, depth=2.6, location=(4.25, 11.6, 13.1), rotation=(0, 0, math.radians(45))); bpy.context.object.name = "ph_gate roof"; paint(bpy.context.object, "#3a3d46")
box("banner 1", (1.3, 0.06, 3.2), (-0.4, 9.95, 4.4), "#2a4fc0"); box("banner 2", (1.3, 0.06, 3.2), (7.6, 9.95, 2.6), "#2a4fc0"); box("banner 3", (1.6, 0.06, 4.0), (1.0, 9.9, 3.2), "#2a4fc0")
box("flag pole", (0.12, 0.12, 7.0), (0.6, 12.6, 9.0), "#3a3d46"); box("flag", (0.06, 1.1, 4.4), (0.6, 13.2, 11.2), "#2a4fc0")
# ---- the board he drills, in the corner
box("board", (1.3, 0.08, 1.25), (-1.9, 8.9, 0.25), "#d9b676", turn=-32); box("board frame", (0.3, 0.3, 1.0), (-1.27, 8.52, 0.9), "#20242c", turn=-32)
box("board foot", (0.5, 0.5, 0.25), (-1.9, 8.8), "#cfa868", turn=-32); box("post", (0.14, 0.14, 0.7), (-2.6, 8.9), "#cfa868")

cam = film_cam()
# ---- the army: a general carried on a litter under a parasol, soldiers before and behind, marching up the road at the fort
camera.RIG.rig.location = (GATE[0] - U[0] * 4000, GATE[1] - U[1] * 4000, 1.6)      # a walk heads for where the lens is when it is called: far behind the gate = straight up the road
probe = actor(T.study(), road(130)[:2], cam, ground=road(130)[2]); V = M.walk_speed(probe, "march") * HEAD_M       # metres a frame
S = 100 + V * 54                                             # the general is 100 m down the road on our frame 54, where the lens lands


def soldier(c, s, off):
    p = road(s, off); c.root.location = (p[0], p[1], p[2] - c.sole * HEAD_M)
    M.walk(c, 0, N + 1, "march", toward=0, travel=True, blend=0)
    z = next(fc for fc in M.M_fcurves(c.root) if fc.data_path == "location" and fc.array_index == 2)      # marching uphill: the walk's own keys are level
    z.keyframe_points[-1].co.y = z.keyframe_points[0].co.y + V * (N + 1) * U[1] * TAN; z.update()
    return c


men = [soldier(probe, S - 3.2, -1.5)] + [soldier(actor(T.study(), (0, 0), cam), S + ds, off) for ds, off in [(-3.2, 1.5), (-4.8, 0.0)] + [(d, o) for d in (3.4, 5.4, 7.4) for o in (-1.9, -0.65, 0.65, 1.9)]]
for i, c in enumerate(men): M.blinks(c, 0, N, seed=i)
carry = bpy.data.objects.new("carried", None); bpy.context.scene.collection.objects.link(carry)
for ob in (box("litter", (2.0, 2.4, 0.3), (0, 0, 0.75), "#9c2f33"), box("parasol pole", (0.08, 0.08, 3.6), (0, 1.0, 1.05), "#3a3d46"), round_("parasol", 1.7, 0.25, (0, 0.6, 4.5), "#c8322c"),
           box("army", (5.0, 80, 1.7), (0, 49, -0.02 * 49), "#c9c9c2", colour2="#a9a9a2", kind="patches", scale=1.2)):
    ob.parent = carry
carry.rotation_euler.z = math.atan2(-U[0], U[1])              # its long side lies down the road
general = actor(M.dummy(), (0, 0), cam); M.idle(general, 0, N); M.blinks(general, 0, N, seed=99)
for ob, lift in ((carry, 0.0), (general.root, 1.05 - general.sole * HEAD_M)):      # carried along at the soldiers' pace
    for f, s in ((0, S), (N + 1, S - V * (N + 1))):
        p = road(s); ob.location = (p[0], p[1], p[2] + lift); ob.keyframe_insert("location", frame=f)
    for fc in M.M_fcurves(ob):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ---- THE MOVE: a FEW places the lens passes, and the reference frame it is there (our frame = that - 52). One smooth
# line through them, one smooth speed, the facing turning smoothly between them (cam_moves.route).
A = road(100)                                                 # where the general is when the lens lands
G = road(100, h=1.05 + 1.3)                                   # his chest
def toward(pos, right, pitch):                                # a point to face: toward the army, `right` m to its right on the map, `pitch` degrees down
    dx, dy = A[0] + right - pos[0], A[1] - pos[1]; d = math.hypot(dx, dy)
    return (pos[0] + dx / d * 20, pos[1] + dy / d * 20, pos[2] + 20 * math.tan(math.radians(pitch)))
P5, P6, P7, P8 = (-1.2, 12.0, 13.8), (-2.5, 24.0, 12.0), road(36, 3.0, 5.0), road(82, 1.5, 2.8)
path = route([(0, (-2.95, 7.25, 0.78), (-2.0, 8.9, 0.9), 62),          # ref 52: close on the board
              (6, (-2.85, 7.40, 0.80), (-2.0, 8.9, 0.9), 62),          # ref 58: the slow push ends; the whip starts
              (10, (-2.6, 5.6, 2.6), (0.4, 10, 2.4), 66),              # ref 62: backing off and rising, lens level, the foot of the wall
              (14, (-2.0, 3.2, 6.0), (4.0, 10, 5.0), 70),              # ref 66: the arch and the banner
              (17, (-1.6, 3.6, 9.8), (6.1, 11.6, 8.5), 73),            # ref 69: above the wall walk, the gate house ahead
              (20, (-1.3, 6.5, 12.8), (4.25, 11.6, 11.0), 74),         # ref 72: beside the roof
              (23, P5, toward(P5, 60, -14), 73),                       # ref 75: over the wall, still turning left off the roof, the fields open
              (26, P6, toward(P6, 24, -14), 72),                       # ref 78: the hill falls away
              (32, P7, toward(P7, 12, -11), 68),                       # ref 84: low over the hillside
              (46, P8, toward(P8, 0, -8), 62),                         # ref 98: the army a third of the frame
              (56, road(92, 0.0, 2.5), G, 60)])                        # ref 108: settled 8 m in front of the general
def move(f):                                                  # as it settles it is already backing away up the road ahead of the march: it never stops dead
    s = path(min(f, 56)); d = V * sum(smooth((t - 46) / 10) for t in range(46, int(f)))
    back = (-U[0] * d, -U[1] * d, U[1] * d * TAN)
    return s._replace(pos=tuple(s.pos[i] + back[i] for i in range(3)), look=tuple(s.look[i] + back[i] for i in range(3)))
take(0, N + 1, move, free=True)
preview(os.path.join(HERE, "out", "ref_cart.mp4"))
