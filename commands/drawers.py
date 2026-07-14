import adsk.core, adsk.fusion, traceback
import math

_app = adsk.core.Application.get()
_design = _app.activeProduct
_root = _design.rootComponent


# ============================================================
#  DRAWER CONFIGURATIONS
# ============================================================

DRAWER_STYLES = {
    'standard_dowel': {
        'name': 'Doweled Drawer Box',
        'joint_type': 'dowel',
        'dowel_diameter': 8,
        'dowel_length': 30,
        'dowel_count_per_joint': 3,
        'side_thickness': 15,
        'front_back_thickness': 15,
        'bottom_thickness': 6,
        'bottom_groove_depth': 8,
        'bottom_groove_offset': 7,  # from bottom edge
        'front_setback': 0  # flush front
    },
    'standard_dovetail': {
        'name': 'Dovetailed Drawer Box',
        'joint_type': 'dovetail',
        'dovetail_pin_width': 15,
        'dovetail_tail_angle': 14,  # degrees
        'dovetail_spacing': 25,
        'side_thickness': 15,
        'front_back_thickness': 18,  # thicker front for dovetail
        'bottom_thickness': 6,
        'bottom_groove_depth': 8,
        'bottom_groove_offset': 7,
        'front_setback': 0
    },
    'undermount_dowel': {
        'name': 'Undermount Drawer Box (Tandem)',
        'joint_type': 'dowel',
        'dowel_diameter': 8,
        'dowel_length': 30,
        'dowel_count_per_joint': 2,
        'side_thickness': 15,
        'front_back_thickness': 15,
        'bottom_thickness': 6,
        'bottom_groove_depth': 8,
        'bottom_groove_offset': 7,
        'front_setback': 0,
        'undermount_notch_width': 20,  # notch for tandem clip
        'undermount_notch_depth': 15,
        'undermount_notch_offset': 37  # from front
    },
    'legrabox': {
        'name': 'Legrabox Style (Metal Sides)',
        'joint_type': 'dowel',
        'dowel_diameter': 8,
        'dowel_length': 25,
        'dowel_count_per_joint': 2,
        'side_thickness': 12.7,  # thin metal/glass sides
        'front_back_thickness': 18,
        'bottom_thickness': 6,
        'bottom_groove_depth': 6,
        'bottom_groove_offset': 10,
        'front_setback': 12,  # inset for metal side profile
        'side_groove_width': 6,
        'side_groove_depth': 5
    }
}


# ============================================================
#  DRAWER FRONT STYLES
# ============================================================

DRAWER_FRONT_STYLES = {
    'slab': {
        'name': 'Slab Front',
        'thickness': 19,
        'edge_profile': 'square',
        'top_reveal': 2,
        'side_reveal': 2,
        'bottom_reveal': 2
    },
    'shaker_5piece': {
        'name': '5-Piece Shaker',
        'thickness': 22,
        'frame_width': 65,
        'panel_thickness': 9,
        'panel_groove_depth': 8,
        'edge_profile': 'beaded',
        'top_reveal': 2,
        'side_reveal': 2,
        'bottom_reveal': 2
    },
    'beaded_inset': {
        'name': 'Beaded Inset',
        'thickness': 22,
        'frame_width': 50,
        'panel_thickness': 9,
        'panel_groove_depth': 8,
        'bead_width': 8,
        'edge_profile': 'beaded',
        'top_reveal': 1.5,
        'side_reveal': 1.5,
        'bottom_reveal': 1.5
    },
    'v_groove': {
        'name': 'V-Groove Slab',
        'thickness': 19,
        'edge_profile': 'square',
        'v_groove_spacing': 100,
        'v_groove_depth': 2,
        'v_groove_angle': 90,
        'top_reveal': 2,
        'side_reveal': 2,
        'bottom_reveal': 2
    }
}


# ============================================================
#  HARDWARE INTEGRATION (Drawer Slides)
# ============================================================

class DrawerSlideData:
    """Mathematical model of drawer slide space claims"""
    
    @staticmethod
    def get_tandem_clearances():
        """Blum Tandem 563H space requirements"""
        return {
            'side_clearance': 12.5,       # mm per side
            'bottom_clearance': 6,        # mm below drawer bottom
            'total_side_space': 12.7,     # slide thickness + gap
            'front_clip_space': 20,       # room for clip mechanism
            'rear_hook_space': 15,        # room for rear hook
            'notch_width': 20,            # notch for front clip
            'notch_depth': 15,            # how far notch goes up
            'notch_setback': 37,          # from front edge
            'minimum_side_height': 68     # minimum drawer side height
        }
    
    @staticmethod
    def get_side_mount_clearances():
        """Standard side mount slide space requirements"""
        return {
            'side_clearance': 12.7,       # per side
            'bottom_clearance': 0,        # drawer sits on slide
            'total_side_space': 12.7,
            'front_clip_space': 0,
            'rear_hook_space': 0,
            'minimum_side_height': 45
        }


# ============================================================
#  MAIN DRAWER BUILDER CLASS
# ============================================================

class DrawerBuilder:
    """Builds complete drawer boxes with fronts and hardware integration"""
    
    def __init__(self, cabinet_component, params):
        self.comp = cabinet_component
        self.params = params
        self.is_faceframe = 'Face' in params.get('construction', '')
        self.cabinet_width = params.get('width', 600)
        self.cabinet_height = params.get('height', 720)
        self.cabinet_depth = params.get('depth', 580)
        self.panel_thick = params.get('panel', 18)
        self.toe_kick_height = params.get('tkHeight', 100) if 'Base' in params.get('type', '') else 0
        
        # Drawer configuration
        self.num_drawers = params.get('drawers', 0)
        self.num_doors = params.get('doors', 0)
        self.drawer_style = params.get('drawerStyle', 'standard_dowel')
        self.front_style = params.get('drawerFrontStyle', 'slab')
        
        # Get space claims
        slide_type = params.get('slideType', '563H')
        if 'Tandem' in slide_type or '563' in slide_type:
            self.slide_clearances = DrawerSlideData.get_tandem_clearances()
        else:
            self.slide_clearances = DrawerSlideData.get_side_mount_clearances()
    
    def build_all_drawers(self):
        """Build all drawer boxes with fronts"""
        if self.num_drawers == 0:
            return []
        
        # Calculate drawer zones
        zones = self._calculate_drawer_zones()
        
        built_drawers = []
        for i, zone in enumerate(zones):
            drawer = self._build_single_drawer(zone, i + 1)
            built_drawers.append(drawer)
        
        return built_drawers
    
    def _calculate_drawer_zones(self):
        """Determine Y position and size of each drawer"""
        usable_height = self.cabinet_height - self.toe_kick_height
        
        # If there are doors below, drawers go above
        # Otherwise drawers fill the whole face
        if self.num_doors > 0:
            door_height = self._calculate_door_height()
            drawer_zone_top = self.cabinet_height - self.toe_kick_height
            drawer_zone_bottom = drawer_zone_top - usable_height + door_height
        else:
            drawer_zone_bottom = self.toe_kick_height
            drawer_zone_top = self.cabinet_height
        
        drawer_zone_height = drawer_zone_top - drawer_zone_bottom
        single_drawer_height = drawer_zone_height / self.num_drawers
        
        zones = []
        for i in range(self.num_drawers):
            zones.append({
                'number': i + 1,
                'bottom_y': drawer_zone_bottom + (i * single_drawer_height),
                'top_y': drawer_zone_bottom + ((i + 1) * single_drawer_height),
                'total_height': single_drawer_height
            })
        
        return zones
    
    def _calculate_door_height(self):
        """Get door height for mixed door/drawer configs"""
        reveal = self.params.get('reveal', 2)
        usable_height = self.cabinet_height - self.toe_kick_height
        
        if self.is_faceframe:
            stile = self.params.get('stile', 50)
            rail = self.params.get('rail', 50)
            overlay = self.params.get('overlay', 12)
            opening_height = usable_height - (2 * rail)
            return opening_height + (2 * overlay) - reveal
        else:
            return usable_height - (2 * reveal)
    
    def _build_single_drawer(self, zone, number):
        """Build one complete drawer box"""
        style = DRAWER_STYLES[self.drawer_style]
        clearances = self.slide_clearances
        
        # Calculate drawer box dimensions
        opening_width = self._get_opening_width()
        
        # Drawer box width = opening - side clearances
        box_width = opening_width - (2 * clearances['side_clearance'])
        
        # Drawer box depth = cabinet depth - 25mm (standard setback)
        box_depth = self.cabinet_depth - 25
        
        # Drawer box height = zone height - reveals - clearance
        front_style_data = DRAWER_FRONT_STYLES[self.front_style]
        top_reveal = front_style_data['top_reveal']
        bottom_reveal = front_style_data['bottom_reveal']
        box_height = zone['total_height'] - top_reveal - bottom_reveal - clearances['bottom_clearance']
        
        # Create drawer sub-component
        drawer_name = f"Drawer_Box_{number}"
        drawer_comp = self.comp.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        drawer_comp.component.name = drawer_name
        
        # Build box based on joint type
        if style['joint_type'] == 'dovetail':
            self._build_dovetail_box(drawer_comp.component, box_width, box_depth, box_height, style, zone)
        else:
            self._build_dowel_box(drawer_comp.component, box_width, box_depth, box_height, style, zone)
        
        # Add bottom panel
        self._add_bottom_panel(drawer_comp.component, box_width, box_depth, style)
        
        # Add undermount notches if Tandem slides
        if 'Tandem' in self.params.get('slideType', '563H') or '563' in self.params.get('slideType', ''):
            self._add_tandem_notches(drawer_comp.component, box_width, box_depth, clearances, zone)
        
        # Build and attach drawer front
        front = self._build_drawer_front(drawer_comp.component, box_width, zone, number)
        
        # Position the drawer
        self._position_drawer(drawer_comp, zone, box_depth)
        
        return drawer_comp
    
    def _get_opening_width(self):
        """Calculate clear opening width"""
        if self.is_faceframe:
            stile = self.params.get('stile', 50)
            return self.cabinet_width - (2 * stile)
        else:
            return self.cabinet_width - (2 * self.panel_thick)
    
    def _build_dowel_box(self, comp, width, depth, height, style, zone):
        """Build drawer box with doweled joints"""
        features = comp.features
        t = style['side_thickness']
        fb_t = style['front_back_thickness']
        
        # Side panels (left and right)
        left_side = self._create_panel(
            comp, 'Left Side',
            t, height, depth,
            adsk.core.Point3D.create(0, 0, 0)
        )
        
        right_side = self._create_panel(
            comp, 'Right Side',
            t, height, depth,
            adsk.core.Point3D.create(width - t, 0, 0)
        )
        
        # Front panel
        front = self._create_panel(
            comp, 'Front',
            width, height, fb_t,
            adsk.core.Point3D.create(0, 0, depth - fb_t)
        )
        
        # Back panel
        back = self._create_panel(
            comp, 'Back',
            width, height, fb_t,
            adsk.core.Point3D.create(0, 0, 0)
        )
        
        # Add dowel holes
        self._add_dowel_joints(comp, width, height, depth, style)
    
    def _build_dovetail_box(self, comp, width, depth, height, style, zone):
        """Build drawer box with dovetailed joints"""
        features = comp.features
        t = style['side_thickness']
        fb_t = style['front_back_thickness']
        
        # Side panels
        left_side = self._create_panel(
            comp, 'Left Side',
            t, height, depth,
            adsk.core.Point3D.create(0, 0, 0)
        )
        
        right_side = self._create_panel(
            comp, 'Right Side',
            t, height, depth,
            adsk.core.Point3D.create(width - t, 0, 0)
        )
        
        # Front panel (pins extend into sides)
        front = self._create_panel(
            comp, 'Front',
            width, height, fb_t,
            adsk.core.Point3D.create(0, 0, depth - fb_t)
        )
        
        # Back panel
        back = self._create_panel(
            comp, 'Back',
            width, height, fb_t,
            adsk.core.Point3D.create(0, 0, 0)
        )
        
        # Generate dovetail profiles and cut
        self._add_dovetail_joints(comp, width, height, depth, style)
    
    def _create_panel(self, comp, name, x_size, y_size, z_size, position):
        """Create a rectangular panel body"""
        features = comp.features
        
        # Choose appropriate sketch plane based on orientation
        if x_size <= max(y_size, z_size) and y_size > x_size:
            # Thin panel in X direction (side panel)
            sketch = comp.sketches.add(comp.yZConstructionPlane)
        else:
            # Panel in Z direction (front/back)
            sketch = comp.sketches.add(comp.xYConstructionPlane)
        
        # Draw rectangle
        lines = sketch.sketchCurves.sketchLines
        p0 = adsk.core.Point3D.create(position.x, position.y, position.z)
        p1 = adsk.core.Point3D.create(position.x + x_size, position.y, position.z)
        p2 = adsk.core.Point3D.create(position.x + x_size, position.y + y_size, position.z)
        p3 = adsk.core.Point3D.create(position.x, position.y + y_size, position.z)
        
        lines.addByTwoPoints(p0, p1)
        lines.addByTwoPoints(p1, p2)
        lines.addByTwoPoints(p2, p3)
        lines.addByTwoPoints(p3, p0)
        
        # Extrude
        profile = sketch.profiles.item(0)
        thickness = min(x_size, y_size, z_size)  # smallest dimension is thickness
        
        if thickness == x_size:
            extrude_dir = adsk.core.ValueInput.createByReal(x_size)
        elif thickness == z_size:
            extrude_dir = adsk.core.ValueInput.createByReal(z_size)
        else:
            extrude_dir = adsk.core.ValueInput.createByReal(thickness)
        
        body = features.extrudeFeatures.addSimple(
            profile,
            extrude_dir,
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        )
        body.bodies.item(0).name = name
        
        return body
    
    def _add_dowel_joints(self, comp, width, height, depth, style):
        """Add dowel holes at joints"""
        dia = style['dowel_diameter']
        length = style['dowel_length']
        count = style['dowel_count_per_joint']
        
        # Calculate dowel positions along joint height
        margin = 25  # margin from top/bottom
        if count == 1:
            positions = [height / 2]
        else:
            spacing = (height - 2 * margin) / (count - 1)
            positions = [margin + i * spacing for i in range(count)]
        
        # Dowels at front joints (left side + front, right side + front)
        # Dowels at back joints (left side + back, right side + back)
        
        for y_pos in positions:
            # Front-left corner
            self._bore_dowel_hole(comp, 0, y_pos, depth - style['front_back_thickness']/2, dia, length)
            # Front-right corner
            self._bore_dowel_hole(comp, width, y_pos, depth - style['front_back_thickness']/2, dia, length)
            # Back-left corner
            self._bore_dowel_hole(comp, 0, y_pos, style['front_back_thickness']/2, dia, length)
            # Back-right corner
            self._bore_dowel_hole(comp, width, y_pos, style['front_back_thickness']/2, dia, length)
    
    def _add_dovetail_joints(self, comp, width, height, depth, style):
        """Generate dovetail joint features"""
        # This creates the dovetail profile and cuts
        # Pins on sides, tails on front/back
        
        pin_width = style['dovetail_pin_width']
        spacing = style['dovetail_spacing']
        angle = style['dovetail_tail_angle']
        
        num_pins = max(2, int(height / spacing) - 1)
        actual_spacing = height / (num_pins + 1)
        
        # Create dovetail sketch on XZ plane (top view of joint)
        for corner_x in [0, width]:
            sketch = comp.sketches.add(comp.xZConstructionPlane)
            
            for i in range(num_pins):
                y_center = (i + 1) * actual_spacing
                
                # Pin profile (trapezoid)
                top_width = pin_width + (2 * style['front_back_thickness'] * math.tan(math.radians(angle)))
                
                # Draw pin outline
                lines = sketch.sketchCurves.sketchLines
                half_pin = pin_width / 2
                half_top = top_width / 2
                
                p1 = adsk.core.Point3D.create(corner_x, y_center - half_pin, depth - style['front_back_thickness'])
                p2 = adsk.core.Point3D.create(corner_x, y_center - half_top, depth)
                p3 = adsk.core.Point3D.create(corner_x, y_center + half_top, depth)
                p4 = adsk.core.Point3D.create(corner_x, y_center + half_pin, depth - style['front_back_thickness'])
                
                lines.addByTwoPoints(p1, p2)
                lines.addByTwoPoints(p2, p3)
                lines.addByTwoPoints(p3, p4)
                lines.addByTwoPoints(p4, p1)
            
            # Extrude cut through the side panel
            profile = sketch.profiles.item(0)
            extrudes = comp.features.extrudeFeatures
            cut_input = extrudes.createInput(
                profile,
                adsk.fusion.FeatureOperations.CutFeatureOperation
            )
            cut_input.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-style['side_thickness']))
            extrudes.add(cut_input)
    
    def _add_bottom_panel(self, comp, width, depth, style):
        """Add drawer bottom with groove"""
        t = style['side_thickness']
        groove_depth = style['bottom_groove_depth']
        groove_offset = style['bottom_groove_offset']
        bottom_t = style['bottom_thickness']
        
        # Bottom panel fits inside the box, riding in grooves
        bottom_width = width - (2 * t) + (2 * groove_depth)
        bottom_depth = depth - style['front_back_thickness'] + groove_depth
        
        # Create bottom sketch
        sketch = comp.sketches.add(comp.xZConstructionPlane)
        lines = sketch.sketchCurves.sketchLines
        
        x_start = t - groove_depth
        z_start = groove_depth  # inset from front
        
        p0 = adsk.core.Point3D.create(x_start, groove_offset, z_start)
        p1 = adsk.core.Point3D.create(x_start + bottom_width, groove_offset, z_start)
        p2 = adsk.core.Point3D.create(x_start + bottom_width, groove_offset, z_start + bottom_depth)
        p3 = adsk.core.Point3D.create(x_start, groove_offset, z_start + bottom_depth)
        
        lines.addByTwoPoints(p0, p1)
        lines.addByTwoPoints(p1, p2)
        lines.addByTwoPoints(p2, p3)
        lines.addByTwoPoints(p3, p0)
        
        profile = sketch.profiles.item(0)
        extrudes = comp.features.extrudeFeatures
        bottom_body = extrudes.addSimple(
            profile,
            adsk.core.ValueInput.createByReal(bottom_t),
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        )
        bottom_body.bodies.item(0).name = 'Bottom Panel'
    
    def _add_tandem_notches(self, comp, width, depth, clearances, zone):
        """Add notches for Tandem undermount slides"""
        notch_w = clearances['notch_width']
        notch_d = clearances['notch_depth']
        notch_offset = clearances['notch_setback']
        
        # Notch at front bottom of both side panels
        for side, x_pos in [('left', 0), ('right', width)]:
            sketch = comp.sketches.add(comp.yZConstructionPlane)
            lines = sketch.sketchCurves.sketchLines
            
            # Notch rectangle
            p0 = adsk.core.Point3D.create(x_pos, 0, notch_offset)
            p1 = adsk.core.Point3D.create(x_pos, 0, notch_offset + notch_w)
            p2 = adsk.core.Point3D.create(x_pos, notch_d, notch_offset + notch_w)
            p3 = adsk.core.Point3D.create(x_pos, notch_d, notch_offset)
            
            lines.addByTwoPoints(p0, p1)
            lines.addByTwoPoints(p1, p2)
            lines.addByTwoPoints(p2, p3)
            lines.addByTwoPoints(p3, p0)
            
            profile = sketch.profiles.item(0)
            extrudes = comp.features.extrudeFeatures
            cut_input = extrudes.createInput(
                profile,
                adsk.fusion.FeatureOperations.CutFeatureOperation
            )
            cut_input.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-self.panel_thick))
            extrudes.add(cut_input)
    
    def _build_drawer_front(self, drawer_comp, box_width, zone, number):
        """Build drawer front based on selected style"""
        front_style = DRAWER_FRONT_STYLES[self.front_style]
        front_thickness = front_style['thickness']
        top_reveal = front_style['top_reveal']
        side_reveal = front_style['side_reveal']
        bottom_reveal = front_style['bottom_reveal']
        
        # Front dimensions
        front_width = self._get_opening_width() - (2 * side_reveal)
        if self.is_faceframe:
            overlay = self.params.get('overlay', 12)
            front_width = self._get_opening_width() + (2 * overlay) - (2 * side_reveal)
        
        front_height = zone['total_height'] - top_reveal - bottom_reveal
        
        if self.front_style == 'slab':
            return self._build_slab_front(drawer_comp, front_width, front_height, front_thickness, number)
        elif self.front_style == 'shaker_5piece':
            return self._build_5piece_front(drawer_comp, front_width, front_height, front_style, number)
        elif self.front_style == 'beaded_inset':
            return self._build_beaded_front(drawer_comp, front_width, front_height, front_style, number)
        elif self.front_style == 'v_groove':
            return self._build_vgroove_front(drawer_comp, front_width, front_height, front_thickness, front_style, number)
        else:
            return self._build_slab_front(drawer_comp, front_width, front_height, front_thickness, number)
    
    def _build_slab_front(self, comp, width, height, thickness, number):
        """Build simple slab drawer front"""
        sketch = comp.sketches.add(comp.xZConstructionPlane)
        lines = sketch.sketchCurves.sketchLines
        
        p0 = adsk.core.Point3D.create(0, 0, 0)
        p1 = adsk.core.Point3D.create(width, 0, 0)
        p2 = adsk.core.Point3D.create(width, height, 0)
        p3 = adsk.core.Point3D.create(0, height, 0)
        
        lines.addByTwoPoints(p0, p1)
        lines.addByTwoPoints(p1, p2)
        lines.addByTwoPoints(p2, p3)
        lines.addByTwoPoints(p3, p0)
        
        profile = sketch.profiles.item(0)
        body = comp.features.extrudeFeatures.addSimple(
            profile,
            adsk.core.ValueInput.createByReal(thickness),
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        )
        body.bodies.item(0).name = f'Drawer Front {number}'
        return body
    
    def _build_5piece_front(self, comp, width, height, style, number):
        """Build 5-piece Shaker drawer front"""
        # Frame pieces
        frame_w = style['frame_width']
        panel_t = style['panel_thickness']
        groove_d = style['panel_groove_depth']
        
        # Top rail
        self._create_rail(comp, width, frame_w, 0, height - frame_w, f'Top Rail {number}')
        # Bottom rail
        self._create_rail(comp, width, frame_w, 0, 0, f'Bottom Rail {number}')
        # Left stile
        self._create_stile(comp, frame_w, height - 2*frame_w, 0, frame_w, f'Left Stile {number}')
        # Right stile
        self._create_stile(comp, frame_w, height - 2*frame_w, width - frame_w, frame_w, f'Right Stile {number}')
        
        # Center panel
        panel_width = width - 2*frame_w + 2*groove_d
        panel_height = height - 2*frame_w + 2*groove_d
        
        sketch = comp.sketches.add(comp.xZConstructionPlane)
        lines = sketch.sketchCurves.sketchLines
        px = frame_w - groove_d
        py = frame_w - groove_d
        
        p0 = adsk.core.Point3D.create(px, py, 0)
        p1 = adsk.core.Point3D.create(px + panel_width, py, 0)
        p2 = adsk.core.Point3D.create(px + panel_width, py + panel_height, 0)
        p3 = adsk.core.Point3D.create(px, py + panel_height, 0)
        
        lines.addByTwoPoints(p0, p1)
        lines.addByTwoPoints(p1, p2)
        lines.addByTwoPoints(p2, p3)
        lines.addByTwoPoints(p3, p0)
        
        profile = sketch.profiles.item(0)
        body = comp.features.extrudeFeatures.addSimple(
            profile,
            adsk.core.ValueInput.createByReal(panel_t),
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        )
        body.bodies.item(0).name = f'Center Panel {number}'
        return body
    
    def _build_beaded_front(self, comp, width, height, style, number):
        """Build beaded inset front with bead detail"""
        # Similar to 5-piece but with bead profile
        self._build_5piece_front(comp, width, height, style, number)
        # Add bead profile to inside edge of frame
        # (Profile sweep along inner edge)
        pass
    
    def _build_vgroove_front(self, comp, width, height, thickness, style, number):
        """Build V-groove textured slab front"""
        # First build slab
        body = self._build_slab_front(comp, width, height, thickness, number)
        
        # Add V-grooves
        spacing = style['v_groove_spacing']
        groove_depth = style['v_groove_depth']
        
        num_grooves = int(width / spacing) - 1
        
        for i in range(num_grooves):
            x_pos = (i + 1) * spacing
            sketch = comp.sketches.add(comp.xZConstructionPlane)
            lines = sketch.sketchCurves.sketchLines
            
            # V profile
            p0 = adsk.core.Point3D.create(x_pos - 1, 0, 0)
            p1 = adsk.core.Point3D.create(x_pos, -groove_depth, 0)
            p2 = adsk.core.Point3D.create(x_pos + 1, 0, 0)
            
            lines.addByTwoPoints(p0, p1)
            lines.addByTwoPoints(p1, p2)
            lines.addByTwoPoints(p2, p0)
            
            profile = sketch.profiles.item(0)
            extrudes = comp.features.extrudeFeatures
            cut_input = extrudes.createInput(
                profile,
                adsk.fusion.FeatureOperations.CutFeatureOperation
            )
            cut_input.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-height))
            extrudes.add(cut_input)
        
        return body
    
    def _create_rail(self, comp, width, height, x, z, name):
        """Create a frame rail piece"""
        sketch = comp.sketches.add(comp.xZConstructionPlane)
        lines = sketch.sketchCurves.sketchLines
        
        p0 = adsk.core.Point3D.create(x, z, 0)
        p1 = adsk.core.Point3D.create(x + width, z, 0)
        p2 = adsk.core.Point3D.create(x + width, z + height, 0)
        p3 = adsk.core.Point3D.create(x, z + height, 0)
        
        lines.addByTwoPoints(p0, p1)
        lines.addByTwoPoints(p1, p2)
        lines.addByTwoPoints(p2, p3)
        lines.addByTwoPoints(p3, p0)
        
        profile = sketch.profiles.item(0)
        body = comp.features.extrudeFeatures.addSimple(
            profile,
            adsk.core.ValueInput.createByReal(22),  # frame thickness
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        )
        body.bodies.item(0).name = name
    
    def _create_stile(self, comp, width, height, x, z, name):
        """Create a frame stile piece"""
        self._create_rail(comp, width, height, x, z, name)
    
    def _bore_dowel_hole(self, comp, x, y, z, dia, depth):
        """Bore a single dowel hole"""
        sketch = comp.sketches.add(comp.xZConstructionPlane)
        point = sketch.sketchPoints.add(adsk.core.Point3D.create(x, y, z))
        
        circles = sketch.sketchCurves.sketchCircles
        circles.addByCenterRadius(point, dia / 2.0)
        
        profile = sketch.profiles.item(0)
        extrudes = comp.features.extrudeFeatures
        cut_input = extrudes.createInput(
            profile,
            adsk.fusion.FeatureOperations.CutFeatureOperation
        )
        cut_input.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-depth))
        extrudes.add(cut_input)
    
    def _position_drawer(self, drawer_occ, zone, box_depth):
        """Position drawer box within cabinet"""
        # Calculate position relative to cabinet opening
        opening_width = self._get_opening_width()
        box_width = opening_width - (2 * self.slide_clearances['side_clearance'])
        
        # X offset: center in opening
        x_offset = (self.cabinet_width - box_width) / 2
        
        # Z offset: flush with front
        z_offset = 0
        
        # Y offset: bottom of zone
        y_offset = zone['bottom_y']
        
        # Create transform
        transform = adsk.core.Matrix3D.create()
        transform.translation = adsk.core.Vector3D.create(x_offset, y_offset, z_offset)
        
        drawer_occ.transform = transform


# ============================================================
#  CONVENIENCE FUNCTION
# ============================================================

def build_all_drawer_boxes(cabinet_component, params):
    """Build all drawer boxes for a cabinet"""
    builder = DrawerBuilder(cabinet_component, params)
    return builder.build_all_drawers()