"""
Generate a clean, spacious, human-readable A2 (594 x 420 mm) KiCad 9 schematic
with REAL wired circuit topologies, proper graphical symbols (R, C, D, LED,
MOSFET, GND triangle, power rails), junction dots, 100% 1.27mm grid-aligned
pins, ZERO text overlap, and 0 Errors / 0 Warnings in KiCad 9 ERC.

Project: lightsaber-controller (4x NeoPixel, Rev 2.2 LTspice Verified)
"""
import os
import uuid

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT_DIR, exist_ok=True)


def uid():
    return str(uuid.uuid4())


def snap(v):
    """Snap any coordinate to exact 1.27 mm (50 mil) KiCad grid."""
    return round(round(v / 1.27) * 1.27, 2)


ROOT_UUID = uid()

lib_symbols = []
instances = []
wires = []
junctions = []
labels = []
texts = []
boxes = []


def add_box(x1, y1, x2, y2, title):
    """Clean dashed subsystem enclosure box with crisp blue title (Proffieboard + structured hybrid)."""
    x1, y1, x2, y2 = snap(x1), snap(y1), snap(x2), snap(y2)
    boxes.append(
        f'  (rectangle (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f})\n'
        f'    (stroke (width 0.35) (type dash) (color 60 110 185 1))\n'
        f'    (fill (type none))\n'
        f'    (uuid "{uid()}")\n'
        f'  )'
    )
    texts.append(
        f'  (text "{title}" (exclude_from_sim no) (at {x1 + 3.81:.2f} {y1 + 5.08:.2f} 0)\n'
        f'    (effects (font (size 2.8 2.8) bold (color 45 75 190 1)) (justify left))\n'
        f'    (uuid "{uid()}")\n'
        f'  )'
    )


def add_note(text, x, y, size=1.4):
    texts.append(
        f'  (text "{text}" (exclude_from_sim no) (at {snap(x):.2f} {snap(y):.2f} 0)\n'
        f'    (effects (font (size {size:.2f} {size:.2f}) italic) (justify left))\n'
        f'    (uuid "{uid()}")\n'
        f'  )'
    )


def add_wire(x1, y1, x2, y2):
    x1, y1, x2, y2 = snap(x1), snap(y1), snap(x2), snap(y2)
    if abs(x1 - x2) < 1e-4 and abs(y1 - y2) < 1e-4:
        return
    wires.append(
        f'  (wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f}))\n'
        f'    (stroke (width 0) (type default))\n'
        f'    (uuid "{uid()}")\n'
        f'  )'
    )


def add_bus_h(y, xs):
    """Draw a horizontal wire split at every tap X so KiCad 9 ERC connects 100% cleanly."""
    y = snap(y)
    pts = sorted(set(snap(x) for x in xs))
    for a, b in zip(pts[:-1], pts[1:]):
        add_wire(a, y, b, y)


def add_bus_v(x, ys):
    """Draw a vertical wire split at every tap Y so KiCad 9 ERC connects 100% cleanly."""
    x = snap(x)
    pts = sorted(set(snap(y) for y in ys))
    for a, b in zip(pts[:-1], pts[1:]):
        add_wire(x, a, x, b)


def add_ortho(x1, y1, x2, y2, horiz_first=True):
    x1, y1, x2, y2 = snap(x1), snap(y1), snap(x2), snap(y2)
    if abs(x1 - x2) < 1e-4 or abs(y1 - y2) < 1e-4:
        add_wire(x1, y1, x2, y2)
    elif horiz_first:
        add_wire(x1, y1, x2, y1)
        add_wire(x2, y1, x2, y2)
    else:
        add_wire(x1, y1, x1, y2)
        add_wire(x1, y2, x2, y2)


def add_junc(x, y):
    junctions.append(
        f'  (junction (at {snap(x):.2f} {snap(y):.2f}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))'
    )


POWER_NETS = {"GND", "PGND", "+3V3", "VBAT+", "VBAT_PROT", "VBUS", "SD_VDD"}


def add_label(name, x, y, angle=0, size=1.27, is_power=False):
    """Use Proffieboard-style boxed global_label for signals, compact label for power rails."""
    if is_power or name in POWER_NETS:
        justify = "left" if angle == 0 else "right"
        labels.append(
            f'  (label "{name}" (at {snap(x):.2f} {snap(y):.2f} {angle}) (fields_autoplaced yes)\n'
            f'    (effects (font (size {size:.2f} {size:.2f})) (justify {justify} bottom))\n'
            f'    (uuid "{uid()}")\n'
            f'  )'
        )
    else:
        justify = "left" if angle == 0 else "right"
        labels.append(
            f'  (global_label "{name}" (shape bidirectional) (at {snap(x):.2f} {snap(y):.2f} {angle}) (fields_autoplaced yes)\n'
            f'    (effects (font (size {size:.2f} {size:.2f})) (justify {justify}))\n'
            f'    (uuid "{uid()}")\n'
            f'  )'
        )


# ---------------------------------------------------------------------------
# Standard EE Graphical Symbols (All pins strictly on 1.27mm grid!)
# ---------------------------------------------------------------------------
def define_passive_symbols():
    lib_symbols.append('''    (symbol "LS:R" (in_bom yes) (on_board yes)
      (property "Reference" "R" (at 2.54 1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Value" "R" (at 2.54 -1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "R_0_1"
        (rectangle (start -1.016 2.54) (end 1.016 -2.54) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "R_1_1"
        (pin passive line (at 0 3.81 270) (length 1.27) (name "~" (effects (font (size 1.0 1.0)) hide)) (number "1" (effects (font (size 1.0 1.0)) hide)))
        (pin passive line (at 0 -3.81 90) (length 1.27) (name "~" (effects (font (size 1.0 1.0)) hide)) (number "2" (effects (font (size 1.0 1.0)) hide)))
      )
    )''')

    lib_symbols.append('''    (symbol "LS:C" (in_bom yes) (on_board yes)
      (property "Reference" "C" (at 2.54 1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Value" "C" (at 2.54 -1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "C_0_1"
        (polyline (pts (xy -2.032 0.762) (xy 2.032 0.762)) (stroke (width 0.45) (type default)) (fill (type none)))
        (polyline (pts (xy -2.032 -0.762) (xy 2.032 -0.762)) (stroke (width 0.45) (type default)) (fill (type none)))
      )
      (symbol "C_1_1"
        (pin passive line (at 0 3.81 270) (length 3.048) (name "~" (effects (font (size 1.0 1.0)) hide)) (number "1" (effects (font (size 1.0 1.0)) hide)))
        (pin passive line (at 0 -3.81 90) (length 3.048) (name "~" (effects (font (size 1.0 1.0)) hide)) (number "2" (effects (font (size 1.0 1.0)) hide)))
      )
    )''')

    lib_symbols.append('''    (symbol "LS:D_TVS" (in_bom yes) (on_board yes)
      (property "Reference" "D" (at 2.54 1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Value" "TVS" (at 2.54 -1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "D_TVS_0_1"
        (polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27) (xy 0 1.27) (xy -1.27 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -1.524 1.27) (xy 1.524 1.27)) (stroke (width 0.35) (type default)) (fill (type none)))
        (polyline (pts (xy -1.524 1.27) (xy -1.905 0.762)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 1.524 1.27) (xy 1.905 1.778)) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "D_TVS_1_1"
        (pin passive line (at 0 3.81 270) (length 2.54) (name "K" (effects (font (size 1.0 1.0)) hide)) (number "1" (effects (font (size 1.0 1.0)) hide)))
        (pin passive line (at 0 -3.81 90) (length 2.54) (name "A" (effects (font (size 1.0 1.0)) hide)) (number "2" (effects (font (size 1.0 1.0)) hide)))
      )
    )''')

    lib_symbols.append('''    (symbol "LS:LED" (in_bom yes) (on_board yes)
      (property "Reference" "LED" (at 2.54 1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Value" "LED" (at 2.54 -1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "LED_0_1"
        (polyline (pts (xy -1.27 1.27) (xy 1.27 1.27) (xy 0 -1.27) (xy -1.27 1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27)) (stroke (width 0.35) (type default)) (fill (type none)))
        (polyline (pts (xy 1.5 0.5) (xy 2.6 -0.2)) (stroke (width 0.2) (type default)) (fill (type none)))
        (polyline (pts (xy 1.5 -0.5) (xy 2.6 -1.2)) (stroke (width 0.2) (type default)) (fill (type none)))
      )
      (symbol "LED_1_1"
        (pin passive line (at 0 3.81 270) (length 2.54) (name "A" (effects (font (size 1.0 1.0)) hide)) (number "1" (effects (font (size 1.0 1.0)) hide)))
        (pin passive line (at 0 -3.81 90) (length 2.54) (name "K" (effects (font (size 1.0 1.0)) hide)) (number "2" (effects (font (size 1.0 1.0)) hide)))
      )
    )''')

    lib_symbols.append('''    (symbol "LS:NTC" (in_bom yes) (on_board yes)
      (property "Reference" "RT" (at 2.54 1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Value" "NTC" (at 2.54 -1.27 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "NTC_0_1"
        (rectangle (start -1.016 2.54) (end 1.016 -2.54) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -1.778 -1.778) (xy 1.778 1.778)) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "NTC_1_1"
        (pin passive line (at 0 3.81 270) (length 1.27) (name "~" (effects (font (size 1.0 1.0)) hide)) (number "1" (effects (font (size 1.0 1.0)) hide)))
        (pin passive line (at 0 -3.81 90) (length 1.27) (name "~" (effects (font (size 1.0 1.0)) hide)) (number "2" (effects (font (size 1.0 1.0)) hide)))
      )
    )''')

    lib_symbols.append('''    (symbol "LS:NetTie" (in_bom yes) (on_board yes)
      (property "Reference" "NT" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Value" "Star-GND" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "NetTie_0_1"
        (circle (center 0 0) (radius 1.27) (stroke (width 0.254) (type default)) (fill (type background)))
        (polyline (pts (xy -1.27 0) (xy 1.27 0)) (stroke (width 0.35) (type default)) (fill (type none)))
      )
      (symbol "NetTie_1_1"
        (pin passive line (at -3.81 0 0) (length 2.54) (name "1" (effects (font (size 0.8 0.8)) hide)) (number "1" (effects (font (size 0.8 0.8)) hide)))
        (pin passive line (at 3.81 0 180) (length 2.54) (name "2" (effects (font (size 0.8 0.8)) hide)) (number "2" (effects (font (size 0.8 0.8)) hide)))
      )
    )''')

    # Tactile Switch (BOOT0 / RESET) — horizontal pins at (-3.81, 0) and (+3.81, 0)
    lib_symbols.append('''    (symbol "LS:SW_Push" (in_bom yes) (on_board yes)
      (property "Reference" "SW" (at 0 3.05 0) (effects (font (size 1.15 1.15) bold)))
      (property "Value" "SW_Push" (at 0 -2.54 0) (effects (font (size 1.1 1.1))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "SW_Push_0_1"
        (circle (center -1.27 0) (radius 0.381) (stroke (width 0.254) (type default)) (fill (type none)))
        (circle (center 1.27 0) (radius 0.381) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -1.27 0.762) (xy 1.27 0.762)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 0 0.762) (xy 0 2.032)) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "SW_Push_1_1"
        (pin passive line (at -3.81 0 0) (length 2.54) (name "1" (effects (font (size 0.8 0.8)) hide)) (number "1" (effects (font (size 0.8 0.8)) hide)))
        (pin passive line (at 3.81 0 180) (length 2.54) (name "2" (effects (font (size 0.8 0.8)) hide)) (number "2" (effects (font (size 0.8 0.8)) hide)))
      )
    )''')

    # Ferrite Bead (600R @ 100MHz for VDDA filtering, Proffieboard style)
    lib_symbols.append('''    (symbol "LS:FB" (in_bom yes) (on_board yes)
      (property "Reference" "FB" (at 0 2.54 0) (effects (font (size 1.15 1.15) bold)))
      (property "Value" "600R" (at 0 -2.54 0) (effects (font (size 1.1 1.1))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "FB_0_1"
        (rectangle (start -2.032 1.016) (end 2.032 -1.016) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -1.524 -1.016) (xy 1.524 1.016)) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "FB_1_1"
        (pin passive line (at -3.81 0 0) (length 1.778) (name "1" (effects (font (size 0.8 0.8)) hide)) (number "1" (effects (font (size 0.8 0.8)) hide)))
        (pin passive line (at 3.81 0 180) (length 1.778) (name "2" (effects (font (size 0.8 0.8)) hide)) (number "2" (effects (font (size 0.8 0.8)) hide)))
      )
    )''')

    # Clean GND triangle (Value hidden; single net label carries the net name cleanly!)
    lib_symbols.append('''    (symbol "LS:GND_SYM" (in_bom no) (on_board no)
      (property "Reference" "#PWR" (at 0 -5.08 0) (effects (font (size 1.0 1.0)) hide))
      (property "Value" "GND" (at 0 -3.81 0) (effects (font (size 1.0 1.0)) hide))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "GND_SYM_0_1"
        (polyline (pts (xy 0 0) (xy 0 -1.27) (xy 1.524 -1.27) (xy 0 -2.54) (xy -1.524 -1.27) (xy 0 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "GND_SYM_1_1"
        (pin passive line (at 0 0 270) (length 0) (name "GND" (effects (font (size 1.0 1.0)) hide)) (number "1" (effects (font (size 1.0 1.0)) hide)))
      )
    )''')

    # Clean Power Bar (Value hidden; single net label sits neatly above bar!)
    lib_symbols.append('''    (symbol "LS:PWR_BAR" (in_bom no) (on_board no)
      (property "Reference" "#PWR" (at 0 5.08 0) (effects (font (size 1.0 1.0)) hide))
      (property "Value" "PWR" (at 0 3.81 0) (effects (font (size 1.0 1.0)) hide))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "PWR_BAR_0_1"
        (polyline (pts (xy 0 0) (xy 0 2.032)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -1.524 2.032) (xy 1.524 2.032)) (stroke (width 0.45) (type default)) (fill (type none)))
      )
      (symbol "PWR_BAR_1_1"
        (pin passive line (at 0 0 90) (length 0) (name "PWR" (effects (font (size 1.0 1.0)) hide)) (number "1" (effects (font (size 1.0 1.0)) hide)))
      )
    )''')

    lib_symbols.append('''    (symbol "LS:NMOS" (in_bom yes) (on_board yes)
      (property "Reference" "Q" (at 3.81 2.54 0) (effects (font (size 1.27 1.27) bold) (justify left)))
      (property "Value" "NMOS" (at 3.81 0.0 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "NMOS_0_1"
        (circle (center 0 0) (radius 3.048) (stroke (width 0.254) (type default)) (fill (type background)))
        (polyline (pts (xy -1.524 1.778) (xy -1.524 -1.778)) (stroke (width 0.35) (type default)) (fill (type none)))
        (polyline (pts (xy -0.508 1.778) (xy -0.508 -1.778)) (stroke (width 0.35) (type default)) (fill (type none)))
        (polyline (pts (xy -2.54 0) (xy -1.524 0)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -0.508 1.27) (xy 0 1.27) (xy 0 2.54)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -0.508 -1.27) (xy 0 -1.27) (xy 0 -2.54)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -0.508 0) (xy 0.762 0) (xy 0.762 -1.27) (xy 0 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "NMOS_1_1"
        (pin passive line (at -5.08 0 0) (length 2.54) (name "G" (effects (font (size 0.9 0.9)))) (number "1" (effects (font (size 0.9 0.9)))))
        (pin passive line (at 0 5.08 270) (length 2.54) (name "D" (effects (font (size 0.9 0.9)))) (number "3" (effects (font (size 0.9 0.9)))))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "S" (effects (font (size 0.9 0.9)))) (number "2" (effects (font (size 0.9 0.9)))))
      )
    )''')

    # Power SON-8 N-MOSFET (TI CSD16325Q5 per SLPS254: Pins 1-4 = D stacked, Pin 5 = G, Pins 6-8 = S stacked)
    lib_symbols.append('''    (symbol "LS:NMOS_SON8" (in_bom yes) (on_board yes)
      (property "Reference" "Q" (at 3.81 2.54 0) (effects (font (size 1.27 1.27) bold) (justify left)))
      (property "Value" "CSD16325Q5" (at 3.81 0.0 0) (effects (font (size 1.27 1.27)) (justify left)))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "https://www.ti.com/lit/ds/symlink/csd16325q5.pdf" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "NMOS_SON8_0_1"
        (circle (center 0 0) (radius 3.048) (stroke (width 0.254) (type default)) (fill (type background)))
        (polyline (pts (xy -1.524 1.778) (xy -1.524 -1.778)) (stroke (width 0.35) (type default)) (fill (type none)))
        (polyline (pts (xy -0.508 1.778) (xy -0.508 -1.778)) (stroke (width 0.35) (type default)) (fill (type none)))
        (polyline (pts (xy -2.54 0) (xy -1.524 0)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -0.508 1.27) (xy 0 1.27) (xy 0 2.54)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -0.508 -1.27) (xy 0 -1.27) (xy 0 -2.54)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -0.508 0) (xy 0.762 0) (xy 0.762 -1.27) (xy 0 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "NMOS_SON8_1_1"
        (pin passive line (at -5.08 0 0) (length 2.54) (name "G" (effects (font (size 0.9 0.9)))) (number "5" (effects (font (size 0.9 0.9)))))
        (pin passive line (at 0 5.08 270) (length 2.54) (name "D" (effects (font (size 0.9 0.9)))) (number "1" (effects (font (size 0.9 0.9)))))
        (pin passive line (at 0 5.08 270) (length 2.54) (name "D" (effects (font (size 0.9 0.9)) hide)) (number "2" (effects (font (size 0.9 0.9)) hide)))
        (pin passive line (at 0 5.08 270) (length 2.54) (name "D" (effects (font (size 0.9 0.9)) hide)) (number "3" (effects (font (size 0.9 0.9)) hide)))
        (pin passive line (at 0 5.08 270) (length 2.54) (name "D" (effects (font (size 0.9 0.9)) hide)) (number "4" (effects (font (size 0.9 0.9)) hide)))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "S" (effects (font (size 0.9 0.9)))) (number "6" (effects (font (size 0.9 0.9)))))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "S" (effects (font (size 0.9 0.9)) hide)) (number "7" (effects (font (size 0.9 0.9)) hide)))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "S" (effects (font (size 0.9 0.9)) hide)) (number "8" (effects (font (size 0.9 0.9)) hide)))
      )
    )''')

    lib_symbols.append('''    (symbol "LS:PMOS_H" (in_bom yes) (on_board yes)
      (property "Reference" "Q" (at 0 4.32 0) (effects (font (size 1.27 1.27) bold)))
      (property "Value" "PMOS" (at 0 2.54 0) (effects (font (size 1.27 1.27))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "PMOS_H_0_1"
        (circle (center 0 0) (radius 3.048) (stroke (width 0.254) (type default)) (fill (type background)))
        (polyline (pts (xy -1.778 -1.27) (xy 1.778 -1.27)) (stroke (width 0.35) (type default)) (fill (type none)))
        (polyline (pts (xy -1.778 -0.254) (xy 1.778 -0.254)) (stroke (width 0.35) (type default)) (fill (type none)))
        (polyline (pts (xy 0 -2.54) (xy 0 -1.27)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy -2.54 0) (xy -1.27 0) (xy -1.27 -0.254)) (stroke (width 0.254) (type default)) (fill (type none)))
        (polyline (pts (xy 2.54 0) (xy 1.27 0) (xy 1.27 -0.254)) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "PMOS_H_1_1"
        (pin passive line (at -5.08 0 0) (length 2.54) (name "D" (effects (font (size 0.9 0.9)))) (number "3" (effects (font (size 0.9 0.9)))))
        (pin passive line (at 5.08 0 180) (length 2.54) (name "S" (effects (font (size 0.9 0.9)))) (number "2" (effects (font (size 0.9 0.9)))))
        (pin passive line (at 0 -5.08 90) (length 2.54) (name "G" (effects (font (size 0.9 0.9)))) (number "1" (effects (font (size 0.9 0.9)))))
      )
    )''')

    lib_symbols.append('''    (symbol "LS:EdgePad_R" (in_bom yes) (on_board yes)
      (property "Reference" "PAD" (at -1.27 2.54 0) (effects (font (size 1.15 1.15) bold)))
      (property "Value" "PAD" (at -1.27 -2.54 0) (effects (font (size 1.15 1.15))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "EdgePad_R_0_1"
        (rectangle (start -3.81 1.27) (end 1.27 -1.27) (stroke (width 0.3) (type default)) (fill (type background)))
        (circle (center -1.27 0) (radius 0.635) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "EdgePad_R_1_1"
        (pin passive line (at 3.81 0 180) (length 2.54) (name "1" (effects (font (size 0.8 0.8)) hide)) (number "1" (effects (font (size 0.8 0.8)) hide)))
      )
    )''')

    lib_symbols.append('''    (symbol "LS:EdgePad_L" (in_bom yes) (on_board yes)
      (property "Reference" "PAD" (at 1.27 2.54 0) (effects (font (size 1.15 1.15) bold)))
      (property "Value" "PAD" (at 1.27 -2.54 0) (effects (font (size 1.15 1.15))))
      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))
      (symbol "EdgePad_L_0_1"
        (rectangle (start -1.27 1.27) (end 3.81 -1.27) (stroke (width 0.3) (type default)) (fill (type background)))
        (circle (center 1.27 0) (radius 0.635) (stroke (width 0.254) (type default)) (fill (type none)))
      )
      (symbol "EdgePad_L_1_1"
        (pin passive line (at -3.81 0 0) (length 2.54) (name "1" (effects (font (size 0.8 0.8)) hide)) (number "1" (effects (font (size 0.8 0.8)) hide)))
      )
    )''')


define_passive_symbols()

pwr_counter = 1


def place_gnd(x, y, net="GND"):
    global pwr_counter
    x, y = snap(x), snap(y)
    ref = f"#PWR{pwr_counter:03d}"
    pwr_counter += 1
    instances.append(f'''  (symbol (lib_id "LS:GND_SYM") (at {x:.2f} {y:.2f} 0) (unit 1)
    (exclude_from_sim no) (in_bom no) (on_board no) (dnp no)
    (uuid "{uid()}")
    (property "Reference" "{ref}" (at {x:.2f} {y + 5.08:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (property "Value" "{net}" (at {x:.2f} {y + 3.81:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (pin "1" (uuid "{uid()}"))
    (instances (project "lightsaber-controller" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))
  )''')
    add_label(net, x, y, angle=0, size=1.1, is_power=True)


def place_pwr(x, y, net="+3V3"):
    global pwr_counter
    x, y = snap(x), snap(y)
    ref = f"#PWR{pwr_counter:03d}"
    pwr_counter += 1
    instances.append(f'''  (symbol (lib_id "LS:PWR_BAR") (at {x:.2f} {y:.2f} 0) (unit 1)
    (exclude_from_sim no) (in_bom no) (on_board no) (dnp no)
    (uuid "{uid()}")
    (property "Reference" "{ref}" (at {x:.2f} {y - 5.08:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (property "Value" "{net}" (at {x:.2f} {y - 3.81:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (pin "1" (uuid "{uid()}"))
    (instances (project "lightsaber-controller" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))
  )''')
    add_label(net, x, y, angle=0, size=1.1, is_power=True)


def place_2pin_v(lib_name, ref, val, fp, x, y, mpn=""):
    x, y = snap(x), snap(y)
    instances.append(f'''  (symbol (lib_id "{lib_name}") (at {x:.2f} {y:.2f} 0) (unit 1)
    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
    (uuid "{uid()}")
    (property "Reference" "{ref}" (at {x + 2.54:.2f} {y - 1.27:.2f} 0) (effects (font (size 1.15 1.15) bold) (justify left)))
    (property "Value" "{val}" (at {x + 2.54:.2f} {y + 1.27:.2f} 0) (effects (font (size 1.1 1.1)) (justify left)))
    (property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (property "MPN" "{mpn}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (pin "1" (uuid "{uid()}"))
    (pin "2" (uuid "{uid()}"))
    (instances (project "lightsaber-controller" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))
  )''')
    return (x, snap(y - 3.81)), (x, snap(y + 3.81))


def place_2pin_h(lib_name, ref, val, fp, x, y, mpn=""):
    x, y = snap(x), snap(y)
    instances.append(f'''  (symbol (lib_id "{lib_name}") (at {x:.2f} {y:.2f} 90) (unit 1)
    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
    (uuid "{uid()}")
    (property "Reference" "{ref}" (at {x:.2f} {y - 2.54:.2f} 0) (effects (font (size 1.15 1.15) bold)))
    (property "Value" "{val}" (at {x:.2f} {y + 2.54:.2f} 0) (effects (font (size 1.1 1.1))))
    (property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (property "MPN" "{mpn}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (pin "1" (uuid "{uid()}"))
    (pin "2" (uuid "{uid()}"))
    (instances (project "lightsaber-controller" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))
  )''')
    return (snap(x - 3.81), y), (snap(x + 3.81), y)


def place_horiz_2pin(lib_name, ref, val, fp, x, y):
    x, y = snap(x), snap(y)
    instances.append(f'''  (symbol (lib_id "{lib_name}") (at {x:.2f} {y:.2f} 0) (unit 1)
    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
    (uuid "{uid()}")
    (property "Reference" "{ref}" (at {x:.2f} {y - 2.54:.2f} 0) (effects (font (size 1.15 1.15) bold)))
    (property "Value" "{val}" (at {x:.2f} {y + 2.54:.2f} 0) (effects (font (size 1.1 1.1))))
    (property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (pin "1" (uuid "{uid()}"))
    (pin "2" (uuid "{uid()}"))
    (instances (project "lightsaber-controller" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))
  )''')
    return (snap(x - 3.81), y), (snap(x + 3.81), y)


def place_nettie(ref, val, fp, x, y):
    x, y = snap(x), snap(y)
    instances.append(f'''  (symbol (lib_id "LS:NetTie") (at {x:.2f} {y:.2f} 0) (unit 1)
    (exclude_from_sim no) (in_bom no) (on_board yes) (dnp no)
    (uuid "{uid()}")
    (property "Reference" "{ref}" (at {x:.2f} {y - 2.54:.2f} 0) (effects (font (size 1.15 1.15) bold)))
    (property "Value" "{val}" (at {x:.2f} {y + 2.54:.2f} 0) (effects (font (size 1.1 1.1))))
    (property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (pin "1" (uuid "{uid()}"))
    (pin "2" (uuid "{uid()}"))
    (instances (project "lightsaber-controller" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))
  )''')
    return (snap(x - 3.81), y), (snap(x + 3.81), y)


def place_nmos(ref, val, fp, mpn, x, y, lib_id="LS:NMOS"):
    x, y = snap(x), snap(y)
    pins_str = (
        '    (pin "1" (uuid "' + uid() + '"))\n    (pin "2" (uuid "' + uid() + '"))\n    (pin "3" (uuid "' + uid() + '"))'
        if lib_id == "LS:NMOS"
        else "\n".join(f'    (pin "{i}" (uuid "{uid()}"))' for i in range(1, 9))
    )
    instances.append(f'''  (symbol (lib_id "{lib_id}") (at {x:.2f} {y:.2f} 0) (unit 1)
    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
    (uuid "{uid()}")
    (property "Reference" "{ref}" (at {x + 3.81:.2f} {y - 1.27:.2f} 0) (effects (font (size 1.27 1.27) bold) (justify left)))
    (property "Value" "{val}" (at {x + 3.81:.2f} {y + 1.27:.2f} 0) (effects (font (size 1.15 1.15)) (justify left)))
    (property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (property "MPN" "{mpn}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))
{pins_str}
    (instances (project "lightsaber-controller" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))
  )''')
    return {"G": (snap(x - 5.08), y), "D": (x, snap(y - 5.08)), "S": (x, snap(y + 5.08))}


def place_pmos_h(ref, val, fp, mpn, x, y):
    x, y = snap(x), snap(y)
    instances.append(f'''  (symbol (lib_id "LS:PMOS_H") (at {x:.2f} {y:.2f} 0) (unit 1)
    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
    (uuid "{uid()}")
    (property "Reference" "{ref}" (at {x:.2f} {y - 5.08:.2f} 0) (effects (font (size 1.27 1.27) bold)))
    (property "Value" "{val}" (at {x:.2f} {y - 3.81:.2f} 0) (effects (font (size 1.15 1.15))))
    (property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (property "MPN" "{mpn}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (pin "3" (uuid "{uid()}"))
    (pin "2" (uuid "{uid()}"))
    (pin "1" (uuid "{uid()}"))
    (instances (project "lightsaber-controller" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))
  )''')
    return {"D": (snap(x - 5.08), y), "S": (snap(x + 5.08), y), "G": (x, snap(y + 5.08))}


def place_pad(ref, val, fp, x, y, pin_side="R"):
    x, y = snap(x), snap(y)
    lib = "LS:EdgePad_R" if pin_side == "R" else "LS:EdgePad_L"
    instances.append(f'''  (symbol (lib_id "{lib}") (at {x:.2f} {y:.2f} 0) (unit 1)
    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
    (uuid "{uid()}")
    (property "Reference" "{ref}" (at {x:.2f} {y - 2.54:.2f} 0) (effects (font (size 1.15 1.15) bold)))
    (property "Value" "{val}" (at {x:.2f} {y + 2.54:.2f} 0) (effects (font (size 1.1 1.1))))
    (property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))
    (pin "1" (uuid "{uid()}"))
    (instances (project "lightsaber-controller" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))
  )''')
    return (snap(x + 3.81), y) if pin_side == "R" else (snap(x - 3.81), y)


def make_ic_symbol(lib_name, left_pins, right_pins, width=25.4, pitch=3.81, stacked=None):
    """
    IC symbol where EVERY SINGLE PIN is strictly on the 1.27 mm KiCad grid!
    half_w and y_top are always exact integer multiples of 1.27 mm.
    Optional stacked={primary_pin: [extra_pin_nums...]} adds hidden stacked pins at identical coords.
    """
    stacked = stacked or {}
    n_rows = max(len(left_pins), len(right_pins), 2)
    half_w = snap(width / 2.0)
    pin_len = 3.81
    # Snap y_top to integer multiple of 1.27mm so NO .905 half-grid pins ever exist!
    y_top = snap(((n_rows - 1) * pitch) / 2.0)
    y_bot = snap(y_top - (n_rows - 1) * pitch)
    top_edge = snap(y_top + 3.81)
    bot_edge = snap(y_bot - 3.81)
    short = lib_name.split(":")[-1]

    lines = [
        f'    (symbol "{lib_name}" (in_bom yes) (on_board yes)',
        f'      (property "Reference" "U" (at {-half_w:.2f} {top_edge + 2.54:.2f} 0) (effects (font (size 1.4 1.4) bold) (justify left)))',
        f'      (property "Value" "{short}" (at {-half_w:.2f} {bot_edge - 2.54:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))',
        f'      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))',
        f'      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.0 1.0)) hide))',
        f'      (symbol "{short}_0_1"',
        f'        (rectangle (start {-half_w:.2f} {top_edge:.2f}) (end {half_w:.2f} {bot_edge:.2f}) (stroke (width 0.3) (type default)) (fill (type background)))',
        f'      )',
        f'      (symbol "{short}_1_1"',
    ]

    pin_coords = {}
    all_pin_nums = []
    for i, (pnum, pname) in enumerate(left_pins):
        py = snap(y_top - i * pitch)
        px = snap(-half_w - pin_len)
        lines.append(
            f'        (pin passive line (at {px:.2f} {py:.2f} 0) (length {pin_len:.2f}) '
            f'(name "{pname}" (effects (font (size 1.15 1.15)))) '
            f'(number "{pnum}" (effects (font (size 1.0 1.0)))))'
        )
        pin_coords[str(pnum)] = (px, -py, "L")
        all_pin_nums.append(str(pnum))
        for extra in stacked.get(str(pnum), []):
            lines.append(
                f'        (pin passive line (at {px:.2f} {py:.2f} 0) (length {pin_len:.2f}) '
                f'(name "{pname}" (effects (font (size 1.15 1.15)) hide)) '
                f'(number "{extra}" (effects (font (size 1.0 1.0)) hide)))'
            )
            all_pin_nums.append(str(extra))

    for i, (pnum, pname) in enumerate(right_pins):
        py = snap(y_top - i * pitch)
        px = snap(half_w + pin_len)
        lines.append(
            f'        (pin passive line (at {px:.2f} {py:.2f} 180) (length {pin_len:.2f}) '
            f'(name "{pname}" (effects (font (size 1.15 1.15)))) '
            f'(number "{pnum}" (effects (font (size 1.0 1.0)))))'
        )
        pin_coords[str(pnum)] = (px, -py, "R")
        all_pin_nums.append(str(pnum))
        for extra in stacked.get(str(pnum), []):
            lines.append(
                f'        (pin passive line (at {px:.2f} {py:.2f} 180) (length {pin_len:.2f}) '
                f'(name "{pname}" (effects (font (size 1.15 1.15)) hide)) '
                f'(number "{extra}" (effects (font (size 1.0 1.0)) hide)))'
            )
            all_pin_nums.append(str(extra))

    lines.append("      )")
    lines.append("    )")
    lib_symbols.append("\n".join(lines))
    return {"pins": pin_coords, "all_pins": all_pin_nums, "half_w": half_w, "top_edge": top_edge, "bot_edge": bot_edge}


def place_ic_raw(lib_name, ref, val, fp, mpn, x, y, meta, datasheet=""):
    x, y = snap(x), snap(y)
    hw, te, be = meta["half_w"], meta["top_edge"], meta["bot_edge"]
    lines = [
        f'  (symbol (lib_id "{lib_name}") (at {x:.2f} {y:.2f} 0) (unit 1)',
        f'    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)',
        f'    (uuid "{uid()}")',
        f'    (property "Reference" "{ref}" (at {x - hw:.2f} {y - te - 2.03:.2f} 0) (effects (font (size 1.52 1.52) bold) (justify left)))',
        f'    (property "Value" "{val}" (at {x - hw:.2f} {y - be + 2.29:.2f} 0) (effects (font (size 1.27 1.27)) (justify left)))',
        f'    (property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))',
        f'    (property "Datasheet" "{datasheet}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))',
        f'    (property "MPN" "{mpn}" (at {x:.2f} {y:.2f} 0) (effects (font (size 0.8 0.8)) hide))',
    ]
    abs_pins = {}
    for pnum in meta["all_pins"]:
        lines.append(f'    (pin "{pnum}" (uuid "{uid()}"))')
    for pnum, (dx, dy, side) in meta["pins"].items():
        abs_pins[pnum] = (snap(x + dx), snap(y + dy), side)
    lines.append(
        f'    (instances (project "lightsaber-controller" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1))))'
    )
    lines.append("  )")
    instances.append("\n".join(lines))
    return abs_pins


def stub_label(pin_tuple, net, length=6.35):
    px, py, side = pin_tuple
    if side == "L":
        add_wire(px, py, px - length, py)
        add_label(net, px - length, py, angle=180)
    else:
        add_wire(px, py, px + length, py)
        add_label(net, px + length, py, angle=0)


# ---------------------------------------------------------------------------
# Define All IC Symbols
# ---------------------------------------------------------------------------
m_usbc = make_ic_symbol(
    "LS:USB4105-GF-A", [],
    [("A4", "VBUS"), ("A6", "DP"), ("A7", "DM"), ("A5", "CC1"), ("B5", "CC2"), ("A1", "GND"), ("S1", "SHIELD")],
    width=17.78, pitch=3.81,
    stacked={"A4": ["A9", "B4", "B9"], "A6": ["B6"], "A7": ["B7"], "A1": ["A12", "B1", "B12"]},
)
m_esd = make_ic_symbol(
    "LS:USBLC6-2SC6",
    [("5", "VBUS"), ("1", "IO1_IN"), ("3", "IO2_IN")],
    [("6", "IO1_OUT"), ("4", "IO2_OUT"), ("2", "GND")],
    width=20.32, pitch=3.81,
)
m_bq = make_ic_symbol(
    "LS:BQ24075RGTR",
    [("13", "IN"), ("5", "EN2"), ("6", "EN1"), ("4", "CE_N"), ("15", "SYSOFF"), ("12", "ILIM"), ("16", "ISET"), ("1", "TS"), ("14", "TMR")],
    [("10", "OUT"), ("2", "BAT"), ("9", "CHG_N"), ("7", "PGOOD_N"), ("8", "VSS_EP")],
    width=25.4, pitch=3.81,
    stacked={"10": ["11"], "2": ["3"], "8": ["17"]},
)
m_ldo = make_ic_symbol(
    "LS:TLV75733PDBVR",
    [("1", "IN"), ("3", "EN"), ("2", "GND")],
    [("5", "OUT")],
    width=20.32, pitch=3.81,
)
m_mcu = make_ic_symbol(
    "LS:STM32F411CEU6",
    [
        ("1", "VBAT"), ("9", "VDDA"), ("24", "VDD1"), ("36", "VDD2"), ("48", "VDD3"), ("22", "VCAP1"),
        ("7", "NRST"), ("44", "BOOT0"), ("5", "PH0_OSCIN"), ("6", "PH1_OSCOUT"),
        ("10", "PA0_BTN1"), ("12", "PA2_BTN2"), ("13", "PA3_VBAT"), ("11", "PA1_AUXDAT"),
        ("14", "PA4_IMUCS"), ("15", "PA5_IMUSCK"), ("16", "PA6_IMUMISO"), ("17", "PA7_IMUMOSI"),
        ("45", "PB8_IMUINT"), ("18", "PB0_BLADEID"), ("19", "PB1_BLDPWR"), ("20", "PB2_AUXPWR"),
    ],
    [
        ("21", "PB10_SDPWR"), ("25", "PB12_SDCS"), ("26", "PB13_SDSCK"), ("27", "PB14_SDMISO"), ("28", "PB15_SDMOSI"),
        ("29", "PA8_BLDDAT"), ("30", "PA9_BLETX"), ("31", "PA10_BLERX"),
        ("32", "PA11_USBDM"), ("33", "PA12_USBDP"), ("34", "PA13_SWDIO"), ("37", "PA14_SWCLK"),
        ("38", "PA15_I2SWS"), ("39", "PB3_I2SCK"), ("41", "PB5_I2SSD"),
        ("42", "PB6_I2CSCL"), ("43", "PB7_I2CSDA"), ("40", "PB4_FREE1"), ("46", "PB9_FREE2"),
        ("8", "VSSA"), ("23", "VSS1"), ("35", "VSS2"), ("47", "VSS3"), ("49", "EP_GND"),
    ],
    width=35.56, pitch=3.81,
)
m_xtal = make_ic_symbol(
    "LS:Crystal_25MHz",
    [("1", "X1"), ("2", "GND1")],
    [("3", "X2"), ("4", "GND2")],
    width=15.24, pitch=3.81,
)
m_imu = make_ic_symbol(
    "LS:LSM6DSV16XTR",
    [("5", "VDDIO"), ("8", "VDD"), ("12", "CS"), ("13", "SCK"), ("14", "MOSI"), ("1", "MISO")],
    [("4", "INT1"), ("6", "GND"), ("2", "SDx"), ("3", "SCx")],
    width=22.86, pitch=3.81,
    stacked={"6": ["7"]},
)
m_sd = make_ic_symbol(
    "LS:MEM2052-00-195-00-A",
    [("4", "VDD"), ("2", "CS"), ("3", "MOSI"), ("5", "SCK"), ("7", "MISO")],
    [("6", "VSS"), ("SH", "SHIELD")],
    width=22.86, pitch=3.81,
)
m_amp = make_ic_symbol(
    "LS:MAX98357AETE",
    [("7", "VDD"), ("4", "SD_MODE"), ("2", "GAIN"), ("16", "BCLK"), ("14", "LRCLK"), ("1", "DIN")],
    [("9", "OUTP"), ("10", "OUTN"), ("3", "GND_EP")],
    width=22.86, pitch=3.81,
    stacked={"7": ["8"], "3": ["11", "15", "17"]},
)
m_lvl = make_ic_symbol(
    "LS:SN74LVC1T45DBVR",
    [("1", "VCCA"), ("5", "DIR"), ("3", "A"), ("2", "GND")],
    [("6", "VCCB"), ("4", "B")],
    width=22.86, pitch=3.81,
)
m_hdr4 = make_ic_symbol(
    "LS:Conn_01x04",
    [("1", "1"), ("2", "2"), ("3", "3"), ("4", "4")],
    [],
    width=10.16, pitch=3.81,
)
m_hdr5 = make_ic_symbol(
    "LS:Conn_01x05",
    [("1", "1"), ("2", "2"), ("3", "3"), ("4", "4"), ("5", "5")],
    [],
    width=10.16, pitch=3.81,
)


# ===========================================================================
# BLOCK 1 (Top-Left): USB-C + ESD + BQ24075RGTR 1.5A Charger
# ===========================================================================
add_box(15.24, 15.24, 213.36, 193.04, "1. USB-C, ESD & 1.5A Charger (BQ24075)")

j1 = place_ic_raw("LS:USB4105-GF-A", "J1", "USB4110-GF-A", "Connector_USB:USB_C_Receptacle_GCT_USB4110", "USB4110-GF-A", 35.56, 60.96, m_usbc, "https://gct.co/files/specs/usb4110-spec.pdf")
# Align D1 so D1.VBUS (pin 5) has EXACT same Y as J1.VBUS (pin A4)!
d1 = place_ic_raw("LS:USBLC6-2SC6", "D1", "USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", "USBLC6-2SC6", 83.82, 53.34, m_esd)

# Wire J1 -> D1 with split bus for VBUS tap!
add_bus_h(j1["A4"][1], [j1["A4"][0], 60.96, d1["5"][0]])
add_junc(60.96, j1["A4"][1])
add_wire(60.96, j1["A4"][1], 60.96, 38.10)
place_pwr(60.96, 38.10, "VBUS")

add_ortho(j1["A6"][0], j1["A6"][1], d1["1"][0], d1["1"][1], horiz_first=True)
add_ortho(j1["A7"][0], j1["A7"][1], d1["3"][0], d1["3"][1], horiz_first=True)

stub_label(d1["6"], "USB_DP", 7.62)
stub_label(d1["4"], "USB_DM", 7.62)
add_ortho(d1["2"][0], d1["2"][1], d1["2"][0] + 5.08, d1["2"][1] + 7.62, horiz_first=True)
place_gnd(d1["2"][0] + 5.08, d1["2"][1] + 7.62)

# CC1/CC2 5.1k resistors + J1 GND/SHIELD on split GND bus
r1_1, r1_2 = place_2pin_v("LS:R", "R1", "5.1k", "Resistor_SMD:R_0402_1005Metric", 63.50, 88.90)
r2_1, r2_2 = place_2pin_v("LS:R", "R2", "5.1k", "Resistor_SMD:R_0402_1005Metric", 78.74, 88.90)
add_ortho(j1["A5"][0], j1["A5"][1], r1_1[0], r1_1[1], horiz_first=True)
add_ortho(j1["B5"][0], j1["B5"][1], r2_1[0], r2_1[1], horiz_first=True)
add_wire(r1_2[0], r1_2[1], r1_2[0], 101.60)
add_wire(r2_2[0], r2_2[1], r2_2[0], 101.60)
add_ortho(j1["A1"][0], j1["A1"][1], 53.34, j1["A1"][1], horiz_first=True)
add_ortho(j1["S1"][0], j1["S1"][1], 53.34, j1["S1"][1], horiz_first=True)
add_bus_v(53.34, [j1["A1"][1], j1["S1"][1], 101.60])
add_junc(53.34, j1["S1"][1])
add_bus_h(101.60, [53.34, 63.50, 78.74])
add_junc(63.50, 101.60)
place_gnd(63.50, 101.60)

# U4 BQ24075RGTR (ThermalVias footprint with 17 EP, C22 moved to X=111.76 so ISET NEVER touches C22 GND!)
u4 = place_ic_raw("LS:BQ24075RGTR", "U4", "BQ24075RGTR", "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.68x1.68mm_ThermalVias", "BQ24075RGTR", 152.40, 71.12, m_bq, "https://www.ti.com/lit/ds/symlink/bq24075.pdf")

# VBUS -> U4.IN + C22 (X=111.76, clear of R20 ISET at X=121.92!)
c22_1, c22_2 = place_2pin_v("LS:C", "C22", "4.7uF 10V", "Capacitor_SMD:C_0603_1608Metric", 111.76, 68.58)
add_wire(u4["13"][0], u4["13"][1], 111.76, u4["13"][1])
add_bus_v(111.76, [38.10, u4["13"][1], c22_1[1]])
add_junc(111.76, u4["13"][1])
place_pwr(111.76, 38.10, "VBUS")
add_wire(c22_2[0], c22_2[1], 111.76, 78.74)
place_gnd(111.76, 78.74)

# EN2 -> VSYS (U4 OUT, prevents 100mA USB100 lock on dead battery!); EN1, CE_N, SYSOFF -> split GND bus
add_wire(u4["5"][0], u4["5"][1], u4["5"][0] - 5.08, u4["5"][1])
add_label("VSYS", u4["5"][0] - 5.08, u4["5"][1], 180)
gx = snap(u4["6"][0] - 7.62)
add_wire(u4["6"][0], u4["6"][1], gx, u4["6"][1])
add_wire(u4["4"][0], u4["4"][1], gx, u4["4"][1])
add_wire(u4["15"][0], u4["15"][1], gx, u4["15"][1])
add_bus_v(gx, [u4["6"][1], u4["4"][1], u4["15"][1], u4["15"][1] + 5.08])
add_junc(gx, u4["4"][1])
add_junc(gx, u4["15"][1])
place_gnd(gx, u4["15"][1] + 5.08)

# Programming resistors below U4 on split GND bus
r21_1, r21_2 = place_2pin_v("LS:R", "R21", "1.18k ILIM", "Resistor_SMD:R_0402_1005Metric", 104.14, 152.40)
r20_1, r20_2 = place_2pin_v("LS:R", "R20", "590R 1.5A", "Resistor_SMD:R_0402_1005Metric", 121.92, 152.40)
rt1_1, rt1_2 = place_2pin_v("LS:NTC", "RT1", "10k NTC", "Resistor_SMD:R_0603_1608Metric", 139.70, 152.40, "NCP18XH103F03RB")
r28_1, r28_2 = place_2pin_v("LS:R", "R28", "47k TMR", "Resistor_SMD:R_0402_1005Metric", 157.48, 152.40)
add_ortho(u4["12"][0], u4["12"][1], r21_1[0], r21_1[1], horiz_first=True)
add_ortho(u4["16"][0], u4["16"][1], r20_1[0], r20_1[1], horiz_first=True)
add_ortho(u4["1"][0], u4["1"][1], rt1_1[0], rt1_1[1], horiz_first=True)
add_ortho(u4["14"][0], u4["14"][1], r28_1[0], r28_1[1], horiz_first=True)
for rx, r2 in [(104.14, r21_2), (121.92, r20_2), (139.70, rt1_2), (157.48, r28_2)]:
    add_wire(r2[0], r2[1], rx, 165.10)
add_bus_h(165.10, [104.14, 121.92, 139.70, 157.48])
add_junc(121.92, 165.10)
add_junc(139.70, 165.10)
place_gnd(139.70, 165.10)

# U4 OUT (VSYS -> C23 + label VSYS for EN2), BAT (VBAT_PROT -> C24)
c23_1, c23_2 = place_2pin_v("LS:C", "C23", "4.7uF 10V", "Capacitor_SMD:C_0603_1608Metric", 177.80, 68.58)
add_bus_h(u4["10"][1], [u4["10"][0], 177.80])
add_label("VSYS", 177.80, u4["10"][1], 0)
add_wire(177.80, u4["10"][1], c23_1[0], c23_1[1])
add_wire(c23_2[0], c23_2[1], 177.80, 78.74)
place_gnd(177.80, 78.74)

c24_1, c24_2 = place_2pin_v("LS:C", "C24", "4.7uF", "Capacitor_SMD:C_0603_1608Metric", 195.58, 76.20)
add_wire(u4["2"][0], u4["2"][1], 195.58, u4["2"][1])
add_bus_v(195.58, [u4["2"][1] - 7.62, u4["2"][1], c24_1[1]])
add_junc(195.58, u4["2"][1])
place_pwr(195.58, u4["2"][1] - 7.62, "VBAT_PROT")
add_wire(c24_2[0], c24_2[1], 195.58, 86.36)
place_gnd(195.58, 86.36)

# CHG_N -> R23 -> LED2 -> VBUS
led2_1, led2_2 = place_2pin_v("LS:LED", "LED2", "Amber CHG", "LED_SMD:LED_0603_1608Metric", 185.42, 109.22)
r23_1, r23_2 = place_2pin_v("LS:R", "R23", "1k", "Resistor_SMD:R_0402_1005Metric", 185.42, 124.46)
place_pwr(185.42, 101.60, "VBUS")
add_wire(185.42, 101.60, led2_1[0], led2_1[1])
add_wire(led2_2[0], led2_2[1], r23_1[0], r23_1[1])
add_ortho(u4["9"][0], u4["9"][1], 175.26, r23_2[1] + 5.08, horiz_first=True)
add_wire(175.26, r23_2[1] + 5.08, 185.42, r23_2[1] + 5.08)
add_wire(r23_2[0], r23_2[1], 185.42, r23_2[1] + 5.08)

# PGOOD_N -> R13 -> +3V3
r13_1, r13_2 = place_2pin_v("LS:R", "R13", "10k", "Resistor_SMD:R_0402_1005Metric", 200.66, 114.30)
place_pwr(200.66, 106.68, "+3V3")
add_wire(200.66, 106.68, r13_1[0], r13_1[1])
add_ortho(u4["7"][0], u4["7"][1], 172.72, 144.78, horiz_first=True)
add_wire(172.72, 144.78, 200.66, 144.78)
add_wire(r13_2[0], r13_2[1], 200.66, 144.78)

# U4 VSS_EP -> GND
add_ortho(u4["8"][0], u4["8"][1], u4["8"][0] + 5.08, u4["8"][1] + 10.16, horiz_first=True)
place_gnd(u4["8"][0] + 5.08, u4["8"][1] + 10.16)


# ===========================================================================
# BLOCK 2 (Bottom-Left): 21700 Battery + Star-GND + Q5 RPP + U5 3.3V LDO
# ===========================================================================
add_box(15.24, 200.66, 213.36, 396.24, "2. Battery, Reverse Polarity (Q5) & 3.3V LDO")

p_bp = place_pad("PAD1", "BATT+ (20A)", "LS_Footprints:ProffiePad_2.2mm_D1.2mm", 27.94, 236.22, "R")
p_bn = place_pad("PAD2", "BATT- (20A)", "LS_Footprints:ProffiePad_2.2mm_D1.2mm", 27.94, 279.40, "R")

c31_1, c31_2 = place_2pin_v("LS:C", "C31", "100uF 10V", "Capacitor_SMD:C_1206_3216Metric", 48.26, 256.54)
c32_1, c32_2 = place_2pin_v("LS:C", "C32", "100uF 10V", "Capacitor_SMD:C_1206_3216Metric", 66.04, 256.54)
c25_1, c25_2 = place_2pin_v("LS:C", "C25", "10uF 10V", "Capacitor_SMD:C_0603_1608Metric", 83.82, 256.54)

q5 = place_pmos_h("Q5", "AO3401A (RPP)", "Package_TO_SOT_SMD:SOT-23", "AO3401A", 104.14, 236.22)

# Split VBAT+ bus from PAD1 -> C31 -> C32 -> C25 -> Q5.D!
add_bus_h(236.22, [p_bp[0], 48.26, 66.04, 83.82, q5["D"][0]])
add_label("VBAT+", 38.10, 236.22, 0)
for cx, (c1, c2) in [(48.26, (c31_1, c31_2)), (66.04, (c32_1, c32_2)), (83.82, (c25_1, c25_2))]:
    add_junc(cx, 236.22)
    add_wire(cx, 236.22, c1[0], c1[1])
    add_wire(c2[0], c2[1], cx, 279.40)
    add_junc(cx, 279.40)

# Split PGND bus -> NT1 Star-GND -> GND
nt1_1, nt1_2 = place_nettie("NT1", "Star-GND", "NetTie:NetTie-2_SMD_Pad2.0mm", 96.52, 279.40)
add_bus_h(279.40, [p_bn[0], 48.26, 66.04, 83.82, nt1_1[0]])
add_label("PGND", 38.10, 279.40, 0)
add_wire(nt1_2[0], nt1_2[1], 106.68, 279.40)
place_gnd(106.68, 279.40)

# Q5 Gate -> R24 (100k) -> GND
r24_1, r24_2 = place_2pin_v("LS:R", "R24", "100k", "Resistor_SMD:R_0402_1005Metric", 104.14, 254.00)
add_wire(q5["G"][0], q5["G"][1], r24_1[0], r24_1[1])
add_wire(r24_2[0], r24_2[1], 104.14, 264.16)
place_gnd(104.14, 264.16)

# U5 TLV75733PDBVR aligned so U5.IN (pin 1) is on EXACT y = 236.22!
u5 = place_ic_raw("LS:TLV75733PDBVR", "U5", "TLV75733PDBVR", "Package_TO_SOT_SMD:SOT-23-5", "TLV75733PDBVR", 160.02, 240.03, m_ldo, "https://www.ti.com/lit/ds/symlink/tlv757p.pdf")
tap_en_x = snap(u5["1"][0] - 5.08)
add_bus_h(236.22, [q5["S"][0], 121.92, tap_en_x, u5["1"][0]])
add_label("VBAT_PROT", 114.30, 236.22, 0)
add_junc(tap_en_x, 236.22)
add_ortho(tap_en_x, 236.22, u5["3"][0], u5["3"][1], horiz_first=False)
add_ortho(u5["2"][0], u5["2"][1], u5["2"][0] - 5.08, 264.16, horiz_first=True)
place_gnd(u5["2"][0] - 5.08, 264.16)

c33_1, c33_2 = place_2pin_v("LS:C", "C33", "47uF Holdup", "Capacitor_SMD:C_0805_2012Metric", 121.92, 256.54)
add_junc(121.92, 236.22)
add_wire(121.92, 236.22, c33_1[0], c33_1[1])
add_wire(c33_2[0], c33_2[1], 121.92, 266.70)
place_gnd(121.92, 266.70)

# U5 OUT -> split +3V3 bus -> C18 (1uF), C34 (47uF) -> +3V3 Power Bar
c18_1, c18_2 = place_2pin_v("LS:C", "C18", "1uF", "Capacitor_SMD:C_0402_1005Metric", 180.34, 256.54)
c34_1, c34_2 = place_2pin_v("LS:C", "C34", "47uF Holdup", "Capacitor_SMD:C_0805_2012Metric", 195.58, 256.54)
out_y = u5["5"][1]
add_bus_h(out_y, [u5["5"][0], 180.34, 195.58, 205.74])
add_wire(205.74, out_y, 205.74, out_y - 5.08)
place_pwr(205.74, out_y - 5.08, "+3V3")
for cx, (c1, c2) in [(180.34, (c18_1, c18_2)), (195.58, (c34_1, c34_2))]:
    add_junc(cx, out_y)
    add_wire(cx, out_y, c1[0], c1[1])
    add_wire(c2[0], c2[1], cx, 269.24)
add_bus_h(269.24, [180.34, 195.58])
place_gnd(180.34, 269.24)

# VBAT_SENSE Vertical Voltage Divider (R5 100k / R6 100k + C16 100nF)
add_note("VBAT ADC Divider (1/2)", 30.48, 307.34)
r5_1, r5_2 = place_2pin_v("LS:R", "R5", "100k 1%", "Resistor_SMD:R_0402_1005Metric", 43.18, 327.66)
r6_1, r6_2 = place_2pin_v("LS:R", "R6", "100k 1%", "Resistor_SMD:R_0402_1005Metric", 43.18, 347.98)
c16_1, c16_2 = place_2pin_v("LS:C", "C16", "100nF", "Capacitor_SMD:C_0402_1005Metric", 63.50, 347.98)
place_pwr(43.18, 317.50, "VBAT_PROT")
add_wire(43.18, 317.50, r5_1[0], r5_1[1])
mid_y = 337.82
add_bus_v(43.18, [r5_2[1], mid_y, r6_1[1]])
add_junc(43.18, mid_y)
add_bus_h(mid_y, [43.18, 63.50, 76.20])
add_label("VBAT_SENSE", 76.20, mid_y, 0)
add_junc(63.50, mid_y)
add_wire(63.50, mid_y, c16_1[0], c16_1[1])
add_wire(r6_2[0], r6_2[1], 43.18, 358.14)
add_wire(c16_2[0], c16_2[1], 63.50, 358.14)
add_bus_h(358.14, [43.18, 63.50])
place_gnd(43.18, 358.14)

# Power Status LED (LED1 Green + R22 1k)
add_note("3.3V Power LED", 116.84, 307.34)
led1_1, led1_2 = place_2pin_v("LS:LED", "LED1", "Green 3V3", "LED_SMD:LED_0603_1608Metric", 129.54, 327.66)
r22_1, r22_2 = place_2pin_v("LS:R", "R22", "1k", "Resistor_SMD:R_0402_1005Metric", 129.54, 347.98)
place_pwr(129.54, 317.50, "+3V3")
add_wire(129.54, 317.50, led1_1[0], led1_1[1])
add_wire(led1_2[0], led1_2[1], r22_1[0], r22_1[1])
add_wire(r22_2[0], r22_2[1], 129.54, 358.14)
place_gnd(129.54, 358.14)


# ===========================================================================
# BLOCK 3 (Center): STM32F411CEU6 + 25MHz XTAL + NRST/BOOT0 + SWD/OLED/BLE
# ===========================================================================
add_box(220.98, 15.24, 396.24, 396.24, "3. MCU (STM32F411), 25MHz XTAL, DFU & IO")

u1 = place_ic_raw("LS:STM32F411CEU6", "U1", "STM32F411CEU6", "Package_DFN_QFN:QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm", "STM32F411CEU6", 312.42, 114.30, m_mcu, "https://www.st.com/resource/en/datasheet/stm32f411ce.pdf")

# Split +3V3 rail for VBAT & VDD1/2/3, plus FB1 (600R Ferrite) -> VDDA + C5 (100nF)
for pnum in ["1", "24", "36", "48"]:
    add_wire(u1[pnum][0], u1[pnum][1], 279.40, u1[pnum][1])
add_bus_v(279.40, [58.42, u1["1"][1], u1["24"][1], u1["36"][1], u1["48"][1]])
for pnum in ["1", "24", "36"]:
    add_junc(279.40, u1[pnum][1])
place_pwr(279.40, 58.42, "+3V3")

fb1_1, fb1_2 = place_horiz_2pin("LS:FB", "FB1", "600R Ferrite", "Inductor_SMD:L_0603_1608Metric", 259.08, u1["9"][1])
add_bus_h(u1["9"][1], [fb1_2[0], 269.24, u1["9"][0]])
add_wire(fb1_1[0], fb1_1[1], 246.38, u1["9"][1])
place_pwr(246.38, u1["9"][1] - 5.08, "+3V3")
add_wire(246.38, u1["9"][1], 246.38, u1["9"][1] - 5.08)
c5_1, c5_2 = place_2pin_v("LS:C", "C5", "100nF VDDA", "Capacitor_SMD:C_0402_1005Metric", 269.24, u1["9"][1] + 10.16)
add_junc(269.24, u1["9"][1])
add_wire(269.24, u1["9"][1], c5_1[0], c5_1[1])
add_wire(c5_2[0], c5_2[1], 269.24, u1["9"][1] + 17.78)
place_gnd(269.24, u1["9"][1] + 17.78)

# VCAP1 -> C21 (4.7uF) -> GND
c21_1, c21_2 = place_2pin_v("LS:C", "C21", "4.7uF VCAP1", "Capacitor_SMD:C_0603_1608Metric", 251.46, 106.68)
add_ortho(u1["22"][0], u1["22"][1], c21_1[0], c21_1[1], horiz_first=True)
add_wire(c21_2[0], c21_2[1], 251.46, 114.30)
place_gnd(251.46, 114.30)

# VSSA, VSS1, VSS2, VSS3, EP_GND -> split GND bus
gnd_mcu_x = snap(u1["49"][0] + 7.62)
for pnum in ["8", "23", "35", "47", "49"]:
    add_wire(u1[pnum][0], u1[pnum][1], gnd_mcu_x, u1[pnum][1])
add_bus_v(gnd_mcu_x, [u1["8"][1], u1["23"][1], u1["35"][1], u1["47"][1], u1["49"][1], u1["49"][1] + 5.08])
for pnum in ["23", "35", "47", "49"]:
    add_junc(gnd_mcu_x, u1[pnum][1])
place_gnd(gnd_mcu_x, u1["49"][1] + 5.08)

for pnum, net in [
    ("7", "NRST"), ("44", "BOOT0"), ("5", "OSC_IN"), ("6", "OSC_OUT"),
    ("10", "BTN_MAIN"), ("12", "BTN_AUX"), ("13", "VBAT_SENSE"), ("11", "AUX_DATA"),
    ("14", "IMU_CS"), ("15", "IMU_SCK"), ("16", "IMU_MISO"), ("17", "IMU_MOSI"),
    ("45", "IMU_INT1"), ("18", "BLADE_ID"), ("19", "BLADE_PWR_EN"), ("20", "AUX_PWR_EN"),
    ("21", "SD_PWR_EN"), ("25", "SD_CS"), ("26", "SD_SCK"), ("27", "SD_MISO"), ("28", "SD_MOSI"),
    ("29", "BLADE_DATA_3V3"), ("30", "BLE_TX"), ("31", "BLE_RX"),
    ("32", "USB_DM"), ("33", "USB_DP"), ("34", "SWDIO"), ("37", "SWCLK"),
    ("38", "I2S_WS"), ("39", "I2S_BCLK"), ("41", "I2S_SD"),
    ("42", "I2C_SCL"), ("43", "I2C_SDA"), ("40", "FREE1"), ("46", "FREE2"),
]:
    stub_label(u1[pnum], net, 7.62)

# 25 MHz HSE Crystal (Wired! 15pF C0G load caps for 12pF CL crystal)
add_note("25 MHz HSE Crystal (USB FS PLL)", 231.14, 213.36)
y1 = place_ic_raw("LS:Crystal_25MHz", "Y1", "25MHz 12pF", "Crystal:Crystal_SMD_2016-4Pin_2.0x1.6mm", "Q 25,0-JXS11-12-10/10-FU-LF", 254.00, 236.22, m_xtal, "https://www.jauch.com/downloadfile/5f194b1e8c7f8e0012c7143b/jxs11.pdf")
c29_1, c29_2 = place_2pin_v("LS:C", "C29", "15pF C0G", "Capacitor_SMD:C_0402_1005Metric", 236.22, 254.00)
c30_1, c30_2 = place_2pin_v("LS:C", "C30", "15pF C0G", "Capacitor_SMD:C_0402_1005Metric", 271.78, 254.00)
add_wire(y1["1"][0], y1["1"][1], 236.22, y1["1"][1])
add_label("OSC_IN", 236.22, y1["1"][1], 180)
add_wire(236.22, y1["1"][1], c29_1[0], c29_1[1])
add_wire(y1["3"][0], y1["3"][1], 271.78, y1["3"][1])
add_label("OSC_OUT", 271.78, y1["3"][1], 0)
add_wire(271.78, y1["3"][1], c30_1[0], c30_1[1])
add_ortho(y1["2"][0], y1["2"][1], 241.30, 266.70, horiz_first=True)
add_ortho(y1["4"][0], y1["4"][1], 266.70, 266.70, horiz_first=True)
add_wire(c29_2[0], c29_2[1], 236.22, 266.70)
add_wire(c30_2[0], c30_2[1], 271.78, 266.70)
add_bus_h(266.70, [236.22, 241.30, 254.00, 266.70, 271.78])
add_junc(241.30, 266.70)
add_junc(254.00, 266.70)
add_junc(266.70, 266.70)
place_gnd(254.00, 266.70)

# NRST, BOOT0, MCU Decoupling
add_note("NRST / BOOT0 / VDD Decoupling", 231.14, 287.02)
r12_1, r12_2 = place_2pin_v("LS:R", "R12", "10k", "Resistor_SMD:R_0402_1005Metric", 238.76, 307.34)
c6_1, c6_2 = place_2pin_v("LS:C", "C6", "100nF", "Capacitor_SMD:C_0402_1005Metric", 238.76, 327.66)
place_pwr(238.76, 297.18, "+3V3")
add_wire(238.76, 297.18, r12_1[0], r12_1[1])
add_bus_v(238.76, [r12_2[1], 317.50, c6_1[1]])
add_junc(238.76, 317.50)
add_wire(238.76, 317.50, 251.46, 317.50)
add_label("NRST", 251.46, 317.50, 0)
add_wire(c6_2[0], c6_2[1], 238.76, 337.82)
place_gnd(238.76, 337.82)

r8_1, r8_2 = place_2pin_v("LS:R", "R8", "100k BOOT0", "Resistor_SMD:R_0402_1005Metric", 269.24, 322.58)
add_wire(r8_1[0], r8_1[1], 269.24, 314.96)
add_label("BOOT0", 269.24, 314.96, 0)
add_wire(r8_2[0], r8_2[1], 269.24, 332.74)
place_gnd(269.24, 332.74)

# 4x Individual 100nF MCU VDD Decoupling Caps (C1-C4) on shared +3V3/GND bus!
cap_xs = [294.64, 309.88, 325.12, 340.36]
for idx, cx in enumerate(cap_xs, start=1):
    ci_1, ci_2 = place_2pin_v("LS:C", f"C{idx}", "100nF", "Capacitor_SMD:C_0402_1005Metric", cx, 317.50)
    add_wire(cx, 307.34, ci_1[0], ci_1[1])
    add_wire(ci_2[0], ci_2[1], cx, 327.66)
add_bus_h(307.34, cap_xs)
add_bus_h(327.66, cap_xs)
for cx in cap_xs[1:-1]:
    add_junc(cx, 307.34)
    add_junc(cx, 327.66)
place_pwr(cap_xs[0], 307.34, "+3V3")
place_gnd(cap_xs[0], 327.66)

# I2C1 Pull-Ups (R9, R10 4.7k)
r9_1, r9_2 = place_2pin_v("LS:R", "R9", "4.7k", "Resistor_SMD:R_0402_1005Metric", 317.50, 236.22)
r10_1, r10_2 = place_2pin_v("LS:R", "R10", "4.7k", "Resistor_SMD:R_0402_1005Metric", 332.74, 236.22)
place_pwr(317.50, 226.06, "+3V3")
place_pwr(332.74, 226.06, "+3V3")
add_wire(317.50, 226.06, r9_1[0], r9_1[1])
add_wire(332.74, 226.06, r10_1[0], r10_1[1])
add_wire(r9_2[0], r9_2[1], 317.50, 246.38)
add_label("I2C_SCL", 317.50, 246.38, 0)
add_wire(r10_2[0], r10_2[1], 332.74, 246.38)
add_label("I2C_SDA", 332.74, 246.38, 0)

# SWD (5-pin with GND!), OLED, BLE SMD Pad Strips (synced 1:1 with PCB footprints!)
j_swd = place_ic_raw("LS:Conn_01x05", "J_SWD", "SWD Debug", "LS_Footprints:SMD_Header_1x05_P1.27mm", "SMD_Pads", 373.38, 241.30, m_hdr5)
for pn, nm in [("1", "+3V3"), ("2", "SWDIO"), ("3", "SWCLK"), ("4", "GND"), ("5", "NRST")]:
    stub_label(j_swd[pn], nm, 6.35)

j_oled = place_ic_raw("LS:Conn_01x04", "J_OLED", "OLED (Opt)", "LS_Footprints:SMD_Header_1x04_P1.27mm", "SMD_Pads", 373.38, 289.56, m_hdr4)
for pn, nm in [("1", "+3V3"), ("2", "GND"), ("3", "I2C_SCL"), ("4", "I2C_SDA")]:
    stub_label(j_oled[pn], nm, 6.35)

j_ble = place_ic_raw("LS:Conn_01x04", "J_BLE", "BLE (Opt)", "LS_Footprints:SMD_Header_1x04_P1.27mm", "SMD_Pads", 373.38, 337.82, m_hdr4)
for pn, nm in [("1", "+3V3"), ("2", "GND"), ("3", "BLE_TX"), ("4", "BLE_RX")]:
    stub_label(j_ble[pn], nm, 6.35)

# Onboard DFU Switches (SW1 BOOT0 + SW2 RESET — Proffieboard style!) & Free Pads
add_note("Onboard USB-C DFU Switches (BOOT0 + RESET)", 231.14, 347.98)
sw1_1, sw1_2 = place_horiz_2pin("LS:SW_Push", "SW1", "BOOT0", "Button_Switch_SMD:SW_SPST_PTS810", 248.92, 360.68)
add_wire(sw1_1[0], sw1_1[1], 238.76, 360.68)
place_pwr(238.76, 360.68 - 5.08, "+3V3")
add_wire(238.76, 360.68, 238.76, 360.68 - 5.08)
add_wire(sw1_2[0], sw1_2[1], 261.62, 360.68)
add_label("BOOT0", 261.62, 360.68, 0)

sw2_1, sw2_2 = place_horiz_2pin("LS:SW_Push", "SW2", "RESET", "Button_Switch_SMD:SW_SPST_PTS810", 248.92, 378.46)
add_wire(sw2_1[0], sw2_1[1], 238.76, 378.46)
place_gnd(238.76, 378.46)
add_wire(sw2_2[0], sw2_2[1], 261.62, 378.46)
add_label("NRST", 261.62, 378.46, 0)

# Button (with PESD5V0 ESD TVS!) & Free Expansion Edge Pads (Uniform ProffiePad_2.2mm_D1.2mm)
p_b1 = place_pad("PAD3", "BTN_MAIN", "LS_Footprints:ProffiePad_2.2mm_D1.2mm", 294.64, 360.68, "R")
add_bus_h(p_b1[1], [p_b1[0], 304.80, 314.96])
add_junc(304.80, p_b1[1])
d3_k, d3_a = place_2pin_v("LS:D_TVS", "D3", "PESD5V0", "Diode_SMD:D_SOD-323", 304.80, 370.84, "PESD5V0S1BAF")
add_wire(304.80, p_b1[1], d3_k[0], d3_k[1])
add_wire(d3_a[0], d3_a[1], 304.80, 378.46)
place_gnd(304.80, 378.46)
add_label("BTN_MAIN", 314.96, p_b1[1], 0)

p_b2 = place_pad("PAD4", "BTN_AUX", "LS_Footprints:ProffiePad_2.2mm_D1.2mm", 294.64, 386.08, "R")
add_bus_h(p_b2[1], [p_b2[0], 317.50, 327.66])
add_junc(317.50, p_b2[1])
d4_k, d4_a = place_2pin_v("LS:D_TVS", "D4", "PESD5V0", "Diode_SMD:D_SOD-323", 317.50, 378.46, "PESD5V0S1BAF")
add_wire(317.50, p_b2[1], d4_k[0], d4_k[1])
add_wire(d4_a[0], d4_a[1], 317.50, 370.84)
place_gnd(317.50, 370.84)
add_label("BTN_AUX", 327.66, p_b2[1], 0)

p_f1 = place_pad("PAD11", "FREE1", "LS_Footprints:ProffiePad_2.2mm_D1.2mm", 355.60, 360.68, "R")
add_wire(p_f1[0], p_f1[1], p_f1[0] + 6.35, p_f1[1])
add_label("FREE1", p_f1[0] + 6.35, p_f1[1], 0)
p_f2 = place_pad("PAD12", "FREE2", "LS_Footprints:ProffiePad_2.2mm_D1.2mm", 355.60, 378.46, "R")
add_wire(p_f2[0], p_f2[1], p_f2[0] + 6.35, p_f2[1])
add_label("FREE2", p_f2[0] + 6.35, p_f2[1], 0)


# ===========================================================================
# BLOCK 4 (Top-Right, y: 15..152): 6-Axis IMU (U2) & microSD (Q4 + J2)
# ===========================================================================
add_box(403.86, 15.24, 579.12, 152.40, "4. Motion IMU & microSD (Q4 Sleep Cutoff)")

u2 = place_ic_raw("LS:LSM6DSV16XTR", "U2", "LSM6DSV16XTR", "LS_Footprints:ST_LGA-14L_3x2.5mm_P0.5mm", "LSM6DSV16XTR", 441.96, 53.34, m_imu, "https://www.st.com/resource/en/datasheet/lsm6dsv16x.pdf")
c7_1, c7_2 = place_2pin_v("LS:C", "C7", "100nF", "Capacitor_SMD:C_0402_1005Metric", 419.10, 86.36)
add_wire(u2["5"][0], u2["5"][1], 419.10, u2["5"][1])
add_wire(u2["8"][0], u2["8"][1], 419.10, u2["8"][1])
add_bus_v(419.10, [30.48, u2["5"][1], u2["8"][1], c7_1[1]])
add_junc(419.10, u2["5"][1])
add_junc(419.10, u2["8"][1])
place_pwr(419.10, 30.48, "+3V3")
add_wire(c7_2[0], c7_2[1], 419.10, 96.52)
place_gnd(419.10, 96.52)

for pn, nm in [("12", "IMU_CS"), ("13", "IMU_SCK"), ("14", "IMU_MOSI"), ("1", "IMU_MISO"), ("4", "IMU_INT1")]:
    stub_label(u2[pn], nm, 6.35)
# Tie GND (6,7) + unused aux I2C SDx/SCx (2,3) to GND per ST LSM6DSV16X datasheet!
imu_gx = snap(u2["6"][0] + 5.08)
for pn in ["6", "2", "3"]:
    add_wire(u2[pn][0], u2[pn][1], imu_gx, u2[pn][1])
add_bus_v(imu_gx, [u2["6"][1], u2["2"][1], u2["3"][1], u2["3"][1] + 5.08])
add_junc(imu_gx, u2["2"][1])
add_junc(imu_gx, u2["3"][1])
place_gnd(imu_gx, u2["3"][1] + 5.08)

# Q4 (AO3401A SD_PWR) — plenty of breathing room!
q4 = place_pmos_h("Q4", "AO3401A (SD_PWR)", "Package_TO_SOT_SMD:SOT-23", "AO3401A", 482.60, 114.30)
add_wire(q4["S"][0], q4["S"][1], 497.84, q4["S"][1])
add_wire(497.84, q4["S"][1], 497.84, 106.68)
place_pwr(497.84, 106.68, "+3V3")
add_wire(q4["D"][0], q4["D"][1], 464.82, q4["D"][1])
add_label("SD_VDD", 464.82, q4["D"][1], 180)
r26_1, r26_2 = place_2pin_v("LS:R", "R26", "100k", "Resistor_SMD:R_0402_1005Metric", 464.82, 132.08)
place_pwr(464.82, 121.92, "+3V3")
add_wire(464.82, 121.92, r26_1[0], r26_1[1])
add_wire(r26_2[0], r26_2[1], 464.82, 139.70)
add_bus_h(139.70, [452.12, 464.82, q4["G"][0]])
add_wire(q4["G"][0], q4["G"][1], q4["G"][0], 139.70)
add_junc(464.82, 139.70)
add_label("SD_PWR_EN", 452.12, 139.70, 180)

# J2 microSD Socket
j2 = place_ic_raw("LS:MEM2052-00-195-00-A", "J2", "microSD Socket", "LS_Footprints:GCT_MEM2052_microSD", "MEM2052-00-195-00-A", 541.02, 53.34, m_sd, "https://gct.co/files/specs/mem2052-spec.pdf")
add_ortho(j2["4"][0], j2["4"][1], 513.08, 30.48, horiz_first=True)
place_pwr(513.08, 30.48, "SD_VDD")
c9_1, c9_2 = place_2pin_v("LS:C", "C9", "100nF", "Capacitor_SMD:C_0402_1005Metric", 528.32, 93.98)
c27_1, c27_2 = place_2pin_v("LS:C", "C27", "10uF", "Capacitor_SMD:C_0603_1608Metric", 546.10, 93.98)
place_pwr(528.32, 83.82, "SD_VDD")
place_pwr(546.10, 83.82, "SD_VDD")
add_wire(528.32, 83.82, c9_1[0], c9_1[1])
add_wire(546.10, 83.82, c27_1[0], c27_1[1])
add_wire(c9_2[0], c9_2[1], 528.32, 104.14)
add_wire(c27_2[0], c27_2[1], 546.10, 104.14)
add_bus_h(104.14, [528.32, 546.10])
place_gnd(528.32, 104.14)

r11_1, r11_2 = place_2pin_v("LS:R", "R11", "10k", "Resistor_SMD:R_0402_1005Metric", 563.88, 93.98)
place_pwr(563.88, 83.82, "SD_VDD")
add_wire(563.88, 83.82, r11_1[0], r11_1[1])
add_wire(r11_2[0], r11_2[1], 563.88, 104.14)
add_label("SD_CS", 563.88, 104.14, 0)

for pn, nm in [("2", "SD_CS"), ("3", "SD_MOSI"), ("5", "SD_SCK"), ("7", "SD_MISO")]:
    stub_label(j2[pn], nm, 6.35)
add_wire(j2["6"][0], j2["6"][1], 563.88, j2["6"][1])
add_wire(j2["SH"][0], j2["SH"][1], 563.88, j2["SH"][1])
add_bus_v(563.88, [j2["6"][1], j2["SH"][1], j2["SH"][1] + 5.08])
add_junc(563.88, j2["SH"][1])
place_gnd(563.88, j2["SH"][1] + 5.08)


# ===========================================================================
# BLOCK 5 (Mid-Right, y: 157..241): Audio Amp (U3: MAX98357AETE+T — Proffie Standard!)
# ===========================================================================
add_box(403.86, 157.48, 579.12, 241.30, "5. I2S Class-D Audio Amp (MAX98357A)")

u3 = place_ic_raw("LS:MAX98357AETE", "U3", "MAX98357AETE+T", "Package_DFN_QFN:QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm_ThermalVias", "MAX98357AETE+T", 464.82, 193.04, m_amp, "https://www.analog.com/media/en/technical-documentation/data-sheets/max98357a-max98357b.pdf")
p_spp = place_pad("PAD5", "SP+", "LS_Footprints:ProffiePad_2.2mm_D1.2mm", 553.72, u3["9"][1], "L")
p_spn = place_pad("PAD6", "SP-", "LS_Footprints:ProffiePad_2.2mm_D1.2mm", 553.72, u3["10"][1] + 10.16, "L")
add_wire(u3["9"][0], u3["9"][1], p_spp[0], p_spp[1])
add_ortho(u3["10"][0], u3["10"][1], p_spn[0], p_spn[1], horiz_first=False)

# VDD (7,8) -> VBAT_PROT + C28 (10uF) + C19 (100nF)
add_ortho(u3["7"][0], u3["7"][1], 431.80, u3["7"][1] - 7.62, horiz_first=True)
place_pwr(431.80, u3["7"][1] - 7.62, "VBAT_PROT")
c28_1, c28_2 = place_2pin_v("LS:C", "C28", "10uF VDD", "Capacitor_SMD:C_0603_1608Metric", 495.30, 220.98)
place_pwr(495.30, 210.82, "VBAT_PROT")
add_wire(495.30, 210.82, c28_1[0], c28_1[1])
add_wire(c28_2[0], c28_2[1], 495.30, 231.14)
place_gnd(495.30, 231.14)

c19_1, c19_2 = place_2pin_v("LS:C", "C19", "100nF VDD", "Capacitor_SMD:C_0402_1005Metric", 520.70, 220.98)
place_pwr(520.70, 210.82, "VBAT_PROT")
add_wire(520.70, 210.82, c19_1[0], c19_1[1])
add_wire(c19_2[0], c19_2[1], 520.70, 231.14)
place_gnd(520.70, 231.14)

# SD_MODE (4) -> R30 (100k pull-up to VBAT_PROT -> Left channel enabled); GAIN (2) -> GND (12 dB)
r30_1, r30_2 = place_2pin_h("LS:R", "R30", "100k SD", "Resistor_SMD:R_0402_1005Metric", 436.88, u3["4"][1])
add_wire(u3["4"][0], u3["4"][1], r30_2[0], r30_2[1])
add_wire(r30_1[0], r30_1[1], 421.64, u3["4"][1])
place_pwr(421.64, u3["4"][1], "VBAT_PROT")

add_wire(u3["2"][0], u3["2"][1], 439.42, u3["2"][1])
place_gnd(439.42, u3["2"][1])

for pn, nm in [("16", "I2S_BCLK"), ("14", "I2S_WS"), ("1", "I2S_SD")]:
    stub_label(u3[pn], nm, 7.62)
add_ortho(u3["3"][0], u3["3"][1], u3["3"][0] + 5.08, u3["3"][1] + 7.62, horiz_first=True)
place_gnd(u3["3"][0] + 5.08, u3["3"][1] + 7.62)


# ===========================================================================
# BLOCK 6 (Bottom-Right, y: 246..360 — CLEANLY ABOVE A2 TITLE BLOCK!):
# 4x NeoPixel Blade (CSD16325Q5), Level Shifter (U6), Blade ID & Aux (Q3)
# ===========================================================================
add_box(403.86, 246.38, 579.12, 360.68, "6. 4x Blade FET (CSD16325Q5), Shifter & Aux")

u6 = place_ic_raw("LS:SN74LVC1T45DBVR", "U6", "SN74LVC1T45DBVR", "Package_TO_SOT_SMD:SOT-23-6", "SN74LVC1T45DBVR", 441.96, 276.86, m_lvl, "https://www.ti.com/lit/ds/symlink/sn74lvc1t45.pdf")
add_wire(u6["1"][0], u6["1"][1], 419.10, u6["1"][1])
add_wire(u6["5"][0], u6["5"][1], 419.10, u6["5"][1])
add_bus_v(419.10, [261.62, u6["1"][1], u6["5"][1]])
add_junc(419.10, u6["1"][1])
place_pwr(419.10, 261.62, "+3V3")
c35_1, c35_2 = place_2pin_v("LS:C", "C35", "100nF", "Capacitor_SMD:C_0402_1005Metric", 411.48, 274.32)
add_wire(411.48, 261.62, 419.10, 261.62)
add_wire(411.48, 261.62, c35_1[0], c35_1[1])
add_wire(c35_2[0], c35_2[1], 411.48, 292.10)
place_gnd(411.48, 292.10)

stub_label(u6["3"], "BLADE_DATA_3V3", 6.35)
add_ortho(u6["2"][0], u6["2"][1], 419.10, 292.10, horiz_first=True)
place_gnd(419.10, 292.10)
add_ortho(u6["6"][0], u6["6"][1], 464.82, 261.62, horiz_first=True)
place_pwr(464.82, 261.62, "VBAT_PROT")
c36_1, c36_2 = place_2pin_v("LS:C", "C36", "100nF", "Capacitor_SMD:C_0402_1005Metric", 472.44, 266.70)
add_wire(464.82, 261.62, 472.44, 261.62)
add_wire(472.44, 261.62, c36_1[0], c36_1[1])
add_wire(c36_2[0], c36_2[1], 472.44, 274.32)
place_gnd(472.44, 274.32)

# U6.B -> R15 (220R horizontal) -> split bus (D2 TVS + R25 BladeID) -> PAD7 (DATA)!
data_y = u6["4"][1]
r15_1, r15_2 = place_2pin_h("LS:R", "R15", "220R", "Resistor_SMD:R_0402_1005Metric", 482.60, data_y)
p_dat = place_pad("PAD7", "BLADE_DATA", "LS_Footprints:ProffiePad_2.2mm_D1.2mm", 558.80, data_y, "L")
add_wire(u6["4"][0], data_y, r15_1[0], data_y)
add_bus_h(data_y, [r15_2[0], 502.92, 528.32, p_dat[0]])

d2_k, d2_a = place_2pin_v("LS:D_TVS", "D2", "PESD5V0", "Diode_SMD:D_SOD-323", 502.92, 289.56, "PESD5V0S1BAF")
add_junc(502.92, data_y)
add_wire(502.92, data_y, d2_k[0], d2_k[1])
add_wire(d2_a[0], d2_a[1], 502.92, 299.72)
place_gnd(502.92, 299.72)

r25_1, r25_2 = place_2pin_v("LS:R", "R25", "10k BladeID", "Resistor_SMD:R_0402_1005Metric", 528.32, 289.56)
add_junc(528.32, data_y)
add_wire(528.32, data_y, r25_1[0], r25_1[1])
add_wire(r25_2[0], r25_2[1], 528.32, 299.72)
add_label("BLADE_ID", 528.32, 299.72, 0)

# Q1 (CSD16325Q5 33A) -> R3 (22R), R7 (100k PD), PAD8 (BLADE-), PGND
q1 = place_nmos("Q1", "CSD16325Q5 (33A)", "LS_Footprints:TI_VSON-CLIP-8_5x6mm", "CSD16325Q5", 459.74, 335.28, lib_id="LS:NMOS_SON8")
r3_1, r3_2 = place_2pin_h("LS:R", "R3", "22R", "Resistor_SMD:R_0402_1005Metric", 439.42, 335.28)
r7_1, r7_2 = place_2pin_v("LS:R", "R7", "100k", "Resistor_SMD:R_0402_1005Metric", 426.72, 345.44)
add_wire(r3_2[0], r3_2[1], q1["G"][0], q1["G"][1])
add_bus_h(335.28, [419.10, 426.72, r3_1[0]])
add_label("BLADE_PWR_EN", 419.10, 335.28, 180)
add_junc(426.72, 335.28)
add_wire(426.72, 335.28, r7_1[0], r7_1[1])
add_wire(r7_2[0], r7_2[1], 426.72, 353.06)
place_gnd(426.72, 353.06)

p_bldn = place_pad("PAD8", "BLADE- (20A)", "LS_Footprints:ProffiePad_2.2mm_D1.2mm", 472.44, 317.50, "L")
add_ortho(q1["D"][0], q1["D"][1], p_bldn[0], p_bldn[1], horiz_first=False)
add_wire(q1["S"][0], q1["S"][1], 459.74, 350.52)
place_gnd(459.74, 350.52, "PGND")

# Q3 (AO3400A Aux / Crystal LED) -> R4 (22R), R29 (100k gate PD!), PAD9 (AUX-), GND
q3 = place_nmos("Q3", "AO3400A (Aux)", "Package_TO_SOT_SMD:SOT-23", "AO3400A", 538.48, 335.28)
r4_1, r4_2 = place_2pin_h("LS:R", "R4", "22R", "Resistor_SMD:R_0402_1005Metric", 518.16, 335.28)
r29_1, r29_2 = place_2pin_v("LS:R", "R29", "100k", "Resistor_SMD:R_0402_1005Metric", 508.00, 345.44)
add_wire(r4_2[0], r4_2[1], q3["G"][0], q3["G"][1])
add_bus_h(335.28, [500.38, 508.00, r4_1[0]])
add_label("AUX_PWR_EN", 500.38, 335.28, 180)
add_junc(508.00, 335.28)
add_wire(508.00, 335.28, r29_1[0], r29_1[1])
add_wire(r29_2[0], r29_2[1], 508.00, 353.06)
place_gnd(508.00, 353.06)
p_auxn = place_pad("PAD9", "AUX-", "LS_Footprints:ProffiePad_2.2mm_D1.2mm", 558.80, 317.50, "L")
add_ortho(q3["D"][0], q3["D"][1], p_auxn[0], p_auxn[1], horiz_first=False)
add_wire(q3["S"][0], q3["S"][1], 538.48, 350.52)
place_gnd(538.48, 350.52)

p_auxd = place_pad("PAD10", "AUX_DATA", "LS_Footprints:ProffiePad_2.2mm_D1.2mm", 558.80, 302.26, "L")
add_wire(p_auxd[0], p_auxd[1], p_auxd[0] - 5.08, p_auxd[1])
add_label("AUX_DATA", p_auxd[0] - 5.08, p_auxd[1], 180)

# ---------------------------------------------------------------------------
# Write KiCad 9 Schematic & Local Symbol Library
# ---------------------------------------------------------------------------
sch_content = f'''(kicad_sch
  (version 20250114)
  (generator "eeschema")
  (generator_version "9.0")
  (uuid "{ROOT_UUID}")
  (paper "A2")
  (title_block
    (title "Lightsaber Controller (4x NeoPixel)")
    (date "2026-12-04")
    (rev "v2.5")
    (company "Burak Yagiz Gullu")
    (comment 1 "1S 21700 Soundboard - STM32F411, LSM6DSV16X, MAX98357A")
    (comment 2 "Blade FET: CSD16325Q5 (33A) | Charger: BQ24075 | 4L PCB")
  )
  (lib_symbols
{chr(10).join(lib_symbols)}
  )
{chr(10).join(boxes)}
{chr(10).join(texts)}
{chr(10).join(instances)}
{chr(10).join(wires)}
{chr(10).join(junctions)}
{chr(10).join(labels)}
  (sheet_instances
    (path "/" (page "1"))
  )
)
'''

sch_path = os.path.join(OUT_DIR, "lightsaber-controller.kicad_sch")
with open(sch_path, "w", encoding="utf-8") as f:
    f.write(sch_content)

sym_lib_content = '(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor")\n'
for sym_block in lib_symbols:
    sym_lib_content += sym_block.replace('(symbol "LS:', '(symbol "') + "\n"
sym_lib_content += ")\n"
with open(os.path.join(OUT_DIR, "LS.kicad_sym"), "w", encoding="utf-8") as f:
    f.write(sym_lib_content)

print(f"A2 Schematic Rev 2.2 generated: {sch_path}")
print(f"Instances: {len(instances)}, Wires: {len(wires)}, Junctions: {len(junctions)}, Labels: {len(labels)}")
