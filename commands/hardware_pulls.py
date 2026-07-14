import adsk.core, adsk.fusion, traceback
import math

_app = adsk.core.Application.get()
_design = _app.activeProduct
_root = _design.rootComponent


# ============================================================
#  HANDLE & KNOB DATABASE
# ============================================================

# Standard mounting patterns
MOUNTING_PATTERNS = {
    'single_hole': {
        'name': 'Single Hole (Knob)',
        'holes': [
            {'x': 0, 'y': 0, 'dia': 4.5, 'depth': 25}  # #8-32 machine screw
        ]
    },
    '3_inch_cc': {
        'name': '3" Center-to-Center (76mm)',
        'holes': [
            {'x': -38, 'y': 0, 'dia': 4.5, 'depth': 25},
            {'x': 38, 'y': 0, 'dia': 4.5, 'depth': 25}
        ]
    },
    '96mm_cc': {
        'name': '96mm Center-to-Center',
        'holes': [
            {'x': -48, 'y': 0, 'dia': 4.5, 'depth': 25},
            {'x': 48, 'y': 0, 'dia': 4.5, 'depth': 25}
        ]
    },
    '128mm_cc': {
        'name': '128mm Center-to-Center',
        'holes': [
            {'x': -64, 'y': 0, 'dia': 4.5, 'depth': 25},
            {'x': 64, 'y': 0, 'dia': 4.5, 'depth': 25}
        ]
    },
    '160mm_cc': {
        'name': '160mm Center-to-Center',
        'holes': [
            {'x': -80, 'y': 0, 'dia': 4.5, 'depth': 25},
            {'x': 80, 'y': 0, 'dia': 4.5, 'depth': 25}
        ]
    },
    '192mm_cc': {
        'name': '192mm Center-to-Center',
        'holes': [
            {'x': -96, 'y': 0, 'dia': 4.5, 'depth': 25},
            {'x': 96, 'y': 0, 'dia': 4.5, 'depth': 25}
        ]
    },
    '320mm_cc': {
        'name': '320mm Center-to-Center (Appliance Pull)',
        'holes': [
            {'x': -160, 'y': 0, 'dia': 5.5, 'depth': 30},
            {'x': 160, 'y': 0, 'dia': 5.5, 'depth': 30}
        ]
    },
    'dual_3in_cc': {
        'name': 'Dual 3" CC (Wide Drawer)',
        'holes': [
            {'x': -96, 'y': 0, 'dia': 4.5, 'depth': 25},
            {'x': -20, 'y': 0, 'dia': 4.5, 'depth': 25},
            {'x': 20, 'y': 0, 'dia': 4.5, 'depth': 25},
            {'x': 96, 'y': 0, 'dia': 4.5, 'depth': 25}
        ]
    }
}


# ============================================================
#  HANDLE STYLE CATALOG
# ============================================================

HANDLE_CATALOG = {
    'round_knob_25mm': {
        'name': 'Round Knob 25mm',
        'type': 'knob',
        'pattern': 'single_hole',
        'diameter': 25,
        'projection': 28,
        'recommended_door_thickness': [16, 25],
        'position': 'centered'  # centered on stile or door edge
    },
    'round_knob_32mm': {
        'name': 'Round Knob 32mm',
        'type': 'knob',
        'pattern': 'single_hole',
        'diameter': 32,
        'projection': 32,
        'recommended_door_thickness': [18, 28],
        'position': 'centered'
    },
    't_knob_32mm': {
        'name': 'T-Knob 32mm',
        'type': 'knob',
        'pattern': 'single_hole',
        'diameter': 32,
        'projection': 35,
        'recommended_door_thickness': [16, 25],
        'position': 'centered'
    },
    'bar_pull_96mm': {
        'name': 'Bar Pull 96mm CC',
        'type': 'pull',
        'pattern': '96mm_cc',
        'overall_length': 128,
        'projection': 32,
        'bar_diameter': 10,
        'recommended_door_thickness': [16, 25],
        'position': 'edge_aligned'  # aligned with door edge
    },
    'bar_pull_128mm': {
        'name': 'Bar Pull 128mm CC',
        'type': 'pull',
        'pattern': '128mm_cc',
        'overall_length': 160,
        'projection': 32,
        'bar_diameter': 12,
        'recommended_door_thickness': [18, 28],
        'position': 'edge_aligned'
    },
    'bar_pull_160mm': {
        'name': 'Bar Pull 160mm CC',
        'type': 'pull',
        'pattern': '160mm_cc',
        'overall_length': 200,
        'projection': 35,
        'bar_diameter': 12,
        'recommended_door_thickness': [18, 30],
        'position': 'edge_aligned'
    },
    'wire_pull_76mm': {
        'name': 'Wire Pull 3" CC',
        'type': 'pull',
        'pattern': '3_inch_cc',
        'overall_length': 110,
        'projection': 28,
        'bar_diameter': 8,
        'recommended_door_thickness': [14, 22],
        'position': 'edge_aligned'
    },
    'cup_pull_76mm': {
        'name': 'Cup Pull 3" CC',
        'type': 'pull',
        'pattern': '3_inch_cc',
        'overall_length': 90,
        'projection': 22,
        'bar_diameter': 8,
        'recommended_door_thickness': [14, 22],
        'position': 'edge_aligned'
    },
    'appliance_pull_320mm': {
        'name': 'Appliance Pull 320mm',
        'type': 'pull',
        'pattern': '320mm_cc',
        'overall_length': 360,
        'projection': 45,
        'bar_diameter': 16,
        'recommended_door_thickness': [18, 35],
        'position': 'edge_aligned'
    },
    'integrated_handle': {
        'name': 'Integrated Rail Handle',
        'type': 'integrated',
        'pattern': None,  # uses groove cut, not holes
        'groove_width': 20,
        'groove_depth': 12,
        'groove_length': 150,
        'finger_pull_depth': 15,
        'position': 'top_edge'
    },
    'j_profile_pull': {
        'name': 'J-Profile Handle',
        'type': 'edge_pull',
        'pattern': None,  # routed into door edge
        'edge_recess_width': 30,
        'edge_recess_depth': 14,
        'edge_recess_height': 60,
        'position': 'top_side_edge'
    }
}


# ============================================================
#  PLACEMENT RULES
# ============================================================

class PlacementRules:
    """Standard rules for handle positioning on doors and drawers"""
    
    # Standard positions for knobs on doors
    KNOB_DOOR_POSITION = {
        'base_cabinet': {
            'x': 'opposite_hinge',  # on the non-hinge stile
            'y': 'top_rail_center'  # centered on top rail
        },
        'wall_cabinet': {
            'x': 'opposite_hinge',
            'y': 'bottom_rail_center'  # centered on bottom rail
        },
        'tall_cabinet': {
            'x': 'opposite_hinge',
            'y': 'mid_upper'  # upper third of door
        }
    }
    
    # Pull positions on doors
    PULL_DOOR_POSITION = {
        'base_cabinet': {
            'x': 'opposite_hinge',
            'y': 'top_rail_center',
            'orientation': 'horizontal'
        },
        'wall_cabinet': {
            'x': 'opposite_hinge',
            'y': 'bottom_rail_center',
            'orientation': 'horizontal'
        },
        'tall_cabinet': {
            'x': 'opposite_hinge',
            'y': 'mid_upper',
            'orientation': 'horizontal'
        }
    }
    
    # Drawer handle positions
    DRAWER_POSITION = {
        'single_knob': {
            'x': 'center',
            'y': 'center',
            'orientation': None
        },
        'single_pull': {
            'x': 'center',
            'y': 'center',
            'orientation': 'horizontal'
        },
        'double_knob': {
            'x': 'thirds',  # two knobs at 1/3 and 2/3 width
            'y': 'center',
            'orientation': None
        },
        'wide_drawer_center_pull': {
            'x': 'center',
            'y': 'center',
            'orientation': 'horizontal'
        }
    }
    
    @staticmethod
    def get_door_handle_position(door_body, handle, cabinet_type='base_cabinet'):
        """Calculate exact X,Y position for handle on door"""
        bbox = door_body.boundingBox
        door_width = bbox.maxPoint.x - bbox.minPoint.x
        door_height = bbox.maxPoint.z - bbox.minPoint.z
        
        if handle['type'] == 'knob':
            position_rule = PlacementRules.KNOB_DOOR_POSITION[cabinet_type]
        else:
            position_rule = PlacementRules.PULL_DOOR_POSITION[cabinet_type]
        
        # X position
        if position_rule['x'] == 'opposite_hinge':
            # Assume hinge on left, handle on right at 50mm from edge
            x = door_width - 50
        elif position_rule['x'] == 'center':
            x = door_width / 2
        else:
            x = 50  # hinge side (unusual)
        
        # Y position
        if position_rule['y'] == 'top_rail_center':
            y = door_height - 65  # center of top rail (assuming 130mm rail)
        elif position_rule['y'] == 'bottom_rail_center':
            y = 65  # center of bottom rail
        elif position_rule['y'] == 'mid_upper':
            y = door_height * 0.65  # upper third
        elif position_rule['y'] == 'center':
            y = door_height / 2
        else:
            y = door_height / 2
        
        return x, y
    
    @staticmethod
    def get_drawer_handle_position(drawer_front_body, handle, drawer_width):
        """Calculate handle position on drawer front"""
        bbox = drawer_front_body.boundingBox
        front_height = bbox.maxPoint.z - bbox.minPoint.z
        
        # Determine if single or double handles
        if drawer_width > 600 and handle['type'] == 'knob':
            # Wide drawer: two knobs
            layout = 'double_knob'
        elif drawer_width > 600:
            layout = 'wide_drawer_center_pull'
        elif handle['type'] == 'knob':
            layout = 'single_knob'
        else:
            layout = 'single_pull'
        
        positions = []
        
        if layout == 'single_knob' or layout == 'single_pull':
            positions.append({
                'x': drawer_width / 2,
                'y': front_height / 2
            })
        elif layout == 'double_knob':
            positions.append({
                'x': drawer_width / 3,
                'y': front_height / 2
            })
            positions.append({
                'x': 2 * drawer_width / 3,
                'y': front_height / 2
            })
        elif layout == 'wide_drawer_center_pull':
            positions.append({
                'x': drawer_width / 2,
                'y': front_height / 2
            })
        
        return positions
    
    @staticmethod
    def get_integrated_handle_position(drawer_front_body):
        """Position for integrated rail handle (top edge of drawer)"""
        bbox = drawer_front_body.boundingBox
        front_width = bbox.maxPoint.x - bbox.minPoint.x
        front_height = bbox.maxPoint.z - bbox.minPoint.z
        
        return {
            'x': front_width / 2,
            'y': front_height - 10,  # 10mm from top edge
            'width': front_width - 100  # centered, 50mm from each edge
        }


# ============================================================
#  MAIN HANDLE PLACER CLASS
# ============================================================

class HandlePlacer:
    """Places handles, knobs, and pulls on doors and drawer fronts"""
    
    def __init__(self, component, params):
        self.comp = component
        self.params = params
        self.is_faceframe = 'Face' in params.get('construction', '')
        self.cabinet_type = params.get('type', 'Base Cabinet')
        
        # Determine cabinet type for positioning rules
        if 'Base' in self.cabinet_type:
            self.cab_type_key = 'base_cabinet'
        elif 'Wall' in self.cabinet_type:
            self.cab_type_key = 'wall_cabinet'
        elif 'Tall' in self.cabinet_type:
            self.cab_type_key = 'tall_cabinet'
        else:
            self.cab_type_key = 'base_cabinet'
    
    def place_all_handles(self):
        """Place handles on all doors and drawer fronts"""
        # Collect all doors and drawer fronts
        bodies = self.comp.bodies
        
        doors = []
        drawer_fronts = []
        
        for body in bodies:
            name = body.name.lower()
            if 'door' in name:
                doors.append(body)
            elif 'drawer front' in name or 'drawer_front' in name:
                drawer_fronts.append(body)
        
        # Get handle selection from params
        door_handle_style = self.params.get('doorHandle', 'bar_pull_128mm')
        drawer_handle_style = self.params.get('drawerHandle', 'bar_pull_128mm')
        
        # Place on doors
        for door in doors:
            self.place_door_handle(door, door_handle_style)
        
        # Place on drawer fronts
        for df in drawer_fronts:
            # Find the drawer width (from parent occurrence or bounding box)
            bbox = df.boundingBox
            drawer_width = bbox.maxPoint.x - bbox.minPoint.x
            self.place_drawer_handle(df, drawer_handle_style, drawer_width)
    
    def place_door_handle(self, door_body, handle_key):
        """Place handle on a single door"""
        handle = HANDLE_CATALOG[handle_key]
        
        if handle['type'] == 'integrated':
            self._rout_integrated_door_handle(door_body, handle)
            return
        
        if handle['type'] == 'edge_pull':
            self._rout_edge_pull(door_body, handle)
            return
        
        # Get position
        x, y = PlacementRules.get_door_handle_position(
            door_body, handle, self.cab_type_key
        )
        
        # Get mounting pattern
        pattern = MOUNTING_PATTERNS[handle['pattern']]
        
        # Bore holes
        self._bore_handle_holes(door_body, pattern, x, y)
    
    def place_drawer_handle(self, drawer_front_body, handle_key, drawer_width):
        """Place handle(s) on drawer front"""
        handle = HANDLE_CATALOG[handle_key]
        
        if handle['type'] == 'integrated':
            self._rout_integrated_drawer_handle(drawer_front_body, handle)
            return
        
        if handle['type'] == 'edge_pull':
            self._rout_edge_pull(drawer_front_body, handle)
            return
        
        # Get positions (may be multiple for wide drawers)
        positions = PlacementRules.get_drawer_handle_position(
            drawer_front_body, handle, drawer_width
        )
        
        pattern = MOUNTING_PATTERNS[handle['pattern']]
        
        for pos in positions:
            self._bore_handle_holes(drawer_front_body, pattern, pos['x'], pos['y'])
    
    def _bore_handle_holes(self, body, pattern, center_x, center_y):
        """Bore mounting holes for a handle at given center position"""
        # Find the outer face of the body
        outer_face = self._get_outer_face(body)
        if not outer_face:
            return
        
        # Create sketch on the face
        sketch = self.comp.sketches.add(outer_face)
        
        for hole in pattern['holes']:
            hole_x = center_x + hole['x']
            hole_y = center_y + hole['y']
            
            # Create sketch point
            point = sketch.sketchPoints.add(
                adsk.core.Point3D.create(hole_x, hole_y, 0)
            )
            
            # Create circle
            circles = sketch.sketchCurves.sketchCircles
            circles.addByCenterRadius(point, hole['dia'] / 2.0)
        
        # Extrude cut through
        profile = sketch.profiles.item(sketch.profiles.count - 1)
        extrudes = self.comp.features.extrudeFeatures
        cut_input = extrudes.createInput(
            profile,
            adsk.fusion.FeatureOperations.CutFeatureOperation
        )
        
        # Through-hole (use panel thickness + 2mm)
        panel_thickness = self.params.get('panel', 18) + 2
        cut_input.setDistanceExtent(
            False,
            adsk.core.ValueInput.createByReal(-panel_thickness)
        )
        extrudes.add(cut_input)
    
    def _rout_integrated_door_handle(self, door_body, handle):
        """Rout an integrated rail handle on door top edge"""
        outer_face = self._get_outer_face(door_body)
        if not outer_face:
            return
        
        bbox = door_body.boundingBox
        door_height = bbox.maxPoint.z - bbox.minPoint.z
        door_width = bbox.maxPoint.x - bbox.minPoint.x
        
        # Position at top of door, centered
        groove_length = min(handle['groove_length'], door_width - 100)
        groove_start_x = (door_width - groove_length) / 2
        groove_y = door_height - handle['groove_width']  # top edge
        
        sketch = self.comp.sketches.add(outer_face)
        lines = sketch.sketchCurves.sketchLines
        
        # Groove rectangle (horizontal at top)
        p0 = adsk.core.Point3D.create(groove_start_x, groove_y, 0)
        p1 = adsk.core.Point3D.create(groove_start_x + groove_length, groove_y, 0)
        p2 = adsk.core.Point3D.create(groove_start_x + groove_length, groove_y + handle['groove_width'], 0)
        p3 = adsk.core.Point3D.create(groove_start_x, groove_y + handle['groove_width'], 0)
        
        lines.addByTwoPoints(p0, p1)
        lines.addByTwoPoints(p1, p2)
        lines.addByTwoPoints(p2, p3)
        lines.addByTwoPoints(p3, p0)
        
        # Add finger pull recess (deeper scoop at center-top)
        pull_center_x = door_width / 2
        pull_center_y = door_height
        
        # Main groove cut
        profile = sketch.profiles.item(0)
        extrudes = self.comp.features.extrudeFeatures
        cut_input = extrudes.createInput(
            profile,
            adsk.fusion.FeatureOperations.CutFeatureOperation
        )
        cut_input.setDistanceExtent(
            False,
            adsk.core.ValueInput.createByReal(-handle['groove_depth'])
        )
        extrudes.add(cut_input)
        
        # Finger pull deeper recess (semi-circle at top center)
        pull_sketch = self.comp.sketches.add(outer_face)
        pull_sketch.sketchCurves.sketchCircles.addByCenterRadius(
            adsk.core.Point3D.create(pull_center_x, pull_center_y - 5, 0),
            handle['finger_pull_depth']
        )
        
        pull_profile = pull_sketch.profiles.item(0)
        pull_cut = extrudes.createInput(
            pull_profile,
            adsk.fusion.FeatureOperations.CutFeatureOperation
        )
        pull_cut.setDistanceExtent(
            False,
            adsk.core.ValueInput.createByReal(-handle['groove_depth'] - 5)
        )
        extrudes.add(pull_cut)
    
    def _rout_integrated_drawer_handle(self, drawer_front_body, handle):
        """Rout integrated rail handle on drawer front"""
        # Similar to door but positioned at top of drawer front
        self._rout_integrated_door_handle(drawer_front_body, handle)
    
    def _rout_edge_pull(self, body, handle):
        """Rout a J-profile edge pull on the top/side edge"""
        outer_face = self._get_outer_face(body)
        if not outer_face:
            return
        
        bbox = body.boundingBox
        body_height = bbox.maxPoint.z - bbox.minPoint.z
        body_width = bbox.maxPoint.x - bbox.minPoint.x
        
        # Position at top-edge corner on the opening side
        recess_width = handle['edge_recess_width']
        recess_height = handle['edge_recess_height']
        recess_depth = handle['edge_recess_depth']
        
        # Top edge, right side (non-hinge side)
        recess_x = body_width - recess_width
        recess_y = body_height - recess_height
        
        sketch = self.comp.sketches.add(outer_face)
        lines = sketch.sketchCurves.sketchLines
        
        # Recess rectangle
        p0 = adsk.core.Point3D.create(recess_x, recess_y, 0)
        p1 = adsk.core.Point3D.create(recess_x + recess_width, recess_y, 0)
        p2 = adsk.core.Point3D.create(recess_x + recess_width, recess_y + recess_height, 0)
        p3 = adsk.core.Point3D.create(recess_x, recess_y + recess_height, 0)
        
        lines.addByTwoPoints(p0, p1)
        lines.addByTwoPoints(p1, p2)
        lines.addByTwoPoints(p2, p3)
        lines.addByTwoPoints(p3, p0)
        
        # Cut recess
        profile = sketch.profiles.item(0)
        extrudes = self.comp.features.extrudeFeatures
        cut_input = extrudes.createInput(
            profile,
            adsk.fusion.FeatureOperations.CutFeatureOperation
        )
        cut_input.setDistanceExtent(
            False,
            adsk.core.ValueInput.createByReal(-recess_depth)
        )
        extrudes.add(cut_input)
        
        # Add rounded finger groove at the inner edge
        groove_sketch = self.comp.sketches.add(outer_face)
        groove_sketch.sketchCurves.sketchCircles.addByCenterRadius(
            adsk.core.Point3D.create(recess_x + recess_width/2, recess_y + recess_height - 10, 0),
            8
        )
        
        groove_profile = groove_sketch.profiles.item(0)
        groove_cut = extrudes.createInput(
            groove_profile,
            adsk.fusion.FeatureOperations.CutFeatureOperation
        )
        groove_cut.setDistanceExtent(
            False,
            adsk.core.ValueInput.createByReal(-(recess_depth + 8))
        )
        extrudes.add(groove_cut)
    
    def _get_outer_face(self, body):
        """Get the outward-facing face of a door/drawer front"""
        faces = body.faces
        if faces.count == 0:
            return None
        
        # The outer face is the one with normal pointing mostly in +Y
        largest_face = None
        largest_area = 0
        
        for face in faces:
            area = face.area
            if area > largest_area:
                evaluator = face.evaluator
                _, normal = evaluator.getNormalAtPoint(face.pointOnFace)
                
                # Outer face normal points in +Y (forward)
                if normal.y > 0.3:
                    largest_area = area
                    largest_face = face
        
        return largest_face


# ============================================================
#  CONVENIENCE FUNCTION
# ============================================================

def place_all_handles(cabinet_component, params):
    """Place handles on all doors and drawer fronts"""
    placer = HandlePlacer(cabinet_component, params)
    placer.place_all_handles()