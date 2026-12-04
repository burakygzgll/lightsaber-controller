<div align="center">

# Lightsaber Controller (`NPXL-4X v2.5`)

**4 Katmanlı 20 × 58 mm STM32F411 4× NeoPixel Işın Kılıcı Ses & Kontrol Kartı — 20 A Pik, SmoothSwing IMU, Class-D I2S Ses ve Kabza İçi Yandan USB-C Şarj**

[![KiCad 9](https://img.shields.io/badge/KiCad-9.0-314CB0?logo=kicad&logoColor=white)](hardware/lightsaber-controller.kicad_pro)
[![MCU](https://img.shields.io/badge/MCU-STM32F411CEU6-03234B?logo=stmicroelectronics&logoColor=white)](DESIGN_SPEC.md)
[![Layers](https://img.shields.io/badge/PCB-4--Katman%202oz%20ENIG-2E7D32)](production/lightsaber-controller_gerbers.zip)
[![ERC/DRC](https://img.shields.io/badge/ERC%20%2F%20DRC-0%20Hata%20%7C%200%20Parity-brightgreen)](hardware/erc_report.txt)
[![LTspice](https://img.shields.io/badge/LTspice-20A%20Clash%20Do%C4%9Fruland%C4%B1-orange)](sim/PHASE2_SIM_REPORT.md)
[![Lisans](https://img.shields.io/badge/Lisans-CERN--OHL--P--2.0%20%2F%20MIT-blue)](LICENSE)

[English](README.md) · [Türkçe](README.tr.md)

<br>

| Üst Görünüm (`F.Cu` — Yandan SMT USB-C, 45° STM32F411, MAX98357A) | Alt Görünüm (`B.Cu` — Üst Kenar microSD, CSD16325Q5 20 A Pour, SWD/OLED/BLE) |
| :---: | :---: |
| ![PCB 3D Üst](docs/images/pcb_3d_top.png) | ![PCB 3D Alt](docs/images/pcb_3d_bottom.png) |

</div>

---

<details>
<summary><strong>İçindekiler</strong></summary>

- [Genel Bakış](#genel-bakış)
- [Sistem Mimarisi](#sistem-mimarisi)
- [Donanım Özellikleri ve 4 Katmanlı Yığın](#donanım-özellikleri-ve-4-katmanlı-yığın)
- [LTspice Güç ve Termal Doğrulama](#ltspice-güç-ve-termal-doğrulama)
- [Şematik ve PCB Tasarım Öne Çıkanları](#şematik-ve-pcb-tasarım-öne-çıkanları)
- [Ana Malzeme Listesi (BOM)](#ana-malzeme-listesi-bom)
- [Depo Yapısı](#depo-yapısı)
- [Proje Yol Haritası](#proje-yol-haritası)
- [Yazar ve İletişim](#yazar-ve-iletişim)

</details>

---

## Genel Bakış

`lightsaber-controller` (`NPXL-4X v2.5`), tek hücreli yüksek deşarjlı **1S 21700 Li-Ion** pil (`≥ 35–45 A CDR`) ile beslenen **360° 4 şeritli (Quad-Strip 4× NeoPixel)** bıçaklar (`520–576` WS2812B/SK6812 LED, **15–22 A pik**) için sıfırdan tasarlanmış açık donanımlı bir ışın kılıcı kontrol kartıdır.

Simülasyon ve üretim öncesi doğrulama sonuçlarına dayalı temel mühendislik kararları:
- **Çok Düşük Kayıplı 20 A Bıçak Anahtarlaması:** Çift `SIR472ADP` yerine tek **TI `CSD16325Q5`** (`3.0 V` gate sürümünde `2.1 mΩ` tipik) seçilerek en kötü durum 22.4 A clash ısıl kaybı `7.10 W`'tan **`1.47 W`** seviyesine indirildi.
- **Kabzayı Sökmeden Yandan USB-C Şarj & DFU:** Sol uzun kenara (`X = 0`) sıfır yerleştirilen saf SMT **`GCT USB4110-GF-A`**, kabza yanındaki küçük bir yuvadan pili şarj etmeyi ve USB-DFU ile yazılım güncellemeyi mümkün kılar; `B.Cu` yüzünde hiç THT bacak bırakmadığı için üst kenardaki `microSD` kart girişi %100 serbesttir.
- **Proffieboard Tarzı Ergonomi:** `20.0 × 58.0 mm` kompakt boyut, 45° döndürülmüş `STM32F411CEU6`, kart üzeri `BOOT0`/`RESET` DFU butonları, 12 adet tek tip delikli kenar lehim pedi (`2.2 × 2.2 mm`, Ø1.2 mm delik, `3.0 mm` aralık) ve opsiyonel `I2C OLED` + `UART BLE` SMD genişleme pedleri.
- **Sade ve Güvenilir Ses & Hareket Katı:** Harici 1.8 V regülatör veya I2C başlatma gerektirmeyen `MAX98357AETE+T` I2S Class-D mono amfi (`3.2 W` @ `4 Ω`, doğrudan `VBAT_PROT`) ve düşük gecikmeli SmoothSwing için ST `LSM6DSV16XTR` 6 eksenli IMU (`±16g` / `±4000 dps`).

---

## Sistem Mimarisi

```mermaid
flowchart LR
    BATT["1S 21700 Li-Ion<br/>3.0–4.2V (≥35A CDR)"] -->|"VBAT+ (20A)"| BLADE["4× NeoPixel Bıçak<br/>520–576 LED"]
    BATT -->|"VBAT+"| Q5["Q5: AO3401A<br/>Ters Polarite Koruması"]
    Q5 -->|"VBAT_PROT"| LDO["U5: TLV75733PDBVR<br/>3.3V 1A LDO"]
    Q5 -->|"VBAT_PROT"| AMP["U3: MAX98357AETE+T<br/>3.2W Class-D I2S Amfi"]
    Q5 -->|"VBAT_PROT"| LVL["U6: SN74LVC1T45DBVR<br/>3.3V → VBAT Seviye Çevirici"]

    USBC["J1: USB4110-GF-A<br/>Yandan Saf SMT"] --> ESD["D1: USBLC6-2SC6"]
    ESD -->|"VBUS 5V"| CHG["U4: BQ24075RGTR<br/>1.5A Şarj + NTC"]
    CHG -->|"BAT"| Q5
    ESD -->|"USB D+/D-"| MCU

    LDO -->|"+3V3"| MCU["U1: STM32F411CEU6<br/>100MHz Cortex-M4F"]
    LDO -->|"Q4 AO3401A Kesim"| SD["J2: MEM2052<br/>microSD (SPI2)"]
    MCU <-->|"SPI1 + INT1"| IMU["U2: LSM6DSV16XTR<br/>6 Eksenli SmoothSwing IMU"]
    MCU <-->|"SPI2"| SD
    MCU -->|"I2S3"| AMP --> SPK["28mm 4Ω 3W Hoparlör"]
    MCU -->|"PA8 PWM/DMA"| LVL -->|"220Ω + PESD5V0"| BLADE
    MCU -->|"PB1 Gate"| Q1["Q1: TI CSD16325Q5<br/>2.1mΩ 33A Low-Side FET"]
    BLADE -->|"BLADE_NEG (20A)"| Q1 -->|"PGND → NT1 Star-GND"| BATT
```

---

## Donanım Özellikleri ve 4 Katmanlı Yığın

| Parametre | Özellik |
| :--- | :--- |
| **Kart Boyutları** | `20.0 × 58.0 mm`, `1.6 mm` FR-4 (standart `Ø28–30 mm` ışın kılıcı iç şasilerine uyumlu) |
| **Katman Yığını** | 4 Katmanlı (`F.Cu` **2 oz** / `In1.Cu` **1 oz kesintisiz GND** / `In2.Cu` **1 oz bölünmüş +3V3, VBAT_PROT, VBAT+** / `B.Cu` **2 oz sinyal + 20 A BLADE_NEG ve PGND dökümleri**) |
| **Yüzey Kaplama & DFM** | `ENIG`, JLCPCB 4-Katman uyumlu (`0.12 mm` min yol, `0.11 mm` boşluk, `0.50/0.25 mm` IPC Class 2 via, 3+3 global fiducial) |
| **MCU & Saat** | `STM32F411CEU6` (48-UFQFPN, 100 MHz, 512 KB Flash, 128 KB RAM) + `25 MHz ±10 ppm` HSE kristal (`15 pF` C0G yük kapasitörleri) |
| **Hareket & Ses** | `LSM6DSV16XTR` (SPI1) + `MAX98357AETE+T` (I2S3, 12 dB kazanç) + `MEM2052-00-195-00-A` microSD (SPI2, `Q4` uyku modu güç kesimi) |
| **Güç & Koruma** | `BQ24075RGTR` (1.5 A USB-C şarj + `10 kΩ` NTC), `Q5 AO3401A` ters polarite koruması, `USBLC6-2SC6` USB ESD, 3× `PESD5V0S1BAF` (Bıçak Data + Ana/Aux butonlar) |
| **Kenar Lehim Pedleri** | 12 adet tek tip Proffieboard tarzı delikli ped (`2.2 × 2.2 mm`, Ø1.2 mm delik, `3.0 mm` aralık) + 5-pin `SWD` (`+3V3, SWDIO, SWCLK, GND, NRST`), 4-pin `OLED (I2C1)`, 4-pin `BLE (USART1)` |
| **Doğrulama Durumu** | KiCad 9 ERC: **`0 Hata, 0 Uyarı`** · KiCad 9 DRC: **`0 Hata, 0 Bağlanmamış Hat, 0 Şematik Parity`** |

---

## LTspice Güç ve Termal Doğrulama

Tüm yüksek akım yolları ve arıza senaryoları PCB yerleşimi öncesinde **LTspice** ile doğrulandı ([sim/PHASE2_SIM_REPORT.md](sim/PHASE2_SIM_REPORT.md)):

| Test Senaryosu | Hedef | Simülasyon Sonucu | Durum |
| :--- | :--- | :--- | :---: |
| **20 A Clash Geçişi (`CSD16325Q5`, `VBAT=3.8 V`)** | MOSFET ısıl kaybı `< 2.5 W`, `3.3 V` hattı `> 3.0 V` | **`1.47 W` pik** (`0.39 W` hum), `3.3 V` kararlı **`3.29 V`** | **GEÇTİ** |
| **Düşük Pil Gerilim Çökmesi (`VBAT=3.4 V`, 20 A)** | MCU reset/brownout yok (`> 2.7 V`) | `3.3 V` min = **`2.86 V`** (`47 µF` holdup kapasitörleri) | **GEÇTİ** |
| **Ters Polarite (`-4.2 V` ters pil takma)** | Lojik/Ses hattı korumalı (`< 0.3 V`) | `VBAT_PROT` = **`0.000 V`**, `I_leak ≈ 1.4 pA` | **GEÇTİ** |

| 20 A Quad-Strip Clash Geçişi (`CSD16325Q5`) | Ters Polarite Koruması (`-4.2 V` Arıza) |
| :---: | :---: |
| ![LTspice 20A Clash](docs/images/ltspice_rev2_csd16325_20a_clash.png) | ![LTspice Ters Polarite](docs/images/ltspice_reverse_polarity_protection.png) |

---

## Şematik ve PCB Tasarım Öne Çıkanları

- **Tam A2 Şematik:** [docs/lightsaber-controller-schematic.pdf](docs/lightsaber-controller-schematic.pdf) · [SVG Önizleme](docs/images/lightsaber-controller.svg)
- **Üretim Paketi:** [4 Katmanlı Gerber + Drill ZIP](production/lightsaber-controller_gerbers.zip) · [SMT Pick-and-Place CPL](production/lightsaber-controller_CPL.csv) · [3D STEP Model](docs/lightsaber-controller.step)

<div align="center">
<img src="docs/images/lightsaber-controller.svg" alt="Rev 2.5 A2 Şematik" width="100%" style="background-color:#ffffff;"/>
</div>

---

## Ana Malzeme Listesi (BOM)

Türkiye tedarikçi fiyatlarıyla tam satır bazlı BOM [BOM.csv](BOM.csv) ve [BOM.md](BOM.md) dosyalarındadır.

| Ref | Parça / MPN | Kılıf | Görev |
| :--- | :--- | :--- | :--- |
| `U1` | `STM32F411CEU6` | 48-UFQFPN (7×7) | Ana MCU (100 MHz M4F, 512 KB Flash) |
| `U2` | `LSM6DSV16XTR` | LGA-14L (2.5×3) | 6 Eksenli SmoothSwing & Clash IMU |
| `U3` | `MAX98357AETE+T` | 16-TQFN (3×3) | 3.2 W Class-D I2S Mono Ses Amfisi |
| `U4` | `BQ24075RGTR` | 16-VQFN (3×3) | 1.5 A 1S Li-Ion Şarj + NTC |
| `U5` | `TLV75733PDBVR` | SOT-23-5 | 3.3 V 1 A LDO Regülatör |
| `U6` | `SN74LVC1T45DBVR` | SOT-23-6 | 3.3 V → VBAT NeoPixel Veri Seviye Çevirici |
| `Q1` | `CSD16325Q5` | 8-VSON-CLIP (5×6) | 25 V, 33 A Ta, `2.1 mΩ` Bıçak Low-Side MOSFET |
| `Q3` | `AO3400A` | SOT-23 | Opsiyonel Aux / Kristal Odası LED MOSFET |
| `Q4, Q5` | `AO3401A` (×2) | SOT-23 | `Q4`: microSD Uyku Kesimi · `Q5`: Ters Polarite Koruması |
| `J1` | `USB4110-GF-A` | Saf SMT 16-pin | Yandan USB-C 2.0 Konnektör (Kabza İçi Şarj & DFU) |
| `J2` | `MEM2052-00-195-00-A` | SMD microSD | WAV Ses Fontu & Ayar Depolama |
| `Y1` | `Q 25,0-JXS11-12-10/10-FU-LF` | 2016 4-SMD | 25 MHz ±10 ppm 12 pF HSE Kristal |
| `D1` | `USBLC6-2SC6` | SOT-23-6 | USB 2.0 ESD Koruması |
| `D2–D4` | `PESD5V0S1BAF` (×3) | SOD-323 | Bıçak Veri + Ana/Aux Buton ESD TVS |
| `RT1` | `NCP18XH103F03RB` | 0603 | 10 kΩ NTC Pil Sıcaklık Sensörü |

---

## Depo Yapısı

```text
lightsaber-controller/
├── README.md                                  # İngilizce dokümantasyon (ana)
├── README.tr.md                               # Türkçe dokümantasyon (1:1 eşlik)
├── DESIGN_SPEC.md                             # Sistem mimarisi ve elektriksel tasarım
├── BOM.md / BOM.csv                           # Tam BOM ve maliyet dökümü
├── docs/
│   ├── lightsaber-controller-schematic.pdf    # Vektör A2 şematik PDF
│   ├── lightsaber-controller.step             # Kabza CAD için 3D mekanik STEP model
│   └── images/                                # 3D PCB render'ları, şematik SVG, LTspice grafikleri
├── hardware/
│   ├── lightsaber-controller.kicad_pro/sch/pcb # KiCad 9 proje, şematik ve 4L PCB
│   ├── LS.kicad_sym & LS_Footprints.pretty/   # Proje sembol ve footprint kütüphaneleri
│   ├── generate_*.py & export_production.py   # Tekrarlanabilir üretim ve CAM scriptleri
│   └── Lightsaber_Controller_Schematic_Review_Report.md
├── production/
│   ├── lightsaber-controller_gerbers.zip      # Siparişe hazır 4L Gerber + Excellon Drill
│   ├── lightsaber-controller_CPL.csv          # SMT Pick-and-Place koordinatları (mm)
│   └── gerbers/                               # Tekil Gerber ve delik katmanları
├── sim/
│   ├── blade_power_v2_csd16325.cir            # 20 A clash ve termal LTspice devresi
│   ├── reverse_polarity_test.cir              # -4.2 V ters polarite arıza devresi
│   └── PHASE2_SIM_REPORT.md                   # Simülasyon raporu ve tasarım revizyonları
├── mechanical/                                # Faz 4: 3D Baskı Kabza ve İç Şasi CAD (Sırada)
└── firmware/                                  # Faz 5: STM32F411 SmoothSwing + DMA Yazılımı (Sırada)
```

---

## Proje Yol Haritası

- [x] **Faz 1:** Sistem Mimarisi, 4× NeoPixel Güç Bütçesi ve Türkiye Stoklu BOM
- [x] **Faz 2:** LTspice 20 A Clash, Termal ve Ters Polarite Doğrulaması (`CSD16325Q5` yükseltmesi)
- [x] **Faz 3A:** KiCad 9 A2 Şematik ve Bağımsız Schemalyzer Denetimi (`0 ERC`)
- [x] **Faz 3B:** 4 Katmanlı `20 × 58 mm` PCB Yerleşimi, Yandan SMT USB-C, Freerouting (`0 DRC / 0 Parity`) ve Üretim CAM Paketi
- [ ] **Faz 4:** 3D Baskı Kabza ve Çıkarılabilir İç Şasi CAD (`docs/lightsaber-controller.step` ile)
- [ ] **Faz 5:** STM32F411 Firmware (TIM+DMA NeoPixel, SmoothSwing IMU DSP, I2S WAV Miksajı, USB-DFU)

---

## Yazar ve İletişim

**Burak Yağız Güllü**
- GitHub: [@burakygzgll](https://github.com/burakygzgll)
- LinkedIn: [linkedin.com/in/gulluburakyagiz](https://www.linkedin.com/in/gulluburakyagiz/)
- E-posta: `gulluburakyagiz@gmail.com`
