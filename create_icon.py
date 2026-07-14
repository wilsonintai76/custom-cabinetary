#!/usr/bin/env python3
"""
Generate cabinet icon PNG for Custom Cabinetry Fusion 360 Add-In.
Outputs: icon_32.png (32×32) and icon_64.png (64×64)
No external dependencies — pure Python standard library.
"""

import struct
import zlib
import os

# ============================================================
#  COLOR PALETTE (RGBA)
# ============================================================
CABINET_BODY     = (0x5B, 0x8D, 0xEF, 0xFF)  # Blue-gray cabinet
CABINET_DARK     = (0x4A, 0x7A, 0xD4, 0xFF)  # Darker for toe kick
DOOR_LEFT        = (0xF5, 0xF7, 0xFA, 0xFF)  # Off-white left door
DOOR_RIGHT       = (0xEE, 0xF0, 0xF4, 0xFF)  # Slightly darker right door
DOOR_GAP         = (0x3A, 0x5A, 0x9F, 0xFF)  # Gap between doors
HANDLE           = (0xD0, 0xD3, 0xD8, 0xFF)  # Silver/chrome handles
SHADOW_LIGHT     = (0x00, 0x00, 0x00, 0x30)  # Subtle shadow
SHADOW_DARK      = (0x00, 0x00, 0x00, 0x15)  # Lighter shadow
TRANSPARENT      = (0x00, 0x00, 0x00, 0x00)
COUNTER_EDGE     = (0x6B, 0x9D, 0xFF, 0xFF)  # Slightly lighter top edge
DOOR_INNER_LINE  = (0xDD, 0xE0, 0xE5, 0xFF)  # Subtle panel line


# ============================================================
#  ICON DESIGN AT 32×32
# ============================================================

def design_32x32():
    """Create 32×32 pixel icon as 2D array of (R,G,B,A) tuples"""
    pixels = [[TRANSPARENT for _ in range(32)] for _ in range(32)]
    
    # ── SHADOW (rows 2-3, 30-31) ──
    for y in [2, 3]:
        for x in range(4, 31):
            pixels[y][x] = SHADOW_DARK
    for y in [30, 31]:
        for x in range(3, 30):
            pixels[y][x] = SHADOW_LIGHT if y == 30 else SHADOW_DARK
    
    # ── CABINET BODY (rows 4-27) ──
    for y in range(4, 28):
        for x in range(3, 29):
            # Top edge highlight (row 4)
            if y == 4:
                pixels[y][x] = COUNTER_EDGE
            # Toe kick area (rows 24-27)
            elif y >= 24:
                if x >= 3 and x <= 28:
                    pixels[y][x] = CABINET_DARK
            # Main body
            else:
                pixels[y][x] = CABINET_BODY
    
    # ── TOE KICK SHADOW LINE ──
    for x in range(3, 29):
        pixels[24][x] = (0x3D, 0x6B, 0xC0, 0xFF)  # Darker line at top of toe kick
    
    # ── LEFT DOOR (rows 6-23, cols 4-14) ──
    for y in range(6, 23):
        for x in range(4, 14):
            pixels[y][x] = DOOR_LEFT
    
    # ── RIGHT DOOR (rows 6-23, cols 16-27) ──
    for y in range(6, 23):
        for x in range(16, 28):
            pixels[y][x] = DOOR_RIGHT
    
    # ── DOOR INNER PANEL LINES (Shaker-style inset) ──
    # Left door panel line
    for y in range(9, 21):
        for x in range(6, 12):
            pixels[y][x] = DOOR_INNER_LINE
    # Right door panel line
    for y in range(9, 21):
        for x in range(18, 25):
            pixels[y][x] = DOOR_INNER_LINE
    
    # ── DOOR GAP (col 15, rows 6-23) ──
    for y in range(6, 23):
        pixels[y][15] = DOOR_GAP
    
    # ── LEFT HANDLE (col 12-13, rows 13-15) ──
    for y in range(13, 16):
        for x in range(12, 14):
            pixels[y][x] = HANDLE
    
    # ── RIGHT HANDLE (col 24-25, rows 13-15) ──
    for y in range(13, 16):
        for x in range(24, 26):
            pixels[y][x] = HANDLE
    
    # ── HANDLE HIGHLIGHT ──
    pixels[14][12] = (0xE8, 0xEA, 0xEE, 0xFF)
    pixels[14][24] = (0xE8, 0xEA, 0xEE, 0xFF)
    
    # ── BOTTOM CABINET LINE (shadow under doors) ──
    for x in range(4, 15):
        pixels[23][x] = (0xC8, 0xCC, 0xD4, 0xFF)
    for x in range(16, 28):
        pixels[23][x] = (0xC0, 0xC4, 0xCC, 0xFF)
    
    # ── CORNER ROUNDING (anti-alias edges) ──
    # Top corners
    pixels[4][3] = (0x5B, 0x8D, 0xEF, 0x80)
    pixels[4][28] = (0x5B, 0x8D, 0xEF, 0x80)
    pixels[5][3] = (0x5B, 0x8D, 0xEF, 0xC0)
    pixels[5][28] = (0x5B, 0x8D, 0xEF, 0xC0)
    
    # Bottom corners (toe kick)
    pixels[27][3] = (0x4A, 0x7A, 0xD4, 0x80)
    pixels[27][28] = (0x4A, 0x7A, 0xD4, 0x80)
    pixels[26][3] = (0x4A, 0x7A, 0xD4, 0xC0)
    pixels[26][28] = (0x4A, 0x7A, 0xD4, 0xC0)
    
    return pixels


def scale_to_64(pixels_32):
    """Scale 32×32 icon to 64×64 using 2× pixel doubling"""
    pixels_64 = [[TRANSPARENT for _ in range(64)] for _ in range(64)]
    
    for y in range(32):
        for x in range(32):
            color = pixels_32[y][x]
            # 2×2 block
            pixels_64[y*2][x*2] = color
            pixels_64[y*2][x*2 + 1] = color
            pixels_64[y*2 + 1][x*2] = color
            pixels_64[y*2 + 1][x*2 + 1] = color
    
    return pixels_64


# ============================================================
#  PNG ENCODER (Pure Python — no PIL required)
# ============================================================

def create_png(pixels, filename):
    """
    Write a proper PNG file from a 2D array of (R,G,B,A) tuples.
    Uses deflate compression (zlib).
    """
    height = len(pixels)
    width = len(pixels[0])
    
    # Build raw image data (filter byte + RGB values per row)
    raw_data = b''
    for row in pixels:
        raw_data += b'\x00'  # Filter byte: None
        for r, g, b, a in row:
            raw_data += struct.pack('BBBB', r, g, b, a)
    
    # Compress with zlib
    compressed = zlib.compress(raw_data)
    
    # ─── PNG CHUNK HELPERS ───
    def make_chunk(chunk_type, data):
        """Create a PNG chunk with CRC"""
        chunk = chunk_type + data
        crc = struct.pack('>I', zlib.crc32(chunk) & 0xFFFFFFFF)
        return struct.pack('>I', len(data)) + chunk + crc
    
    # ─── BUILD PNG ───
    png = b''
    
    # PNG Signature
    png += b'\x89PNG\r\n\x1a\n'
    
    # IHDR Chunk (Image Header)
    ihdr_data = struct.pack('>IIBBBBB',
        width, height,       # Width, Height
        8,                   # Bit depth (8 bits per channel)
        6,                   # Color type (6 = RGBA)
        0,                   # Compression method
        0,                   # Filter method
        0                    # Interlace method
    )
    png += make_chunk(b'IHDR', ihdr_data)
    
    # IDAT Chunk (Image Data)
    png += make_chunk(b'IDAT', compressed)
    
    # IEND Chunk (Image End)
    png += make_chunk(b'IEND', b'')
    
    # Write to file
    with open(filename, 'wb') as f:
        f.write(png)
    
    print(f'  ✓ Created: {filename} ({width}×{height}, {os.path.getsize(filename)} bytes)')


# ============================================================
#  MAIN
# ============================================================

def main():
    output_dir = os.path.dirname(os.path.abspath(__file__))
    resources_dir = os.path.join(output_dir, 'resources')
    
    # Create resources directory if it doesn't exist
    os.makedirs(resources_dir, exist_ok=True)
    
    print('\n' + '='*50)
    print('  Custom Cabinetry — Icon Generator')
    print('='*50 + '\n')
    
    # Generate 32×32 icon
    pixels_32 = design_32x32()
    create_png(pixels_32, os.path.join(resources_dir, 'icon_32.png'))
    
    # Generate 64×64 icon (retina)
    pixels_64 = scale_to_64(pixels_32)
    create_png(pixels_64, os.path.join(resources_dir, 'icon_64.png'))
    
    # Copy 32×32 as default icon.png (what Fusion 360 expects)
    import shutil
    icon_default = os.path.join(resources_dir, 'icon.png')
    shutil.copy(os.path.join(resources_dir, 'icon_32.png'), icon_default)
    print(f'  ✓ Created: {icon_default} (default)')
    
    print('\n' + '='*50)
    print('  Icons generated successfully!')
    print(f'  Location: {resources_dir}')
    print('='*50 + '\n')
    
    # Print preview as ASCII art
    print('  Preview (ASCII):\n')
    ascii_preview(pixels_32)
    print()


def ascii_preview(pixels):
    """Print ASCII art preview of the icon"""
    # Map colors to ASCII characters
    color_map = {
        CABINET_BODY: '█',
        CABINET_DARK: '▓',
        COUNTER_EDGE: '▀',
        DOOR_LEFT: '░',
        DOOR_RIGHT: '▒',
        DOOR_GAP: '│',
        HANDLE: '■',
        DOOR_INNER_LINE: '·',
        (0x4A, 0x7A, 0xD4, 0x80): '▓',
        (0x4A, 0x7A, 0xD4, 0xC0): '▓',
        (0x5B, 0x8D, 0xEF, 0x80): '█',
        (0x5B, 0x8D, 0xEF, 0xC0): '█',
    }
    
    for y in range(0, len(pixels), 2):  # Skip every other row for preview
        row = '  '
        for x in range(len(pixels[0])):
            color = pixels[y][x]
            if color[3] == 0:  # Fully transparent
                row += ' '
            elif color in color_map:
                row += color_map[color]
            elif color == SHADOW_LIGHT or color == SHADOW_DARK:
                row += '·'
            elif color == (0x3D, 0x6B, 0xC0, 0xFF):
                row += '─'
            elif color == (0xC8, 0xCC, 0xD4, 0xFF) or color == (0xC0, 0xC4, 0xCC, 0xFF):
                row += '═'
            elif color == HANDLE or color == (0xE8, 0xEA, 0xEE, 0xFF):
                row += '■'
            else:
                row += '?'
        print(row)


if __name__ == '__main__':
    main()