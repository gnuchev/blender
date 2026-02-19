# SPDX-FileCopyrightText: 2024 EditPoly Team
#
# SPDX-License-Identifier: GPL-2.0-or-later

# Legacy bl_info for Blender 3.0 - 4.1 (ignored by Blender 4.2+ when
# blender_manifest.toml is present).
bl_info = {
    "name": "EditPoly Modifier (3ds Max Style)",
    "author": "EditPoly Team",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "3D Viewport > Sidebar > EditPoly",
    "description": "3ds Max-style EditPoly modifier with sub-object levels, "
                   "line extrude, line loft, and Max keyboard shortcuts",
    "warning": "",
    "category": "Mesh",
}

# Handle reload correctly when developing
if "bpy" in locals():
    import importlib
    if "operators" in locals():
        importlib.reload(operators)
    if "modifier" in locals():
        importlib.reload(modifier)
    if "ui" in locals():
        importlib.reload(ui)
    if "keymap" in locals():
        importlib.reload(keymap)
    if "preferences" in locals():
        importlib.reload(preferences)

import bpy

from . import operators
from . import modifier
from . import ui
from . import keymap
from . import preferences


def register():
    preferences.register()
    modifier.register()
    operators.register()
    ui.register()
    keymap.register()


def unregister():
    keymap.unregister()
    ui.unregister()
    operators.unregister()
    modifier.unregister()
    preferences.unregister()


if __name__ == "__main__":
    register()
