"""THE FULL-TURN CHECK (user 2026-12-04: "360 means 360 in 30fps or 60fps"): every person in the current scene turns
through the whole circle at 1 deg steps (361 viewport grabs, no renders), from one lens. Measure afterwards with
turn_sweep_measure.py (system Python): the frame-to-frame change per person, a pop = a step far over the median.
exec in the open Blender with the globals: OUT = folder, LENS = (camera, aim, lens mm), PCT = 25 (size %)."""
import os, bpy, mathutils
sc = bpy.context.scene; cam = sc.camera
loc, aim, lens = globals()["LENS"]
cam.location = loc; cam.rotation_euler = (mathutils.Vector(aim) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
area = next(a for a in bpy.context.window.screen.areas if a.type == "VIEW_3D"); region = next(r for r in area.regions if r.type == "WINDOW")
area.spaces.active.region_3d.view_perspective = "CAMERA"
out = globals()["OUT"]; os.makedirs(out, exist_ok=True)
arms = [o for o in sc.objects if o.type == "ARMATURE" and "turn" in o.keys()]
was = {a.name: a["turn"] for a in arms}; pct = sc.render.resolution_percentage; sc.render.resolution_percentage = globals().get("PCT", 25)
try:
    for d in range(361):
        for a in arms: a["turn"] = float(d if d <= 180 else d - 360); a.update_tag()
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(out, f"t{d:03d}.png")
        with bpy.context.temp_override(area=area, region=region):
            bpy.ops.render.opengl(write_still=True, view_context=True)
finally:
    for a in arms: a["turn"] = was[a.name]; a.update_tag()
    sc.render.resolution_percentage = pct
print("SWEEP_OK", out, len(arms))
