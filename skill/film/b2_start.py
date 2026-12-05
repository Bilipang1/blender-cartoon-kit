"""BLENDER B (user 2026-12-04: "can you use like 2 blenders so no wait?"): a second Blender GUI with its MCP bridge on 9877.
   start:  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" --python skill/film/b2_start.py   (run in the background)
   prefs are never saved there, so the user's own Blender keeps 9876."""
# second Blender: MCP bridge on port 9877, prefs never saved (the user's own prefs keep 9876)
import bpy
bpy.context.preferences.use_preferences_save = False
for k in bpy.context.preferences.addons.keys():
    if k.endswith(".mcp") and "lab_blender_org" in k:
        bpy.context.preferences.addons[k].preferences.port = 9877
        bpy.context.preferences.addons[k].preferences.use_autostart = True
