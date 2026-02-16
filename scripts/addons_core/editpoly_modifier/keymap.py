# SPDX-FileCopyrightText: 2024 Blender Authors
#
# SPDX-License-Identifier: GPL-2.0-or-later

"""
3ds Max-style keyboard shortcuts for EditPoly operations.

3ds Max EditPoly default shortcuts reference:
  1 - Vertex sub-object level
  2 - Edge sub-object level
  3 - Border sub-object level
  4 - Polygon (Face) sub-object level
  5 - Element sub-object level

  Shift+E / Alt+E - Extrude (context-sensitive based on sub-object level)
  Shift+X - Line Extrude (Extrude Along Spline)
  Ctrl+Shift+L - Line Loft

  Shift+Ctrl+C - Connect (edges)
  Shift+Ctrl+B - Chamfer / Bevel

  I - Inset (faces)
  Ctrl+W - Weld
  Shift+Ctrl+W - Target Weld

  Backspace - Remove (dissolve)
  Delete - Delete

  Ctrl+B - Bridge
  Ctrl+P - Cap (patch holes)

  Alt+H - Hinge From Edge
  Ctrl+D - Detach

  Alt+F - Flip Normals
  Alt+P - Make Planar

  Shift+Ctrl+S - Slice Plane

  Ctrl+G - Grow Selection
  Ctrl+Shift+G - Shrink Selection

  Alt+L - Select Edge Loop (in edge mode)
  Alt+R - Select Edge Ring (in edge mode)

  Ctrl+T - Tessellate

  Ctrl+Shift+E - Select Element (in element mode)
"""

import bpy

# Store keymaps for cleanup
addon_keymaps = []


def register():
    wm = bpy.context.window_manager
    if wm.keyconfigs.addon is None:
        return

    km = wm.keyconfigs.addon.keymaps.new(
        name='Mesh', space_type='EMPTY'
    )

    # -----------------------------------------------------------
    # Sub-Object Levels (1-5) - exactly matching 3ds Max
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.set_sub_object_level', 'ONE', 'PRESS'
    )
    kmi.properties.level = 1  # Vertex

    kmi = km.keymap_items.new(
        'editpoly.set_sub_object_level', 'TWO', 'PRESS'
    )
    kmi.properties.level = 2  # Edge

    kmi = km.keymap_items.new(
        'editpoly.set_sub_object_level', 'THREE', 'PRESS'
    )
    kmi.properties.level = 3  # Border

    kmi = km.keymap_items.new(
        'editpoly.set_sub_object_level', 'FOUR', 'PRESS'
    )
    kmi.properties.level = 4  # Polygon/Face

    kmi = km.keymap_items.new(
        'editpoly.set_sub_object_level', 'FIVE', 'PRESS'
    )
    kmi.properties.level = 5  # Element

    # -----------------------------------------------------------
    # Extrude - Shift+E (3ds Max standard)
    # Context-sensitive: works on faces, edges, or verts
    # -----------------------------------------------------------

    # Face extrude - Shift+E in face mode
    kmi = km.keymap_items.new(
        'editpoly.extrude_face', 'E', 'PRESS', shift=True
    )

    # Edge extrude - Alt+E
    kmi = km.keymap_items.new(
        'editpoly.extrude_edge', 'E', 'PRESS', alt=True
    )

    # Vertex extrude - Ctrl+Shift+E
    kmi = km.keymap_items.new(
        'editpoly.extrude_vertex', 'E', 'PRESS', ctrl=True, shift=True
    )

    # -----------------------------------------------------------
    # Line Extrude - Shift+X (Extrude Along Spline)
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.line_extrude', 'X', 'PRESS', shift=True
    )

    # -----------------------------------------------------------
    # Line Loft - Ctrl+Shift+L
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.line_loft', 'L', 'PRESS', ctrl=True, shift=True
    )

    # -----------------------------------------------------------
    # Connect - Ctrl+Shift+C (edges and verts)
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.connect_edges', 'C', 'PRESS', ctrl=True, shift=True
    )

    kmi = km.keymap_items.new(
        'editpoly.connect_verts', 'C', 'PRESS', ctrl=True
    )

    # -----------------------------------------------------------
    # Chamfer/Bevel - Ctrl+Shift+B
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.chamfer_edge', 'B', 'PRESS', ctrl=True, shift=True
    )

    kmi = km.keymap_items.new(
        'editpoly.chamfer_vertex', 'B', 'PRESS', alt=True, shift=True
    )

    # -----------------------------------------------------------
    # Inset - I (3ds Max standard)
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.inset_face', 'I', 'PRESS'
    )

    # -----------------------------------------------------------
    # Weld - Ctrl+W
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.weld', 'W', 'PRESS', ctrl=True
    )

    # -----------------------------------------------------------
    # Target Weld - Ctrl+Shift+W
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.target_weld', 'W', 'PRESS', ctrl=True, shift=True
    )

    # -----------------------------------------------------------
    # Remove (Dissolve) - Backspace (3ds Max: Remove)
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.remove', 'BACK_SPACE', 'PRESS'
    )

    # -----------------------------------------------------------
    # Bridge - Ctrl+B
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.bridge', 'B', 'PRESS', ctrl=True
    )

    # -----------------------------------------------------------
    # Cap - Ctrl+P
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.cap', 'P', 'PRESS', ctrl=True
    )

    # -----------------------------------------------------------
    # Hinge From Edge - Alt+H
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.hinge_from_edge', 'H', 'PRESS', alt=True
    )

    # -----------------------------------------------------------
    # Detach - Ctrl+D
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.detach', 'D', 'PRESS', ctrl=True
    )

    # -----------------------------------------------------------
    # Flip Normals - Alt+F
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.flip_normals', 'F', 'PRESS', alt=True
    )

    # -----------------------------------------------------------
    # Make Planar - Alt+P
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.make_planar', 'P', 'PRESS', alt=True
    )

    # -----------------------------------------------------------
    # Slice Plane - Ctrl+Shift+S
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.slice_plane', 'S', 'PRESS', ctrl=True, shift=True
    )

    # -----------------------------------------------------------
    # Grow / Shrink Selection - Ctrl+Numpad+/- (3ds Max style)
    # Also mapped to Ctrl+G / Ctrl+Shift+G for convenience
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.grow_selection', 'NUMPAD_PLUS', 'PRESS', ctrl=True
    )

    kmi = km.keymap_items.new(
        'editpoly.shrink_selection', 'NUMPAD_MINUS', 'PRESS', ctrl=True
    )

    kmi = km.keymap_items.new(
        'editpoly.grow_selection', 'G', 'PRESS', ctrl=True
    )

    kmi = km.keymap_items.new(
        'editpoly.shrink_selection', 'G', 'PRESS', ctrl=True, shift=True
    )

    # -----------------------------------------------------------
    # Select Edge Loop / Ring - Alt+L / Alt+R
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.select_edge_loop', 'L', 'PRESS', alt=True
    )

    kmi = km.keymap_items.new(
        'editpoly.select_edge_ring', 'R', 'PRESS', alt=True
    )

    # -----------------------------------------------------------
    # Tessellate - Ctrl+T
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.tessellate', 'T', 'PRESS', ctrl=True
    )

    # -----------------------------------------------------------
    # Collapse - Ctrl+Alt+C
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.collapse', 'C', 'PRESS', ctrl=True, alt=True
    )

    # -----------------------------------------------------------
    # Select Element - Ctrl+Shift+E (when in element mode)
    # -----------------------------------------------------------

    kmi = km.keymap_items.new(
        'editpoly.select_element', 'E', 'PRESS', ctrl=True, shift=True, alt=True
    )

    # -----------------------------------------------------------
    # Enter/Exit EditPoly
    # -----------------------------------------------------------

    # Enter EditPoly: Tab (when object is selected with editpoly state)
    # This is handled by Blender's default Tab for edit mode

    addon_keymaps.append((km, km.keymap_items[:]))


def unregister():
    for km, items in addon_keymaps:
        for kmi in items:
            km.keymap_items.remove(kmi)
    addon_keymaps.clear()
