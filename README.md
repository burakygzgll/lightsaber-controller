<div align="center">

# Lightsaber Controller (`NPXL-4X v2.5`)

**4-Layer 20 × 58 mm STM32F411 Quad-Strip (4× NeoPixel) Lightsaber Soundboard — 20 A Peak, SmoothSwing IMU, Class-D I2S Audio, and Side-Edge USB-C In-Hilt Charging.**

[English](README.md) · [Türkçe](README.tr.md)

[![License](https://img.shields.io/badge/License-CERN--OHL--P--2.0%20%2F%20MIT-blue?style=flat-square)](LICENSE)
[![KiCad](https://img.shields.io/badge/KiCad-9.0-314CB0?style=flat-square&logo=kicad&logoColor=white)](hardware/lightsaber-controller.kicad_pro)
[![MCU](https://img.shields.io/badge/MCU-STM32F411CEU6-03234B?style=flat-square&logo=stmicroelectronics&logoColor=white)](DESIGN_SPEC.md)
[![ERC/DRC](https://img.shields.io/badge/ERC%20%2F%20DRC-0%20Errors%20%7C%200%20Parity-brightgreen?style=flat-square)](hardware/erc_report.txt)
[![LTspice](https://img.shields.io/badge/LTspice-24%20Verified-0067B9?style=flat-square)](sim/PHASE2_SIM_REPORT.md)

<br />

| Top 3D Render (`F.Cu`) | Bottom 3D Render (`B.Cu`) |
| :---: | :---: |
| <img src="docs/assets/pcb-3d-top.png" alt="PCB 3D Top" width="420" /> | <img src="docs/assets/pcb-3d-bottom.png" alt="PCB 3D Bottom" width="420" /> |

</div>

---

<details>
<summary><b>Table of Contents</b></summary>

- [Overview](#overview)
- [Key Specifications](#key-specifications)
- [System Architecture](#system-architecture)
- [Hardware Design](#hardware-design)
  - [Schematic](#schematic)
  - [PCB Layout & 3D Renders](#pcb-layout--3d-renders)
  - [Stackup & Fabrication Specs](#stackup--fabrication-specs)
  - [Bill of Materials (BOM)](#bill-of-materials-bom)
- [Simulation & Analysis](#simulation--analysis)
  - [Simulation Setup](#simulation-setup)
  - [Key Simulation Results](#key-simulation-results)
  - [Target vs. Simulated](#target-vs-simulated)
- [Firmware & Pinout](#firmware--pinout)
  - [Pin Mapping](#pin-mapping)
- [Repository Structure](#repository-structure)
- [Getting Started / Reproduction](#getting-started--reproduction)
- [Roadmap](#roadmap)
- [License](#license)
- [Contact](#contact)

</details>

---

## Overview

`lightsaber-controller` (`NPXL-4X v2.5`) is an open-hardware soundboard engineered for **360° Quad-Strip (4× NeoPixel)** blades (`520–576` WS2812B/SK6812 LEDs, **15–22 A peak**) powered by a single high-drain **1S 21700 Li-Ion** cell (`≥ 35–45 A CDR`).

- **Low-Loss 20 A Blade Switching:** Uses a single **TI `CSD16325Q5`** (`2.1 mΩ` typ at `3.0 V` gate drive), reducing worst-case 22.4 A clash dissipation from `7.10 W` (dual `SIR472ADP`) down to **`1.47 W`**.
- **In-Hilt Side-Edge Charging & DFU:** Pure-SMT **`GCT USB4110-GF-A`** mounted flush on the left edge (`X = 0`) allows USB-C charging and DFU firmware updates without disassembling the chassis, while keeping `B.Cu` completely clear for top-edge `microSD` insertion.
- **Audio & Motion Subsystem:** `MAX98357AETE+T` I2S Class-D mono amplifier (`3.2 W` @ `4 Ω`, direct `VBAT_PROT`, no external 1.8 V rail or I2C init) paired with ST's `LSM6DSV16XTR` 6-axis IMU (`±16g` / `±4000 dps`) for low-latency SmoothSwing.
- **Verified Hardware Release:** Passes KiCad 9 ERC (`0 Errors, 0 Warnings`) and PCB DRC (`0 Errors, 0 Unconnected, 0 Schematic Parity`).

## Key Specifications

| Parameter | Target | Achieved / Simulated | Notes |
| :--- | :--- | :--- | :--- |
| **Board Outline** | Fit `Ø28–30 mm` hilt chassis | `20.0 × 58.0 × 1.6 mm` | Proffieboard-style 12 edge pads |
| **Blade Peak Current** | `≥ 20 A` (4× NeoPixel clash) | `22.4 A` clash verified | Single `CSD16325Q5` (`2.1 mΩ` typ) |
| **MOSFET Clash Dissipation** | `< 2.5 W` | `1.47 W` peak (`0.39 W` hum) | LTspice transient @ `VBAT = 3.8 V` |
| **3.3 V Rail under 20 A Sag** | `> 2.7 V` (no MCU brownout) | `2.86 V` min @ `VBAT = 3.4 V` | `TLV75733PDBVR` + `2× 47 µF` holdup |
| **Reverse Polarity Fault** | `< 0.3 V` on logic/audio rail | `0.000 V` (`I_leak ≈ 1.4 pA`) | `Q5 AO3401A` P-MOSFET protection |
| **Audio Output** | `≥ 3 W` into `4 Ω` | `3.2 W` Class-D I2S mono | `MAX98357AETE+T` (12 dB gain) |
| **USB-C Charging** | `≥ 1.5 A` in-hilt | `1.5 A` + `10 kΩ` NTC | `BQ24075RGTR` + side-edge `USB4110-GF-A` |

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

## Hardware Design

### Schematic

<p align="center">
  <img src="docs/assets/schematic-main.png" alt="Rev 2.5 A2 Schematic" width="900" />
</p>

> Full high-resolution vector schematic: [`docs/lightsaber-controller-schematic.pdf`](docs/lightsaber-controller-schematic.pdf) · [`docs/assets/schematic-main.svg`](docs/assets/schematic-main.svg)

### PCB Layout & 3D Renders

| Top 3D Render (`F.Cu`) | Bottom 3D Render (`B.Cu`) |
| :---: | :---: |
| <img src="docs/assets/pcb-3d-top.png" alt="PCB 3D Top" width="420" /> | <img src="docs/assets/pcb-3d-bottom.png" alt="PCB 3D Bottom" width="420" /> |

| Top Copper & Silkscreen (2D `F.Cu`) | Bottom Copper & Silkscreen (2D `B.Cu`) |
| :---: | :---: |
| <img src="docs/assets/pcb-2d-top.png" alt="PCB 2D Top" width="420" /> | <img src="docs/assets/pcb-2d-bottom.png" alt="PCB 2D Bottom" width="420" /> |

### Stackup & Fabrication Specs

| Property | Value |
| :--- | :--- |
| **EDA Tool** | KiCad 9.0 |
| **Layer Count & Copper** | 4-Layer (`F.Cu` **2 oz** / `In1.Cu` **1 oz solid GND** / `In2.Cu` **1 oz split +3V3, VBAT_PROT, VBAT+** / `B.Cu` **2 oz signal + 20 A pours**) |
| **Substrate & Thickness** | FR-4, `1.6 mm`, `ENIG` surface finish |
| **Min Trace / Space / Via** | `0.12 mm` / `0.11 mm` / `0.50 mm` pad, `0.25 mm` drill (IPC Class 2, JLCPCB 4-Layer compatible) |
| **Assembly Aids** | 3+3 global ENIG fiducials (`FID1–6`), 58% segmented paste on `Q1` thermal pad |
| **Fabrication Files** | [`production/lightsaber-controller_gerbers.zip`](production/lightsaber-controller_gerbers.zip) · [`production/lightsaber-controller_CPL.csv`](production/lightsaber-controller_CPL.csv) · [`docs/lightsaber-controller.step`](docs/lightsaber-controller.step) |

### Bill of Materials (BOM)

Key active components (complete line-by-line BOM with Turkey supplier pricing in [`BOM.csv`](BOM.csv) and [`BOM.md`](BOM.md)):

| Designator | Part Number | Description | Package | Qty |
| :--- | :--- | :--- | :--- | :---: |
| `U1` | `STM32F411CEU6` | 100 MHz ARM Cortex-M4F MCU (512 KB Flash, 128 KB RAM) | UFQFPN-48 (7×7) | 1 |
| `U2` | `LSM6DSV16XTR` | 6-Axis SmoothSwing & Clash IMU (`±16g` / `±4000 dps`) | LGA-14L (2.5×3) | 1 |
| `U3` | `MAX98357AETE+T` | 3.2 W Class-D I2S Mono Audio Amplifier | TQFN-16 (3×3) | 1 |
| `U4` | `BQ24075RGTR` | 1.5 A 1S Li-Ion USB-C Charger + NTC | VQFN-16 (3×3) | 1 |
| `U5` | `TLV75733PDBVR` | 3.3 V 1 A Low-Dropout Regulator | SOT-23-5 | 1 |
| `U6` | `SN74LVC1T45DBVR` | 3.3 V → VBAT NeoPixel Data Level Shifter | SOT-23-6 | 1 |
| `Q1` | `CSD16325Q5` | 25 V, 33 A Ta, `2.1 mΩ` Blade Low-Side N-MOSFET | VSON-CLIP-8 (5×6) | 1 |
| `Q3` | `AO3400A` | Optional Aux / Crystal Chamber LED N-MOSFET | SOT-23 | 1 |
| `Q4, Q5` | `AO3401A` | `Q4`: microSD Sleep Cutoff · `Q5`: Reverse Polarity Protection | SOT-23 | 2 |
| `J1` | `USB4110-GF-A` | Side-Edge Pure-SMT USB-C 2.0 Receptacle | SMD 16-pin | 1 |
| `J2` | `MEM2052-00-195-00-A` | Push-Push microSD Card Socket | SMD | 1 |
| `Y1` | `Q 25,0-JXS11-12-10/10-FU-LF` | 25 MHz ±10 ppm 12 pF HSE Crystal | SMD 2016 | 1 |
| `D1` | `USBLC6-2SC6` | USB 2.0 ESD Protection Array | SOT-23-6 | 1 |
| `D2–D4` | `PESD5V0S1BAF` | Blade Data + Main/Aux Button ESD TVS Diode | SOD-323 | 3 |
| `RT1` | `NCP18XH103F03RB` | 10 kΩ NTC Battery Temperature Sensor | 0603 | 1 |

## Simulation & Analysis

### Simulation Setup

- **Simulator:** LTspice 24
- **Conditions:** 1S 21700 cell (`3.8 V` nominal & `3.4 V` low-battery sag, `20 mΩ` ESR), `12 A` steady hum → `20–22.4 A` clash step transient (`12 ms`), and `-4.2 V` reverse battery insertion fault (`2 ms`).
- **Workspace Files:** [`sim/blade_power_v2_csd16325.cir`](sim/blade_power_v2_csd16325.cir) · [`sim/reverse_polarity_test.cir`](sim/reverse_polarity_test.cir) · [`sim/PHASE2_SIM_REPORT.md`](sim/PHASE2_SIM_REPORT.md)

### Key Simulation Results

| 20 A Quad-Strip Clash Transient (`CSD16325Q5`) | Reverse Polarity Protection (`-4.2 V` Fault) |
| :---: | :---: |
| <img src="docs/assets/sim-transient-clash.png" alt="LTspice 20A Clash Transient" width="420" /> | <img src="docs/assets/sim-reverse-polarity.png" alt="LTspice Reverse Polarity Protection" width="420" /> |

### Target vs. Simulated

| Metric | Target | Simulated | Status |
| :--- | :---: | :---: | :---: |
| **MOSFET Clash Power (`CSD16325Q5`, `3.8 V`)** | `< 2.5 W` | `1.47 W` peak (`0.39 W` hum) | **Pass** |
| **3.3 V Rail at `VBAT = 3.8 V` (20 A Clash)** | `> 3.0 V` | `3.29 V` | **Pass** |
| **3.3 V Rail at `VBAT = 3.4 V` (Low-Batt Sag)** | `> 2.7 V` (no brownout) | `2.86 V` min | **Pass** |
| **Reverse Polarity (`-4.2 V` Insertion)** | `VBAT_PROT < 0.3 V` | `0.000 V`, `I_leak ≈ 1.4 pA` | **Pass** |

## Firmware & Pinout

### Pin Mapping

| MCU Pin / Pad | Signal | Direction | Connected To |
| :--- | :--- | :---: | :--- |
| `PA5 / PA6 / PA7 / PA4 / PB0` | `SPI1` + `IMU_INT1` | Bidir | `U2` (`LSM6DSV16XTR` 6-Axis IMU) |
| `PB13 / PB14 / PB15 / PB12` | `SPI2` (`microSD`) | Bidir | `J2` (`MEM2052` microSD, `PB10` = `Q4` power cutoff) |
| `PB3 / PA15 / PB5` | `I2S3` (`BCLK / LRCLK / DIN`) | Output | `U3` (`MAX98357AETE+T` Class-D Amp) |
| `PA8` | `BLADE_DATA_3V3` (TIM1+DMA) | Output | `U6` (`SN74LVC1T45`) → `220 Ω` → `PAD7` (`D1`) |
| `PB1` / `PB2` | `BLADE_PWR_EN` / `AUX_PWR_EN` | Output | `Q1` (`CSD16325Q5` 20 A) / `Q3` (`AO3400A` Aux) |
| `PA11 / PA12` | `USB_DM / USB_DP` | Bidir | `D1` (`USBLC6-2SC6`) → `J1` (`USB4110-GF-A` DFU) |
| `PA1 / PA2` | `BTN_MAIN / BTN_AUX` | Input | `PAD3` (`S1`) / `PAD4` (`S2`) + `PESD5V0S1BAF` ESD |
| `PA3` | `VBAT_SENSE` (ADC) | Input | `100k / 100k` battery voltage divider |
| `PB6 / PB7` · `PA9 / PA10` | `I2C1 (OLED)` · `USART1 (BLE)` | Bidir | `J_OLED` (4-pin SMD) · `J_BLE` (4-pin SMD) |
| `PAD1–PAD12` | `B+, B-, S1, S2, P+, P-, D1, L-, A-, AD, F1, F2` | Power / IO | 12 uniform `2.2 × 2.2 mm` Ø1.2 mm edge solder pads |

## Repository Structure

```text
lightsaber-controller/
├── README.md                                   # English documentation (primary)
├── README.tr.md                                # Turkish documentation (1:1 mirror)
├── LICENSE                                     # Dual license (CERN-OHL-P v2 + MIT)
├── DESIGN_SPEC.md                              # System architecture & electrical specs
├── BOM.md / BOM.csv                            # Complete BOM & Turkey supplier pricing
├── docs/
│   ├── assets/                                 # Schematic PNG/SVG, 3D/2D PCB renders, LTspice plots
│   ├── lightsaber-controller-schematic.pdf     # Vector A2 schematic PDF
│   └── lightsaber-controller.step              # 3D mechanical STEP model for hilt CAD
├── hardware/
│   ├── lightsaber-controller.kicad_pro/sch/pcb # KiCad 9 project, schematic & 4L PCB
│   ├── LS.kicad_sym & LS_Footprints.pretty/    # Project symbol & footprint libraries
│   ├── erc_report.txt                          # KiCad 9 ERC report (0 Errors, 0 Warnings)
│   └── Lightsaber_Controller_Schematic_Review_Report.md
├── production/
│   ├── lightsaber-controller_gerbers.zip       # Ready-to-order 4L Gerbers + Excellon Drill
│   ├── lightsaber-controller_CPL.csv           # SMT Pick-and-Place coordinates (mm)
│   └── gerbers/                                # Individual Gerber & drill layers
└── sim/
    ├── blade_power_v2_csd16325.cir             # 20 A clash & thermal LTspice deck
    ├── reverse_polarity_test.cir               # -4.2 V reverse polarity fault deck
    └── PHASE2_SIM_REPORT.md                    # Simulation report & design changes
```

## Getting Started / Reproduction

- **Prerequisites:** `KiCad 9.0.x`, `LTspice 24`
- **Open Hardware Project:** Open `hardware/lightsaber-controller.kicad_pro` in KiCad 9.0 to inspect the A2 schematic and 4-layer PCB.
- **Order Fabricated Boards:** Upload [`production/lightsaber-controller_gerbers.zip`](production/lightsaber-controller_gerbers.zip) (4-Layer, `1.6 mm`, `2 oz` outer / `1 oz` inner, `ENIG`) and [`production/lightsaber-controller_CPL.csv`](production/lightsaber-controller_CPL.csv) + [`BOM.csv`](BOM.csv) to JLCPCB or your preferred PCB fab.
- **Run Power & Fault Simulations:** Open `sim/blade_power_v2_csd16325.cir` or `sim/reverse_polarity_test.cir` in LTspice 24 and run transient analysis (`.tran`).

## Roadmap

- [x] **Phase 1:** System Architecture, 4× NeoPixel Power Budget & Turkey-Sourced BOM
- [x] **Phase 2:** LTspice 20 A Clash, Thermal & Reverse-Polarity Verification (`CSD16325Q5` upgrade)
- [x] **Phase 3A:** KiCad 9 A2 Schematic & Independent Schemalyzer Audit (`0 ERC`)
- [x] **Phase 3B:** 4-Layer `20 × 58 mm` PCB Layout, Side-Edge SMT USB-C, Freerouting (`0 DRC / 0 Parity`) & Production CAM Pack
- [ ] **Phase 4:** 3D Printable Hilt & Removable Internal Chassis CAD (using `docs/lightsaber-controller.step`)
- [ ] **Phase 5:** STM32F411 Firmware (TIM+DMA NeoPixel, SmoothSwing IMU DSP, I2S WAV Mixing, USB-DFU)

## License

Dual-licensed: Hardware design files (`hardware/`, `production/`, `docs/`) are distributed under the **CERN-OHL-P v2** License; scripts and future firmware are distributed under the **MIT** License. See [LICENSE](LICENSE) for details.

## Contact

**Burak Yağız Güllü** — [LinkedIn](https://www.linkedin.com/in/gulluburakyagiz/) · [GitHub](https://github.com/burakygzgll) · `gulluburakyagiz@gmail.com`
