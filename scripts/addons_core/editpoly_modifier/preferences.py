# SPDX-FileCopyrightText: 2024 Blender Authors
#
# SPDX-License-Identifier: GPL-2.0-or-later

import bpy
from bpy.props import (
    BoolProperty,
    EnumProperty,
    FloatProperty,
    IntProperty,
)


class EditPolyPreferences(bpy.types.AddonPreferences):
    bl_idname = "editpoly_modifier"

    use_max_shortcuts: BoolProperty(
        name="Use 3ds Max Shortcuts",
        description="Enable 3ds Max-style keyboard shortcuts for polygon editing",
        default=True,
    )

    default_extrude_height: FloatProperty(
        name="Default Extrude Height",
        description="Default height for extrusion operations",
        default=0.0,
        soft_min=-10.0,
        soft_max=10.0,
    )

    line_extrude_segments: IntProperty(
        name="Line Extrude Default Segments",
        description="Default number of segments for line extrude",
        default=1,
        min=1,
        max=100,
    )

    loft_segments: IntProperty(
        name="Loft Default Segments",
        description="Default number of cross-section segments for loft",
        default=5,
        min=1,
        max=100,
    )

    selection_color_vertex: bpy.props.FloatVectorProperty(
        name="Vertex Selection Color",
        subtype='COLOR',
        size=3,
        default=(1.0, 0.0, 0.0),
        min=0.0, max=1.0,
    )

    selection_color_edge: bpy.props.FloatVectorProperty(
        name="Edge Selection Color",
        subtype='COLOR',
        size=3,
        default=(0.0, 0.5, 1.0),
        min=0.0, max=1.0,
    )

    selection_color_face: bpy.props.FloatVectorProperty(
        name="Face Selection Color",
        subtype='COLOR',
        size=3,
        default=(1.0, 0.5, 0.0),
        min=0.0, max=1.0,
    )

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True

        box = layout.box()
        box.label(text="Shortcuts", icon='KEYINGSET')
        box.prop(self, "use_max_shortcuts")

        box = layout.box()
        box.label(text="Defaults", icon='PREFERENCES')
        box.prop(self, "default_extrude_height")
        box.prop(self, "line_extrude_segments")
        box.prop(self, "loft_segments")

        box = layout.box()
        box.label(text="Selection Colors", icon='COLOR')
        box.prop(self, "selection_color_vertex")
        box.prop(self, "selection_color_edge")
        box.prop(self, "selection_color_face")


classes = (
    EditPolyPreferences,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
