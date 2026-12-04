<div align="center">

# Lightsaber Controller (`NPXL-4X v2.5`)

**4-Layer 20 × 58 mm STM32F411 Quad-Strip (4× NeoPixel) Lightsaber Soundboard — 20 A Peak, SmoothSwing IMU, Class-D I2S Audio, and Side-Edge USB-C In-Hilt Charging**

[![KiCad 9](https://img.shields.io/badge/KiCad-9.0-314CB0?logo=kicad&logoColor=white)](hardware/lightsaber-controller.kicad_pro)
[![MCU](https://img.shields.io/badge/MCU-STM32F411CEU6-03234B?logo=stmicroelectronics&logoColor=white)](DESIGN_SPEC.md)
[![Layers](https://img.shields.io/badge/PCB-4--Layer%202oz%20ENIG-2E7D32)](production/lightsaber-controller_gerbers.zip)
[![ERC/DRC](https://img.shields.io/badge/ERC%20%2F%20DRC-0%20Errors%20%7C%200%20Parity-brightgreen)](hardware/erc_report.txt)
[![LTspice](https://img.shields.io/badge/LTspice-Verified%2020A%20Clash-orange)](sim/PHASE2_SIM_REPORT.md)
[![License](https://img.shields.io/badge/License-CERN--OHL--P--2.0%20%2F%20MIT-blue)](LICENSE)

[English](README.md) · [Türkçe](README.tr.md)

<br>

| Top View (`F.Cu` — Side-Edge SMT USB-C, 45° STM32F411, MAX98357A) | Bottom View (`B.Cu` — Top-Edge microSD, CSD16325Q5 20 A Pour, SWD/OLED/BLE) |
| :---: | :---: |
| ![PCB 3D Top](docs/images/pcb_3d_top.png) | ![PCB 3D Bottom](docs/images/pcb_3d_bottom.png) |

</div>

---

<details>
<summary><strong>Table of Contents</strong></summary>

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Hardware Specifications & 4-Layer Stackup](#hardware-specifications--4-layer-stackup)
- [LTspice Power & Thermal Verification](#ltspice-power--thermal-verification)
- [Schematic & PCB Design Highlights](#schematic--pcb-design-highlights)
- [Key Bill of Materials (BOM)](#key-bill-of-materials-bom)
- [Repository Structure](#repository-structure)
- [Project Roadmap](#project-roadmap)
- [Author & Contact](#author--contact)

</details>

---

## Overview

`lightsaber-controller` (`NPXL-4X v2.5`) is an open hardware soundboard engineered from the ground up for **360° Quad-Strip (4× NeoPixel)** blades (`520–576` WS2812B/SK6812 LEDs, **15–22 A peak**) powered by a single high-drain **1S 21700 Li-Ion** cell (`≥ 35–45 A CDR`).

Key engineering decisions driven by simulation and pre-fabrication verification:
- **Ultra-Low-Loss 20 A Blade Switching:** Upgraded from dual `SIR472ADP` to a single **TI `CSD16325Q5`** (`2.1 mΩ` typ at `3.0 V` gate drive), cutting worst-case 22.4 A clash dissipation from `7.10 W` down to **`1.47 W`**.
- **In-Hilt Side-Edge Charging & DFU:** Pure-SMT **`GCT USB4110-GF-A`** mounted flush on the left edge (`X = 0`) enables charging and USB-DFU firmware updates through a small hilt slot without disassembling the chassis, while keeping the bottom layer completely clear for top-edge `microSD` insertion.
- **Proffieboard-Inspired Ergonomics:** Compact `20.0 × 58.0 mm` outline, 45°-rotated `STM32F411CEU6`, onboard `BOOT0`/`RESET` DFU switches, 12 uniform plated through-hole edge solder pads (`2.2 × 2.2 mm`, Ø1.2 mm drill, `3.0 mm` pitch), and optional `I2C OLED` + `UART BLE` SMD expansion headers.
- **Zero-Compromise Audio & Motion:** `MAX98357AETE+T` I2S Class-D mono amplifier (`3.2 W` @ `4 Ω`, direct `VBAT_PROT`, no external 1.8 V rail or I2C init required) paired with ST's `LSM6DSV16XTR` 6-axis IMU (`±16g` / `±4000 dps`) for low-latency SmoothSwing.

---

## System Architecture

```mermaid
flowchart LR
    BATT["1S 21700 Li-Ion<br/>3.0–4.2V (≥35A CDR)"] -->|"VBAT+ (20A)"| BLADE["4× NeoPixel Blade<br/>520–576 LEDs"]
    BATT -->|"VBAT+"| Q5["Q5: AO3401A<br/>Reverse Polarity Prot."]
    Q5 -->|"VBAT_PROT"| LDO["U5: TLV75733PDBVR<br/>3.3V 1A LDO"]
    Q5 -->|"VBAT_PROT"| AMP["U3: MAX98357AETE+T<br/>3.2W Class-D I2S Amp"]
    Q5 -->|"VBAT_PROT"| LVL["U6: SN74LVC1T45DBVR<br/>3.3V → VBAT Level Shift"]

    USBC["J1: USB4110-GF-A<br/>Side-Edge Pure-SMT"] --> ESD["D1: USBLC6-2SC6"]
    ESD -->|"VBUS 5V"| CHG["U4: BQ24075RGTR<br/>1.5A Charger + NTC"]
    CHG -->|"BAT"| Q5
    ESD -->|"USB D+/D-"| MCU

    LDO -->|"+3V3"| MCU["U1: STM32F411CEU6<br/>100MHz Cortex-M4F"]
    LDO -->|"Q4 AO3401A Cutoff"| SD["J2: MEM2052<br/>microSD (SPI2)"]
    MCU <-->|"SPI1 + INT1"| IMU["U2: LSM6DSV16XTR<br/>6-Axis SmoothSwing IMU"]
    MCU <-->|"SPI2"| SD
    MCU -->|"I2S3"| AMP --> SPK["28mm 4Ω 3W Speaker"]
    MCU -->|"PA8 PWM/DMA"| LVL -->|"220Ω + PESD5V0"| BLADE
    MCU -->|"PB1 Gate"| Q1["Q1: TI CSD16325Q5<br/>2.1mΩ 33A Low-Side FET"]
    BLADE -->|"BLADE_NEG (20A)"| Q1 -->|"PGND → NT1 Star-GND"| BATT
```

---

## Hardware Specifications & 4-Layer Stackup

| Parameter | Specification |
| :--- | :--- |
| **Board Dimensions** | `20.0 × 58.0 mm`, `1.6 mm` FR-4 (fits standard `Ø28–30 mm` lightsaber chassis) |
| **Layer Stackup** | 4-Layer (`F.Cu` **2 oz** / `In1.Cu` **1 oz solid GND** / `In2.Cu` **1 oz split +3V3, VBAT_PROT, VBAT+** / `B.Cu` **2 oz signal + 20 A BLADE_NEG & PGND pours**) |
| **Surface Finish & DFM** | `ENIG`, JLCPCB 4-Layer compatible (`0.12 mm` min track, `0.11 mm` clearance, `0.50/0.25 mm` IPC Class 2 vias, 3+3 global fiducials) |
| **MCU & Clock** | `STM32F411CEU6` (48-UFQFPN, 100 MHz, 512 KB Flash, 128 KB RAM) + `25 MHz ±10 ppm` HSE crystal (`15 pF` C0G load caps) |
| **Motion & Audio** | `LSM6DSV16XTR` (SPI1) + `MAX98357AETE+T` (I2S3, 12 dB gain) + `MEM2052-00-195-00-A` microSD (SPI2, `Q4` deep-sleep power cutoff) |
| **Power & Protection** | `BQ24075RGTR` (1.5 A USB-C charger + `10 kΩ` NTC), `Q5 AO3401A` reverse-polarity protection, `USBLC6-2SC6` USB ESD, 3× `PESD5V0S1BAF` (Blade Data + Main/Aux buttons) |
| **Edge Solder Pads** | 12 uniform Proffieboard-style plated through-hole pads (`2.2 × 2.2 mm`, Ø1.2 mm drill, `3.0 mm` pitch) + 5-pin `SWD` (`+3V3, SWDIO, SWCLK, GND, NRST`), 4-pin `OLED (I2C1)`, 4-pin `BLE (USART1)` |
| **Verification Status** | KiCad 9 ERC: **`0 Errors, 0 Warnings`** · KiCad 9 DRC: **`0 Errors, 0 Unconnected, 0 Schematic Parity`** |

---

## LTspice Power & Thermal Verification

All high-current power paths and fault conditions were simulated in **LTspice** prior to layout ([sim/PHASE2_SIM_REPORT.md](sim/PHASE2_SIM_REPORT.md)):

| Test Case | Target | Simulated Result | Status |
| :--- | :--- | :--- | :---: |
| **20 A Clash Transient (`CSD16325Q5`, `VBAT=3.8 V`)** | MOSFET dissipation `< 2.5 W`, `3.3 V` rail `> 3.0 V` | **`1.47 W` peak** (`0.39 W` hum), `3.3 V` stable at **`3.29 V`** | **PASS** |
| **Low-Battery Sag (`VBAT=3.4 V`, 20 A peak)** | No MCU brownout (`> 2.7 V`) | `3.3 V` min = **`2.86 V`** (`47 µF` holdup caps) | **PASS** |
| **Reverse Polarity (`-4.2 V` battery insertion)** | Logic/Audio rail protected (`< 0.3 V`) | `VBAT_PROT` = **`0.000 V`**, `I_leak ≈ 1.4 pA` | **PASS** |

| 20 A Quad-Strip Clash Transient (`CSD16325Q5`) | Reverse Polarity Protection (`-4.2 V` Fault) |
| :---: | :---: |
| ![LTspice 20A Clash](docs/images/ltspice_rev2_csd16325_20a_clash.png) | ![LTspice Reverse Polarity](docs/images/ltspice_reverse_polarity_protection.png) |

---

## Schematic & PCB Design Highlights

- **Full A2 Schematic:** [docs/lightsaber-controller-schematic.pdf](docs/lightsaber-controller-schematic.pdf) · [SVG Preview](docs/images/lightsaber-controller.svg)
- **Production Package:** [4-Layer Gerber + Drill ZIP](production/lightsaber-controller_gerbers.zip) · [SMT Pick-and-Place CPL](production/lightsaber-controller_CPL.csv) · [3D STEP Model](docs/lightsaber-controller.step)

<div align="center">
<img src="docs/images/lightsaber-controller.svg" alt="Rev 2.5 A2 Schematic" width="100%" style="background-color:#ffffff;"/>
</div>

---

## Key Bill of Materials (BOM)

Complete line-by-line BOM with live Turkey supplier pricing is in [BOM.csv](BOM.csv) and [BOM.md](BOM.md).

| Ref | Part / MPN | Package | Function |
| :--- | :--- | :--- | :--- |
| `U1` | `STM32F411CEU6` | 48-UFQFPN (7×7) | Main MCU (100 MHz M4F, 512 KB Flash) |
| `U2` | `LSM6DSV16XTR` | LGA-14L (2.5×3) | 6-Axis SmoothSwing & Clash IMU |
| `U3` | `MAX98357AETE+T` | 16-TQFN (3×3) | 3.2 W Class-D I2S Mono Audio Amp |
| `U4` | `BQ24075RGTR` | 16-VQFN (3×3) | 1.5 A 1S Li-Ion Charger + NTC |
| `U5` | `TLV75733PDBVR` | SOT-23-5 | 3.3 V 1 A Low-Dropout Regulator |
| `U6` | `SN74LVC1T45DBVR` | SOT-23-6 | 3.3 V → VBAT NeoPixel Data Level Shifter |
| `Q1` | `CSD16325Q5` | 8-VSON-CLIP (5×6) | 25 V, 33 A Ta, `2.1 mΩ` Blade Low-Side MOSFET |
| `Q3` | `AO3400A` | SOT-23 | Optional Aux / Crystal Chamber LED MOSFET |
| `Q4, Q5` | `AO3401A` (×2) | SOT-23 | `Q4`: microSD Sleep Cutoff · `Q5`: Reverse Polarity Protection |
| `J1` | `USB4110-GF-A` | Pure-SMT 16-pin | Side-Edge USB-C 2.0 Receptacle (In-Hilt Charging & DFU) |
| `J2` | `MEM2052-00-195-00-A` | SMD microSD | WAV Sound Font & Config Storage |
| `Y1` | `Q 25,0-JXS11-12-10/10-FU-LF` | 2016 4-SMD | 25 MHz ±10 ppm 12 pF HSE Crystal |
| `D1` | `USBLC6-2SC6` | SOT-23-6 | USB 2.0 ESD Protection |
| `D2–D4` | `PESD5V0S1BAF` (×3) | SOD-323 | Blade Data + Main/Aux Button ESD TVS |
| `RT1` | `NCP18XH103F03RB` | 0603 | 10 kΩ NTC Battery Temperature Sensor |

---

## Repository Structure

```text
lightsaber-controller/
├── README.md                                  # English documentation (primary)
├── README.tr.md                               # Turkish documentation (1:1 mirror)
├── DESIGN_SPEC.md                             # System architecture & electrical specs
├── BOM.md / BOM.csv                           # Complete BOM & cost breakdown
├── docs/
│   ├── lightsaber-controller-schematic.pdf    # Vector A2 schematic PDF
│   ├── lightsaber-controller.step             # 3D mechanical STEP model for hilt CAD
│   └── images/                                # 3D PCB renders, schematic SVG, LTspice plots
├── hardware/
│   ├── lightsaber-controller.kicad_pro/sch/pcb # KiCad 9 project, schematic & 4L PCB
│   ├── LS.kicad_sym & LS_Footprints.pretty/   # Project symbol & footprint libraries
│   ├── generate_*.py & export_production.py   # Reproducible generation & CAM export scripts
│   └── Lightsaber_Controller_Schematic_Review_Report.md
├── production/
│   ├── lightsaber-controller_gerbers.zip      # Ready-to-order 4L Gerbers + Excellon Drill
│   ├── lightsaber-controller_CPL.csv          # SMT Pick-and-Place coordinates (mm)
│   └── gerbers/                               # Individual Gerber & drill layers
├── sim/
│   ├── blade_power_v2_csd16325.cir            # 20 A clash & thermal LTspice deck
│   ├── reverse_polarity_test.cir              # -4.2 V reverse polarity fault deck
│   └── PHASE2_SIM_REPORT.md                   # Simulation report & design changes
├── mechanical/                                # Phase 4: 3D Hilt & Removable Chassis CAD (WIP)
└── firmware/                                  # Phase 5: STM32F411 SmoothSwing + DMA Firmware (WIP)
```

---

## Project Roadmap

- [x] **Phase 1:** System Architecture, 4× NeoPixel Power Budget & Turkey-Sourced BOM
- [x] **Phase 2:** LTspice 20 A Clash, Thermal & Reverse-Polarity Verification (`CSD16325Q5` upgrade)
- [x] **Phase 3A:** KiCad 9 A2 Schematic & Independent Schemalyzer Audit (`0 ERC`)
- [x] **Phase 3B:** 4-Layer `20 × 58 mm` PCB Layout, Side-Edge SMT USB-C, Freerouting (`0 DRC / 0 Parity`) & Production CAM Pack
- [ ] **Phase 4:** 3D Printable Hilt & Removable Internal Chassis CAD (using `docs/lightsaber-controller.step`)
- [ ] **Phase 5:** STM32F411 Firmware (TIM+DMA NeoPixel, SmoothSwing IMU DSP, I2S WAV Mixing, USB-DFU)

---

## Author & Contact

**Burak Yağız Güllü**
- GitHub: [@burakygzgll](https://github.com/burakygzgll)
- LinkedIn: [linkedin.com/in/gulluburakyagiz](https://www.linkedin.com/in/gulluburakyagiz/)
- Email: `gulluburakyagiz@gmail.com`
