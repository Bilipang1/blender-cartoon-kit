# Shared by probe + render: rebuild the camera's f-stop curve from world._focus's own keys only (even frames, 4.5/6/8),
# dropping the camera rig's f/128 keys that made the Bezier swing to f/0 / f/128 on odd frames. -> {frame: (old, new)}
import bpy
def fix(sc):
    c = sc.camera.data; ad = c.animation_data
    if not (ad and ad.action): return {}
    from bpy_extras import anim_utils
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    fc = next((f for f in cb.fcurves if f.data_path == "dof.aperture_fstop"), None)
    if not fc: return {}
    good = [(k.co.x, k.co.y) for k in fc.keyframe_points if round(k.co.y, 2) in (4.5, 6.0, 8.0)]
    if not good: return {}
    old = {f: fc.evaluate(f) for f in range(sc.frame_start, sc.frame_end + 1)}
    cb.fcurves.remove(fc); fc = cb.fcurves.new("dof.aperture_fstop")
    for x, y in good: fc.keyframe_points.insert(x, y, options={'FAST'})
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    fc.update()
    return {f: (old[f], fc.evaluate(f)) for f in old}
if __name__ == "__main__":
    import sys
    ch = fix(bpy.context.scene); bad = [f for f, (o, n) in ch.items() if max(o, 0.01) / n > 1.35 or n / max(o, 0.01) > 1.35]
    print("BADF", bpy.path.basename(bpy.data.filepath), len(bad), ",".join(map(str, bad)))
