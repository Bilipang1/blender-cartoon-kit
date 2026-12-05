# Render a GPU-ink shot file on THIS PC's graphics card, frame by frame, skipping every frame that already exists in any
# of the given folders (farm downloads or local). Resumable.
#   blender -b farm/gpu/sNN.blend --python render_local.py -- <out_dir> <first> <last> <skip_dir> [<skip_dir> ...]
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]; out, f0, f1, skips = a[0], int(a[1]), int(a[2]), a[3:]
pr = bpy.context.preferences.addons["cycles"].preferences
for kind in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = kind; pr.get_devices(); gpus = [d for d in pr.devices if d.type == kind]
        if gpus:
            for d in pr.devices: d.use = d.type == kind
            break
    except TypeError: pass
sc = bpy.context.scene; sc.cycles.device = "GPU"; sc.cycles.denoising_use_gpu = True
if sc.view_layers.get("ink_passes"): sc.view_layers["ink_passes"].cycles.use_denoising = False
if os.environ.get("SAMPLES"): sc.cycles.samples = int(os.environ["SAMPLES"])      # r21p: s16 fire volumes took 9 min a frame at 128; 16 looks the same
if os.path.basename(bpy.data.filepath) == "s16.blend": sc.cycles.samples = 8      # s16 fire: 8 = 16 to the eye (side by side 2026-11-28), half the time
if os.environ.get("LIGHT_SCALE"):      # s01 hook (user 2026-11-28): the back wall a step darker than the hero pipe; people keep their own colours
    for o in sc.objects:
        if o.type == "LIGHT" and (o.name == "Sun" or "skylight" in o.name): o.data.energy *= float(os.environ["LIGHT_SCALE"])
sc.cycles.device = "GPU"; sc.render.resolution_percentage = 100; sc.render.use_persistent_data = not os.environ.get("NOPERSIST")      # 2026-11-28: suspected cause of one-frame black-object ink fills
sc.render.image_settings.file_format = "PNG"; os.makedirs(out, exist_ok=True)
print("LOCAL device", pr.compute_device_type, [d.name for d in pr.devices if d.use], flush=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fix_fstop; fix_fstop.fix(sc)      # the focus curve without the rig's f/128 keys (haze + sharp-pop frames)
VOL = [o for o in sc.objects if o.type == 'MESH' and any(m.material and m.material.node_tree and any(n.type == 'OUTPUT_MATERIAL' and n.inputs['Volume'].is_linked for n in m.material.node_tree.nodes) for m in o.material_slots)]
ONLY = [int(x) for x in os.environ.get('ONLY', '').split(',') if x]      # re-render just these frames
have = lambda f: any(os.path.exists(os.path.join(d, f"frame_{f:06d}.png")) for d in [out] + skips)
for f in range(f0, f1 + 1):
    if (ONLY and f not in ONLY) or have(f): continue
    sc.frame_set(f)
    tiny = [o for o in VOL if not o.hide_render and min(o.matrix_world.to_scale()) < 0.02]      # a near-zero-scale volume = haze over the whole frame (s20 f76-83)
    for o in tiny: o.hide_render = True
    sc.render.filepath = os.path.join(out, f"frame_{f:06d}.png"); t = time.time()
    bpy.ops.render.render(write_still=True)
    for o in tiny: o.hide_render = False
    print("LOCAL", sc.name, os.path.basename(out), f, round(time.time() - t, 1), "s", flush=True)
print("LOCAL_DONE", os.path.basename(out), flush=True)
