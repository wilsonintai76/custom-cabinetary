"""Cabinet geometry builder - frameless and face-frame construction."""

import adsk.core, adsk.fusion, traceback

_app = adsk.core.Application.get()
_design = None
_root = None


def _get_design():
    global _design, _root
    _app = adsk.core.Application.get()
    _design = _app.activeProduct
    _root = _design.rootComponent
    return _design, _root


def build_frameless_cabinet(p):
    """Build European frameless cabinet"""
    _design, _root = _get_design()
    
    w = p['width']
    h = p['height']
    d = p['depth']
    t = p['panel']
    tb = p['back']
    tk_h = p['tkHeight'] if 'Base' in p['type'] else 0
    tk_d = p['tkDepth'] if 'Base' in p['type'] else 0
    
    # Create main component
    occ = _root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    cab_comp = occ.component
    cab_comp.name = f"Base_{int(w)}x{int(h)}x{int(d)}_Frameless"
    
    # Left Panel
    left_sketch = cab_comp.sketches.add(cab_comp.yZConstructionPlane)
    _sketch_panel_profile(left_sketch, h, d, tk_h, tk_d)
    left_extrude = cab_comp.features.extrudeFeatures.addSimple(
        left_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(-t),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    )
    left_extrude.bodies.item(0).name = 'Left Panel'
    
    # Right Panel (offset by width - thickness)
    right_sketch = cab_comp.sketches.add(cab_comp.yZConstructionPlane)
    _sketch_panel_profile(right_sketch, h, d, tk_h, tk_d)
    right_extrude = cab_comp.features.extrudeFeatures.addSimple(
        right_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(w - t),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    )
    right_extrude.bodies.item(0).name = 'Right Panel'
    
    # Bottom Panel
    bottom_sketch = cab_comp.sketches.add(cab_comp.xYConstructionPlane)
    _sketch_rect(bottom_sketch, w - 2*t, d - tb, 0, tk_h)
    bottom_extrude = cab_comp.features.extrudeFeatures.addSimple(
        bottom_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(t),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    )
    bottom_extrude.bodies.item(0).name = 'Bottom Panel'
    
    # Top Panel
    top_sketch = cab_comp.sketches.add(cab_comp.xYConstructionPlane)
    _sketch_rect(top_sketch, w - 2*t, d - tb, 0, h - t)
    top_extrude = cab_comp.features.extrudeFeatures.addSimple(
        top_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(t),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    )
    top_extrude.bodies.item(0).name = 'Top Panel'
    
    # Back Panel
    back_sketch = cab_comp.sketches.add(cab_comp.xZConstructionPlane)
    _sketch_rect(back_sketch, w, h - tk_h, t - tb/2, tk_h)
    back_extrude = cab_comp.features.extrudeFeatures.addSimple(
        back_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(tb),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    )
    back_extrude.bodies.item(0).name = 'Back Panel'
    
    # Toe Kick Cleat
    if tk_h > 0:
        cleat_sketch = cab_comp.sketches.add(cab_comp.xYConstructionPlane)
        _sketch_rect(cleat_sketch, w - 2*t, 80, 0, tk_h)
        cleat_extrude = cab_comp.features.extrudeFeatures.addSimple(
            cleat_sketch.profiles.item(0),
            adsk.core.ValueInput.createByReal(tk_d - t),
            adsk.fusion.FeatureOperations.NewBodyFeatureOperation
        )
        cleat_extrude.bodies.item(0).name = 'Toe Kick Cleat'
    
    # Doors
    reveal = p['reveal']
    num_doors = p['doors']
    if num_doors > 0:
        door_height = h - tk_h - (2 * reveal)
        door_width = (w - (num_doors + 1) * reveal) / num_doors
        
        for i in range(num_doors):
            x_pos = reveal + i * (door_width + reveal)
            door_sketch = cab_comp.sketches.add(cab_comp.xZConstructionPlane)
            _sketch_rect(door_sketch, door_width, door_height, x_pos, reveal + tk_h)
            door_extrude = cab_comp.features.extrudeFeatures.addSimple(
                door_sketch.profiles.item(0),
                adsk.core.ValueInput.createByReal(19),
                adsk.fusion.FeatureOperations.NewBodyFeatureOperation
            )
            door_extrude.bodies.item(0).name = f'Door_{i+1}'
    
    return cab_comp


def build_faceframe_cabinet(p):
    """Build face-frame cabinet"""
    _design, _root = _get_design()
    
    w = p['width']
    h = p['height']
    d = p['depth']
    t = p['panel']
    tb = p['back']
    stile = p['stile']
    rail = p['rail']
    overlay = p['overlay']
    tk_h = p['tkHeight'] if 'Base' in p['type'] else 0
    tk_d = p['tkDepth'] if 'Base' in p['type'] else 0
    
    carcass_w = w - 2 * stile
    carcass_h = h - tk_h - 2 * rail
    
    occ = _root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    cab_comp = occ.component
    cab_comp.name = f"Base_{int(w)}x{int(h)}x{int(d)}_FaceFrame"
    
    # Carcass panels
    # Left Panel
    left_sketch = cab_comp.sketches.add(cab_comp.yZConstructionPlane)
    _sketch_panel_profile(left_sketch, carcass_h + tk_h, d, tk_h, tk_d)
    cab_comp.features.extrudeFeatures.addSimple(
        left_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(-t),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    ).bodies.item(0).name = 'Left Panel'
    
    # Right Panel
    right_sketch = cab_comp.sketches.add(cab_comp.yZConstructionPlane)
    _sketch_panel_profile(right_sketch, carcass_h + tk_h, d, tk_h, tk_d)
    cab_comp.features.extrudeFeatures.addSimple(
        right_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(carcass_w),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    ).bodies.item(0).name = 'Right Panel'
    
    # Bottom
    bot_sketch = cab_comp.sketches.add(cab_comp.xYConstructionPlane)
    _sketch_rect(bot_sketch, carcass_w, d - tb, 0, tk_h)
    cab_comp.features.extrudeFeatures.addSimple(
        bot_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(t),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    ).bodies.item(0).name = 'Bottom Panel'
    
    # Top
    top_sketch = cab_comp.sketches.add(cab_comp.xYConstructionPlane)
    _sketch_rect(top_sketch, carcass_w, d - tb, 0, tk_h + carcass_h - t)
    cab_comp.features.extrudeFeatures.addSimple(
        top_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(t),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    ).bodies.item(0).name = 'Top Panel'
    
    # Back
    back_sketch = cab_comp.sketches.add(cab_comp.xZConstructionPlane)
    _sketch_rect(back_sketch, carcass_w, carcass_h + tk_h, stile, tk_h)
    cab_comp.features.extrudeFeatures.addSimple(
        back_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(tb),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    ).bodies.item(0).name = 'Back Panel'
    
    # Face Frame
    frame_thick = 19
    
    # Left Stile
    ls_sketch = cab_comp.sketches.add(cab_comp.xZConstructionPlane)
    _sketch_rect(ls_sketch, stile, h - tk_h, 0, tk_h)
    cab_comp.features.extrudeFeatures.addSimple(
        ls_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(frame_thick),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    ).bodies.item(0).name = 'Left Stile'
    
    # Right Stile
    rs_sketch = cab_comp.sketches.add(cab_comp.xZConstructionPlane)
    _sketch_rect(rs_sketch, stile, h - tk_h, w - stile, tk_h)
    cab_comp.features.extrudeFeatures.addSimple(
        rs_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(frame_thick),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    ).bodies.item(0).name = 'Right Stile'
    
    # Top Rail
    tr_sketch = cab_comp.sketches.add(cab_comp.xZConstructionPlane)
    _sketch_rect(tr_sketch, w - 2*stile, rail, stile, h - rail - tk_h)
    cab_comp.features.extrudeFeatures.addSimple(
        tr_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(frame_thick),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    ).bodies.item(0).name = 'Top Rail'
    
    # Bottom Rail
    br_sketch = cab_comp.sketches.add(cab_comp.xZConstructionPlane)
    _sketch_rect(br_sketch, w - 2*stile, rail, stile, tk_h)
    cab_comp.features.extrudeFeatures.addSimple(
        br_sketch.profiles.item(0),
        adsk.core.ValueInput.createByReal(frame_thick),
        adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    ).bodies.item(0).name = 'Bottom Rail'
    
    # Doors (overlay on face frame)
    reveal = p['reveal']
    num_doors = p['doors']
    if num_doors > 0:
        opening_w = w - 2*stile
        opening_h = h - tk_h - 2*rail
        door_w = (opening_w + 2*overlay - reveal) / num_doors
        door_h = opening_h + 2*overlay - reveal
        
        for i in range(num_doors):
            door_x = stile - overlay + reveal/2 + i * door_w
            door_sketch = cab_comp.sketches.add(cab_comp.xZConstructionPlane)
            _sketch_rect(door_sketch, door_w, door_h, door_x, tk_h + rail - overlay + reveal/2)
            cab_comp.features.extrudeFeatures.addSimple(
                door_sketch.profiles.item(0),
                adsk.core.ValueInput.createByReal(19),
                adsk.fusion.FeatureOperations.NewBodyFeatureOperation
            ).bodies.item(0).name = f'Door_{i+1}'
    
    return cab_comp


# ─── SKETCH UTILITIES ───

def _sketch_panel_profile(sketch, height, depth, tk_height, tk_depth):
    """Draw side panel profile with toe kick notch"""
    lines = sketch.sketchCurves.sketchLines
    p0 = adsk.core.Point3D.create(0, 0, 0)
    p1 = adsk.core.Point3D.create(0, tk_height, 0)
    p2 = adsk.core.Point3D.create(0, tk_height, -tk_depth)
    p3 = adsk.core.Point3D.create(0, height, -tk_depth)
    p4 = adsk.core.Point3D.create(0, height, 0)
    
    lines.addByTwoPoints(p0, p1)
    lines.addByTwoPoints(p1, p2)
    lines.addByTwoPoints(p2, p3)
    lines.addByTwoPoints(p3, p4)
    lines.addByTwoPoints(p4, p0)
    return sketch.profiles.item(0)


def _sketch_rect(sketch, width, height, x, z):
    """Draw rectangle on XZ plane (vertical face)"""
    lines = sketch.sketchCurves.sketchLines
    p1 = adsk.core.Point3D.create(x, z, 0)
    p2 = adsk.core.Point3D.create(x + width, z, 0)
    p3 = adsk.core.Point3D.create(x + width, z + height, 0)
    p4 = adsk.core.Point3D.create(x, z + height, 0)
    
    lines.addByTwoPoints(p1, p2)
    lines.addByTwoPoints(p2, p3)
    lines.addByTwoPoints(p3, p4)
    lines.addByTwoPoints(p4, p1)
    return sketch.profiles.item(0)