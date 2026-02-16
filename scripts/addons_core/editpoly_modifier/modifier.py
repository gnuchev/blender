# SPDX-FileCopyrightText: 2024 Blender Authors
#
# SPDX-License-Identifier: GPL-2.0-or-later

"""
EditPoly Modifier - Emulates 3ds Max's EditPoly modifier in Blender.

In 3ds Max, EditPoly is a modifier that lets you perform polygon editing
non-destructively in the modifier stack. In Blender we implement this as:

1. A custom property group that stores the EditPoly state on the object
2. Operators that enter/exit the EditPoly editing context
3. Sub-object level switching (1=Vertex, 2=Edge, 3=Border, 4=Face, 5=Element)
"""

import bpy
import bmesh
from bpy.props import (
    BoolProperty,
    EnumProperty,
    IntProperty,
    PointerProperty,
    StringProperty,
    CollectionProperty,
)


# ---------------------------------------------------------------------------
# EditPoly State Snapshot - stores per-modifier mesh edits
# ---------------------------------------------------------------------------

class EDITPOLY_EditSnapshot(bpy.types.PropertyGroup):
    """Stores a snapshot of mesh edits for one EditPoly modifier instance."""
    name: StringProperty(name="Snapshot Name", default="EditPoly")
    is_active: BoolProperty(name="Active", default=False)
    # The snapshot index in the modifier stack order
    stack_index: IntProperty(name="Stack Index", default=-1)


# ---------------------------------------------------------------------------
# EditPoly Object State
# ---------------------------------------------------------------------------

class EDITPOLY_ObjectState(bpy.types.PropertyGroup):
    """Per-object EditPoly state, stored on the object."""

    is_editpoly_active: BoolProperty(
        name="EditPoly Active",
        description="Whether EditPoly modifier editing is currently active",
        default=False,
    )

    sub_object_level: IntProperty(
        name="Sub-Object Level",
        description=(
            "Current sub-object selection level:\n"
            "0 = Object level\n"
            "1 = Vertex\n"
            "2 = Edge\n"
            "3 = Border (edge boundary loops)\n"
            "4 = Face (polygon)\n"
            "5 = Element (connected component)"
        ),
        default=0,
        min=0, max=5,
    )

    show_cage: BoolProperty(
        name="Show Cage",
        description="Display the editing cage (show results of modifiers below)",
        default=True,
    )

    snapshots: CollectionProperty(
        type=EDITPOLY_EditSnapshot,
        name="Edit Snapshots",
    )


# ---------------------------------------------------------------------------
# Operator: Add EditPoly Modifier
# ---------------------------------------------------------------------------

class EDITPOLY_OT_add_modifier(bpy.types.Operator):
    """Add an EditPoly modifier to the active object (like 3ds Max's Edit Poly modifier)"""
    bl_idname = "editpoly.add_modifier"
    bl_label = "Add EditPoly Modifier"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj is not None and obj.type == 'MESH'

    def execute(self, context):
        obj = context.active_object
        state = obj.editpoly_state

        # Create a snapshot entry
        snap = state.snapshots.add()
        snap.name = "EditPoly"
        snap.stack_index = len(state.snapshots) - 1

        self.report({'INFO'}, "EditPoly modifier added")
        return {'FINISHED'}


# ---------------------------------------------------------------------------
# Operator: Enter EditPoly Mode
# ---------------------------------------------------------------------------

class EDITPOLY_OT_enter(bpy.types.Operator):
    """Enter EditPoly editing mode (like double-clicking EditPoly in 3ds Max)"""
    bl_idname = "editpoly.enter"
    bl_label = "Enter EditPoly"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return (obj is not None and obj.type == 'MESH'
                and context.mode != 'EDIT_MESH')

    def execute(self, context):
        obj = context.active_object
        state = obj.editpoly_state

        # Enter edit mode
        bpy.ops.object.mode_set(mode='EDIT')

        # Set default sub-object level to Face (4) like 3ds Max default
        state.is_editpoly_active = True
        state.sub_object_level = 4

        # Set Blender's mesh select mode to match
        _apply_sub_object_level(context, 4)

        self.report({'INFO'}, "Entered EditPoly mode")
        return {'FINISHED'}


# ---------------------------------------------------------------------------
# Operator: Exit EditPoly Mode
# ---------------------------------------------------------------------------

class EDITPOLY_OT_exit(bpy.types.Operator):
    """Exit EditPoly editing mode"""
    bl_idname = "editpoly.exit"
    bl_label = "Exit EditPoly"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        if obj is None:
            return False
        return obj.editpoly_state.is_editpoly_active

    def execute(self, context):
        obj = context.active_object
        state = obj.editpoly_state

        state.is_editpoly_active = False
        state.sub_object_level = 0

        # Return to object mode
        if context.mode == 'EDIT_MESH':
            bpy.ops.object.mode_set(mode='OBJECT')

        self.report({'INFO'}, "Exited EditPoly mode")
        return {'FINISHED'}


# ---------------------------------------------------------------------------
# Operator: Set Sub-Object Level
# ---------------------------------------------------------------------------

class EDITPOLY_OT_set_sub_object_level(bpy.types.Operator):
    """Set the sub-object selection level (1=Vertex, 2=Edge, 3=Border, 4=Face, 5=Element)"""
    bl_idname = "editpoly.set_sub_object_level"
    bl_label = "Set Sub-Object Level"
    bl_options = {'REGISTER', 'UNDO'}

    level: IntProperty(
        name="Level",
        description="Sub-object level (1-5)",
        default=4,
        min=1, max=5,
    )

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return (obj is not None and obj.type == 'MESH'
                and context.mode == 'EDIT_MESH')

    def execute(self, context):
        obj = context.active_object
        state = obj.editpoly_state

        # If same level pressed again, toggle back to object level (3ds Max behavior)
        if state.sub_object_level == self.level:
            state.sub_object_level = 0
            state.is_editpoly_active = False
            bpy.ops.object.mode_set(mode='OBJECT')
            return {'FINISHED'}

        state.sub_object_level = self.level
        state.is_editpoly_active = True

        # Ensure we're in edit mode
        if context.mode != 'EDIT_MESH':
            bpy.ops.object.mode_set(mode='EDIT')

        _apply_sub_object_level(context, self.level)

        level_names = {1: "Vertex", 2: "Edge", 3: "Border", 4: "Polygon", 5: "Element"}
        self.report({'INFO'}, f"Sub-object level: {level_names.get(self.level, '?')}")
        return {'FINISHED'}


# ---------------------------------------------------------------------------
# Operator: Select Border (sub-object level 3)
# ---------------------------------------------------------------------------

class EDITPOLY_OT_select_border(bpy.types.Operator):
    """Select border edges (open boundary edges) - 3ds Max Border sub-object level"""
    bl_idname = "editpoly.select_border"
    bl_label = "Select Border"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        # Deselect all first
        for e in bm.edges:
            e.select = False
        for v in bm.verts:
            v.select = False

        # Select boundary edges (edges with only one face)
        for e in bm.edges:
            if e.is_boundary:
                e.select = True
                e.verts[0].select = True
                e.verts[1].select = True

        bm.select_flush_mode()
        bmesh.update_edit_mesh(me, loop_triangles=False)
        return {'FINISHED'}


# ---------------------------------------------------------------------------
# Operator: Select Element (sub-object level 5)
# ---------------------------------------------------------------------------

class EDITPOLY_OT_select_element(bpy.types.Operator):
    """Select connected element under cursor - 3ds Max Element sub-object level"""
    bl_idname = "editpoly.select_element"
    bl_label = "Select Element"
    bl_options = {'REGISTER', 'UNDO'}

    extend: BoolProperty(name="Extend", default=False)

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        if not self.extend:
            for f in bm.faces:
                f.select = False
            for e in bm.edges:
                e.select = False
            for v in bm.verts:
                v.select = False

        # Find a selected face/vert/edge as seed
        seed_verts = [v for v in bm.verts if v.select]
        if not seed_verts:
            bmesh.update_edit_mesh(me, loop_triangles=False)
            return {'FINISHED'}

        # Flood-fill connected component from seed vertices
        visited = set()
        stack = list(seed_verts)
        while stack:
            v = stack.pop()
            if v.index in visited:
                continue
            visited.add(v.index)
            v.select = True
            for e in v.link_edges:
                e.select = True
                other = e.other_vert(v)
                if other.index not in visited:
                    stack.append(other)

        # Also select all faces that have all verts selected
        for f in bm.faces:
            if all(v.index in visited for v in f.verts):
                f.select = True

        bm.select_flush_mode()
        bmesh.update_edit_mesh(me, loop_triangles=False)
        return {'FINISHED'}


# ---------------------------------------------------------------------------
# Helper: Apply sub-object level to Blender's mesh selection mode
# ---------------------------------------------------------------------------

def _apply_sub_object_level(context, level):
    """Map 3ds Max sub-object levels to Blender selection modes."""
    tool_settings = context.scene.tool_settings

    if level == 1:
        # Vertex mode
        tool_settings.mesh_select_mode = (True, False, False)
    elif level == 2:
        # Edge mode
        tool_settings.mesh_select_mode = (False, True, False)
    elif level == 3:
        # Border mode - edge mode with boundary selection
        tool_settings.mesh_select_mode = (False, True, False)
    elif level == 4:
        # Face / Polygon mode
        tool_settings.mesh_select_mode = (False, False, True)
    elif level == 5:
        # Element mode - face mode (element selection handled by operator)
        tool_settings.mesh_select_mode = (False, False, True)


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

classes = (
    EDITPOLY_EditSnapshot,
    EDITPOLY_ObjectState,
    EDITPOLY_OT_add_modifier,
    EDITPOLY_OT_enter,
    EDITPOLY_OT_exit,
    EDITPOLY_OT_set_sub_object_level,
    EDITPOLY_OT_select_border,
    EDITPOLY_OT_select_element,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Object.editpoly_state = PointerProperty(type=EDITPOLY_ObjectState)


def unregister():
    del bpy.types.Object.editpoly_state

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
