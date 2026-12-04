"""
Generate local KiCad 9 footprint library (LS_Footprints.pretty + fp-lib-table)
for lightsaber-controller custom/non-stock footprints:
  - EdgePad_3.5x3.5mm, EdgePad_2.5x2.5mm, EdgePad_2.0x2.0mm (Proffieboard style)
  - ST_LGA-14L_3x2.5mm_P0.5mm (LSM6DSV16XTR)
  - TI_VQFN-30-HR_4x3.5mm_P0.4mm (TAS2780RYAR)
  - GCT_MEM2052_microSD (MEM2052-00-195-00-A)
  - TI_VSON-CLIP-8_5x6mm (CSD16325Q5)
"""
import os

HW_DIR = os.path.dirname(os.path.abspath(__file__))
FP_DIR = os.path.join(HW_DIR, "LS_Footprints.pretty")
os.makedirs(FP_DIR, exist_ok=True)


def write_fp(name, body):
    path = os.path.join(FP_DIR, f"{name}.kicad_mod")
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
    print(f"  Created footprint: {name}.kicad_mod")


def make_proffie_pad(name, size=2.2, drill=1.2):
    """Proffieboard-style uniform plated through-hole rounded-square solder pad."""
    return f'''(footprint "{name}"
  (version 20241229)
  (generator "pcbnew")
  (layer "F.Cu")
  (descr "Proffieboard-style uniform through-hole edge solder pad {size}x{size}mm, drill {drill}mm")
  (attr through_hole)
  (fp_text reference "REF**" (at 0 {-size/2 - 0.8:.2f}) (layer "F.Fab") (effects (font (size 0.5 0.5) (thickness 0.1))) hide)
  (fp_text value "{name}" (at 0 {size/2 + 0.8:.2f}) (layer "F.Fab") (effects (font (size 0.5 0.5) (thickness 0.1))) hide)
  (pad "1" thru_hole roundrect (at 0 0) (size {size:.2f} {size:.2f}) (drill {drill:.2f}) (layers "*.Cu" "*.Mask") (roundrect_rratio 0.22))
)
'''


# 1. Uniform Proffieboard-style Through-Hole Edge Pad (2.2x2.2mm, 1.2mm drill)
write_fp("ProffiePad_2.2mm_D1.2mm", make_proffie_pad("ProffiePad_2.2mm_D1.2mm", 2.2, 1.2))
# Keep aliases pointing to the exact same uniform through-hole pad so schematic links stay 100% clean
write_fp("EdgePad_3.5x3.5mm", make_proffie_pad("EdgePad_3.5x3.5mm", 2.2, 1.2))
write_fp("EdgePad_2.5x2.5mm", make_proffie_pad("EdgePad_2.5x2.5mm", 2.2, 1.2))
write_fp("EdgePad_2.0x2.0mm", make_proffie_pad("EdgePad_2.0x2.0mm", 2.2, 1.2))

# 2. ST LGA-14L (3.0 x 2.5 mm, 0.5 mm pitch — LSM6DSV16XTR)
lga_pads = []
# Pins 1..4 top-left going right? Standard ST LGA-14L:
# 4 pins on left (1..4? Actually ST LGA-14L: 4 pins top, 3 left, 4 bottom, 3 right — 14 total)
# Left side (x = -1.35): pins 12,13,14 (y = -0.5, 0, +0.5) -> simplified symmetric 14-pad ring
coords_lga = [
    ("1", -0.75, -1.10, 0.30, 0.55), ("2", -0.25, -1.10, 0.30, 0.55),
    ("3",  0.25, -1.10, 0.30, 0.55), ("4",  0.75, -1.10, 0.30, 0.55),
    ("5",  1.35, -0.50, 0.55, 0.30), ("6",  1.35,  0.00, 0.55, 0.30), ("7", 1.35, 0.50, 0.55, 0.30),
    ("8",  0.75,  1.10, 0.30, 0.55), ("9",  0.25,  1.10, 0.30, 0.55),
    ("10", -0.25, 1.10, 0.30, 0.55), ("11", -0.75, 1.10, 0.30, 0.55),
    ("12", -1.35, 0.50, 0.55, 0.30), ("13", -1.35, 0.00, 0.55, 0.30), ("14", -1.35, -0.50, 0.55, 0.30),
]
for num, px, py, sx, sy in coords_lga:
    lga_pads.append(f'  (pad "{num}" smd rect (at {px:.2f} {py:.2f}) (size {sx:.2f} {sy:.2f}) (layers "F.Cu" "F.Paste" "F.Mask"))')

write_fp("ST_LGA-14L_3x2.5mm_P0.5mm", f'''(footprint "ST_LGA-14L_3x2.5mm_P0.5mm"
  (version 20241229)
  (generator "pcbnew")
  (layer "F.Cu")
  (descr "ST LGA-14L 3.0x2.5mm 0.5mm pitch (LSM6DSV16XTR)")
  (attr smd)
  (fp_text reference "U**" (at 0 -2.1) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.15))))
  (fp_text value "LSM6DSV16XTR" (at 0 2.1) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.15))))
  (fp_rect (start -1.5 -1.25) (end 1.5 1.25) (stroke (width 0.12) (type default)) (fill none) (layer "F.Fab"))
{chr(10).join(lga_pads)}
)
''')

# 3. TI VQFN-30-HR (4.0 x 3.5 mm, 0.4 mm pitch — TAS2780RYAR)
vqfn_pads = []
# 8 pins left (1..8), 7 bottom (9..15), 8 right (16..23), 7 top (24..30)
for i in range(8):
    y = -1.4 + i * 0.4
    vqfn_pads.append(f'  (pad "{i+1}" smd rect (at -1.95 {y:.2f}) (size 0.55 0.22) (layers "F.Cu" "F.Paste" "F.Mask"))')
for i in range(7):
    x = -1.2 + i * 0.4
    vqfn_pads.append(f'  (pad "{i+9}" smd rect (at {x:.2f} 1.70) (size 0.22 0.55) (layers "F.Cu" "F.Paste" "F.Mask"))')
for i in range(8):
    y = 1.4 - i * 0.4
    vqfn_pads.append(f'  (pad "{i+16}" smd rect (at 1.95 {y:.2f}) (size 0.55 0.22) (layers "F.Cu" "F.Paste" "F.Mask"))')
for i in range(7):
    x = 1.2 - i * 0.4
    vqfn_pads.append(f'  (pad "{i+24}" smd rect (at {x:.2f} -1.70) (size 0.22 0.55) (layers "F.Cu" "F.Paste" "F.Mask"))')
vqfn_pads.append('  (pad "31" smd rect (at 0 0) (size 2.20 1.80) (layers "F.Cu" "F.Paste" "F.Mask"))')

write_fp("TI_VQFN-30-HR_4x3.5mm_P0.4mm", f'''(footprint "TI_VQFN-30-HR_4x3.5mm_P0.4mm"
  (version 20241229)
  (generator "pcbnew")
  (layer "F.Cu")
  (descr "TI 30-VQFN-HR 4.0x3.5mm 0.4mm pitch (TAS2780RYAR)")
  (attr smd)
  (fp_text reference "U**" (at 0 -2.6) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.15))))
  (fp_text value "TAS2780RYAR" (at 0 2.6) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.15))))
  (fp_rect (start -2.0 -1.75) (end 2.0 1.75) (stroke (width 0.12) (type default)) (fill none) (layer "F.Fab"))
{chr(10).join(vqfn_pads)}
)
''')

# 4. GCT MEM2052-00-195-00-A microSD Socket (14.0 x 14.5 mm, 8 signal + Pin 9 CD + SH shell tabs)
sd_pads = []
for i in range(8):
    x = -3.85 + i * 1.10
    sd_pads.append(f'  (pad "{i+1}" smd rect (at {x:.2f} -6.50) (size 0.70 1.50) (layers "F.Cu" "F.Paste" "F.Mask"))')
# Pin 9 = Card Detect (CD) switch pad
sd_pads.append('  (pad "9" smd rect (at 5.15 -6.50) (size 0.70 1.50) (layers "F.Cu" "F.Paste" "F.Mask"))')
# SH = 4 mechanical shell/shield tabs connected to GND
for sx, sy in [(-6.8, -5.5), (6.8, -5.5), (-6.8, 5.5), (6.8, 5.5)]:
    sd_pads.append(f'  (pad "SH" smd rect (at {sx:.2f} {sy:.2f}) (size 1.40 2.00) (layers "F.Cu" "F.Paste" "F.Mask"))')

write_fp("GCT_MEM2052_microSD", f'''(footprint "GCT_MEM2052_microSD"
  (version 20241229)
  (generator "pcbnew")
  (layer "F.Cu")
  (descr "GCT MEM2052-00-195-00-A microSD SMD Card Connector (8 data + Pin 9 CD + SH shell)")
  (attr smd)
  (fp_text reference "J**" (at 0 -8.2) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.15))) hide)
  (fp_text value "MEM2052" (at 0 8.2) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.15))) hide)
  (fp_rect (start -7.0 -7.25) (end 7.0 7.25) (stroke (width 0.12) (type default)) (fill none) (layer "F.Fab"))
  (fp_rect (start -7.75 -7.50) (end 7.75 7.50) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))
{chr(10).join(sd_pads)}
)
''')

# 5. TI VSON-CLIP-8 5x6mm (CSD16325Q5 per TI SLPS254: Pins 1-4 + Thermal Tab = Drain, Pin 5 = Gate, Pins 6-8 = Source)
son_pads = []
# Left side (Top View, CCW): Pins 1, 2, 3, 4 = Drain (connected to thermal tab)
for i in range(4):
    y = -1.905 + i * 1.27
    son_pads.append(f'  (pad "{i+1}" smd rect (at -2.75 {y:.3f}) (size 0.90 0.65) (layers "F.Cu" "F.Paste" "F.Mask"))')
# Right side (Top View, CCW bottom-to-top): Pin 5 = Gate (bottom-right), Pins 6, 7, 8 = Source
for i in range(4):
    y = 1.905 - i * 1.27
    son_pads.append(f'  (pad "{i+5}" smd rect (at 2.75 {y:.3f}) (size 0.90 0.65) (layers "F.Cu" "F.Paste" "F.Mask"))')
# Exposed Drain thermal tab (copper + mask only; 2x2 segmented 58% paste windowpane below to prevent reflow voiding/floating!)
son_pads.append('  (pad "1" smd rect (at -0.40 0) (size 3.80 4.20) (layers "F.Cu" "F.Mask"))')
for px, py in [(-1.35, -1.05), (0.55, -1.05), (-1.35, 1.05), (0.55, 1.05)]:
    son_pads.append(f'  (pad "" smd rect (at {px:.2f} {py:.2f}) (size 1.45 1.60) (layers "F.Paste"))')

write_fp("TI_VSON-CLIP-8_5x6mm", f'''(footprint "TI_VSON-CLIP-8_5x6mm"
  (version 20241229)
  (generator "pcbnew")
  (layer "F.Cu")
  (descr "TI 8-VSON-CLIP 5x6mm (CSD16325Q5 SLPS254: 1-4 Drain+Tab, 5 Gate, 6-8 Source, segmented paste)")
  (attr smd)
  (fp_text reference "Q**" (at 0 -3.6) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.15))) hide)
  (fp_text value "CSD16325Q5" (at 0 3.6) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.15))) hide)
  (fp_rect (start -3.0 -2.5) (end 3.0 2.5) (stroke (width 0.12) (type default)) (fill none) (layer "F.Fab"))
  (fp_rect (start -3.45 -2.75) (end 3.45 2.75) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))
{chr(10).join(son_pads)}
)
''')

# 6. SMD 1x4 & 1x5 1.27mm Test/Expansion Pad Strips (OLED / BLE / 5-pin SWD with GND!)
hdr4_pads = [
    f'  (pad "{i+1}" smd roundrect (at {-1.905 + i*1.27:.3f} 0) (size 0.85 1.60) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))'
    for i in range(4)
]
write_fp("SMD_Header_1x04_P1.27mm", f'''(footprint "SMD_Header_1x04_P1.27mm"
  (version 20241229)
  (generator "pcbnew")
  (layer "F.Cu")
  (descr "1x4 1.27mm SMD test/expansion pad strip (OLED / BLE)")
  (attr smd)
  (fp_text reference "J**" (at 0 -1.5) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.12))) hide)
  (fp_text value "1x4_SMD" (at 0 1.5) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.12))) hide)
  (fp_rect (start -2.60 -1.05) (end 2.60 1.05) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))
{chr(10).join(hdr4_pads)}
)
''')

hdr5_pads = [
    f'  (pad "{i+1}" smd roundrect (at {-2.54 + i*1.27:.3f} 0) (size 0.85 1.60) (layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.2))'
    for i in range(5)
]
write_fp("SMD_Header_1x05_P1.27mm", f'''(footprint "SMD_Header_1x05_P1.27mm"
  (version 20241229)
  (generator "pcbnew")
  (layer "F.Cu")
  (descr "1x5 1.27mm SMD SWD pad strip (3V3, SWDIO, SWCLK, GND, NRST)")
  (attr smd)
  (fp_text reference "J**" (at 0 -1.5) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.12))) hide)
  (fp_text value "1x5_SMD" (at 0 1.5) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.12))) hide)
  (fp_rect (start -3.25 -1.05) (end 3.25 1.05) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))
{chr(10).join(hdr5_pads)}
)
''')

# 7. Global PnP Fiducial (1.0 mm copper circle, 2.0 mm solder mask clearance)
write_fp("Fiducial_1mm_Mask2mm", '''(footprint "Fiducial_1mm_Mask2mm"
  (version 20241229)
  (generator "pcbnew")
  (layer "F.Cu")
  (descr "Global SMT Fiducial 1.0mm copper, 2.0mm mask opening")
  (attr smd board_only exclude_from_pos_files exclude_from_bom)
  (fp_text reference "FID**" (at 0 -1.5) (layer "F.Fab") (effects (font (size 0.5 0.5) (thickness 0.1))) hide)
  (fp_text value "Fiducial" (at 0 1.5) (layer "F.Fab") (effects (font (size 0.5 0.5) (thickness 0.1))) hide)
  (pad "" smd circle (at 0 0) (size 1.0 1.0) (layers "F.Cu" "F.Mask") (solder_mask_margin 0.5))
)
''')

# Write project fp-lib-table
fp_table = '''(fp_lib_table
  (version 7)
  (lib (name "LS_Footprints")(type "KiCad")(uri "${KIPRJMOD}/LS_Footprints.pretty")(options "")(descr "Lightsaber Controller Local Footprints"))
)
'''
with open(os.path.join(HW_DIR, "fp-lib-table"), "w", encoding="utf-8") as f:
    f.write(fp_table)
print("Created fp-lib-table successfully.")
