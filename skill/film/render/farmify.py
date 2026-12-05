# Open a built sNN_world.blend, apply the look settings parts.stills() uses (no frames rendered), save the farm copy.
import bpy, sys, os
out = sys.argv[sys.argv.index("--")+1]
sys.path.insert(0, os.path.join(os.environ.get("CARTOON_KIT", os.getcwd()), "skill", "world"))
import parts
sc = bpy.context.scene
parts.INK = bpy.data.collections.get("ink")   # module global the world build set; a fresh import has None
parts.stills(os.path.dirname(out), "farm", [], scale=100, samples=128)   # frames=[] -> settings only
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.01
sc.render.use_persistent_data = False      # ON = random one-frame black-filled objects with the GPU ink (cannon 2026-11-28)
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
print("FARM_SAVED", out, sc.render.engine, sc.cycles.samples, sc.render.resolution_percentage, sc.view_settings.view_transform, sc.view_settings.exposure, sc.render.use_freestyle)
