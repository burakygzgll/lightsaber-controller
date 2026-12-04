"""
One-command Production Export Script for lightsaber-controller (4-Layer 20x58mm PCB).
Exports:
  1. Specctra DSN (hardware/lightsaber-controller.dsn) for Freerouting / Fastroute
  2. Gerbers (F.Cu, In1.Cu, In2.Cu, B.Cu, F/B.Paste, F/B.SilkS, F/B.Mask, Edge.Cuts) -> production/gerbers/
  3. Excellon Drill + Map -> production/gerbers/
  4. JLCPCB / Turkish SMT Pick-and-Place CPL -> production/lightsaber-controller_CPL.csv
  5. 3D STEP Mechanical Model -> docs/lightsaber-controller.step (for Phase 4 3D Hilt/Chassis CAD!)
  6. Production ZIP Archive -> production/lightsaber-controller_gerbers.zip
"""
import os
import subprocess
import zipfile
try:
    import wx
    wx.DisableAsserts()
except Exception:
    pass
import pcbnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HW_DIR = os.path.join(ROOT, "hardware")
PROD_DIR = os.path.join(ROOT, "production")
GERBER_DIR = os.path.join(PROD_DIR, "gerbers")
DOCS_DIR = os.path.join(ROOT, "docs")
PCB_PATH = os.path.join(HW_DIR, "lightsaber-controller.kicad_pcb")
KICAD_CLI = r"C:\Program Files\KiCad\9.0\bin\kicad-cli.exe"

os.makedirs(GERBER_DIR, exist_ok=True)
os.makedirs(DOCS_DIR, exist_ok=True)

# 1. Refill 4-layer zones & export Specctra DSN via pcbnew
board = pcbnew.LoadBoard(PCB_PATH)
filler = pcbnew.ZONE_FILLER(board)
filler.Fill(board.Zones())
board.Save(PCB_PATH)

dsn_path = os.path.join(HW_DIR, "lightsaber-controller.dsn")
pcbnew.ExportSpecctraDSN(board, dsn_path)
print(f"[OK] Exported Specctra DSN: {dsn_path}")

# 2. Export Gerbers (4-Layer) via kicad-cli
subprocess.run([
    KICAD_CLI, "pcb", "export", "gerbers",
    "--layers", "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts",
    "--use-drill-file-origin",
    "--output", GERBER_DIR + os.sep,
    PCB_PATH,
], check=True)
print(f"[OK] Exported 4-Layer Gerbers -> {GERBER_DIR}")

# 3. Export Excellon Drill files
subprocess.run([
    KICAD_CLI, "pcb", "export", "drill",
    "--format", "excellon",
    "--drill-origin", "plot",
    "--excellon-units", "mm",
    "--generate-map",
    "--output", GERBER_DIR + os.sep,
    PCB_PATH,
], check=True)
print(f"[OK] Exported Excellon Drill -> {GERBER_DIR}")

# 4. Export Pick-and-Place CPL (CSV, mm)
cpl_path = os.path.join(PROD_DIR, "lightsaber-controller_CPL.csv")
subprocess.run([
    KICAD_CLI, "pcb", "export", "pos",
    "--format", "csv",
    "--units", "mm",
    "--side", "both",
    "--output", cpl_path,
    PCB_PATH,
], check=True)
print(f"[OK] Exported Pick-and-Place CPL -> {cpl_path}")

# 5. Export 3D STEP model for Phase 4 Hilt & Chassis CAD!
step_path = os.path.join(DOCS_DIR, "lightsaber-controller.step")
subprocess.run([
    KICAD_CLI, "pcb", "export", "step",
    "--subst-models",
    "--output", step_path,
    PCB_PATH,
], check=True)
print(f"[OK] Exported 3D STEP model -> {step_path}")

# 6. Zip Gerbers + Drill for JLCPCB / Turkish Fab upload
zip_path = os.path.join(PROD_DIR, "lightsaber-controller_gerbers.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
    for fn in sorted(os.listdir(GERBER_DIR)):
        zf.write(os.path.join(GERBER_DIR, fn), arcname=fn)
print(f"[OK] Packaged Gerber ZIP -> {zip_path}")
