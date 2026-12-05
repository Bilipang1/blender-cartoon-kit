"""Cartoon Kit: a sidebar tab (3D Viewport > N panel > Cartoon Kit) that builds the kit's props and its character
library. The scripts under skill/ stay plain Python files, so they also run from the command line (see README)."""
import importlib
import os
import subprocess
import sys
import time

import bpy

KIT = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(KIT, "skill")
OBJECTS = os.path.join(SKILL, "assets", "objects")
CAST = os.path.join(SKILL, "characters", "cast.py")
LIBRARY = os.path.join(SKILL, "characters", "library.blend")
# the folders a prop script imports from (the same ones skill/assets/objects/show.py sets)
PATHS = [os.path.join(SKILL, *p.split("/")) for p in ("assets/objects", "assets/tex_pack", "world", "look")]

_items = []      # Blender needs the enum strings kept alive


def prop_items(self, context):
    if not _items:
        names = sorted(f[:-3] for f in os.listdir(OBJECTS) if f.endswith(".py") and f not in ("show.py", "drawn.py"))
        _items.extend((n, n.replace("_", " ").title(), "Build the %s demo set" % n.replace("_", " ")) for n in names)
    return _items


def use_kit_paths():
    # shortcut: the kit's scripts find each other through sys.path and CARTOON_KIT; a package layout would remove both
    os.environ.setdefault("CARTOON_KIT", KIT)
    for p in PATHS:
        if p not in sys.path:
            sys.path.insert(0, p)


def build_prop(name):
    """build one prop's demo set in the current scene; returns the objects made"""
    use_kit_paths()
    return importlib.import_module(name).demo()


def cast_command():
    """the background Blender run that builds skill/characters/library.blend (about a minute)"""
    return [bpy.app.binary_path, "-b", "--factory-startup", "--python", CAST, "--", "build"]


class CARTOONKIT_OT_build_prop(bpy.types.Operator):
    bl_idname = "cartoon_kit.build_prop"
    bl_label = "Build Prop"
    bl_description = "Build the chosen prop's demo set in this scene"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        name = context.scene.cartoon_kit_prop
        try:
            made = build_prop(name)
        except Exception as e:
            self.report({"ERROR"}, "%s failed: %s" % (name, e))
            return {"CANCELLED"}
        self.report({"INFO"}, "Built %s: %d objects" % (name, len(made)))
        return {"FINISHED"}


class CARTOONKIT_OT_build_cast(bpy.types.Operator):
    bl_idname = "cartoon_kit.build_cast"
    bl_label = "Build Character Library"
    bl_description = "Draw every character into library.blend in a background Blender (about a minute)"

    _proc = None
    _timer = None
    _start = 0.0

    def execute(self, context):
        self._start = time.time()
        env = dict(os.environ, CARTOON_KIT=KIT)
        self._proc = subprocess.Popen(cast_command(), cwd=KIT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self._timer = context.window_manager.event_timer_add(1.0, window=context.window)
        context.window_manager.modal_handler_add(self)
        self.report({"INFO"}, "Building the character library in the background...")
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        if event.type != "TIMER" or self._proc.poll() is None:
            return {"PASS_THROUGH"}
        context.window_manager.event_timer_remove(self._timer)
        if os.path.exists(LIBRARY) and os.path.getmtime(LIBRARY) >= self._start:      # saved before the sheets, which need a system Python with Pillow
            self.report({"INFO"}, "Character library ready: " + LIBRARY)
            return {"FINISHED"}
        self.report({"ERROR"}, "The character build failed (exit %d)" % self._proc.returncode)
        return {"CANCELLED"}


class CARTOONKIT_PT_main(bpy.types.Panel):
    bl_label = "Cartoon Kit"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Cartoon Kit"

    def draw(self, context):
        layout = self.layout
        if context.scene is None:
            return
        box = layout.box()
        box.label(text="Props", icon="MESH_CUBE")
        box.prop(context.scene, "cartoon_kit_prop", text="")
        box.operator(CARTOONKIT_OT_build_prop.bl_idname, icon="ADD")
        box = layout.box()
        box.label(text="Characters", icon="ARMATURE_DATA")
        box.operator(CARTOONKIT_OT_build_cast.bl_idname, icon="COMMUNITY")
        box.label(text="Library: " + ("built" if os.path.exists(LIBRARY) else "not built yet"))


classes = (CARTOONKIT_OT_build_prop, CARTOONKIT_OT_build_cast, CARTOONKIT_PT_main)


def register():
    for c in classes:
        bpy.utils.register_class(c)
    bpy.types.Scene.cartoon_kit_prop = bpy.props.EnumProperty(name="Prop", items=prop_items)


def unregister():
    del bpy.types.Scene.cartoon_kit_prop
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
