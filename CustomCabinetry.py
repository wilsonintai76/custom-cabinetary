"""Custom Cabinetry Builder - Fusion 360 Add-In
Parametric cabinet generator for frameless and face-frame construction.
"""

import adsk.core, adsk.fusion, adsk.cam, traceback
import os
import sys

# Add commands folder to path
addin_path = os.path.dirname(os.path.abspath(__file__))
commands_path = os.path.join(addin_path, 'commands')
if commands_path not in sys.path:
    sys.path.append(commands_path)

from cabinetBuilder import build_frameless_cabinet, build_faceframe_cabinet
from hardware import place_all_hardware
from drawers import build_all_drawer_boxes
from hardware_pulls import place_all_handles

# Global references
_handlers = []
_app = None
_ui = None
_cmd_def = None

CMD_ID = 'CustomCabinetryAddIn'
CMD_NAME = 'Custom Cabinetry Builder'
CMD_DESC = 'Parametric cabinet generator - frameless & face-frame'


class CabinetryCommandCreatedHandler(adsk.core.CommandCreatedEventHandler):
    """Handles command creation - builds the UI dialog"""
    
    def notify(self, args):
        try:
            cmd = args.command
            inputs = cmd.commandInputs
            
            # ─── CABINET TYPE ───
            cabinetType = inputs.addDropDownCommandInput(
                'cabinetType', 'Cabinet Type',
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            cabinetType.listItems.add('Base Cabinet', True, 'base_cabinet')
            cabinetType.listItems.add('Wall Cabinet', False, 'wall_cabinet')
            cabinetType.listItems.add('Tall Cabinet', False, 'tall_cabinet')
            
            # ─── CONSTRUCTION METHOD ───
            construction = inputs.addDropDownCommandInput(
                'constructionType', 'Construction Method',
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            construction.listItems.add('Frameless (European)', True, 'frameless')
            construction.listItems.add('Face Frame', False, 'faceframe')
            
            # ─── DIMENSIONS ───
            dims = inputs.addGroupCommandInput('dimensions', 'Cabinet Dimensions')
            dims.children.addValueInput(
                'cabWidth', 'Width', 'mm',
                adsk.core.ValueInput.createByReal(600)
            )
            dims.children.addValueInput(
                'cabHeight', 'Height', 'mm',
                adsk.core.ValueInput.createByReal(720)
            )
            dims.children.addValueInput(
                'cabDepth', 'Depth', 'mm',
                adsk.core.ValueInput.createByReal(580)
            )
            
            # ─── MATERIAL ───
            matGroup = inputs.addGroupCommandInput('materials', 'Material Thickness')
            matGroup.children.addValueInput(
                'panelThick', 'Panel', 'mm',
                adsk.core.ValueInput.createByReal(18)
            )
            matGroup.children.addValueInput(
                'backThick', 'Back Panel', 'mm',
                adsk.core.ValueInput.createByReal(6)
            )
            
            # ─── FACE FRAME OPTIONS ───
            ffGroup = inputs.addGroupCommandInput('faceFrameOpts', 'Face Frame Options')
            ffGroup.children.addValueInput(
                'stileWidth', 'Stile Width', 'mm',
                adsk.core.ValueInput.createByReal(50)
            )
            ffGroup.children.addValueInput(
                'railWidth', 'Rail Width', 'mm',
                adsk.core.ValueInput.createByReal(50)
            )
            ffGroup.children.addValueInput(
                'overlay', 'Door Overlay', 'mm',
                adsk.core.ValueInput.createByReal(12)
            )
            
            # ─── DOOR & DRAWER CONFIG ───
            doorConfig = inputs.addGroupCommandInput('doorConfig', 'Door Configuration')
            doorConfig.children.addIntegerSpinnerCommandInput(
                'doorCount', 'Number of Doors', 0, 4, 1, 2
            )
            doorConfig.children.addValueInput(
                'reveal', 'Door Reveal/Gap', 'mm',
                adsk.core.ValueInput.createByReal(2)
            )
            
            drawerConfig = inputs.addGroupCommandInput('drawerConfig', 'Drawer Configuration')
            drawerConfig.children.addIntegerSpinnerCommandInput(
                'drawerCount', 'Number of Drawers', 0, 6, 1, 0
            )
            
            # ─── DRAWER BOX STYLE ───
            drawerStyle = drawerConfig.children.addDropDownCommandInput(
                'drawerStyle', 'Box Construction',
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drawerStyle.listItems.add('Dowelled', True, 'standard_dowel')
            drawerStyle.listItems.add('Dovetailed', False, 'standard_dovetail')
            drawerStyle.listItems.add('Undermount (Tandem)', False, 'undermount_dowel')
            
            # ─── DRAWER FRONT STYLE ───
            drawerFrontStyle = drawerConfig.children.addDropDownCommandInput(
                'drawerFrontStyle', 'Drawer Front Style',
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drawerFrontStyle.listItems.add('Slab', True, 'slab')
            drawerFrontStyle.listItems.add('5-Piece Shaker', False, 'shaker_5piece')
            drawerFrontStyle.listItems.add('Beaded Inset', False, 'beaded_inset')
            drawerFrontStyle.listItems.add('V-Groove', False, 'v_groove')
            
            # ─── TOE KICK ───
            tkGroup = inputs.addGroupCommandInput('toeKick', 'Toe Kick')
            tkGroup.children.addValueInput(
                'tkHeight', 'Height', 'mm',
                adsk.core.ValueInput.createByReal(100)
            )
            tkGroup.children.addValueInput(
                'tkDepth', 'Depth', 'mm',
                adsk.core.ValueInput.createByReal(50)
            )
            
            # ─── HARDWARE ───
            hwGroup = inputs.addGroupCommandInput('hardware', 'Hardware')
            
            # Hinges
            hingeSel = hwGroup.children.addDropDownCommandInput(
                'hingeType', 'Hinge Type',
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            hingeSel.listItems.add('Blum Clip Top 110° Full Overlay', True, '71B3550')
            hingeSel.listItems.add('Blum Clip Top 110° Half Overlay', False, '71B3650')
            hingeSel.listItems.add('Blum Clip Top 110° Inset', False, '71B3750')
            hingeSel.listItems.add('Blum Clip Top 170° Full Overlay', False, '71B7550')
            
            # Slides
            slideSel = hwGroup.children.addDropDownCommandInput(
                'slideType', 'Drawer Slide Type',
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            slideSel.listItems.add('Blum Tandem 563H (Undermount)', True, '563H')
            slideSel.listItems.add('Side Mount 45mm', False, '430E')
            
            # ─── HANDLES & PULLS ───
            handleGroup = inputs.addGroupCommandInput('handles', 'Handles & Pulls')
            
            handleGroup.children.addTextBoxCommandInput(
                'doorHandleLabel', '', 'DOOR HANDLES', 1, True
            )
            doorHandle = handleGroup.children.addDropDownCommandInput(
                'doorHandle', 'Door Handle Style',
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            doorHandle.listItems.add('Bar Pull 128mm CC', True, 'bar_pull_128mm')
            doorHandle.listItems.add('Bar Pull 96mm CC', False, 'bar_pull_96mm')
            doorHandle.listItems.add('Bar Pull 160mm CC', False, 'bar_pull_160mm')
            doorHandle.listItems.add('Wire Pull 3" CC', False, 'wire_pull_76mm')
            doorHandle.listItems.add('Cup Pull 3" CC', False, 'cup_pull_76mm')
            doorHandle.listItems.add('Round Knob 25mm', False, 'round_knob_25mm')
            doorHandle.listItems.add('Round Knob 32mm', False, 'round_knob_32mm')
            doorHandle.listItems.add('T-Knob 32mm', False, 't_knob_32mm')
            doorHandle.listItems.add('Integrated Rail Handle', False, 'integrated_handle')
            doorHandle.listItems.add('J-Profile Edge Pull', False, 'j_profile_pull')
            
            handleGroup.children.addTextBoxCommandInput(
                'drawerHandleLabel', '', 'DRAWER HANDLES', 1, True
            )
            drawerHandle = handleGroup.children.addDropDownCommandInput(
                'drawerHandle', 'Drawer Handle Style',
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            drawerHandle.listItems.add('Same as Doors', True, 'same_as_doors')
            drawerHandle.listItems.add('Bar Pull 128mm CC', False, 'bar_pull_128mm')
            drawerHandle.listItems.add('Bar Pull 96mm CC', False, 'bar_pull_96mm')
            drawerHandle.listItems.add('Bar Pull 160mm CC', False, 'bar_pull_160mm')
            drawerHandle.listItems.add('Wire Pull 3" CC', False, 'wire_pull_76mm')
            drawerHandle.listItems.add('Cup Pull 3" CC', False, 'cup_pull_76mm')
            drawerHandle.listItems.add('Round Knob 25mm', False, 'round_knob_25mm')
            drawerHandle.listItems.add('T-Knob 32mm', False, 't_knob_32mm')
            drawerHandle.listItems.add('Appliance Pull 320mm CC', False, 'appliance_pull_320mm')
            drawerHandle.listItems.add('Integrated Rail Handle', False, 'integrated_handle')
            
            handleFinish = handleGroup.children.addDropDownCommandInput(
                'handleFinish', 'Handle Finish',
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            handleFinish.listItems.add('Brushed Nickel', True)
            handleFinish.listItems.add('Matte Black', False)
            handleFinish.listItems.add('Polished Chrome', False)
            handleFinish.listItems.add('Oil-Rubbed Bronze', False)
            handleFinish.listItems.add('Satin Brass', False)
            
            # ─── EXECUTE HANDLER ───
            onExecute = CabinetExecuteHandler()
            cmd.execute.add(onExecute)
            _handlers.append(onExecute)
            
        except:
            _ui.messageBox('Failed to create command:\n{}'.format(traceback.format_exc()))


class CabinetExecuteHandler(adsk.core.CommandEventHandler):
    """Handles command execution - builds the cabinet"""
    
    def notify(self, args):
        try:
            inputs = args.command.commandInputs
            params = self._gather_params(inputs)
            self._build_cabinet(params)
        except:
            _ui.messageBox('Build failed:\n{}'.format(traceback.format_exc()))
    
    def _gather_params(self, inputs):
        """Collect all parameters from UI"""
        drawer_handle = inputs.itemById('drawerHandle').selectedItem.name
        if drawer_handle == 'same_as_doors':
            drawer_handle = inputs.itemById('doorHandle').selectedItem.name
        
        return {
            'type': inputs.itemById('cabinetType').selectedItem.name,
            'cabinet_type_key': inputs.itemById('cabinetType').selectedItem.value,
            'construction': inputs.itemById('constructionType').selectedItem.name,
            'construction_key': inputs.itemById('constructionType').selectedItem.value,
            'width': inputs.itemById('cabWidth').value,
            'height': inputs.itemById('cabHeight').value,
            'depth': inputs.itemById('cabDepth').value,
            'panel': inputs.itemById('panelThick').value,
            'back': inputs.itemById('backThick').value,
            'stile': inputs.itemById('stileWidth').value,
            'rail': inputs.itemById('railWidth').value,
            'overlay': inputs.itemById('overlay').value,
            'doors': int(inputs.itemById('doorCount').value),
            'drawers': int(inputs.itemById('drawerCount').value),
            'reveal': inputs.itemById('reveal').value,
            'tkHeight': inputs.itemById('tkHeight').value,
            'tkDepth': inputs.itemById('tkDepth').value,
            'hingeType': inputs.itemById('hingeType').selectedItem.value,
            'slideType': inputs.itemById('slideType').selectedItem.value,
            'drawerStyle': inputs.itemById('drawerStyle').selectedItem.value,
            'drawerFrontStyle': inputs.itemById('drawerFrontStyle').selectedItem.value,
            'doorHandle': inputs.itemById('doorHandle').selectedItem.value,
            'drawerHandle': drawer_handle,
            'handleFinish': inputs.itemById('handleFinish').selectedItem.name,
        }
    
    def _build_cabinet(self, p):
        """Build the complete cabinet"""
        is_faceframe = 'faceframe' in p.get('construction_key', '')
        
        if is_faceframe:
            cab_comp = build_faceframe_cabinet(p)
        else:
            cab_comp = build_frameless_cabinet(p)
        
        # Build drawer boxes
        build_all_drawer_boxes(cab_comp, p)
        
        # Place hardware (hinges, slides, system 32)
        place_all_hardware(cab_comp, p)
        
        # Place handles and pulls
        place_all_handles(cab_comp, p)
        
        _ui.messageBox(
            f'Cabinet built successfully!\n\n'
            f'Type: {p["type"]}\n'
            f'Construction: {p["construction"]}\n'
            f'Size: {p["width"]:.0f} × {p["height"]:.0f} × {p["depth"]:.0f} mm\n'
            f'Doors: {p["doors"]} | Drawers: {p["drawers"]}'
        )


class CustomCabinetryAddIn:
    """Main add-in class"""
    
    def __init__(self):
        self._cmd_def = None
    
    def run(self, context):
        global _app, _ui, _cmd_def
        _app = adsk.core.Application.get()
        _ui = _app.userInterface
        
        # Create command definition
        _cmd_def = _ui.commandDefinitions.addButtonDefinition(
            CMD_ID, CMD_NAME, CMD_DESC, ''
        )
        
        created_handler = CabinetryCommandCreatedHandler()
        _cmd_def.commandCreated.add(created_handler)
        _handlers.append(created_handler)
        
        # Add to SOLID panel in DESIGN workspace
        design_ws = _ui.workspaces.itemById('FusionSolidEnvironment')
        panel = design_ws.toolbarPanels.itemById('SolidCreatePanel')
        ctrl = panel.controls.addCommand(_cmd_def)
        ctrl.isPromoted = False
        ctrl.isPromotedByDefault = False
    
    def stop(self, context):
        global _handlers, _cmd_def
        _handlers = []
        if _cmd_def:
            _cmd_def.deleteMe()
            _cmd_def = None


def run(context):
    """Entry point called by Fusion 360"""
    addin = CustomCabinetryAddIn()
    addin.run(context)


def stop(context):
    """Called when add-in is stopped"""
    pass