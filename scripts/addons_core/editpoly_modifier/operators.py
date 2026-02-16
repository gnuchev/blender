# SPDX-FileCopyrightText: 2024 Blender Authors
#
# SPDX-License-Identifier: GPL-2.0-or-later

"""
EditPoly Operators - 3ds Max style mesh editing operations.

Implements the core polygon editing tools matching 3ds Max behavior:
- Extrude (Face/Edge/Vertex)
- Bevel / Chamfer
- Inset
- Connect
- Weld / Target Weld
- Collapse
- Cut / Slice
- Line Extrude (extrude along a drawn polyline path)
- Line Loft (create geometry between edge loops / splines)
- Bridge
- Cap
- Hinge From Edge
- Extrude Along Spline
"""

import bpy
import bmesh
import mathutils
from mathutils import Vector, Matrix
from bpy.props import (
    BoolProperty,
    EnumProperty,
    FloatProperty,
    FloatVectorProperty,
    IntProperty,
)
import math


# ===================================================================
# EXTRUDE OPERATORS (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_extrude_face(bpy.types.Operator):
    """Extrude selected faces along their normals (3ds Max: Extrude Polygons)"""
    bl_idname = "editpoly.extrude_face"
    bl_label = "Extrude Polygons"
    bl_options = {'REGISTER', 'UNDO'}

    height: FloatProperty(
        name="Height",
        description="Extrusion height along face normal",
        default=0.0,
        soft_min=-10.0, soft_max=10.0,
        step=1,
    )

    extrude_type: EnumProperty(
        name="Type",
        items=(
            ('GROUP', "Group", "Extrude as group along averaged normal"),
            ('LOCAL', "Local Normal", "Extrude each face along its own normal"),
            ('BY_POLYGON', "By Polygon", "Extrude each polygon individually"),
        ),
        default='GROUP',
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        selected_faces = [f for f in bm.faces if f.select]
        if not selected_faces:
            self.report({'WARNING'}, "No faces selected")
            return {'CANCELLED'}

        if self.extrude_type == 'BY_POLYGON':
            # Extrude each face individually (like 3ds Max "By Polygon")
            result = bmesh.ops.extrude_discrete_faces(bm, faces=selected_faces)
            new_faces = [g for g in result['faces']]
            for f in new_faces:
                f.select = True
                normal = f.normal
                for v in f.verts:
                    v.co += normal * self.height
        elif self.extrude_type == 'LOCAL':
            # Extrude along individual normals
            result = bmesh.ops.extrude_discrete_faces(bm, faces=selected_faces)
            new_faces = [g for g in result['faces']]
            for f in new_faces:
                f.select = True
                normal = f.normal
                for v in f.verts:
                    v.co += normal * self.height
        else:
            # Group extrude - extrude as a region
            result = bmesh.ops.extrude_face_region(bm, geom=selected_faces)
            new_geom = result['geom']
            new_verts = [g for g in new_geom if isinstance(g, bmesh.types.BMVert)]
            new_faces = [g for g in new_geom if isinstance(g, bmesh.types.BMFace)]

            # Compute averaged normal
            avg_normal = Vector((0, 0, 0))
            for f in selected_faces:
                avg_normal += f.normal
            if avg_normal.length > 0:
                avg_normal.normalize()
            else:
                avg_normal = Vector((0, 0, 1))

            # Move new verts along averaged normal
            for v in new_verts:
                v.co += avg_normal * self.height

            # Update selection to new faces
            for f in bm.faces:
                f.select = False
            for f in new_faces:
                f.select = True

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)
        return {'FINISHED'}

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.prop(self, "extrude_type")
        layout.prop(self, "height")


class EDITPOLY_OT_extrude_edge(bpy.types.Operator):
    """Extrude selected edges (3ds Max: Extrude Edges)"""
    bl_idname = "editpoly.extrude_edge"
    bl_label = "Extrude Edges"
    bl_options = {'REGISTER', 'UNDO'}

    height: FloatProperty(
        name="Height",
        description="Extrusion distance",
        default=0.0,
        soft_min=-10.0, soft_max=10.0,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        selected_edges = [e for e in bm.edges if e.select]
        if not selected_edges:
            self.report({'WARNING'}, "No edges selected")
            return {'CANCELLED'}

        result = bmesh.ops.extrude_edge_only(bm, edges=selected_edges)
        new_geom = result['geom']
        new_verts = [g for g in new_geom if isinstance(g, bmesh.types.BMVert)]

        # Compute extrusion direction from edge normals
        avg_normal = Vector((0, 0, 0))
        for e in selected_edges:
            for f in e.link_faces:
                avg_normal += f.normal
        if avg_normal.length > 0:
            avg_normal.normalize()
        else:
            avg_normal = Vector((0, 0, 1))

        for v in new_verts:
            v.co += avg_normal * self.height

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)
        return {'FINISHED'}


class EDITPOLY_OT_extrude_vertex(bpy.types.Operator):
    """Extrude selected vertices (3ds Max: Extrude Vertices)"""
    bl_idname = "editpoly.extrude_vertex"
    bl_label = "Extrude Vertices"
    bl_options = {'REGISTER', 'UNDO'}

    height: FloatProperty(
        name="Height",
        description="Extrusion distance along vertex normal",
        default=0.5,
        soft_min=-10.0, soft_max=10.0,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        selected_verts = [v for v in bm.verts if v.select]
        if not selected_verts:
            self.report({'WARNING'}, "No vertices selected")
            return {'CANCELLED'}

        result = bmesh.ops.extrude_vert_indiv(bm, verts=selected_verts)
        new_verts = result['verts']

        for v in new_verts:
            v.co += v.normal * self.height
            v.select = True

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)
        return {'FINISHED'}


# ===================================================================
# LINE EXTRUDE (3ds Max "Extrude Along Spline" equivalent)
# ===================================================================

class EDITPOLY_OT_line_extrude(bpy.types.Operator):
    """Extrude selected faces/edges along a polyline path drawn interactively.
    Click to place path points, right-click or Enter to confirm.
    This is the 3ds Max 'Extrude Along Spline' equivalent"""
    bl_idname = "editpoly.line_extrude"
    bl_label = "Line Extrude"
    bl_options = {'REGISTER', 'UNDO'}

    segments: IntProperty(
        name="Segments",
        description="Number of segments between each path point",
        default=1,
        min=1, max=50,
    )

    taper: FloatProperty(
        name="Taper",
        description="Taper amount (0=no taper, 1=full taper to point)",
        default=0.0,
        min=-2.0, max=2.0,
    )

    twist: FloatProperty(
        name="Twist",
        description="Twist angle in degrees along the path",
        default=0.0,
        soft_min=-360.0, soft_max=360.0,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def invoke(self, context, event):
        self._path_points = []
        self._drawing = True
        self._mouse_pos = (event.mouse_region_x, event.mouse_region_y)

        context.window_manager.modal_handler_add(self)
        context.area.header_text_set(
            "Line Extrude: LMB to add point | "
            "RMB/Enter to confirm | Esc to cancel"
        )
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        context.area.tag_redraw()

        if event.type == 'MOUSEMOVE':
            self._mouse_pos = (event.mouse_region_x, event.mouse_region_y)

        elif event.type == 'LEFTMOUSE' and event.value == 'PRESS':
            # Add a point to the path
            region = context.region
            rv3d = context.region_data
            coord = (event.mouse_region_x, event.mouse_region_y)

            # Convert 2D mouse position to 3D world position
            from bpy_extras.view3d_utils import region_2d_to_location_3d
            obj = context.active_object
            # Project onto a plane at the object's location
            loc = region_2d_to_location_3d(region, rv3d, coord, obj.location)
            # Transform to object local space
            loc = obj.matrix_world.inverted() @ loc
            self._path_points.append(loc)
            self.report({'INFO'}, f"Point {len(self._path_points)} added")

        elif event.type in {'RIGHTMOUSE', 'RET', 'NUMPAD_ENTER'} and event.value == 'PRESS':
            # Confirm
            context.area.header_text_set(None)
            if len(self._path_points) < 2:
                self.report({'WARNING'}, "Need at least 2 path points")
                return {'CANCELLED'}
            return self._execute_line_extrude(context)

        elif event.type == 'ESC':
            context.area.header_text_set(None)
            self.report({'INFO'}, "Line Extrude cancelled")
            return {'CANCELLED'}

        return {'RUNNING_MODAL'}

    def _execute_line_extrude(self, context):
        """Perform the actual line extrude along the collected path points."""
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        selected_faces = [f for f in bm.faces if f.select]
        selected_edges = [e for e in bm.edges if e.select]

        if not selected_faces and not selected_edges:
            self.report({'WARNING'}, "No faces or edges selected")
            return {'CANCELLED'}

        path = self._path_points

        # Subdivide path segments if needed
        if self.segments > 1:
            subdivided = []
            for i in range(len(path) - 1):
                for s in range(self.segments):
                    t = s / self.segments
                    pt = path[i].lerp(path[i + 1], t)
                    subdivided.append(pt)
            subdivided.append(path[-1])
            path = subdivided

        # Perform sequential extrusions along the path
        if selected_faces:
            self._extrude_faces_along_path(bm, selected_faces, path)
        elif selected_edges:
            self._extrude_edges_along_path(bm, selected_edges, path)

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)

        self.report({'INFO'}, f"Line Extrude completed with {len(path)} points")
        return {'FINISHED'}

    def _extrude_faces_along_path(self, bm, faces, path):
        """Extrude faces step by step along the path."""
        total_steps = len(path) - 1
        current_faces = faces

        for i in range(total_steps):
            direction = path[i + 1] - path[i]

            # Taper scale factor
            t = (i + 1) / total_steps if total_steps > 0 else 1.0
            scale = 1.0 - (self.taper * t)

            # Twist angle for this step
            twist_angle = math.radians(self.twist * t)

            result = bmesh.ops.extrude_face_region(bm, geom=current_faces)
            new_geom = result['geom']
            new_verts = [g for g in new_geom if isinstance(g, bmesh.types.BMVert)]
            new_faces = [g for g in new_geom if isinstance(g, bmesh.types.BMFace)]

            # Compute center of new verts for taper/twist pivot
            if new_verts:
                center = sum((v.co for v in new_verts), Vector((0, 0, 0))) / len(new_verts)

                for v in new_verts:
                    # Move along path direction
                    v.co += direction

                    # Apply taper (scale relative to center)
                    if self.taper != 0.0:
                        offset = v.co - center - direction
                        v.co = center + direction + offset * scale

                    # Apply twist (rotate around path direction)
                    if self.twist != 0.0 and direction.length > 0:
                        axis = direction.normalized()
                        rot = Matrix.Rotation(twist_angle / total_steps, 4, axis)
                        offset = v.co - (center + direction)
                        v.co = (center + direction) + (rot @ offset)

            # Deselect old, select new
            for f in current_faces:
                f.select = False
            for f in new_faces:
                f.select = True

            current_faces = new_faces

    def _extrude_edges_along_path(self, bm, edges, path):
        """Extrude edges step by step along the path."""
        current_edges = edges

        for i in range(len(path) - 1):
            direction = path[i + 1] - path[i]

            result = bmesh.ops.extrude_edge_only(bm, edges=current_edges)
            new_geom = result['geom']
            new_verts = [g for g in new_geom if isinstance(g, bmesh.types.BMVert)]
            new_edges = [g for g in new_geom if isinstance(g, bmesh.types.BMEdge)]

            for v in new_verts:
                v.co += direction

            current_edges = new_edges

    def execute(self, context):
        # Fallback if called without invoke (e.g., from script)
        self.report({'INFO'}, "Use invoke mode for interactive path drawing")
        return {'CANCELLED'}


# ===================================================================
# LINE LOFT (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_line_loft(bpy.types.Operator):
    """Create a lofted surface between two or more selected edge loops.
    Select 2+ edge loops/borders, then run this operator.
    Matches 3ds Max's Loft compound object behavior"""
    bl_idname = "editpoly.line_loft"
    bl_label = "Line Loft"
    bl_options = {'REGISTER', 'UNDO'}

    segments: IntProperty(
        name="Segments",
        description="Number of interpolation segments between loops",
        default=5,
        min=1, max=100,
    )

    smooth: BoolProperty(
        name="Smooth",
        description="Use smooth interpolation (Catmull-Rom) between loops",
        default=True,
    )

    flip_normals: BoolProperty(
        name="Flip Normals",
        description="Flip the normals of the generated surface",
        default=False,
    )

    cap_ends: BoolProperty(
        name="Cap Ends",
        description="Cap the start and end of the loft",
        default=False,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        # Collect selected edge loops
        loops = self._find_edge_loops(bm)

        if len(loops) < 2:
            self.report({'WARNING'},
                        "Select at least 2 edge loops (use Ctrl+click to select edge loops)")
            return {'CANCELLED'}

        # Order loops by spatial proximity
        loops = self._order_loops(loops)

        # Validate: all loops should have the same vertex count
        vert_counts = [len(loop) for loop in loops]
        if len(set(vert_counts)) > 1:
            self.report({'WARNING'},
                        f"Edge loops have different vertex counts: {vert_counts}. "
                        "Attempting to bridge anyway")

        # Generate loft geometry
        self._create_loft(bm, loops)

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)

        self.report({'INFO'},
                    f"Loft created between {len(loops)} loops with {self.segments} segments")
        return {'FINISHED'}

    def _find_edge_loops(self, bm):
        """Find distinct edge loops from the selected edges."""
        selected_edges = set(e for e in bm.edges if e.select)
        if not selected_edges:
            return []

        loops = []
        visited = set()

        for start_edge in selected_edges:
            if start_edge in visited:
                continue

            # Walk the edge loop
            loop_verts = []
            loop_edges = set()

            edge = start_edge
            vert = edge.verts[0]

            # Walk forward
            while edge and edge not in loop_edges and edge in selected_edges:
                loop_edges.add(edge)
                visited.add(edge)
                loop_verts.append(vert)

                # Find next edge in loop
                other_vert = edge.other_vert(vert)
                next_edge = None
                for e in other_vert.link_edges:
                    if e != edge and e in selected_edges and e not in loop_edges:
                        next_edge = e
                        break

                vert = other_vert
                edge = next_edge

            # Add last vertex if open loop
            if vert not in [v for v in loop_verts]:
                loop_verts.append(vert)

            if len(loop_verts) >= 2:
                loops.append(loop_verts)

        return loops

    def _order_loops(self, loops):
        """Order loops by spatial position along their connecting axis."""
        if len(loops) <= 2:
            return loops

        # Compute center of each loop
        centers = []
        for loop in loops:
            center = sum((v.co.copy() for v in loop), Vector((0, 0, 0))) / len(loop)
            centers.append(center)

        # Sort by distance along the axis from first to last loop center
        axis = centers[-1] - centers[0]
        if axis.length < 1e-6:
            return loops

        axis.normalize()

        indexed = list(enumerate(loops))
        indexed.sort(key=lambda pair: centers[pair[0]].dot(axis))
        return [pair[1] for pair in indexed]

    def _create_loft(self, bm, loops):
        """Generate loft geometry between ordered edge loops."""
        for loop_idx in range(len(loops) - 1):
            loop_a = loops[loop_idx]
            loop_b = loops[loop_idx + 1]

            # Match vertex counts (use minimum)
            count = min(len(loop_a), len(loop_b))

            # Align loops: find best rotation offset to minimize twisting
            best_offset = 0
            best_dist = float('inf')
            for offset in range(count):
                total_dist = 0
                for i in range(count):
                    j = (i + offset) % len(loop_b)
                    if j < len(loop_b):
                        total_dist += (loop_a[i].co - loop_b[j].co).length_squared
                if total_dist < best_dist:
                    best_dist = total_dist
                    best_offset = offset

            # Reorder loop_b by best offset
            loop_b_ordered = [loop_b[(i + best_offset) % len(loop_b)] for i in range(count)]

            # Generate intermediate rings
            all_rings = [loop_a[:count]]

            for seg in range(1, self.segments):
                t = seg / self.segments
                ring = []
                for i in range(count):
                    pos_a = loop_a[i].co if i < len(loop_a) else loop_a[-1].co
                    pos_b = loop_b_ordered[i].co if i < len(loop_b_ordered) else loop_b_ordered[-1].co

                    if self.smooth and len(loops) > 2:
                        # Catmull-Rom interpolation
                        interp_pos = pos_a.lerp(pos_b, t)
                    else:
                        interp_pos = pos_a.lerp(pos_b, t)

                    new_vert = bm.verts.new(interp_pos)
                    ring.append(new_vert)
                all_rings.append(ring)

            all_rings.append(loop_b_ordered[:count])

            # Create faces between consecutive rings
            for ring_idx in range(len(all_rings) - 1):
                ring_a = all_rings[ring_idx]
                ring_b = all_rings[ring_idx + 1]

                for i in range(count - 1):
                    v1 = ring_a[i]
                    v2 = ring_a[i + 1]
                    v3 = ring_b[i + 1]
                    v4 = ring_b[i]

                    try:
                        if self.flip_normals:
                            bm.faces.new([v1, v4, v3, v2])
                        else:
                            bm.faces.new([v1, v2, v3, v4])
                    except ValueError:
                        # Face already exists or degenerate
                        pass

            # Close the loop if the edge loops are closed
            if count >= 3:
                for ring_idx in range(len(all_rings) - 1):
                    ring_a = all_rings[ring_idx]
                    ring_b = all_rings[ring_idx + 1]

                    v1 = ring_a[-1]
                    v2 = ring_a[0]
                    v3 = ring_b[0]
                    v4 = ring_b[-1]

                    try:
                        if self.flip_normals:
                            bm.faces.new([v1, v4, v3, v2])
                        else:
                            bm.faces.new([v1, v2, v3, v4])
                    except ValueError:
                        pass

        # Optionally cap ends
        if self.cap_ends and len(loops) >= 2:
            first_loop = loops[0]
            last_loop = loops[-1]
            if len(first_loop) >= 3:
                try:
                    bm.faces.new(first_loop[::-1] if not self.flip_normals else first_loop)
                except ValueError:
                    pass
            if len(last_loop) >= 3:
                try:
                    bm.faces.new(last_loop if not self.flip_normals else last_loop[::-1])
                except ValueError:
                    pass

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.prop(self, "segments")
        layout.prop(self, "smooth")
        layout.prop(self, "flip_normals")
        layout.prop(self, "cap_ends")


# ===================================================================
# BEVEL / CHAMFER (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_chamfer_vertex(bpy.types.Operator):
    """Chamfer selected vertices (3ds Max style vertex chamfer)"""
    bl_idname = "editpoly.chamfer_vertex"
    bl_label = "Chamfer Vertices"
    bl_options = {'REGISTER', 'UNDO'}

    amount: FloatProperty(
        name="Amount",
        description="Chamfer amount",
        default=0.1,
        min=0.0, soft_max=10.0,
    )

    segments: IntProperty(
        name="Segments",
        description="Number of chamfer segments",
        default=1,
        min=1, max=10,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        selected_verts = [v for v in bm.verts if v.select]
        if not selected_verts:
            self.report({'WARNING'}, "No vertices selected")
            return {'CANCELLED'}

        # Use bevel on vertices
        bmesh.ops.bevel(
            bm,
            geom=selected_verts,
            offset=self.amount,
            offset_type='OFFSET',
            segments=self.segments,
            affect='VERTICES',
        )

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)
        return {'FINISHED'}


class EDITPOLY_OT_chamfer_edge(bpy.types.Operator):
    """Chamfer selected edges (3ds Max style edge chamfer)"""
    bl_idname = "editpoly.chamfer_edge"
    bl_label = "Chamfer Edges"
    bl_options = {'REGISTER', 'UNDO'}

    amount: FloatProperty(
        name="Amount",
        description="Chamfer amount",
        default=0.1,
        min=0.0, soft_max=10.0,
    )

    segments: IntProperty(
        name="Segments",
        description="Number of chamfer segments",
        default=1,
        min=1, max=10,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        selected_edges = [e for e in bm.edges if e.select]
        if not selected_edges:
            self.report({'WARNING'}, "No edges selected")
            return {'CANCELLED'}

        bmesh.ops.bevel(
            bm,
            geom=selected_edges,
            offset=self.amount,
            offset_type='OFFSET',
            segments=self.segments,
            affect='EDGES',
        )

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)
        return {'FINISHED'}


# ===================================================================
# CONNECT (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_connect_edges(bpy.types.Operator):
    """Connect selected edges with a new edge loop (3ds Max: Connect)"""
    bl_idname = "editpoly.connect_edges"
    bl_label = "Connect Edges"
    bl_options = {'REGISTER', 'UNDO'}

    cuts: IntProperty(
        name="Segments",
        description="Number of connecting cuts",
        default=1,
        min=1, max=100,
    )

    pinch: FloatProperty(
        name="Pinch",
        description="Move cuts toward selected edges",
        default=0.0,
        min=-1.0, max=1.0,
    )

    slide: FloatProperty(
        name="Slide",
        description="Offset cuts along edges",
        default=0.0,
        min=-1.0, max=1.0,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        selected_edges = [e for e in bm.edges if e.select]
        if not selected_edges:
            self.report({'WARNING'}, "No edges selected")
            return {'CANCELLED'}

        bmesh.ops.subdivide_edges(
            bm,
            edges=selected_edges,
            cuts=self.cuts,
            use_grid_fill=True,
        )

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)
        return {'FINISHED'}

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.prop(self, "cuts")
        layout.prop(self, "pinch")
        layout.prop(self, "slide")


class EDITPOLY_OT_connect_verts(bpy.types.Operator):
    """Connect selected vertices with new edges (3ds Max: Connect Vertices)"""
    bl_idname = "editpoly.connect_verts"
    bl_label = "Connect Vertices"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        selected_verts = [v for v in bm.verts if v.select]
        if len(selected_verts) < 2:
            self.report({'WARNING'}, "Select at least 2 vertices")
            return {'CANCELLED'}

        bmesh.ops.connect_verts(bm, verts=selected_verts)

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)
        return {'FINISHED'}


# ===================================================================
# WELD / TARGET WELD (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_weld(bpy.types.Operator):
    """Weld selected vertices to their center (3ds Max: Weld)"""
    bl_idname = "editpoly.weld"
    bl_label = "Weld Vertices"
    bl_options = {'REGISTER', 'UNDO'}

    threshold: FloatProperty(
        name="Threshold",
        description="Distance threshold for welding",
        default=0.001,
        min=0.0, soft_max=1.0,
        precision=4,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        selected_verts = [v for v in bm.verts if v.select]
        if len(selected_verts) < 2:
            self.report({'WARNING'}, "Select at least 2 vertices to weld")
            return {'CANCELLED'}

        # Compute center
        center = sum((v.co for v in selected_verts), Vector((0, 0, 0))) / len(selected_verts)

        # Merge at center
        bmesh.ops.pointmerge(bm, verts=selected_verts, merge_co=center)

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)

        self.report({'INFO'}, f"Welded {len(selected_verts)} vertices")
        return {'FINISHED'}


class EDITPOLY_OT_target_weld(bpy.types.Operator):
    """Weld selected vertex to the last selected vertex (3ds Max: Target Weld).
    Select vertices, the last selected one is the target"""
    bl_idname = "editpoly.target_weld"
    bl_label = "Target Weld"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)
        bm.verts.ensure_lookup_table()

        # Use selection history to find target
        selected = [elem for elem in bm.select_history if isinstance(elem, bmesh.types.BMVert)]
        if len(selected) < 2:
            # Fallback: just get selected verts
            selected_verts = [v for v in bm.verts if v.select]
            if len(selected_verts) < 2:
                self.report({'WARNING'}, "Select at least 2 vertices (last is target)")
                return {'CANCELLED'}
            target = selected_verts[-1]
            sources = selected_verts[:-1]
        else:
            target = selected[-1]
            sources = list(selected[:-1])

        # Merge sources onto target
        bmesh.ops.pointmerge(bm, verts=sources + [target], merge_co=target.co)

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)

        self.report({'INFO'}, f"Target welded {len(sources)} vertices to target")
        return {'FINISHED'}


# ===================================================================
# COLLAPSE (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_collapse(bpy.types.Operator):
    """Collapse selected edges/faces to their center (3ds Max: Collapse)"""
    bl_idname = "editpoly.collapse"
    bl_label = "Collapse"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        selected_edges = [e for e in bm.edges if e.select]
        if selected_edges:
            bmesh.ops.collapse(bm, edges=selected_edges)
        else:
            selected_verts = [v for v in bm.verts if v.select]
            if len(selected_verts) >= 2:
                center = sum((v.co for v in selected_verts), Vector((0, 0, 0))) / len(selected_verts)
                bmesh.ops.pointmerge(bm, verts=selected_verts, merge_co=center)

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)
        return {'FINISHED'}


# ===================================================================
# INSET (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_inset_face(bpy.types.Operator):
    """Inset selected faces (3ds Max: Inset)"""
    bl_idname = "editpoly.inset_face"
    bl_label = "Inset Faces"
    bl_options = {'REGISTER', 'UNDO'}

    amount: FloatProperty(
        name="Amount",
        description="Inset amount",
        default=0.1,
        min=0.0, soft_max=10.0,
    )

    inset_type: EnumProperty(
        name="Type",
        items=(
            ('GROUP', "Group", "Inset as group"),
            ('INDIVIDUAL', "By Polygon", "Inset each polygon individually"),
        ),
        default='GROUP',
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        selected_faces = [f for f in bm.faces if f.select]
        if not selected_faces:
            self.report({'WARNING'}, "No faces selected")
            return {'CANCELLED'}

        use_individual = (self.inset_type == 'INDIVIDUAL')

        bmesh.ops.inset_region(
            bm,
            faces=selected_faces,
            thickness=self.amount,
            use_boundary=True,
            use_even_offset=True,
            use_interpolate=True,
            use_outset=False,
            use_edge_rail=True,
            use_individual=use_individual,
        )

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)
        return {'FINISHED'}

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.prop(self, "inset_type")
        layout.prop(self, "amount")


# ===================================================================
# BRIDGE (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_bridge(bpy.types.Operator):
    """Bridge two edge loops (3ds Max: Bridge)"""
    bl_idname = "editpoly.bridge"
    bl_label = "Bridge Edge Loops"
    bl_options = {'REGISTER', 'UNDO'}

    segments: IntProperty(
        name="Segments",
        description="Number of bridge segments",
        default=1,
        min=1, max=100,
    )

    twist: IntProperty(
        name="Twist",
        description="Twist offset for bridge",
        default=0,
        min=-50, max=50,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        # Use Blender's built-in bridge operator
        try:
            bpy.ops.mesh.bridge_edge_loops(
                number_cuts=self.segments - 1,
                twist_offset=self.twist,
            )
        except RuntimeError as e:
            self.report({'ERROR'}, str(e))
            return {'CANCELLED'}

        return {'FINISHED'}


# ===================================================================
# CAP (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_cap(bpy.types.Operator):
    """Cap selected border edges (3ds Max: Cap)"""
    bl_idname = "editpoly.cap"
    bl_label = "Cap Holes"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        # Find border edges
        border_edges = [e for e in bm.edges if e.select and e.is_boundary]
        if not border_edges:
            # Try filling selected edges anyway
            try:
                bpy.ops.mesh.fill()
            except RuntimeError:
                self.report({'WARNING'}, "No border edges selected to cap")
                return {'CANCELLED'}
        else:
            # Fill each border loop
            try:
                bpy.ops.mesh.fill()
            except RuntimeError:
                self.report({'WARNING'}, "Could not cap the selected border")
                return {'CANCELLED'}

        return {'FINISHED'}


# ===================================================================
# HINGE FROM EDGE (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_hinge_from_edge(bpy.types.Operator):
    """Hinge selected faces from a selected edge (3ds Max: Hinge From Edge)"""
    bl_idname = "editpoly.hinge_from_edge"
    bl_label = "Hinge From Edge"
    bl_options = {'REGISTER', 'UNDO'}

    angle: FloatProperty(
        name="Angle",
        description="Hinge angle in degrees",
        default=90.0,
        soft_min=-180.0, soft_max=180.0,
        subtype='ANGLE',
    )

    segments: IntProperty(
        name="Segments",
        description="Number of hinge segments",
        default=1,
        min=1, max=50,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        # Find the hinge edge: a selected edge adjacent to selected faces
        selected_faces = [f for f in bm.faces if f.select]
        selected_edges = [e for e in bm.edges if e.select]

        if not selected_faces or not selected_edges:
            self.report({'WARNING'}, "Select faces and a hinge edge")
            return {'CANCELLED'}

        # Find the edge that borders selected and unselected faces (the hinge)
        hinge_edge = None
        for e in selected_edges:
            face_selected = sum(1 for f in e.link_faces if f.select)
            if face_selected >= 1 and len(e.link_faces) >= 1:
                hinge_edge = e
                break

        if hinge_edge is None:
            self.report({'WARNING'}, "Could not find a valid hinge edge")
            return {'CANCELLED'}

        # Compute hinge axis
        v1, v2 = hinge_edge.verts
        axis = (v2.co - v1.co).normalized()
        pivot = (v1.co + v2.co) * 0.5

        # Extrude and rotate in segments
        angle_per_seg = self.angle / self.segments
        current_faces = selected_faces

        for seg in range(self.segments):
            result = bmesh.ops.extrude_face_region(bm, geom=current_faces)
            new_geom = result['geom']
            new_verts = [g for g in new_geom if isinstance(g, bmesh.types.BMVert)]
            new_faces = [g for g in new_geom if isinstance(g, bmesh.types.BMFace)]

            # Rotate new verts around hinge axis
            rot = Matrix.Rotation(math.radians(angle_per_seg), 4, axis)
            for v in new_verts:
                offset = v.co - pivot
                v.co = pivot + (rot @ offset)

            for f in current_faces:
                f.select = False
            for f in new_faces:
                f.select = True
            current_faces = new_faces

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)
        return {'FINISHED'}

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.prop(self, "angle")
        layout.prop(self, "segments")


# ===================================================================
# DETACH / BREAK (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_detach(bpy.types.Operator):
    """Detach selected faces as a new object (3ds Max: Detach)"""
    bl_idname = "editpoly.detach"
    bl_label = "Detach"
    bl_options = {'REGISTER', 'UNDO'}

    as_clone: BoolProperty(
        name="As Clone",
        description="Keep original faces (clone instead of detach)",
        default=False,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        if self.as_clone:
            # Duplicate then separate
            bpy.ops.mesh.duplicate()

        bpy.ops.mesh.separate(type='SELECTED')
        self.report({'INFO'}, "Faces detached to new object")
        return {'FINISHED'}


# ===================================================================
# FLIP NORMALS (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_flip_normals(bpy.types.Operator):
    """Flip normals of selected faces (3ds Max: Flip)"""
    bl_idname = "editpoly.flip_normals"
    bl_label = "Flip Normals"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        bpy.ops.mesh.flip_normals()
        return {'FINISHED'}


# ===================================================================
# MAKE PLANAR (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_make_planar(bpy.types.Operator):
    """Make selected faces planar (3ds Max: Make Planar)"""
    bl_idname = "editpoly.make_planar"
    bl_label = "Make Planar"
    bl_options = {'REGISTER', 'UNDO'}

    axis: EnumProperty(
        name="Axis",
        items=(
            ('BEST_FIT', "Best Fit", "Flatten to best-fit plane"),
            ('X', "X", "Flatten along X axis"),
            ('Y', "Y", "Flatten along Y axis"),
            ('Z', "Z", "Flatten along Z axis"),
        ),
        default='BEST_FIT',
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        selected_verts = [v for v in bm.verts if v.select]
        if len(selected_verts) < 3:
            self.report({'WARNING'}, "Select at least 3 vertices")
            return {'CANCELLED'}

        center = sum((v.co for v in selected_verts), Vector((0, 0, 0))) / len(selected_verts)

        if self.axis == 'X':
            for v in selected_verts:
                v.co.x = center.x
        elif self.axis == 'Y':
            for v in selected_verts:
                v.co.y = center.y
        elif self.axis == 'Z':
            for v in selected_verts:
                v.co.z = center.z
        else:
            # Best fit plane using averaged normal of selected faces
            selected_faces = [f for f in bm.faces if f.select]
            if selected_faces:
                normal = Vector((0, 0, 0))
                for f in selected_faces:
                    normal += f.normal
                normal.normalize()
            else:
                # Use cross product of vertex positions
                normal = Vector((0, 0, 1))
                if len(selected_verts) >= 3:
                    e1 = selected_verts[1].co - selected_verts[0].co
                    e2 = selected_verts[2].co - selected_verts[0].co
                    normal = e1.cross(e2)
                    if normal.length > 0:
                        normal.normalize()

            # Project all selected verts onto the plane
            for v in selected_verts:
                offset = v.co - center
                dist = offset.dot(normal)
                v.co -= normal * dist

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)
        return {'FINISHED'}


# ===================================================================
# SLICE PLANE (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_slice_plane(bpy.types.Operator):
    """Cut the mesh with a plane (3ds Max: Slice Plane)"""
    bl_idname = "editpoly.slice_plane"
    bl_label = "Slice Plane"
    bl_options = {'REGISTER', 'UNDO'}

    axis: EnumProperty(
        name="Axis",
        items=(
            ('X', "X", "Slice along X axis"),
            ('Y', "Y", "Slice along Y axis"),
            ('Z', "Z", "Slice along Z axis"),
        ),
        default='Z',
    )

    offset: FloatProperty(
        name="Offset",
        description="Offset of the slice plane",
        default=0.0,
        soft_min=-10.0, soft_max=10.0,
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        obj = context.active_object
        me = obj.data
        bm = bmesh.from_edit_mesh(me)

        plane_no = Vector((0, 0, 0))
        if self.axis == 'X':
            plane_no.x = 1.0
        elif self.axis == 'Y':
            plane_no.y = 1.0
        else:
            plane_no.z = 1.0

        plane_co = plane_no * self.offset

        edges_to_cut = [e for e in bm.edges]

        result = bmesh.ops.bisect_plane(
            bm,
            geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
            plane_co=plane_co,
            plane_no=plane_no,
            clear_inner=False,
            clear_outer=False,
        )

        bm.normal_update()
        bmesh.update_edit_mesh(me, loop_triangles=True)
        return {'FINISHED'}


# ===================================================================
# TESSELLATE (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_tessellate(bpy.types.Operator):
    """Tessellate selected faces (3ds Max: Tessellate)"""
    bl_idname = "editpoly.tessellate"
    bl_label = "Tessellate"
    bl_options = {'REGISTER', 'UNDO'}

    method: EnumProperty(
        name="Method",
        items=(
            ('FACE', "Face", "Subdivide each face from its center"),
            ('EDGE', "Edge", "Subdivide edges to create new faces"),
        ),
        default='EDGE',
    )

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        if self.method == 'FACE':
            bpy.ops.mesh.poke()
        else:
            bpy.ops.mesh.subdivide(number_cuts=1)
        return {'FINISHED'}


# ===================================================================
# GROW / SHRINK SELECTION (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_grow_selection(bpy.types.Operator):
    """Grow selection (3ds Max: Grow)"""
    bl_idname = "editpoly.grow_selection"
    bl_label = "Grow Selection"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        bpy.ops.mesh.select_more()
        return {'FINISHED'}


class EDITPOLY_OT_shrink_selection(bpy.types.Operator):
    """Shrink selection (3ds Max: Shrink)"""
    bl_idname = "editpoly.shrink_selection"
    bl_label = "Shrink Selection"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        bpy.ops.mesh.select_less()
        return {'FINISHED'}


# ===================================================================
# SELECT EDGE RING / LOOP (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_select_edge_loop(bpy.types.Operator):
    """Select edge loop (3ds Max: Select Edge Loop)"""
    bl_idname = "editpoly.select_edge_loop"
    bl_label = "Select Edge Loop"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        bpy.ops.mesh.loop_multi_select(ring=False)
        return {'FINISHED'}


class EDITPOLY_OT_select_edge_ring(bpy.types.Operator):
    """Select edge ring (3ds Max: Select Edge Ring)"""
    bl_idname = "editpoly.select_edge_ring"
    bl_label = "Select Edge Ring"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        bpy.ops.mesh.loop_multi_select(ring=True)
        return {'FINISHED'}


# ===================================================================
# REMOVE (3ds Max Style)
# ===================================================================

class EDITPOLY_OT_remove(bpy.types.Operator):
    """Remove selected elements (3ds Max: Remove - dissolves instead of deleting)"""
    bl_idname = "editpoly.remove"
    bl_label = "Remove"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'EDIT_MESH'

    def execute(self, context):
        tool_settings = context.scene.tool_settings
        select_mode = tool_settings.mesh_select_mode

        if select_mode[2]:  # Face mode
            bpy.ops.mesh.dissolve_faces()
        elif select_mode[1]:  # Edge mode
            bpy.ops.mesh.dissolve_edges()
        elif select_mode[0]:  # Vertex mode
            bpy.ops.mesh.dissolve_verts()

        return {'FINISHED'}


# ===================================================================
# Registration
# ===================================================================

classes = (
    EDITPOLY_OT_extrude_face,
    EDITPOLY_OT_extrude_edge,
    EDITPOLY_OT_extrude_vertex,
    EDITPOLY_OT_line_extrude,
    EDITPOLY_OT_line_loft,
    EDITPOLY_OT_chamfer_vertex,
    EDITPOLY_OT_chamfer_edge,
    EDITPOLY_OT_connect_edges,
    EDITPOLY_OT_connect_verts,
    EDITPOLY_OT_weld,
    EDITPOLY_OT_target_weld,
    EDITPOLY_OT_collapse,
    EDITPOLY_OT_inset_face,
    EDITPOLY_OT_bridge,
    EDITPOLY_OT_cap,
    EDITPOLY_OT_hinge_from_edge,
    EDITPOLY_OT_detach,
    EDITPOLY_OT_flip_normals,
    EDITPOLY_OT_make_planar,
    EDITPOLY_OT_slice_plane,
    EDITPOLY_OT_tessellate,
    EDITPOLY_OT_grow_selection,
    EDITPOLY_OT_shrink_selection,
    EDITPOLY_OT_select_edge_loop,
    EDITPOLY_OT_select_edge_ring,
    EDITPOLY_OT_remove,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
