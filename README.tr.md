<div align="center">

# Lightsaber Controller (`NPXL-4X v2.5`)

**4 Katmanlı 20 × 58 mm STM32F411 4× NeoPixel Işın Kılıcı Ses & Kontrol Kartı — 20 A Pik, SmoothSwing IMU, Class-D I2S Ses ve Kabza İçi Yandan USB-C Şarj.**

[English](README.md) · [Türkçe](README.tr.md)

[![Lisans](https://img.shields.io/badge/Lisans-CERN--OHL--P--2.0%20%2F%20MIT-blue?style=flat-square)](LICENSE)
[![KiCad](https://img.shields.io/badge/KiCad-9.0-314CB0?style=flat-square&logo=kicad&logoColor=white)](hardware/lightsaber-controller.kicad_pro)
[![MCU](https://img.shields.io/badge/MCU-STM32F411CEU6-03234B?style=flat-square&logo=stmicroelectronics&logoColor=white)](DESIGN_SPEC.md)
[![ERC/DRC](https://img.shields.io/badge/ERC%20%2F%20DRC-0%20Hata%20%7C%200%20Parity-brightgreen?style=flat-square)](hardware/erc_report.txt)
[![LTspice](https://img.shields.io/badge/LTspice-24%20Do%C4%9Fruland%C4%B1-0067B9?style=flat-square)](sim/PHASE2_SIM_REPORT.md)

<br />

| Üst 3B Görünüm (`F.Cu`) | Alt 3B Görünüm (`B.Cu`) |
| :---: | :---: |
| <img src="docs/assets/pcb-3d-top.png" alt="PCB 3B Üst" width="420" /> | <img src="docs/assets/pcb-3d-bottom.png" alt="PCB 3B Alt" width="420" /> |

</div>

---

<details>
<summary><b>İçindekiler</b></summary>

- [Genel Bakış](#genel-bakış)
- [Temel Teknik Özellikler](#temel-teknik-özellikler)
- [Sistem Mimarisi](#sistem-mimarisi)
- [Donanım Tasarımı](#donanım-tasarımı)
  - [Şematik](#şematik)
  - [PCB Yerleşimi ve 3B Görseller](#pcb-yerleşimi-ve-3b-görseller)
  - [Katman Yapısı ve Üretim Özellikleri](#katman-yapısı-ve-üretim-özellikleri)
  - [Malzeme Listesi (BOM)](#malzeme-listesi-bom)
- [Simülasyon ve Analiz](#simülasyon-ve-analiz)
  - [Simülasyon Kurulumu](#simülasyon-kurulumu)
  - [Temel Simülasyon Sonuçları](#temel-simülasyon-sonuçları)
  - [Hedef vs. Simülasyon](#hedef-vs-simülasyon)
- [Gömülü Yazılım ve Pin Haritası](#gömülü-yazılım-ve-pin-haritası)
  - [Pin Bağlantıları](#pin-bağlantıları)
- [Depo Yapısı](#depo-yapısı)
- [Kurulum ve Yeniden Üretim](#kurulum-ve-yeniden-üretim)
- [Yol Haritası](#yol-haritası)
- [Lisans](#lisans)
- [İletişim](#i̇letişim)

</details>

---

## Genel Bakış

`lightsaber-controller` (`NPXL-4X v2.5`), tek hücreli yüksek deşarjlı **1S 21700 Li-Ion** pil (`≥ 35–45 A CDR`) ile beslenen **360° 4 şeritli (Quad-Strip 4× NeoPixel)** bıçaklar (`520–576` WS2812B/SK6812 LED, **15–22 A pik**) için tasarlanmış açık donanımlı bir ışın kılıcı kontrol kartıdır.

- **Düşük Kayıplı 20 A Bıçak Anahtarlaması:** Tek **TI `CSD16325Q5`** (`3.0 V` gate sürümünde `2.1 mΩ` tipik) kullanılarak en kötü durum 22.4 A clash ısıl kaybı `7.10 W` (çift `SIR472ADP`) seviyesinden **`1.47 W`** seviyesine indirildi.
- **Kabzayı Sökmeden Yandan USB-C Şarj & DFU:** Sol kenara (`X = 0`) sıfır yerleştirilen saf SMT **`GCT USB4110-GF-A`**, iç şasiyi sökmeden USB-C şarj ve DFU yazılım güncelleme imkânı sunarken `B.Cu` yüzünü üst kenar `microSD` girişi için tamamen serbest bırakır.
- **Ses ve Hareket Alt Sistemi:** Harici 1.8 V regülatör veya I2C başlatma gerektirmeyen `MAX98357AETE+T` I2S Class-D mono amfi (`3.2 W` @ `4 Ω`, doğrudan `VBAT_PROT`) ve düşük gecikmeli SmoothSwing için ST `LSM6DSV16XTR` 6 eksenli IMU (`±16g` / `±4000 dps`).
- **Doğrulanmış Donanım Sürümü:** KiCad 9 ERC (`0 Hata, 0 Uyarı`) ve PCB DRC (`0 Hata, 0 Bağlanmamış Hat, 0 Şematik Parity`) testlerinden sıfır hata ile geçer.

## Temel Teknik Özellikler

| Parametre | Hedef | Ulaşılan / Simüle Edilen | Notlar |
| :--- | :--- | :--- | :--- |
| **Kart Boyutu** | `Ø28–30 mm` kabza şasisine uyum | `20.0 × 58.0 × 1.6 mm` | Proffieboard tarzı 12 kenar pedi |
| **Bıçak Pik Akımı** | `≥ 20 A` (4× NeoPixel clash) | `22.4 A` clash doğrulandı | Tek `CSD16325Q5` (`2.1 mΩ` tipik) |
| **MOSFET Clash Kaybı** | `< 2.5 W` | `1.47 W` pik (`0.39 W` hum) | LTspice geçici analiz @ `VBAT = 3.8 V` |
| **20 A Çökmede 3.3 V Hattı** | `> 2.7 V` (MCU brownout yok) | `2.86 V` min @ `VBAT = 3.4 V` | `TLV75733PDBVR` + `2× 47 µF` holdup |
| **Ters Polarite Koruması** | Lojik/ses hattı `< 0.3 V` | `0.000 V` (`I_leak ≈ 1.4 pA`) | `Q5 AO3401A` P-MOSFET koruma |
| **Ses Çıkışı** | `4 Ω` yükte `≥ 3 W` | `3.2 W` Class-D I2S mono | `MAX98357AETE+T` (12 dB kazanç) |
| **USB-C Şarj** | Kabza içi `≥ 1.5 A` | `1.5 A` + `10 kΩ` NTC | `BQ24075RGTR` + yandan `USB4110-GF-A` |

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

## Donanım Tasarımı

### Şematik

<p align="center">
  <img src="docs/assets/schematic-main.png" alt="Rev 2.5 A2 Şematik" width="900" />
</p>

> Tam yüksek çözünürlüklü vektörel şematik: [`docs/lightsaber-controller-schematic.pdf`](docs/lightsaber-controller-schematic.pdf) · [`docs/assets/schematic-main.svg`](docs/assets/schematic-main.svg)

### PCB Yerleşimi ve 3B Görseller

| Üst 3B Görünüm (`F.Cu`) | Alt 3B Görünüm (`B.Cu`) |
| :---: | :---: |
| <img src="docs/assets/pcb-3d-top.png" alt="PCB 3B Üst" width="420" /> | <img src="docs/assets/pcb-3d-bottom.png" alt="PCB 3B Alt" width="420" /> |

| Üst Bakır ve Silkscreen (2B `F.Cu`) | Alt Bakır ve Silkscreen (2B `B.Cu`) |
| :---: | :---: |
| <img src="docs/assets/pcb-2d-top.png" alt="PCB 2B Üst" width="420" /> | <img src="docs/assets/pcb-2d-bottom.png" alt="PCB 2B Alt" width="420" /> |

### Katman Yapısı ve Üretim Özellikleri

| Özellik | Değer |
| :--- | :--- |
| **EDA Aracı** | KiCad 9.0 |
| **Katman Sayısı ve Bakır** | 4 Katmanlı (`F.Cu` **2 oz** / `In1.Cu` **1 oz kesintisiz GND** / `In2.Cu` **1 oz bölünmüş +3V3, VBAT_PROT, VBAT+** / `B.Cu` **2 oz sinyal + 20 A dökümler**) |
| **Altlık ve Kalınlık** | FR-4, `1.6 mm`, `ENIG` yüzey kaplama |
| **Min Yol / Boşluk / Via** | `0.12 mm` / `0.11 mm` / `0.50 mm` ped, `0.25 mm` delik (IPC Class 2, JLCPCB 4-Katman uyumlu) |
| **Montaj Destekleri** | 3+3 global ENIG fiducial (`FID1–6`), `Q1` termal pedinde %58 parçalı lehim kreması |
| **Üretim Dosyaları** | [`production/lightsaber-controller_gerbers.zip`](production/lightsaber-controller_gerbers.zip) · [`production/lightsaber-controller_CPL.csv`](production/lightsaber-controller_CPL.csv) · [`docs/lightsaber-controller.step`](docs/lightsaber-controller.step) |

### Malzeme Listesi (BOM)

Temel aktif bileşenler (Türkiye tedarikçi fiyatlarıyla tam satır bazlı BOM [`BOM.csv`](BOM.csv) ve [`BOM.md`](BOM.md) dosyalarındadır):

| Referans | Parça Kodu | Açıklama | Kılıf | Adet |
| :--- | :--- | :--- | :--- | :---: |
| `U1` | `STM32F411CEU6` | 100 MHz ARM Cortex-M4F MCU (512 KB Flash, 128 KB RAM) | UFQFPN-48 (7×7) | 1 |
| `U2` | `LSM6DSV16XTR` | 6 Eksenli SmoothSwing & Clash IMU (`±16g` / `±4000 dps`) | LGA-14L (2.5×3) | 1 |
| `U3` | `MAX98357AETE+T` | 3.2 W Class-D I2S Mono Ses Amfisi | TQFN-16 (3×3) | 1 |
| `U4` | `BQ24075RGTR` | 1.5 A 1S Li-Ion USB-C Şarj + NTC | VQFN-16 (3×3) | 1 |
| `U5` | `TLV75733PDBVR` | 3.3 V 1 A LDO Regülatör | SOT-23-5 | 1 |
| `U6` | `SN74LVC1T45DBVR` | 3.3 V → VBAT NeoPixel Veri Seviye Çevirici | SOT-23-6 | 1 |
| `Q1` | `CSD16325Q5` | 25 V, 33 A Ta, `2.1 mΩ` Bıçak Low-Side N-MOSFET | VSON-CLIP-8 (5×6) | 1 |
| `Q3` | `AO3400A` | Opsiyonel Aux / Kristal Odası LED N-MOSFET | SOT-23 | 1 |
| `Q4, Q5` | `AO3401A` | `Q4`: microSD Uyku Kesimi · `Q5`: Ters Polarite Koruması | SOT-23 | 2 |
| `J1` | `USB4110-GF-A` | Yandan Saf SMT USB-C 2.0 Konnektör | SMD 16-pin | 1 |
| `J2` | `MEM2052-00-195-00-A` | Push-Push microSD Kart Yuvası | SMD | 1 |
| `Y1` | `Q 25,0-JXS11-12-10/10-FU-LF` | 25 MHz ±10 ppm 12 pF HSE Kristal | SMD 2016 | 1 |
| `D1` | `USBLC6-2SC6` | USB 2.0 ESD Koruma Dizisi | SOT-23-6 | 1 |
| `D2–D4` | `PESD5V0S1BAF` | Bıçak Veri + Ana/Aux Buton ESD TVS Diyot | SOD-323 | 3 |
| `RT1` | `NCP18XH103F03RB` | 10 kΩ NTC Pil Sıcaklık Sensörü | 0603 | 1 |

## Simülasyon ve Analiz

### Simülasyon Kurulumu

- **Simülatör:** LTspice 24
- **Koşullar:** 1S 21700 hücre (`3.8 V` nominal ve `3.4 V` düşük pil çökmesi, `20 mΩ` ESR), `12 A` sürekli hum → `20–22.4 A` clash basamak geçişi (`12 ms`) ve `-4.2 V` ters pil takma arızası (`2 ms`).
- **Çalışma Dosyaları:** [`sim/blade_power_v2_csd16325.cir`](sim/blade_power_v2_csd16325.cir) · [`sim/reverse_polarity_test.cir`](sim/reverse_polarity_test.cir) · [`sim/PHASE2_SIM_REPORT.md`](sim/PHASE2_SIM_REPORT.md)

### Temel Simülasyon Sonuçları

| 20 A Quad-Strip Clash Geçişi (`CSD16325Q5`) | Ters Polarite Koruması (`-4.2 V` Arıza) |
| :---: | :---: |
| <img src="docs/assets/sim-transient-clash.png" alt="LTspice 20A Clash Geçişi" width="420" /> | <img src="docs/assets/sim-reverse-polarity.png" alt="LTspice Ters Polarite Koruması" width="420" /> |

### Hedef vs. Simülasyon

| Metrik | Hedef | Simülasyon | Durum |
| :--- | :---: | :---: | :---: |
| **MOSFET Clash Gücü (`CSD16325Q5`, `3.8 V`)** | `< 2.5 W` | `1.47 W` pik (`0.39 W` hum) | **Geçti** |
| **`VBAT = 3.8 V` (20 A Clash) 3.3 V Hattı** | `> 3.0 V` | `3.29 V` | **Geçti** |
| **`VBAT = 3.4 V` (Düşük Pil) 3.3 V Hattı** | `> 2.7 V` (brownout yok) | `2.86 V` min | **Geçti** |
| **Ters Polarite (`-4.2 V` Ters Takma)** | `VBAT_PROT < 0.3 V` | `0.000 V`, `I_leak ≈ 1.4 pA` | **Geçti** |

## Gömülü Yazılım ve Pin Haritası

### Pin Bağlantıları

| MCU Pini / Ped | Sinyal | Yön | Bağlantı |
| :--- | :--- | :---: | :--- |
| `PA5 / PA6 / PA7 / PA4 / PB0` | `SPI1` + `IMU_INT1` | Çift Yön | `U2` (`LSM6DSV16XTR` 6 Eksenli IMU) |
| `PB13 / PB14 / PB15 / PB12` | `SPI2` (`microSD`) | Çift Yön | `J2` (`MEM2052` microSD, `PB10` = `Q4` güç kesimi) |
| `PB3 / PA15 / PB5` | `I2S3` (`BCLK / LRCLK / DIN`) | Çıkış | `U3` (`MAX98357AETE+T` Class-D Amfi) |
| `PA8` | `BLADE_DATA_3V3` (TIM1+DMA) | Çıkış | `U6` (`SN74LVC1T45`) → `220 Ω` → `PAD7` (`D1`) |
| `PB1` / `PB2` | `BLADE_PWR_EN` / `AUX_PWR_EN` | Çıkış | `Q1` (`CSD16325Q5` 20 A) / `Q3` (`AO3400A` Aux) |
| `PA11 / PA12` | `USB_DM / USB_DP` | Çift Yön | `D1` (`USBLC6-2SC6`) → `J1` (`USB4110-GF-A` DFU) |
| `PA1 / PA2` | `BTN_MAIN / BTN_AUX` | Giriş | `PAD3` (`S1`) / `PAD4` (`S2`) + `PESD5V0S1BAF` ESD |
| `PA3` | `VBAT_SENSE` (ADC) | Giriş | `100k / 100k` pil gerilim bölücü |
| `PB6 / PB7` · `PA9 / PA10` | `I2C1 (OLED)` · `USART1 (BLE)` | Çift Yön | `J_OLED` (4-pin SMD) · `J_BLE` (4-pin SMD) |
| `PAD1–PAD12` | `B+, B-, S1, S2, P+, P-, D1, L-, A-, AD, F1, F2` | Güç / IO | 12 adet tek tip `2.2 × 2.2 mm` Ø1.2 mm kenar lehim pedi |

## Depo Yapısı

```text
lightsaber-controller/
├── README.md                                   # İngilizce dokümantasyon (ana)
├── README.tr.md                                # Türkçe dokümantasyon (1:1 eşlik)
├── LICENSE                                     # Çift lisans (CERN-OHL-P v2 + MIT)
├── DESIGN_SPEC.md                              # Sistem mimarisi ve elektriksel tasarım
├── BOM.md / BOM.csv                            # Tam BOM ve Türkiye tedarikçi fiyatları
├── docs/
│   ├── assets/                                 # Şematik PNG/SVG, 3B/2B PCB görselleri, LTspice grafikleri
│   ├── lightsaber-controller-schematic.pdf     # Vektör A2 şematik PDF
│   └── lightsaber-controller.step              # Kabza CAD için 3B mekanik STEP model
├── hardware/
│   ├── lightsaber-controller.kicad_pro/sch/pcb # KiCad 9 proje, şematik ve 4L PCB
│   ├── LS.kicad_sym & LS_Footprints.pretty/    # Proje sembol ve footprint kütüphaneleri
│   ├── erc_report.txt                          # KiCad 9 ERC raporu (0 Hata, 0 Uyarı)
│   └── Lightsaber_Controller_Schematic_Review_Report.md
├── production/
│   ├── lightsaber-controller_gerbers.zip       # Siparişe hazır 4L Gerber + Excellon Drill
│   ├── lightsaber-controller_CPL.csv           # SMT Pick-and-Place koordinatları (mm)
│   └── gerbers/                                # Tekil Gerber ve delik katmanları
└── sim/
    ├── blade_power_v2_csd16325.cir             # 20 A clash ve termal LTspice devresi
    ├── reverse_polarity_test.cir               # -4.2 V ters polarite arıza devresi
    └── PHASE2_SIM_REPORT.md                    # Simülasyon raporu ve tasarım revizyonları
```

## Kurulum ve Yeniden Üretim

- **Gereksinimler:** `KiCad 9.0.x`, `LTspice 24`
- **Donanım Projesini Açma:** A2 şematiği ve 4 katmanlı PCB'yi incelemek için KiCad 9.0 ile `hardware/lightsaber-controller.kicad_pro` dosyasını açın.
- **PCB Üretim Siparişi:** [`production/lightsaber-controller_gerbers.zip`](production/lightsaber-controller_gerbers.zip) (4 Katman, `1.6 mm`, `2 oz` dış / `1 oz` iç, `ENIG`) ile [`production/lightsaber-controller_CPL.csv`](production/lightsaber-controller_CPL.csv) + [`BOM.csv`](BOM.csv) dosyalarını JLCPCB veya tercih ettiğiniz üreticiye yükleyin.
- **Güç ve Arıza Simülasyonlarını Çalıştırma:** LTspice 24 ile `sim/blade_power_v2_csd16325.cir` veya `sim/reverse_polarity_test.cir` dosyasını açıp geçici analizi (`.tran`) çalıştırın.

## Yol Haritası

- [x] **Faz 1:** Sistem Mimarisi, 4× NeoPixel Güç Bütçesi ve Türkiye Stoklu BOM
- [x] **Faz 2:** LTspice 20 A Clash, Termal ve Ters Polarite Doğrulaması (`CSD16325Q5` yükseltmesi)
- [x] **Faz 3A:** KiCad 9 A2 Şematik ve Bağımsız Schemalyzer Denetimi (`0 ERC`)
- [x] **Faz 3B:** 4 Katmanlı `20 × 58 mm` PCB Yerleşimi, Yandan SMT USB-C, Freerouting (`0 DRC / 0 Parity`) ve Üretim CAM Paketi
- [ ] **Faz 4:** 3B Baskı Kabza ve Çıkarılabilir İç Şasi CAD (`docs/lightsaber-controller.step` ile)
- [ ] **Faz 5:** STM32F411 Firmware (TIM+DMA NeoPixel, SmoothSwing IMU DSP, I2S WAV Miksajı, USB-DFU)

## Lisans

Çift lisanslıdır: Donanım tasarım dosyaları (`hardware/`, `production/`, `docs/`) **CERN-OHL-P v2** lisansı ile; scriptler ve gelecek yazılım dosyaları **MIT** lisansı ile dağıtılmaktadır. Ayrıntılar için [LICENSE](LICENSE) dosyasına bakın.

## İletişim

**Burak Yağız Güllü** — [LinkedIn](https://www.linkedin.com/in/gulluburakyagiz/) · [GitHub](https://github.com/burakygzgll) · `gulluburakyagiz@gmail.com`
