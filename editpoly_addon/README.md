# EditPoly Modifier for Blender - 3ds Max Style Polygon Editing

A professional Blender addon that brings 3ds Max's EditPoly modifier workflow
to Blender, with exact keyboard shortcuts, sub-object levels, Line Extrude,
Line Loft, and the full suite of polygon editing tools.

## Features

### Sub-Object Levels (exactly matching 3ds Max)
- **1** = Vertex
- **2** = Edge
- **3** = Border (boundary edge loops)
- **4** = Polygon (face)
- **5** = Element (connected component)

Pressing the same number key again toggles back to Object level, matching 3ds Max behavior.

### Polygon Editing Tools
| Tool | Shortcut | Description |
|------|----------|-------------|
| Extrude Faces | `Shift+E` | Extrude faces (Group / Local Normal / By Polygon) |
| Extrude Edges | `Alt+E` | Extrude edges along averaged normal |
| Extrude Vertices | `Ctrl+Shift+E` | Extrude vertices along normal |
| **Line Extrude** | `Shift+X` | Interactive path-based extrude (3ds Max "Extrude Along Spline") |
| **Line Loft** | `Ctrl+Shift+L` | Create lofted surface between edge loops |
| Inset | `I` | Inset faces (Group or By Polygon) |
| Chamfer Edge | `Ctrl+Shift+B` | Chamfer/bevel edges with segments |
| Chamfer Vertex | `Alt+Shift+B` | Chamfer/bevel vertices with segments |
| Connect Edges | `Ctrl+Shift+C` | Connect edges with new edge loop |
| Connect Vertices | `Ctrl+C` | Connect vertices with new edges |
| Weld | `Ctrl+W` | Weld vertices to center |
| Target Weld | `Ctrl+Shift+W` | Weld to last selected vertex |
| Bridge | `Ctrl+B` | Bridge edge loops |
| Cap | `Ctrl+P` | Cap border holes |
| Hinge From Edge | `Alt+H` | Hinge faces from an edge |
| Detach | `Ctrl+D` | Detach faces as new object |
| Flip Normals | `Alt+F` | Flip face normals |
| Make Planar | `Alt+P` | Flatten to best-fit plane |
| Slice Plane | `Ctrl+Shift+S` | Cut mesh with a plane |
| Tessellate | `Ctrl+T` | Subdivide faces |
| Collapse | `Ctrl+Alt+C` | Collapse edges to center |
| Remove | `Backspace` | Dissolve (3ds Max "Remove") |

### Selection Tools
| Tool | Shortcut |
|------|----------|
| Grow Selection | `Ctrl+Numpad+` or `Ctrl+G` |
| Shrink Selection | `Ctrl+Numpad-` or `Ctrl+Shift+G` |
| Select Edge Loop | `Alt+L` |
| Select Edge Ring | `Alt+R` |

### Line Extrude (Extrude Along Spline)
- Click to place path points in the viewport
- Right-click or Enter to confirm the path
- Escape to cancel
- Supports **Taper** (scale along path) and **Twist** (rotation along path)
- Configurable number of segments between points

### Line Loft
- Select 2 or more edge loops
- Creates a smooth lofted surface between them
- Configurable segments, smoothing, normal direction, and end capping
- Automatic loop ordering and vertex alignment to prevent twisting

## Installation

### Method 1: Blender 4.2+ Extension (Recommended)
1. Open Blender
2. Go to **Edit > Preferences > Get Extensions**
3. Click the dropdown arrow and choose **Install from Disk...**
4. Select the `editpoly_modifier.zip` file
5. The addon will be installed and enabled automatically

### Method 2: Legacy Addon Install (Blender 3.0 - 4.1)
1. Open Blender
2. Go to **Edit > Preferences > Add-ons**
3. Click **Install...**
4. Select the `editpoly_modifier.zip` file
5. Enable the addon by checking the checkbox next to "EditPoly Modifier (3ds Max Style)"

### Method 3: Manual Install
1. Extract the `editpoly_modifier` folder from the ZIP
2. Copy it to your Blender addons directory:
   - **Windows**: `%APPDATA%\Blender Foundation\Blender\<version>\scripts\addons\`
   - **macOS**: `~/Library/Application Support/Blender/<version>/scripts/addons/`
   - **Linux**: `~/.config/blender/<version>/scripts/addons/`
3. Restart Blender and enable the addon in Preferences

## Usage

1. Select a mesh object
2. Open the **EditPoly** tab in the N-panel (sidebar)
3. Click **Enter EditPoly** or press `Tab`
4. Use number keys **1-5** to switch sub-object levels
5. Use the toolbar buttons or keyboard shortcuts to edit

## Compatibility

- **Blender 3.0+** (legacy addon format)
- **Blender 4.2+** (extension system with `blender_manifest.toml`)
- Works on Windows, macOS, and Linux

## License

This addon is licensed under the GNU General Public License v2 or later (GPL-2.0-or-later).

**Commercial distribution is allowed** under the GPL. You may sell this addon on
Blender Market, Gumroad, or other platforms. Buyers receive the source code and
the right to modify it under the GPL terms. This is the same model used by many
successful commercial Blender addons.

## Version History

### v1.0.0
- Initial release
- Full EditPoly modifier system with sub-object levels
- Line Extrude with taper and twist
- Line Loft with segments and smoothing
- 25+ polygon editing operators
- 3ds Max keyboard shortcuts
- Context-sensitive UI panels
- Right-click context menu integration
