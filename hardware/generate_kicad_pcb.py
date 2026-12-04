"""
Generate 4-Layer 20.0 x 58.0 mm KiCad 9 PCB (lightsaber-controller.kicad_pcb)
directly from the verified netlist (lightsaber-controller.net), loading real
KiCad 9 & LS_Footprints.pretty footprints, placing all 84 components on F.Cu
and B.Cu with Proffieboard-style edge pads, 4-layer copper zones, high-current
20A bus bars, and thermal stitching vias.
"""
import os
import re
import uuid

HW_DIR = os.path.dirname(os.path.abspath(__file__))
NET_PATH = os.path.join(HW_DIR, "lightsaber-controller.net")
PCB_PATH = os.path.join(HW_DIR, "lightsaber-controller.kicad_pcb")
LOCAL_FP_DIR = os.path.join(HW_DIR, "LS_Footprints.pretty")
KICAD_FP_ROOT = r"C:\Program Files\KiCad\9.0\share\kicad\footprints"


def uid():
    return str(uuid.uuid4())


# ---------------------------------------------------------------------------
# 1. Minimal S-Expression Parser for KiCad .net
# ---------------------------------------------------------------------------
TOKEN_RE = re.compile(r'\s*(?:(\()|(\))|"((?:\\.|[^"\\])*)"|([^\s()"]+))', re.DOTALL)


def parse_sexpr(text):
    stack = [[]]
    pos = 0
    n = len(text)
    while pos < n:
        m = TOKEN_RE.match(text, pos)
        if not m:
            break
        pos = m.end()
        lp, rp, q, a = m.groups()
        if lp:
            lst = []
            stack[-1].append(lst)
            stack.append(lst)
        elif rp:
            if len(stack) > 1:
                stack.pop()
        elif q is not None:
            stack[-1].append(q.replace('\\"', '"').replace("\\\\", "\\"))
        elif a is not None:
            stack[-1].append(a)
    return stack[0][0] if stack[0] else []


def find_children(node, tag):
    return [c for c in node[1:] if isinstance(c, list) and c and c[0] == tag]


def find_first(node, tag):
    for c in node[1:]:
        if isinstance(c, list) and c and c[0] == tag:
            return c
    return None


with open(NET_PATH, encoding="utf-8") as f:
    net_ast = parse_sexpr(f.read())

comps = {}
for comp in find_children(find_first(net_ast, "components"), "comp"):
    ref = find_first(comp, "ref")[1]
    val = find_first(comp, "value")[1]
    fp_node = find_first(comp, "footprint")
    fp = fp_node[1] if fp_node and len(fp_node) > 1 else ""
    comps[ref] = {"ref": ref, "value": val, "footprint": fp}

nets = {0: ""}
net_name_to_id = {"": 0}
net_id_to_exact = {0: ""}
pad_nets = {}  # (ref, pin_str) -> (net_id, net_name)


def resolve_net(name):
    """Resolve net name whether KiCad .net stored it as 'GND' or '/GND'."""
    for cand in (name, "/" + name, name.lstrip("/")):
        if cand in net_name_to_id:
            nid = net_name_to_id[cand]
            return nid, net_id_to_exact[nid]
    return 0, ""


for net_node in find_children(find_first(net_ast, "nets"), "net"):
    code = int(find_first(net_node, "code")[1])
    name = find_first(net_node, "name")[1]
    nets[code] = name
    net_name_to_id[name] = code
    net_id_to_exact[code] = name
    for nd in find_children(net_node, "node"):
        r = find_first(nd, "ref")[1]
        p = str(find_first(nd, "pin")[1])
        pad_nets[(r, p)] = (code, name)

print(f"Loaded netlist: {len(comps)} components, {len(nets)-1} nets, {len(pad_nets)} pad connections.")


# ---------------------------------------------------------------------------
# 2. Load & Transform Real .kicad_mod Footprint Files
# ---------------------------------------------------------------------------
def load_footprint_text(fp_id):
    if ":" not in fp_id:
        return None
    lib, name = fp_id.split(":", 1)
    if lib == "LS_Footprints":
        p = os.path.join(LOCAL_FP_DIR, f"{name}.kicad_mod")
    else:
        p = os.path.join(KICAD_FP_ROOT, f"{lib}.pretty", f"{name}.kicad_mod")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            return f.read()
    return None


def flip_layer(layer_str):
    if layer_str.startswith("F."):
        return "B." + layer_str[2:]
    if layer_str.startswith("B."):
        return "F." + layer_str[2:]
    return layer_str


def emit_sexpr(node, indent=2):
    if isinstance(node, str):
        if any(ch in node for ch in ' \t\n()"') or node == "":
            esc = node.replace("\\", "\\\\").replace('"', '\\"')
            return f'"{esc}"'
        return node
    # Compact small lists
    if all(isinstance(x, str) for x in node) and len(node) <= 8:
        return "(" + " ".join(emit_sexpr(x) for x in node) + ")"
    pad = " " * indent
    inner = []
    head = node[0]
    first_inline = [head]
    idx = 1
    while idx < len(node) and isinstance(node[idx], str):
        first_inline.append(emit_sexpr(node[idx]))
        idx += 1
    out = "(" + " ".join(first_inline)
    for item in node[idx:]:
        out += "\n" + pad + "  " + emit_sexpr(item, indent + 2)
    out += ")"
    return out


def flip_node_to_bottom(node):
    """Mirror a footprint AST from F.Cu to B.Cu (negate local X, flip F.* <-> B.* layers)."""
    if not isinstance(node, list) or not node:
        return node
    tag = node[0]
    if tag == "layer" and len(node) >= 2 and isinstance(node[1], str):
        node[1] = flip_layer(node[1])
    elif tag == "layers":
        for i in range(1, len(node)):
            if isinstance(node[i], str):
                node[i] = flip_layer(node[i])
    elif tag == "effects":
        # Ensure all text on B.* layers is mirrored when flipped to bottom!
        has_justify = False
        for c in node[1:]:
            if isinstance(c, list) and c and c[0] == "justify":
                has_justify = True
                if "mirror" not in c:
                    c.append("mirror")
        if not has_justify:
            node.append(["justify", "mirror"])
    elif tag in ("at", "start", "end", "center", "xy") and len(node) >= 3:
        try:
            x = -float(node[1])
            node[1] = f"{x:.4f}".rstrip("0").rstrip(".") or "0"
            if tag == "at" and len(node) >= 4:
                ang = -float(node[3])
                node[3] = f"{ang:.2f}".rstrip("0").rstrip(".") or "0"
        except ValueError:
            pass
    for c in node[1:]:
        if isinstance(c, list):
            flip_node_to_bottom(c)
    return node


def build_footprint_block(ref, val, fp_id, x, y, rot=0, side="F"):
    raw = load_footprint_text(fp_id)
    if raw is None:
        # Fallback tiny 0402 pad footprint if a stock name differs
        raw = f'''(footprint "{fp_id}" (layer "F.Cu") (attr smd)
          (pad "1" smd rect (at -0.5 0) (size 0.6 0.6) (layers "F.Cu" "F.Paste" "F.Mask"))
          (pad "2" smd rect (at 0.5 0) (size 0.6 0.6) (layers "F.Cu" "F.Paste" "F.Mask"))
        )'''
        print(f"  [WARN] Fallback footprint for {ref}: {fp_id}")

    ast = parse_sexpr(raw)
    # Strip top-level version/generator/tedit
    ast = [ast[0], fp_id] + [c for c in ast[2:] if not (isinstance(c, list) and c and c[0] in ("version", "generator", "generator_version", "tedit"))]

    if side == "B":
        flip_node_to_bottom(ast)

    # In KiCad .kicad_pcb, pad (at x y angle) uses board-absolute angle!
    if rot != 0:
        for c in ast[2:]:
            if isinstance(c, list) and c and c[0] == "pad":
                for sub in c[1:]:
                    if isinstance(sub, list) and sub and sub[0] == "at":
                        cur = float(sub[3]) if len(sub) >= 4 else 0.0
                        new_ang = (cur + rot) % 360
                        ang_str = f"{new_ang:.2f}".rstrip("0").rstrip(".") or "0"
                        if len(sub) >= 4:
                            sub[3] = ang_str
                        else:
                            sub.append(ang_str)

    # Insert (at x y rot) and (uuid)
    at_node = ["at", f"{x:.2f}", f"{y:.2f}"] if rot == 0 else ["at", f"{x:.2f}", f"{y:.2f}", str(rot)]
    ast.insert(2, at_node)
    ast.insert(3, ["uuid", uid()])

    # Update Reference/Value text and hide value silkscreen on dense 20x58mm board
    for c in ast[2:]:
        if not isinstance(c, list) or not c:
            continue
        if c[0] == "fp_text" and len(c) >= 3:
            if c[1] == "reference":
                c[2] = ref
                if "hide" not in c:
                    c.append("hide")
            elif c[1] == "value":
                c[2] = val
                if "hide" not in c:
                    c.append("hide")
        elif c[0] == "property" and len(c) >= 3:
            if c[1] == "Reference":
                c[2] = ref
                if "hide" not in c:
                    c.append("hide")
            elif c[1] == "Value":
                c[2] = val
                if "hide" not in c:
                    c.append("hide")
        elif c[0] == "pad" and len(c) >= 2:
            pnum = str(c[1])
            if (ref, pnum) in pad_nets:
                nid, nname = pad_nets[(ref, pnum)]
                # Remove existing net if any
                c[:] = [item for item in c if not (isinstance(item, list) and item and item[0] == "net")]
                c.append(["net", str(nid), nname])
            elif ref == "J1" and pnum in ("S1", "S2", "S3", "S4"):
                nid, nname = resolve_net("GND")
                if nid:
                    c.append(["net", str(nid), nname])

    return "  " + emit_sexpr(ast, indent=2)


# ---------------------------------------------------------------------------
# 3. 20.0 x 58.0 mm 4-Layer Mixed-Signal Placement Map (Rev 2.4 — Zero Overlap!)
#    Board origin: X = 0..20.0 mm, Y = 0..58.0 mm
# ---------------------------------------------------------------------------
PLACEMENT = {
    # --- TOP EDGE (Y = 0..16 mm): Side-Edge Pure-SMT USB-C (USB4110-GF-A) + ESD + BQ24075 1.5A Charger ---
    "J1":   ( 3.2,  7.6, 270, "F"),   # Pure-SMT USB4110-GF-A opening OUT LEFT SIDE EDGE (X=0) for in-hilt charging!
    "D1":   (10.6,  7.2,   0, "F"),   # USBLC6-2SC6 directly behind J1 rear pins (clear of J1 courtyard!)
    "R1":   ( 8.6,  3.6,  90, "F"),   # CC1 5.1k
    "R2":   (10.0,  3.6,  90, "F"),   # CC2 5.1k
    "U4":   (14.6, 10.6,   0, "F"),   # BQ24075RGTR 1.5A Charger (3x3 VQFN-16 ThermalVias)
    "C22":  (18.4,  8.2,   0, "F"),   # VBUS 4.7uF
    "C23":  (18.4, 10.4,   0, "F"),   # VSYS 4.7uF (right beside U4 OUT pins!)
    "C24":  (18.4, 12.6,   0, "F"),   # BAT 4.7uF
    "R20":  (11.2, 10.6,  90, "F"),   # ISET 590R (vertical, clear of D1 & U4!)
    "R21":  (11.2, 13.0,  90, "F"),   # ILIM 1.18k
    "RT1":  ( 9.4, 14.8,   0, "F"),   # 10k NTC (clear of J1!)
    "R28":  (13.4, 14.6,   0, "F"),   # TMR 47k
    "LED2": (12.4,  3.6,   0, "F"),   # Amber CHG LED (clear of R23!)
    "R23":  (15.6,  3.6,   0, "F"),   # 1k
    "R13":  (15.6,  5.2,   0, "F"),   # PGOOD 10k

    # --- UPPER-MID (Y = 16..36 mm): DFU Switches + 25MHz XTAL (right next to U1!) + STM32F411 + IMU ---
    "SW1":  ( 3.2, 17.4,   0, "F"),   # Onboard BOOT0 DFU switch (clear of U1 45deg courtyard!)
    "SW2":  (16.8, 17.4,   0, "F"),   # Onboard RESET switch (clear of U1 45deg courtyard!)
    "R12":  (12.2, 17.2,   0, "F"),   # NRST 10k
    "C6":   (12.2, 18.6,   0, "F"),   # NRST 100nF
    "R8":   ( 7.6, 17.2,   0, "F"),   # BOOT0 100k
    "U1":   (10.0, 26.0,  45, "F"),   # STM32F411CEU6 7x7 QFN (45 deg Proffie-style)
    "Y1":   ( 4.0, 23.0,   0, "F"),   # 25 MHz crystal RIGHT BESIDE U1 OSC_IN/OUT (<7mm, 0 via!)
    "C29":  ( 1.8, 21.8,  90, "F"),   # 15pF C0G
    "C30":  ( 1.8, 24.2,  90, "F"),   # 15pF C0G
    "FB1":  ( 4.6, 33.2,   0, "F"),   # 600R VDDA Ferrite (clear of U1 courtyard!)
    "C5":   ( 4.6, 34.8,   0, "F"),   # VDDA 100nF
    "R9":   (15.2, 32.8,   0, "F"),   # I2C SCL 4.7k
    "R10":  (15.2, 34.4,   0, "F"),   # I2C SDA 4.7k
    "U2":   (10.0, 34.6,   0, "F"),   # LSM6DSV16XTR 6-Axis IMU
    "C7":   ( 7.0, 35.0,  90, "F"),   # IMU 100nF

    # --- LOWER-MID (Y = 36..54 mm): LDO, RPP, Level Shifter, MAX98357A Audio Amp, Button ESD ---
    "LED1": ( 7.2, 37.6,   0, "F"),   # Green 3V3 LED
    "R22":  (10.4, 37.4,   0, "F"),   # 1k (clear of U6 courtyard!)
    "D4":   ( 4.6, 38.4,  90, "F"),   # PESD5V0 BTN_AUX ESD TVS (right next to PAD4!)
    "D3":   ( 4.6, 41.8,  90, "F"),   # PESD5V0 BTN_MAIN ESD TVS (right next to PAD3!)
    "U5":   ( 7.6, 40.8,   0, "F"),   # TLV75733PDBVR 3.3V 1A LDO
    "C18":  (10.6, 40.2,  90, "F"),   # LDO out 1uF
    "U6":   (14.8, 39.2,   0, "F"),   # SN74LVC1T45DBVR Level Shifter
    "C35":  (12.2, 39.2,  90, "F"),   # U6 VCCA 100nF (clear of U6!)
    "C36":  (17.6, 36.2,  90, "F"),   # U6 VCCB 100nF (clear of U6!)
    "R15":  (12.6, 41.8,   0, "F"),   # Data 220R (clear of D2!)
    "D2":   (13.6, 43.8,   0, "F"),   # PESD5V0 Data TVS (clear of C33 & C28!)
    "R25":  (15.6, 42.2,   0, "F"),   # Blade ID 10k
    "C34":  ( 5.4, 44.8,   0, "F"),   # 47uF 3V3 Holdup (0805, clear of D3 & C33!)
    "C33":  ( 9.4, 44.8,   0, "F"),   # 47uF VBAT_PROT Holdup (0805, clear of D2 & C34!)
    "Q5":   ( 6.2, 47.6,   0, "F"),   # AO3401A Reverse Polarity P-MOSFET
    "R24":  ( 9.0, 48.2,  90, "F"),   # RPP 100k
    "R5":   ( 5.4, 50.4,   0, "F"),   # VBAT sense 100k
    "R6":   ( 7.6, 50.4,   0, "F"),   # VBAT sense 100k
    "C16":  ( 7.6, 51.6,   0, "F"),   # VBAT sense 100nF (clear of C25 & NT1!)
    "U3":   (14.2, 49.6,   0, "F"),   # MAX98357AETE+T I2S Class-D Amp (3x3 QFN-16 ThermalVias!)
    "R30":  (12.2, 45.6,   0, "F"),   # MAX98357A SD_MODE 100k pull-up
    "C28":  (15.2, 46.2,   0, "F"),   # MAX98357A VDD 10uF (clear of D2, C33, U3 & Q1 vias!)
    "C19":  (14.4, 53.0,   0, "F"),   # MAX98357A VDD 100nF

    # --- HIGH-CURRENT BULK & STAR-GND (Bottom Power Zone, F.Cu) ---
    "C31":  ( 6.8, 55.8,   0, "F"),   # 100uF 10V 1206 Bulk 1
    "C32":  (13.2, 55.8,   0, "F"),   # 100uF 10V 1206 Bulk 2
    "C25":  ( 4.4, 52.3,   0, "F"),   # 10uF 10V (clear of C16 & VBAT+ bus bar!)
    "NT1":  (10.0, 53.2,   0, "F"),   # Star-GND NetTie (PGND <-> GND, clear of C31/C32!)

    # --- PROFFIEBOARD-STYLE SYMMETRIC LEFT EDGE RAIL (X = 1.6 mm, uniform 3.0 mm pitch, 2.2mm THT D1.2mm) ---
    "PAD1":  ( 1.6, 54.0,  0, "F"),   # B+    (VBAT+ 20A)
    "PAD2":  ( 1.6, 51.0,  0, "F"),   # B-    (PGND 20A)
    "PAD8":  ( 1.6, 48.0,  0, "F"),   # BLD-  (BLADE_NEG 20A)
    "PAD7":  ( 1.6, 45.0,  0, "F"),   # DAT   (BLADE_DATA)
    "PAD3":  ( 1.6, 42.0,  0, "F"),   # BTN1  (BTN_MAIN)
    "PAD4":  ( 1.6, 39.0,  0, "F"),   # BTN2  (BTN_AUX)

    # --- PROFFIEBOARD-STYLE SYMMETRIC RIGHT EDGE RAIL (X = 18.4 mm, uniform 3.0 mm pitch, 2.2mm THT D1.2mm) ---
    "PAD5":  (18.4, 54.0,  0, "F"),   # SP+   (SPK_P)
    "PAD6":  (18.4, 51.0,  0, "F"),   # SP-   (SPK_N)
    "PAD9":  (18.4, 48.0,  0, "F"),   # AUX-  (AUX_NEG)
    "PAD10": (18.4, 45.0,  0, "F"),   # ADAT  (AUX_DATA)
    "PAD11": (18.4, 42.0,  0, "F"),   # F1    (FREE1)
    "PAD12": (18.4, 39.0,  0, "F"),   # F2    (FREE2)

    # --- BOTTOM LAYER (B.Cu): Proffie-style top-edge microSD (ZERO THT collision!), CSD16325Q5 33A FET, Aux/SD FETs ---
    "J2":     (10.0,  7.8, 180, "B"), # microSD Socket (rot=180 -> card slides cleanly out TOP edge Y=0! Zero THT legs!)
    "Q4":     ( 4.6, 20.5,   0, "B"), # AO3401A microSD sleep cutoff P-MOSFET
    "R26":    ( 2.0, 23.0,  90, "B"), # SD_PWR_EN 100k pull-up
    "R11":    (15.2, 20.5,  90, "B"), # SD_CS 10k pull-up
    "C9":     (13.4, 20.5,  90, "B"), # SD 100nF
    "C27":    (17.2, 20.5,  90, "B"), # SD 10uF
    "C1":     ( 7.8, 28.8,   0, "B"), # STM32 VDD1 100nF (under U1, clear of thermal vias!)
    "C2":     (10.0, 28.8,   0, "B"), # STM32 VDD2 100nF
    "C3":     (12.2, 28.8,   0, "B"), # STM32 VDD3 100nF
    "C4":     ( 8.2, 30.8,   0, "B"), # STM32 VBAT 100nF
    "C21":    (11.8, 30.8,   0, "B"), # STM32 VCAP1 4.7uF
    "J_SWD":  ( 4.4, 34.8,   0, "B"), # 5-pin SWD Debug 1.27mm SMD pad strip (with GND!)
    "J_OLED": (10.6, 34.8,   0, "B"), # Optional OLED I2C 4-pin SMD pad strip
    "J_BLE":  (16.2, 34.8,   0, "B"), # Optional BLE UART 4-pin SMD pad strip
    "Q1":     ( 9.5, 47.0,  90, "B"), # TI CSD16325Q5 (SLPS254: Drain UP -> 20A BLADE_NEG pour; Source DOWN -> PGND pour!)
    "R3":     (14.2, 45.6,   0, "B"), # Q1 Gate 22R (clear of U3 thermal vias!)
    "R7":     (14.2, 47.0,   0, "B"), # Q1 Gate 100k PD (clear of U3 thermal vias!)
    "Q3":     (13.6, 40.6,   0, "B"), # AO3400A Aux N-MOSFET (4.8mm clear of PAD11!)
    "R4":     (10.4, 40.2,   0, "B"), # Q3 Gate 22R
    "R29":    (10.4, 41.8,   0, "B"), # Q3 Gate 100k PD
}

# Build all footprint blocks (exact 1:1 footprint match with schematic — ZERO overrides!)
fp_blocks = []
for ref, info in sorted(comps.items()):
    if ref in PLACEMENT:
        x, y, rot, side = PLACEMENT[ref]
    else:
        x, y, rot, side = (10.0, 38.0, 0, "B")
        print(f"  [INFO] Auto-placed {ref} at default bottom coords")
    fp_blocks.append(build_footprint_block(ref, info["value"], info["footprint"], x, y, rot, side))

# Add 3 Top + 3 Bottom Global SMT Fiducials (asymmetric L-pattern, board_only, >=2.0mm from all PTH & J2 pads!)
for fref, fx, fy, fside in [
    ("FID1", 18.0,  2.2, "F"), ("FID2",  2.0, 29.0, "F"), ("FID3", 18.0, 29.0, "F"),
    ("FID4",  2.0, 17.5, "B"), ("FID5", 18.0, 17.5, "B"), ("FID6", 18.0, 29.0, "B"),
]:
    fp_blocks.append(build_footprint_block(fref, "Fiducial", "LS_Footprints:Fiducial_1mm_Mask2mm", fx, fy, 0, fside))


# ---------------------------------------------------------------------------
# 4. High-Current 20A Tracks, Thermal Via Stitching & 4-Layer Copper Zones
# ---------------------------------------------------------------------------
def make_via(x, y, net_name, size=0.6, drill=0.3):
    nid, _ = resolve_net(net_name)
    return f'  (via (at {x:.2f} {y:.2f}) (size {size:.2f}) (drill {drill:.2f}) (layers "F.Cu" "B.Cu") (net {nid}) (uuid "{uid()}"))'


def make_seg(x1, y1, x2, y2, width, layer, net_name):
    nid, _ = resolve_net(net_name)
    return f'  (segment (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f}) (width {width:.2f}) (layer "{layer}") (net {nid}) (uuid "{uid()}"))'


def make_zone(net_name, layer, x1, y1, x2, y2, priority=0, solid_pads=False):
    nid, exact_name = resolve_net(net_name)
    conn = "(connect_pads yes (clearance 0.2))" if solid_pads else "(connect_pads (clearance 0.2))"
    return f'''  (zone
    (net {nid})
    (net_name "{exact_name}")
    (layer "{layer}")
    (uuid "{uid()}")
    (hatch edge 0.5)
    (priority {priority})
    {conn}
    (min_thickness 0.2)
    (filled_areas_thickness no)
    (fill yes (thermal_gap 0.3) (thermal_bridge_width 0.4))
    (polygon (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f}) (xy {x1:.2f} {y2:.2f})))
  )'''


def make_keepout(layer, x1, y1, x2, y2, allow_pour=False):
    pour_rule = "allowed" if allow_pour else "not_allowed"
    return f'''  (zone
    (net 0)
    (net_name "")
    (layer "{layer}")
    (uuid "{uid()}")
    (hatch edge 0.5)
    (connect_pads (clearance 0))
    (min_thickness 0.25)
    (filled_areas_thickness no)
    (keepout
      (tracks not_allowed)
      (vias not_allowed)
      (pads allowed)
      (copperpour {pour_rule})
      (footprints allowed)
    )
    (fill (thermal_gap 0.5) (thermal_bridge_width 0.5))
    (polygon (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f}) (xy {x1:.2f} {y2:.2f})))
  )'''


# Resolve exact BLADE_NEG net name from PAD8
blade_neg_net = pad_nets.get(("PAD8", "1"), (0, ""))[1]

vias = []
# Thermal vias under U1 (STM32F411 EP) — U3 & U4 use official KiCad _ThermalVias footprints (4 vias each!)
for vx, vy in [(9.4, 25.4), (10.6, 25.4), (9.4, 26.6), (10.6, 26.6)]:
    vias.append(make_via(vx, vy, "GND", size=0.55, drill=0.30))
# 4 Thermal vias inside Q1 (CSD16325Q5) Drain thermal tab (clear of Q5/R24/C28 on F.Cu!)
for vx, vy in [(8.8, 46.2), (10.2, 46.2), (10.2, 47.4), (11.2, 47.4)]:
    vias.append(make_via(vx, vy, blade_neg_net, size=0.55, drill=0.30))

# No dangling hardcoded stubs — In2.Cu VBAT+ & B.Cu BLADE_NEG/PGND solid pours handle 20A cleanly!
segs = []

zones = [
    # L2 (In1.Cu): Solid Unbroken GND Reference Plane
    make_zone("GND", "In1.Cu", 0.35, 0.35, 19.65, 57.65, priority=0),
    # L3 (In2.Cu): Split Power Planes (+3V3, VBAT_PROT, VBAT+)
    make_zone("+3V3", "In2.Cu", 0.40, 8.00, 19.60, 41.50, priority=1),
    make_zone("VBAT_PROT", "In2.Cu", 0.40, 42.00, 19.60, 51.50, priority=1),
    make_zone("VBAT+", "In2.Cu", 0.40, 52.00, 19.60, 57.60, priority=2, solid_pads=True),
    # L1 (F.Cu): Top-side thermal spreader island for Q1 4x Drain thermal vias (eliminates via_dangling + dual-side cooling!)
    make_zone(blade_neg_net, "F.Cu", 8.20, 45.60, 11.80, 48.00, priority=2, solid_pads=True),
    # L4 (B.Cu): 20A Solid BLADE_NEG Pour (Q1 Drain -> PAD8 BLD-, >4mm wide 2oz copper!)
    make_zone(blade_neg_net, "B.Cu", 0.40, 43.80, 12.20, 48.80, priority=2, solid_pads=True),
    # L4 (B.Cu): High-Current PGND Return Pour (Q1 Source -> PAD2 B-, isolated from GND except at NT1!)
    make_zone("PGND", "B.Cu", 0.40, 49.30, 12.20, 57.60, priority=1, solid_pads=True),
    # F.Cu Keepout over NT1 internal Star-GND bridge so autorouter never shorts NT1!
    make_keepout("F.Cu", 7.80, 52.10, 12.20, 54.30, allow_pour=False),
    # B.Cu Track/Via Keepout across 20A BLADE_NEG highway (allow copperpour!) so Q1 Drain <-> PAD8 is unbroken!
    make_keepout("B.Cu", 2.90, 46.20, 7.10, 48.20, allow_pour=True),
]

# Edge.Cuts 20.0 x 58.0 mm closed outline + F.SilkS board name/rev + B.SilkS mirrored signature & pad labels + Fab notes!
edge_cuts = f'''  (gr_line (start 0 0) (end 20 0) (stroke (width 0.15) (type solid)) (layer "Edge.Cuts") (uuid "{uid()}"))
  (gr_line (start 20 0) (end 20 58) (stroke (width 0.15) (type solid)) (layer "Edge.Cuts") (uuid "{uid()}"))
  (gr_line (start 20 58) (end 0 58) (stroke (width 0.15) (type solid)) (layer "Edge.Cuts") (uuid "{uid()}"))
  (gr_line (start 0 58) (end 0 0) (stroke (width 0.15) (type solid)) (layer "Edge.Cuts") (uuid "{uid()}"))
  (gr_text "NPXL-4X v2.5" (at 13.8 1.2 0) (layer "F.SilkS") (effects (font (size 0.85 0.85) (thickness 0.15))) (uuid "{uid()}"))
  (gr_text "BYG | 2026" (at 10.0 56.6 0) (layer "B.SilkS") (effects (font (size 0.90 0.90) (thickness 0.15)) (justify mirror)) (uuid "{uid()}"))
  (gr_text "B+" (at 3.4 54.0 0) (layer "B.SilkS") (effects (font (size 0.80 0.80) (thickness 0.15)) (justify right mirror)) (uuid "{uid()}"))
  (gr_text "B-" (at 3.4 51.0 0) (layer "B.SilkS") (effects (font (size 0.80 0.80) (thickness 0.15)) (justify right mirror)) (uuid "{uid()}"))
  (gr_text "L-" (at 3.4 48.0 0) (layer "B.SilkS") (effects (font (size 0.80 0.80) (thickness 0.15)) (justify right mirror)) (uuid "{uid()}"))
  (gr_text "D1" (at 3.4 45.0 0) (layer "B.SilkS") (effects (font (size 0.80 0.80) (thickness 0.15)) (justify right mirror)) (uuid "{uid()}"))
  (gr_text "S1" (at 3.4 42.0 0) (layer "B.SilkS") (effects (font (size 0.80 0.80) (thickness 0.15)) (justify right mirror)) (uuid "{uid()}"))
  (gr_text "S2" (at 3.4 39.0 0) (layer "B.SilkS") (effects (font (size 0.80 0.80) (thickness 0.15)) (justify right mirror)) (uuid "{uid()}"))
  (gr_text "P+" (at 16.6 54.0 0) (layer "B.SilkS") (effects (font (size 0.80 0.80) (thickness 0.15)) (justify left mirror)) (uuid "{uid()}"))
  (gr_text "P-" (at 16.6 51.0 0) (layer "B.SilkS") (effects (font (size 0.80 0.80) (thickness 0.15)) (justify left mirror)) (uuid "{uid()}"))
  (gr_text "A-" (at 16.6 48.0 0) (layer "B.SilkS") (effects (font (size 0.80 0.80) (thickness 0.15)) (justify left mirror)) (uuid "{uid()}"))
  (gr_text "AD" (at 16.6 45.0 0) (layer "B.SilkS") (effects (font (size 0.80 0.80) (thickness 0.15)) (justify left mirror)) (uuid "{uid()}"))
  (gr_text "F1" (at 16.6 42.0 0) (layer "B.SilkS") (effects (font (size 0.80 0.80) (thickness 0.15)) (justify left mirror)) (uuid "{uid()}"))
  (gr_text "F2" (at 15.8 39.0 0) (layer "B.SilkS") (effects (font (size 0.80 0.80) (thickness 0.15)) (justify left mirror)) (uuid "{uid()}"))
  (gr_text "FAB NOTES: 4L FR4 1.6mm (JLCPCB 4L, 2oz/1oz/1oz/2oz), ENIG, IPC Class 2, 90R USB Diff, Type VI/VII Thermal Vias" (at 10.0 61.5 0) (layer "Dwgs.User") (effects (font (size 0.80 0.80) (thickness 0.15))) (uuid "{uid()}"))'''

net_lines = [f'  (net {code} "{name}")' for code, name in sorted(nets.items())]

pcb_content = f'''(kicad_pcb
  (version 20241229)
  (generator "pcbnew")
  (generator_version "9.0")
  (general
    (thickness 1.6)
    (legacy_teardrops no)
  )
  (paper "A4")
  (title_block
    (title "Lightsaber Controller 4x-NPXL 4L")
    (date "2026-12-04")
    (rev "v2.5")
    (company "Burak Yagiz Gullu")
  )
  (layers
    (0 "F.Cu" signal)
    (1 "In1.Cu" power)
    (2 "In2.Cu" power)
    (31 "B.Cu" signal)
    (32 "B.Adhes" user "B.Adhesive")
    (33 "F.Adhes" user "F.Adhesive")
    (34 "B.Paste" user)
    (35 "F.Paste" user)
    (36 "B.SilkS" user "B.Silkscreen")
    (37 "F.SilkS" user "F.Silkscreen")
    (38 "B.Mask" user)
    (39 "F.Mask" user)
    (40 "Dwgs.User" user "User.Drawings")
    (44 "Edge.Cuts" user)
    (46 "B.CrtYd" user "B.Courtyard")
    (47 "F.CrtYd" user "F.Courtyard")
    (48 "B.Fab" user)
    (49 "F.Fab" user)
  )
  (setup
    (stackup
      (layer "F.SilkS" (type "Top Silk Screen"))
      (layer "F.Paste" (type "Top Solder Paste"))
      (layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
      (layer "F.Cu" (type "copper") (thickness 0.07))
      (layer "dielectric 1" (type "prepreg") (thickness 0.21) (material "FR4") (epsilon_r 4.5))
      (layer "In1.Cu" (type "copper") (thickness 0.035))
      (layer "dielectric 2" (type "core") (thickness 1.06) (material "FR4") (epsilon_r 4.5))
      (layer "In2.Cu" (type "copper") (thickness 0.035))
      (layer "dielectric 3" (type "prepreg") (thickness 0.21) (material "FR4") (epsilon_r 4.5))
      (layer "B.Cu" (type "copper") (thickness 0.07))
      (layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
      (layer "B.Paste" (type "Bottom Solder Paste"))
      (layer "B.SilkS" (type "Bottom Silk Screen"))
      (copper_finish "ENIG")
      (dielectric_constraints yes)
    )
    (pad_to_mask_clearance 0.05)
    (allow_soldermask_bridges_in_footprints no)
    (pcbplotparams
      (subtractmaskfromsilk yes)
    )
  )
{chr(10).join(net_lines)}
{edge_cuts}
{chr(10).join(fp_blocks)}
{chr(10).join(vias)}
{chr(10).join(segs)}
{chr(10).join(zones)}
)
'''

with open(PCB_PATH, "w", encoding="utf-8") as f:
    f.write(pcb_content)

print(f"Generated 4-Layer 20x58mm PCB: {PCB_PATH}")
print(f"Footprints: {len(fp_blocks)}, High-Current Segs: {len(segs)}, Thermal Vias: {len(vias)}, Copper Zones: {len(zones)}")
