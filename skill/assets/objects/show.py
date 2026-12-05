"""Show one pack object beside its reference: builds a small test scene "objects" in the user's open Blender (the
corner scene is left alone), the object close + in use, one warm sun + the sky node (RESOURCE_PACK rules), viewport grabs.
exec with OBJ = "sandbag" set in the globals."""
import importlib, math, os, sys
import bpy, mathutils
HERE = os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "assets", "objects")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "tex_pack")); sys.path.insert(0, os.path.join(HERE, "..", "..", "world"))
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "look"))      # cl_lib: a fresh Blender has no path to it
import texmat as TM; importlib.reload(TM)
from cl_lib import hx, hx4

sc = bpy.data.scenes.get("objects") or bpy.data.scenes.new("objects")
bpy.context.window.scene = sc
for o in list(sc.objects): bpy.data.objects.remove(o, do_unlink=True)
for m in [m for m in bpy.data.materials if m.name.startswith(("sandbag", "t_obj", "trench", OBJ))]: bpy.data.materials.remove(m)
bpy.data.orphans_purge(do_recursive=True)      # other objects' cached materials too: a demo that imports crate.py showed the OLD crate look (2026-12-04)
sc.render.engine = "BLENDER_EEVEE"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = -0.2
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 50
w = bpy.data.worlds.get("pack_sky")
if w is None:      # a fresh Blender has none: the same sky as tex_pack/corner.py (sky node, the viewport shows it; painted sky = step 3)
    w = bpy.data.worlds.new("pack_sky"); w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputWorld"); bg = N.new("ShaderNodeBackground"); sky = N.new("ShaderNodeTexSky"); sky.sun_disc = False
    sky.sun_elevation = math.radians(30); sky.sun_rotation = math.radians(142)
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.8; hs.inputs["Value"].default_value = 0.8
    L.new(sky.outputs[0], hs.inputs["Color"]); L.new(hs.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.22; L.new(bg.outputs[0], out.inputs["Surface"])
sc.world = w
sd = bpy.data.lights.new("objSun", "SUN"); sd.energy = 3.4; sd.color = hx("#ffd6a0"); sd.angle = math.radians(3)
so = bpy.data.objects.new("objSun", sd); sc.collection.objects.link(so); so.rotation_euler = (math.radians(48), 0, math.radians(-38))
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); g = bpy.context.active_object; g.data.materials.append(TM.hand("t_obj_dirt", "dirtHD", 1.4))
cam_d = bpy.data.cameras.new("objCam"); cam = bpy.data.objects.new("objCam", cam_d); sc.collection.objects.link(cam); sc.camera = cam; cam_d.clip_end = 300

M = importlib.import_module(OBJ); importlib.reload(M)
if getattr(M, "OWN_GROUND", False): bpy.data.objects.remove(g, do_unlink=True)      # the object brings its own ground (trench)
built = M.demo() if hasattr(M, "demo") else None

area = next(a for a in bpy.context.window.screen.areas if a.type == "VIEW_3D"); region = next(r for r in area.regions if r.type == "WINDOW")
sp = area.spaces.active; sp.shading.type = "RENDERED"; sp.region_3d.view_perspective = "CAMERA"; sp.overlay.show_overlays = False
OUT = os.path.join(HERE, OBJ, "ours"); os.makedirs(OUT, exist_ok=True)
for name, loc, aim, lens in M.VIEWS:
    cam.location = loc; cam.rotation_euler = (mathutils.Vector(aim) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam_d.lens = lens
    sc.render.filepath = os.path.join(OUT, name + ".png")
    with bpy.context.temp_override(area=area, region=region):
        bpy.ops.render.opengl(write_still=True, view_context=True)
for i, sp_ in enumerate([o for o in sc.objects if o.name.endswith("_split")]):   # every damaged part framed close
    at = sp_.location; cam.location = (at.x + 0.45, at.y - 0.85, at.z + 0.15); cam.rotation_euler = (mathutils.Vector(at) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam_d.lens = 32
    sc.render.filepath = os.path.join(OUT, f"torn{i}.png")
    with bpy.context.temp_override(area=area, region=region):
        bpy.ops.render.opengl(write_still=True, view_context=True)
print("SHOW_OK", OBJ)
