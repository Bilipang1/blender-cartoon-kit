"""Grab viewport frames of the open timeline (Blender B) into a VideoHub live project (user 2026-12-04: VideoHub preview, no render).
Run INSIDE Blender (python skill/film/b2.py <a file that does: H = runpy.run_path(<this>); result = H["grab"](film, frames)>).
  grab("peegun", range(0, 69), scenes=[{"name": "s01", "t0": 0, "t1": 2.3}])  -> <VideoHub>/films/peegun-blender/frames/f0000.png ...
Writes index.html (hub_page.html), frames.json (fps 30, the film's length from the timeline, which frames exist), audio/mix.wav."""
import os, json, shutil, time

HUB = os.environ.get("VIDEOHUB_FILMS", os.path.join(os.path.expanduser("~"), "VideoHub", "films"))
HERE = os.path.dirname(os.path.abspath(__file__))


def grab(film, frames, scenes=None, pct=50):
    import bpy
    sc = bpy.context.scene; root = os.path.join(HUB, f"{film}-blender"); fd = os.path.join(root, "frames"); os.makedirs(fd, exist_ok=True)
    os.makedirs(os.path.join(root, "audio"), exist_ok=True)
    src = os.path.join(HERE, "..", "..", "films", film)
    if not os.path.exists(os.path.join(root, "audio", "mix.wav")): shutil.copy(os.path.join(src, "voice.wav"), os.path.join(root, "audio", "mix.wav"))
    shutil.copy(os.path.join(HERE, "hub_page.html"), os.path.join(root, "index.html"))
    keep_pct, keep_end = sc.render.resolution_percentage, sc.frame_end
    sc.render.resolution_percentage = pct; sc.render.image_settings.file_format = "PNG"; n = 0
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type != "VIEW_3D": continue
            reg = next(r for r in a.regions if r.type == "WINDOW"); r3 = a.spaces.active.region_3d; keep = r3.view_perspective
            r3.view_perspective = "CAMERA"
            try:
                for f in frames:
                    sc.frame_set(int(f)); sc.render.filepath = os.path.join(fd, f"f{int(f):04d}.png")
                    with bpy.context.temp_override(window=w, area=a, region=reg): bpy.ops.render.opengl(write_still=True, view_context=True)
                    n += 1
            finally:
                r3.view_perspective = keep; sc.render.resolution_percentage = keep_pct
            break
        break
    have = sorted(int(x[1:5]) for x in os.listdir(fd) if x.startswith("f") and x.endswith(".png"))
    W, H = round(sc.render.resolution_x * pct / 100), round(sc.render.resolution_y * pct / 100)
    m = {"fps": 30, "frames": max(keep_end + 1, have[-1] + 1), "w": W, "h": H, "have": have, "stamp": int(time.time()), "scenes": scenes or []}
    json.dump(m, open(os.path.join(root, "frames.json"), "w"))
    json.dump({"width": W, "height": H}, open(os.path.join(root, "data.json"), "w"))
    return {"grabbed": n, "have": len(have), "root": root}
