# SPDX-FileCopyrightText: 2024 Blender Authors
#
# SPDX-License-Identifier: GPL-2.0-or-later

bl_info = {
    "name": "EditPoly Modifier (3ds Max Style)",
    "author": "Blender Foundation",
    "version": (1, 0, 0),
    "blender": (5, 0, 0),
    "location": "3D Viewport > Sidebar > EditPoly",
    "description": "3ds Max-style EditPoly modifier with sub-object levels, "
                   "line extrude, line loft, and Max keyboard shortcuts",
    "support": 'OFFICIAL',
    "category": "Mesh",
}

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
