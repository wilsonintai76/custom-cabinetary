================================================================================
                    CUSTOM CABINETRY BUILDER
              Fusion 360 Add-In — Version 1.0.0
================================================================================

OVERVIEW
--------
Parametric cabinet generator that builds complete frameless and face-frame
cabinets with all hardware boring patterns, drawer boxes, and handles.

WHAT IT BUILDS
--------------
✓ Complete cabinet carcass (left, right, top, bottom, back panels)
✓ Toe kick with cleat
✓ Doors with proper reveals and overlays
✓ Face frames with stiles and rails (when selected)
✓ Drawer boxes — doweled, dovetailed, or undermount
✓ Drawer fronts — slab, 5-piece shaker, beaded inset, V-groove
✓ Blum hinge cup boring (35mm) with screw holes
✓ Mounting plate holes on cabinet sides
✓ System 32 line boring (shelf pin holes, 5mm @ 32mm pitch)
✓ Drawer slide mounting holes (Blum Tandem or side-mount)
✓ Handles and pulls — knobs, bar pulls, wire pulls, cup pulls
✓ Integrated rail handles and J-profile edge pulls
✓ Wide drawer double-handle placement (auto-detected)


REQUIREMENTS
------------
• Autodesk Fusion 360 (latest version recommended)
• Windows 10/11 or macOS 10.15+
• DESIGN workspace


INSTALLATION — WINDOWS
----------------------
1. Close Fusion 360
2. Navigate to:
   %AppData%\Autodesk\Autodesk Fusion 360\API\AddIns\
3. Create folder: CustomCabinetry
4. Copy ALL files from this package into that folder
5. Launch Fusion 360
6. Go to: Tools → Add-Ins → Add-Ins tab
7. Find "Custom Cabinetry Builder"
8. Click "Run"
9. Optional: Check "Run on Startup" for automatic loading


INSTALLATION — MAC
------------------
1. Close Fusion 360
2. Navigate to:
   ~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns/
3. Create folder: CustomCabinetry
4. Copy ALL files from this package into that folder
5. Launch Fusion 360
6. Tools → Add-Ins → Add-Ins tab
7. Find "Custom Cabinetry Builder" → Run
8. Optional: Enable "Run on Startup"


USAGE
-----
1. In DESIGN workspace, SOLID tab, find the cabinet icon in the Create panel
2. Click to open the dialog
3. Configure your cabinet:
   a. Cabinet Type: Base / Wall / Tall
   b. Construction: Frameless (European) / Face Frame
   c. Dimensions: Width, Height, Depth
   d. Material: Panel thickness, Back thickness
   e. Face Frame: Stile width, Rail width, Door overlay
   f. Doors: Count, Reveal gap
   g. Drawers: Count, Box construction style, Front style
   h. Hardware: Hinge type, Slide type
   i. Handles: Door handle style, Drawer handle style, Finish
4. Click OK
5. Cabinet generates in seconds


BUILT-IN HARDWARE DATABASE
--------------------------
HINGES:
  • Blum 71B3550 — Clip Top 110° Full Overlay
  • Blum 71B3650 — Clip Top 110° Half Overlay
  • Blum 71B3750 — Clip Top 110° Inset
  • Blum 71B7550 — Clip Top 170° Full Overlay

SLIDES:
  • Blum Tandem 563H — Undermount, full extension
  • Blum 430E — Side mount, 45mm

HANDLES:
  • Round Knob 25mm / 32mm
  • T-Knob 32mm
  • Bar Pull 96mm / 128mm / 160mm CC
  • Wire Pull 3" CC (76mm)
  • Cup Pull 3" CC (76mm)
  • Appliance Pull 320mm CC
  • Integrated Rail Handle
  • J-Profile Edge Pull

DRAWER BOXES:
  • Dowelled — 8mm dowels, 3 per joint
  • Dovetailed — Through dovetails, 14° angle
  • Undermount — Notched for Tandem clips

DRAWER FRONTS:
  • Slab — Clean modern
  • 5-Piece Shaker — Classic framed
  • Beaded Inset — Traditional detail
  • V-Groove — Textured surface


PARAMETRIC BEHAVIOR
-------------------
All dimensions are driven by parameters in the Fusion 360 model.
After generation, you can:
  • Modify Parameters → Change any dimension
  • Edit sketches to adjust geometry
  • Use Configurations for size variants
  • Export for CNC via MapBoards Pro or Arrange tool


FILE STRUCTURE
--------------
CustomCabinetry/
├── CustomCabinetry.manifest    ← Add-in manifest (required)
├── CustomCabinetry.py          ← Main entry point & UI
├── commands/
│   ├── __init__.py             ← Package init
│   ├── cabinetBuilder.py       ← Carcass & door geometry
│   ├── hardware.py             ← Hinges, System 32, slides
│   ├── drawers.py              ← Drawer boxes & fronts
│   └── hardware_pulls.py      ← Handles & pulls placement
├── resources/
│   └── icon.png                ← Toolbar icon (32×32 PNG)
└── README.txt                  ← This file


TROUBLESHOOTING
---------------
Q: Add-in doesn't appear in the list
A: Verify folder path is exactly correct. Restart Fusion 360.

Q: Error "Failed to create command"
A: Check that all .py files are present in the commands/ folder.

Q: Cabinet generates with wrong dimensions
A: Units should be millimeters. Check Document Settings.

Q: Holes don't appear on panels
A: Holes are cut features. Ensure panels are solid bodies.

Q: Drawers don't generate
A: Set Drawer Count > 0 in the dialog. Base cabinets only.

Q: "Run on Startup" doesn't persist
A: Check Fusion 360 is not running in restricted mode.
   Some corporate IT policies block persistent add-ins.


EXTENDING THE ADD-IN
--------------------
To add new hardware:
  1. Open commands/hardware.py
  2. Add new entry to BLUM_HINGES or BLUM_SLIDES dict
  3. Follow the existing format

To add new drawer styles:
  1. Open commands/drawers.py
  2. Add new entry to DRAWER_STYLES dict
  3. Implement the build method if needed

To add new handle styles:
  1. Open commands/hardware_pulls.py
  2. Add to HANDLE_CATALOG and MOUNTING_PATTERNS
  3. Follow existing patterns


CNC EXPORT WORKFLOW
-------------------
1. Build cabinet with this add-in
2. Use MapBoards Pro (Autodesk App Store) to:
   - Nest parts onto sheet goods
   - Add dogbone fillets
   - Export DXF for CNC
3. Alternative: Use Fusion's built-in Arrange tool
   (Manufacturing workspace → Arrange)


KNOWN LIMITATIONS
-----------------
• Dovetail joints are visual representations, not full 3D joinery
• Edge banding thickness not yet parameterized
• No cut list export (use Fusion's Parts List in Drawings)
• Single cabinet per run (batch mode not supported)
• Hardware is geometric only (no motion/joints on hinges)


SUPPORT
-------
This is a community add-in. For issues:
• Check the Fusion 360 API forums
• Verify against latest Fusion 360 version
• Test with simple configurations first


VERSION HISTORY
---------------
1.0.0 — Initial release
       • Frameless & face-frame cabinets
       • Blum hinge & slide boring
       • System 32 line boring
       • Doweled & dovetailed drawer boxes
       • Multiple drawer front styles
       • Handle & pull placement


================================================================================
                  Built for Fusion 360 — Happy Cabinetmaking!
================================================================================