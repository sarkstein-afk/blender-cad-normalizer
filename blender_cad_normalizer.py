# -*- coding: utf-8 -*-
"""
Blender CAD Normalizer Lite (MIT Open-Source Add-on for Blender 4.2 - 4.5+)
One-click millimeter-to-meter scaling & Z=0 floor grounding for imported FreeCAD / SolidWorks / Fusion 360 STL & OBJ meshes.

Looking for 14 pure procedural industrial/FDM shaders, 3 studio lighting rigs, 360-deg turntable + exploded view automation,
and 36 Asset-Browser hardware KitBash parts?
Check the full commercial Blender Hardware Artist Bundle:
  https://sarkstein-afk.github.io/xuanchuang-3d-studio/#bundles
"""

bl_info = {
    "name": "CAD Normalizer Lite (mm to m + Ground Z=0)",
    "author": "XuanChuang Industrial Digital Studio",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar (N) > CAD Lite",
    "description": "One-click mm-to-m scale fix, XY centering, and Z=0 grounding for CAD STL/OBJ imports.",
    "category": "Object",
}

import bpy
from mathutils import Vector


class CADLITE_OT_Normalize(bpy.types.Operator):
    bl_idname = "cadlite.normalize_selected"
    bl_label = "Fix CAD Scale (mm -> m) & Ground Z=0"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        objs = [o for o in context.selected_objects if o.type == "MESH"]
        if not objs:
            self.report({"WARNING"}, "Select at least one mesh object.")
            return {"CANCELLED"}
        max_dim = max(max(o.dimensions) for o in objs)
        sf = 0.001 if max_dim > 2.0 else 1.0
        for o in objs:
            o.scale = (o.scale.x * sf, o.scale.y * sf, o.scale.z * sf)
        bpy.context.view_layer.update()
        xs, ys, zs = [], [], []
        for o in objs:
            for c in o.bound_box:
                wc = o.matrix_world @ Vector(c)
                xs.append(wc.x); ys.append(wc.y); zs.append(wc.z)
        cx, cy, zmin = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys)), min(zs)
        for o in objs:
            o.location.x -= cx; o.location.y -= cy; o.location.z -= zmin
        self.report({"INFO"}, f"Normalized {len(objs)} CAD meshes (scale={sf}) grounded on Z=0.")
        return {"FINISHED"}


class CADLITE_PT_Panel(bpy.types.Panel):
    bl_label = "CAD Normalizer Lite"
    bl_idname = "CADLITE_PT_Panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "CAD Lite"

    def draw(self, context):
        self.layout.operator("cadlite.normalize_selected", icon="OBJECT_ORIGIN")


def register():
    bpy.utils.register_class(CADLITE_OT_Normalize)
    bpy.utils.register_class(CADLITE_PT_Panel)


def unregister():
    bpy.utils.unregister_class(CADLITE_PT_Panel)
    bpy.utils.unregister_class(CADLITE_OT_Normalize)
