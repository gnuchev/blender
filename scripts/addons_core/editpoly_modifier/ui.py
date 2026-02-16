# SPDX-FileCopyrightText: 2024 Blender Authors
#
# SPDX-License-Identifier: GPL-2.0-or-later

"""
EditPoly UI - 3ds Max-style panel layout for the EditPoly modifier.

The panel is organized to match 3ds Max's EditPoly rollout structure:
  - Selection rollout (sub-object levels, selection tools)
  - Edit Geometry rollout (editing operations)
  - Edit Polygons/Edges/Vertices rollout (context-sensitive tools)
"""

import bpy


# ===================================================================
# Main EditPoly Panel (Sidebar N-Panel)
# ===================================================================

class EDITPOLY_PT_main(bpy.types.Panel):
    bl_label = "EditPoly"
    bl_idname = "EDITPOLY_PT_main"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "EditPoly"

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj is not None and obj.type == 'MESH'

    def draw(self, context):
        layout = self.layout
        obj = context.active_object
        state = obj.editpoly_state

        # Modifier header
        row = layout.row(align=True)
        if state.is_editpoly_active:
            row.operator("editpoly.exit", text="Exit EditPoly", icon='CANCEL')
        else:
            row.operator("editpoly.enter", text="Enter EditPoly", icon='EDITMODE_HLT')

        row = layout.row(align=True)
        row.operator("editpoly.add_modifier", text="Add EditPoly", icon='MODIFIER')


# ===================================================================
# Selection Sub-Panel (3ds Max: Selection rollout)
# ===================================================================

class EDITPOLY_PT_selection(bpy.types.Panel):
    bl_label = "Selection"
    bl_idname = "EDITPOLY_PT_selection"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "EditPoly"
    bl_parent_id = "EDITPOLY_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def draw(self, context):
        layout = self.layout
        obj = context.active_object
        state = obj.editpoly_state

        # Sub-object level buttons (matching 3ds Max layout)
        row = layout.row(align=True)

        level = state.sub_object_level

        # Vertex (1)
        sub = row.operator("editpoly.set_sub_object_level", text="",
                           icon='VERTEXSEL', depress=(level == 1))
        sub.level = 1

        # Edge (2)
        sub = row.operator("editpoly.set_sub_object_level", text="",
                           icon='EDGESEL', depress=(level == 2))
        sub.level = 2

        # Border (3)
        sub = row.operator("editpoly.set_sub_object_level", text="",
                           icon='MOD_EDGESPLIT', depress=(level == 3))
        sub.level = 3

        # Polygon (4)
        sub = row.operator("editpoly.set_sub_object_level", text="",
                           icon='FACESEL', depress=(level == 4))
        sub.level = 4

        # Element (5)
        sub = row.operator("editpoly.set_sub_object_level", text="",
                           icon='MESH_ICOSPHERE', depress=(level == 5))
        sub.level = 5

        # Level label
        level_names = {
            0: "Object",
            1: "Vertex (1)",
            2: "Edge (2)",
            3: "Border (3)",
            4: "Polygon (4)",
            5: "Element (5)",
        }
        layout.label(text=f"Level: {level_names.get(level, '?')}")

        # Selection tools
        col = layout.column(align=True)

        row = col.row(align=True)
        row.operator("editpoly.grow_selection", text="Grow", icon='ADD')
        row.operator("editpoly.shrink_selection", text="Shrink", icon='REMOVE')

        if level == 2 or level == 3:
            row = col.row(align=True)
            row.operator("editpoly.select_edge_loop", text="Loop", icon='CURVE_BEZCIRCLE')
            row.operator("editpoly.select_edge_ring", text="Ring", icon='CURVE_NCIRCLE')

        if level == 3:
            col.operator("editpoly.select_border", text="Select Open Borders",
                         icon='MESH_PLANE')

        if level == 5:
            col.operator("editpoly.select_element", text="Select Element",
                         icon='MESH_ICOSPHERE')


# ===================================================================
# Edit Geometry Sub-Panel (3ds Max: Edit Geometry rollout)
# ===================================================================

class EDITPOLY_PT_edit_geometry(bpy.types.Panel):
    bl_label = "Edit Geometry"
    bl_idname = "EDITPOLY_PT_edit_geometry"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "EditPoly"
    bl_parent_id = "EDITPOLY_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def draw(self, context):
        layout = self.layout
        obj = context.active_object
        state = obj.editpoly_state
        level = state.sub_object_level

        col = layout.column(align=True)

        # Common tools
        col.label(text="Transform:")
        row = col.row(align=True)
        row.operator("editpoly.make_planar", text="Make Planar", icon='MESH_PLANE')

        col.separator()
        col.label(text="Topology:")

        row = col.row(align=True)
        row.operator("editpoly.slice_plane", text="Slice Plane", icon='MOD_BOOLEAN')
        row.operator("editpoly.tessellate", text="Tessellate", icon='MOD_TRIANGULATE')

        col.separator()

        row = col.row(align=True)
        row.operator("editpoly.collapse", text="Collapse", icon='FULLSCREEN_EXIT')
        row.operator("editpoly.remove", text="Remove", icon='PANEL_CLOSE')

        col.separator()
        col.operator("editpoly.detach", text="Detach", icon='UNLINKED')
        col.operator("editpoly.flip_normals", text="Flip Normals", icon='NORMALS_FACE')


# ===================================================================
# Context-Sensitive Tools Panel
# ===================================================================

class EDITPOLY_PT_tools_vertex(bpy.types.Panel):
    bl_label = "Edit Vertices"
    bl_idname = "EDITPOLY_PT_tools_vertex"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "EditPoly"
    bl_parent_id = "EDITPOLY_PT_main"

    @classmethod
    def poll(cls, context):
        if context.mode != 'EDIT_MESH':
            return False
        obj = context.active_object
        return obj and obj.editpoly_state.sub_object_level == 1

    def draw(self, context):
        layout = self.layout
        col = layout.column(align=True)

        col.operator("editpoly.extrude_vertex", text="Extrude", icon='ORIENTATION_NORMAL')
        col.operator("editpoly.chamfer_vertex", text="Chamfer", icon='MOD_BEVEL')

        col.separator()
        col.operator("editpoly.weld", text="Weld", icon='AUTOMERGE_ON')
        col.operator("editpoly.target_weld", text="Target Weld", icon='SNAP_VERTEX')
        col.operator("editpoly.connect_verts", text="Connect", icon='SNAP_MIDPOINT')


class EDITPOLY_PT_tools_edge(bpy.types.Panel):
    bl_label = "Edit Edges"
    bl_idname = "EDITPOLY_PT_tools_edge"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "EditPoly"
    bl_parent_id = "EDITPOLY_PT_main"

    @classmethod
    def poll(cls, context):
        if context.mode != 'EDIT_MESH':
            return False
        obj = context.active_object
        return obj and obj.editpoly_state.sub_object_level in {2, 3}

    def draw(self, context):
        layout = self.layout
        col = layout.column(align=True)

        col.operator("editpoly.extrude_edge", text="Extrude", icon='ORIENTATION_NORMAL')
        col.operator("editpoly.chamfer_edge", text="Chamfer", icon='MOD_BEVEL')
        col.operator("editpoly.connect_edges", text="Connect", icon='SNAP_MIDPOINT')

        col.separator()
        col.operator("editpoly.bridge", text="Bridge", icon='SURFACE_NSURFACE')
        col.operator("editpoly.cap", text="Cap", icon='MESH_PLANE')
        col.operator("editpoly.weld", text="Weld", icon='AUTOMERGE_ON')

        col.separator()
        col.label(text="Advanced:")
        col.operator("editpoly.line_extrude", text="Line Extrude", icon='IPO_LINEAR')
        col.operator("editpoly.line_loft", text="Line Loft", icon='SURFACE_NSURFACE')


class EDITPOLY_PT_tools_face(bpy.types.Panel):
    bl_label = "Edit Polygons"
    bl_idname = "EDITPOLY_PT_tools_face"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "EditPoly"
    bl_parent_id = "EDITPOLY_PT_main"

    @classmethod
    def poll(cls, context):
        if context.mode != 'EDIT_MESH':
            return False
        obj = context.active_object
        return obj and obj.editpoly_state.sub_object_level in {4, 5}

    def draw(self, context):
        layout = self.layout
        col = layout.column(align=True)

        col.operator("editpoly.extrude_face", text="Extrude", icon='ORIENTATION_NORMAL')
        col.operator("editpoly.inset_face", text="Inset", icon='FULLSCREEN_EXIT')
        col.operator("editpoly.hinge_from_edge", text="Hinge From Edge",
                      icon='DRIVER_ROTATIONAL_DIFFERENCE')

        col.separator()
        col.operator("editpoly.bridge", text="Bridge", icon='SURFACE_NSURFACE')

        col.separator()
        col.label(text="Advanced:")
        col.operator("editpoly.line_extrude", text="Line Extrude", icon='IPO_LINEAR')
        col.operator("editpoly.line_loft", text="Line Loft", icon='SURFACE_NSURFACE')

        col.separator()
        col.operator("editpoly.detach", text="Detach", icon='UNLINKED')
        col.operator("editpoly.flip_normals", text="Flip", icon='NORMALS_FACE')


# ===================================================================
# Shortcut Reference Panel
# ===================================================================

class EDITPOLY_PT_shortcuts(bpy.types.Panel):
    bl_label = "3ds Max Shortcuts"
    bl_idname = "EDITPOLY_PT_shortcuts"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "EditPoly"
    bl_parent_id = "EDITPOLY_PT_main"
    bl_options = {'DEFAULT_CLOSED'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def draw(self, context):
        layout = self.layout
        col = layout.column(align=True)
        col.scale_y = 0.8

        col.label(text="Sub-Object Levels:")
        col.label(text="  1 = Vertex")
        col.label(text="  2 = Edge")
        col.label(text="  3 = Border")
        col.label(text="  4 = Polygon")
        col.label(text="  5 = Element")

        col.separator()
        col.label(text="Editing:")
        col.label(text="  Shift+E = Extrude Faces")
        col.label(text="  Alt+E = Extrude Edges")
        col.label(text="  Shift+X = Line Extrude")
        col.label(text="  Ctrl+Shift+L = Line Loft")
        col.label(text="  I = Inset")
        col.label(text="  Ctrl+Shift+C = Connect Edges")
        col.label(text="  Ctrl+C = Connect Verts")
        col.label(text="  Ctrl+Shift+B = Chamfer Edge")
        col.label(text="  Alt+Shift+B = Chamfer Vertex")

        col.separator()
        col.label(text="Selection:")
        col.label(text="  Ctrl+Num+ = Grow")
        col.label(text="  Ctrl+Num- = Shrink")
        col.label(text="  Alt+L = Edge Loop")
        col.label(text="  Alt+R = Edge Ring")

        col.separator()
        col.label(text="Operations:")
        col.label(text="  Ctrl+W = Weld")
        col.label(text="  Ctrl+Shift+W = Target Weld")
        col.label(text="  Ctrl+B = Bridge")
        col.label(text="  Ctrl+P = Cap")
        col.label(text="  Alt+H = Hinge From Edge")
        col.label(text="  Ctrl+D = Detach")
        col.label(text="  Backspace = Remove")
        col.label(text="  Alt+F = Flip Normals")
        col.label(text="  Alt+P = Make Planar")
        col.label(text="  Ctrl+Shift+S = Slice Plane")
        col.label(text="  Ctrl+T = Tessellate")


# ===================================================================
# Right-Click Context Menu (3ds Max Quad Menu equivalent)
# ===================================================================

def editpoly_context_menu(self, context):
    """Add EditPoly operations to the right-click context menu in edit mode."""
    if context.mode != 'EDIT_MESH':
        return

    obj = context.active_object
    if not obj:
        return

    state = obj.editpoly_state
    if not state.is_editpoly_active:
        return

    layout = self.layout
    layout.separator()
    layout.label(text="EditPoly", icon='EDITMODE_HLT')

    level = state.sub_object_level

    if level == 1:
        layout.operator("editpoly.extrude_vertex", text="Extrude Vertex")
        layout.operator("editpoly.chamfer_vertex", text="Chamfer")
        layout.operator("editpoly.weld", text="Weld")
        layout.operator("editpoly.target_weld", text="Target Weld")
        layout.operator("editpoly.connect_verts", text="Connect")
        layout.operator("editpoly.remove", text="Remove")
    elif level in {2, 3}:
        layout.operator("editpoly.extrude_edge", text="Extrude Edge")
        layout.operator("editpoly.chamfer_edge", text="Chamfer")
        layout.operator("editpoly.connect_edges", text="Connect")
        layout.operator("editpoly.bridge", text="Bridge")
        layout.operator("editpoly.weld", text="Weld")
        layout.operator("editpoly.line_extrude", text="Line Extrude")
        layout.operator("editpoly.line_loft", text="Line Loft")
        layout.operator("editpoly.remove", text="Remove")
    elif level in {4, 5}:
        layout.operator("editpoly.extrude_face", text="Extrude Polygon")
        layout.operator("editpoly.inset_face", text="Inset")
        layout.operator("editpoly.hinge_from_edge", text="Hinge From Edge")
        layout.operator("editpoly.bridge", text="Bridge")
        layout.operator("editpoly.line_extrude", text="Line Extrude")
        layout.operator("editpoly.line_loft", text="Line Loft")
        layout.operator("editpoly.detach", text="Detach")
        layout.operator("editpoly.flip_normals", text="Flip Normals")
        layout.operator("editpoly.remove", text="Remove")


# ===================================================================
# Registration
# ===================================================================

classes = (
    EDITPOLY_PT_main,
    EDITPOLY_PT_selection,
    EDITPOLY_PT_edit_geometry,
    EDITPOLY_PT_tools_vertex,
    EDITPOLY_PT_tools_edge,
    EDITPOLY_PT_tools_face,
    EDITPOLY_PT_shortcuts,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

    # Add to right-click context menu
    bpy.types.VIEW3D_MT_edit_mesh_context_menu.append(editpoly_context_menu)


def unregister():
    bpy.types.VIEW3D_MT_edit_mesh_context_menu.remove(editpoly_context_menu)

    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
