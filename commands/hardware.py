"""Hardware placement: Blum hinges, System 32 boring, drawer slides."""

import adsk.core, adsk.fusion, traceback
import math

_app = adsk.core.Application.get()

# ─── BLUM HINGE DATABASE (abbreviated - full version from earlier) ───

BLUM_HINGES = {
    '71B3550': {
        'name': 'Blum 71B3550 - 110° Full Overlay',
        'cup_diameter': 35, 'cup_depth': 12.7,
        'cup_edge_distance': 3, 'cup_spacing': 52,
        'mounting_plate_height': 0, 'bore_pattern': 'straight',
        'door_thickness_range': [14, 24],
        'screw_holes': [
            {'x': 0, 'y': 22, 'dia': 3.5, 'depth': 8},
            {'x': 0, 'y': 74, 'dia': 3.5, 'depth': 8}
        ]
    },
    '71B7550': {
        'name': 'Blum 71B7550 - 170° Full Overlay',
        'cup_diameter': 35, 'cup_depth': 12.7,
        'cup_edge_distance': 3, 'cup_spacing': 52,
        'mounting_plate_height': 0, 'bore_pattern': 'straight',
        'door_thickness_range': [18, 28],
        'screw_holes': [
            {'x': 0, 'y': 22, 'dia': 3.5, 'depth': 8},
            {'x': 0, 'y': 74, 'dia': 3.5, 'depth': 8}
        ]
    }
}

BLUM_SLIDES = {
    '563H': {
        'name': 'Blum Tandem 563H',
        'slide_thickness': 12.7, 'bottom_clearance': 15,
        'front_clip_position': 37, 'rear_hook_position': 37,
        'front_fixing_holes': [
            {'x': 37, 'y': 6, 'dia': 3.5, 'depth': 10},
            {'x': 37, 'y': 11, 'dia': 5, 'depth': 12}
        ],
        'drawer_side_clearance': 12.5,
        'minimum_drawer_side_height': 68
    },
    '430E': {
        'name': 'Side Mount 430E',
        'slide_thickness': 12.7, 'bottom_clearance': 12.5,
        'front_fixing_holes': [
            {'x': 35, 'y': 5, 'dia': 3, 'depth': 12},
            {'x': 35, 'y': 18, 'dia': 3, 'depth': 12}
        ],
        'drawer_side_clearance': 12.7,
        'minimum_drawer_side_height': 45
    }
}

SYSTEM32 = {
    'vertical_pitch': 32, 'front_setback': 37,
    'hole_diameter': 5, 'hole_depth': 13,
    'dowel_hole_diameter': 8, 'rafix_hole_diameter': 20,
    'rafix_edge_distance': 9.5
}


class HardwarePlacer:
    """Places all hardware boring patterns"""
    
    def __init__(self, component, params):
        self.comp = component
        self.params = params
        self.design = _app.activeProduct
    
    def place_all(self):
        """Place all hardware on cabinet"""
        bodies = self.comp.bodies
        left_panel, right_panel = None, None
        doors = []
        
        for body in bodies:
            name = body.name.lower()
            if 'left panel' in name or ('left' in name and 'panel' in name):
                left_panel = body
            elif 'right panel' in name or ('right' in name and 'panel' in name):
                right_panel = body
            elif 'door' in name:
                doors.append(body)
        
        # System 32 boring
        if left_panel:
            self._bore_system32(left_panel)
        if right_panel:
            self._bore_system32(right_panel)
        
        # Hinges on doors
        hinge_model = self.params.get('hingeType', '71B3550')
        for door in doors:
            self._place_hinges_on_door(door, hinge_model)
        
        # Mounting plates on side panels
        if left_panel:
            self._place_mounting_plates(left_panel)
        if right_panel:
            self._place_mounting_plates(right_panel)
        
        # Drawer slides
        slide_model = self.params.get('slideType', '563H')
        num_drawers = self.params.get('drawers', 0)
        for i in range(num_drawers):
            if left_panel:
                self._place_slide(left_panel, slide_model, i + 1)
            if right_panel:
                self._place_slide(right_panel, slide_model, i + 1)
    
    def _bore_system32(self, panel_body):
        """Bore System 32 hole lines"""
        face = self._get_inner_face(panel_body)
        if not face:
            return
        
        bbox = panel_body.boundingBox
        panel_height = bbox.maxPoint.z - bbox.minPoint.z
        panel_depth = bbox.maxPoint.x - bbox.minPoint.x
        
        sketch = self.comp.sketches.add(face)
        start_y = 50
        usable = panel_height - 100
        num_holes = int(usable / SYSTEM32['vertical_pitch']) + 1
        
        for i in range(num_holes):
            y = start_y + i * SYSTEM32['vertical_pitch']
            # Front row
            p1 = sketch.sketchPoints.add(adsk.core.Point3D.create(SYSTEM32['front_setback'], 0, y))
            self._bore(sketch, p1.geometry, SYSTEM32['hole_diameter'], SYSTEM32['hole_depth'])
            # Rear row
            p2 = sketch.sketchPoints.add(adsk.core.Point3D.create(panel_depth - SYSTEM32['front_setback'], 0, y))
            self._bore(sketch, p2.geometry, SYSTEM32['hole_diameter'], SYSTEM32['hole_depth'])
    
    def _place_hinges_on_door(self, door_body, hinge_model):
        """Bore hinge cup holes in door"""
        hinge = BLUM_HINGES.get(hinge_model, BLUM_HINGES['71B3550'])
        face = self._get_inner_face(door_body)
        if not face:
            return
        
        bbox = door_body.boundingBox
        door_height = bbox.maxPoint.z - bbox.minPoint.z
        
        if door_height <= 1200:
            y_positions = [100, door_height - 100]
        elif door_height <= 2000:
            y_positions = [100, door_height/2, door_height - 100]
        else:
            y_positions = [100, door_height/3, 2*door_height/3, door_height - 100]
        
        sketch = self.comp.sketches.add(face)
        edge_dist = hinge['cup_edge_distance']
        
        for y_pos in y_positions:
            # Cup hole
            cup_center = sketch.sketchPoints.add(
                adsk.core.Point3D.create(edge_dist + hinge['cup_diameter']/2, 0, y_pos)
            )
            self._bore(sketch, cup_center.geometry, hinge['cup_diameter'], hinge['cup_depth'])
            
            # Screw holes
            for screw in hinge['screw_holes']:
                sp = sketch.sketchPoints.add(
                    adsk.core.Point3D.create(
                        edge_dist + hinge['cup_diameter']/2 + screw['x'],
                        0, y_pos + screw['y']
                    )
                )
                self._bore(sketch, sp.geometry, screw['dia'], screw['depth'])
    
    def _place_mounting_plates(self, panel_body):
        """Place mounting plate holes on side panel"""
        face = self._get_inner_face(panel_body)
        if not face:
            return
        
        bbox = panel_body.boundingBox
        panel_height = bbox.maxPoint.z - bbox.minPoint.z
        sketch = self.comp.sketches.add(face)
        
        if panel_height <= 1200:
            y_positions = [100, panel_height - 100]
        else:
            y_positions = [100, panel_height/2, panel_height - 100]
        
        for y_pos in y_positions:
            p1 = sketch.sketchPoints.add(adsk.core.Point3D.create(37, 0, y_pos - 16))
            p2 = sketch.sketchPoints.add(adsk.core.Point3D.create(37, 0, y_pos + 16))
            p3 = sketch.sketchPoints.add(adsk.core.Point3D.create(37, 0, y_pos))
            self._bore(sketch, p1.geometry, 5, 10)
            self._bore(sketch, p2.geometry, 5, 10)
            self._bore(sketch, p3.geometry, 3, 8)
    
    def _place_slide(self, panel_body, slide_model, drawer_num):
        """Place drawer slide mounting holes"""
        slide = BLUM_SLIDES.get(slide_model, BLUM_SLIDES['563H'])
        face = self._get_inner_face(panel_body)
        if not face:
            return
        
        bbox = panel_body.boundingBox
        panel_height = bbox.maxPoint.z - bbox.minPoint.z
        panel_depth = bbox.maxPoint.x - bbox.minPoint.x
        
        num_drawers = self.params.get('drawers', 0)
        drawer_height = panel_height / num_drawers if num_drawers > 0 else 0
        bottom_y = (drawer_num - 1) * drawer_height
        
        sketch = self.comp.sketches.add(face)
        slide_height = bottom_y + slide['bottom_clearance']
        
        # Front holes
        for hole in slide.get('front_fixing_holes', []):
            p = sketch.sketchPoints.add(
                adsk.core.Point3D.create(hole['x'], 0, slide_height + hole['y'])
            )
            self._bore(sketch, p.geometry, hole['dia'], hole['depth'])
    
    def _bore(self, sketch, point, dia, depth):
        """Create a bored hole"""
        try:
            circles = sketch.sketchCurves.sketchCircles
            circles.addByCenterRadius(point, dia / 2.0)
            profile = sketch.profiles.item(sketch.profiles.count - 1)
            extrudes = self.comp.features.extrudeFeatures
            cut_input = extrudes.createInput(profile, adsk.fusion.FeatureOperations.CutFeatureOperation)
            cut_input.setDistanceExtent(False, adsk.core.ValueInput.createByReal(-depth))
            extrudes.add(cut_input)
        except:
            pass
    
    def _get_inner_face(self, body):
        """Get inner face of panel"""
        faces = body.faces
        if faces.count == 0:
            return None
        largest = None
        largest_area = 0
        for face in faces:
            area = face.area
            if area > largest_area:
                evaluator = face.evaluator
                _, normal = evaluator.getNormalAtPoint(face.pointOnFace)
                if abs(normal.x) > 0.5 or normal.y > 0.5:
                    largest_area = area
                    largest = face
        return largest


def place_all_hardware(cabinet_component, params):
    """Convenience function"""
    placer = HardwarePlacer(cabinet_component, params)
    placer.place_all()