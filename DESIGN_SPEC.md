# Işın Kılıcı Kontrol Kartı (Soundboard) & Kabza Tasarımı — DESIGN_SPEC

> **Proje Kodu:** `lightsaber-controller` (Backlog B1 — Aktif)  
> **Hedef:** %100 Türkiye'den temin edilebilir (e-komponent / Özdisan / yerel tedarik) bileşenlerle profesyonel seviye NeoPixel ışın kılıcı kontrol kartı (**4-katmanlı mixed-signal PCB**), sıfırdan **STM32 C/C++ smooth-swing firmware** ve **3D baskı kabza + iç şasi (chassis)** tasarımı.  
> **Oluşturma Tarihi:** 2026-12-02  
> **Whimsical Sistem Mimarisi:** https://whimsical.com/lightsaber-controller-sistem-mimarisi-4-neopixel-SBgyE1oc1Kj7d3LhCRekvh

---

## 1. Sistem Gereksinimleri & Kilitlenen Kararlar

| Parametre | Hedef / Karar | Gerekçe |
|---|---|---|
| **Aydınlatma (Blade)** | **4× NeoPixel Şerit (Quad-Strip 360°)** (`WS2812B` / `SK6812`, 144 LED/m × 4 şerit, paralel data ≈ 520–576 LED toplam / 130–144 mantıksal piksel) | Gölgesiz 360° ultra parlak bıçak; paralel data ile 144 piksel hızında (>250 Hz) ignition, lokal clash, blaster, lockup ve unstable efektleri |
| **Güç Kaynağı** | **1S Yüksek Deşarjlı Li-Ion** (`21700` birincil öneri: ≥ 35–45 A CDR — örn. Molicel P42A / P45B, Samsung 40T; veya yüksek akımlı `18650` ≥ 25–35 A — Molicel P28A) | 4 şerit için 15–22 A tepe (10–16 A tipik, yazılım akım limitli) NeoPixel akımı + 3 W ses amfisi; yüksek akımlı pil kontakları (Keystone 209 / yaprak yay) |
| **MCU** | **`STM32F411CEU6`** (ARM Cortex-M4F, 100 MHz, 512 KB Flash, 128 KB RAM, 48-UFQFPN 7×7 mm) | Dar tüp PCB'ye sığan 7×7 mm kılıf; donanımsal I2S + SPI + TIM/DMA + USB FS; TR stoklu |
| **Hareket Sensörü (IMU)** | **`LSM6DSV16XTR`** (6-eksen: ±16g Accel + ±4000 dps Gyro, SPI, 2.5×3 mm) | Yüksek açısal hız menziliyle doyuma uğramayan gerçek zamanlı *Smooth-Swing* ve darbe (*Clash*) algılama |
| **Ses Alt Sistemi** | **`TAS2780RYAR`** (TI Mono Class-D I2S/TDM Smart Amp, 2.5–5.5 V direkt batarya besleme) + 28 mm 4 Ω 3 W Bass Hoparlör | Tam dijital I2S yolu sayesinde 10 A NeoPixel PWM anahtarlama gürültüsünden (ground bounce / whine) bağışık ses |
| **Ses Fontu Depolama** | **microSD Kart** (`MEM2052-00-195-00-A` SMD soket, SPI / 1-bit SDIO) | Bilgisayardan sürükle-bırak WAV ses fontu (hum, swing, clash, ignition, blaster) ve profil dosyası yükleme |
| **Şarj & Güç Yönetimi** | **`BQ24075RGTR`** (TI 1.5 A USB-C Power-Path Li-Ion Charger) + **`AP2112K-3.3TRG1`** (3.3 V 600 mA LDO) | USB-C üzerinden dahili 1.5 A hızlı şarj, Power-Path yük ayrımı ve `SYSOFF` (kill-switch) desteği |
| **Bıçak Güç Anahtarlama** | **1× `CSD16325Q5`** (TI NexFET 25 V, 33 A Ta / 100 A Tc, **2.1 mΩ @ 3.0 V**, 5×6 SON) + **`SN74LVC1T45DBVR`** (3.3 V → VBAT data level shifter) | Uyku modunda 560 mA sızıntıyı 0 mA'e indirir; 3.3 V STM32 GPIO ile 22 A clash'te bile yalnızca ~1.4 W (LTspice Rev2 doğrulamalı) |
| **PCB Form Faktörü** | **20 mm × 58 mm** (4-Katmanlı, 1.6 mm FR-4, 2 oz dış bakır önerilir) | İç çapı ≥ 25 mm olan 3D şasiye rahatça oturur (Proffieboard / CFX sınıfı kompaktlık) |
| **Kabza & Bıçak Mekanik** | **3D Baskı Kabza (PLA+/PETG)** + **Modüler 3D İç Şasi** + **25 mm (1") Polikarbonat (PC) Boru** | Hızlı iterasyon, kolay sökülüp takılan pil/kart çekmecesi ve Türkiye'de kolay bulunan 25 mm PC boru |

---

## 2. Türkiye Stoklu Kritik Komponent Listesi (Ön BOM — `e-komponent.com` Doğrulamalı)

> Tüm aktif yarı iletkenler ve kritik konnektörler **2026-12-02** tarihinde `e-komponent.com` Türkiye stoğunda doğrulanmıştır (KDV dahil yaklaşık birim fiyatlar):

| Ref | Fonksiyon | MPN (Parça Kodu) | Üretici | Kılıf | Birim Fiyat (TL) | Notlar |
|---|---|---|---|---|---|---|
| `U1` | Ana MCU | `STM32F411CEU6` | STMicroelectronics | 48-UFQFPN (7×7) | ~598 TL | 100 MHz M4F, 512 KB Flash, 128 KB RAM, I2S, USB FS |
| `U2` | 6-Eksen IMU | `LSM6DSV16XTR` | STMicroelectronics | LGA-14L (2.5×3) | ~438 TL | ±16g / ±4000 dps, SPI + INT1/INT2, dahili FSM/MLC |
| `U3` | I2S Class-D Ses Amfisi | `TAS2780RYAR` | Texas Instruments | 30-VQFN-HR (4×3.5) | ~206 TL | I2S + I2C kontrol, 2.5–5.5 V direkt batarya, Mono Class-D |
| `U4` | 1S Li-Ion Şarj IC | `BQ24075RGTR` | Texas Instruments | 16-VQFN (3×3) | ~172 TL | 1.5 A Power-Path, SYSOFF, termistör korumalı *(Alt: `MCP73831T-2ACI/OT` ~56 TL)* |
| `U5` | 3.3 V LDO Regülatör | `TLV75733PDBVR` | Texas Instruments | SOT-23-5 | ~25 TL | 1 A, düşük dropout, EN pinli *(Pin uyumlu alt: `AP2112K-3.3TRG1`)* |
| `U6` | Data Level Shifter | `SN74LVC1T45DBVR` | Texas Instruments | SOT-23-6 | ~45 TL | 3.3 V → VBAT (3.0–4.2 V) NeoPixel data buffer + 330 Ω seri |
| `Q1` | Bıçak Güç MOSFET (Low-Side) | `CSD16325Q5` | Texas Instruments | 8-VSON-CLIP (5×6) | ~221 TL | 25 V, 33 A Ta / 100 A Tc, **2.1 mΩ @ 3.0 V** (LTspice Rev2 onaylı; Aux için `AO3400A`) |
| `Q4, Q5` | microSD Uyku Kesme & Ters Pil Koruması (P-MOSFET) | `AO3401A` | Alpha & Omega | SOT-23-3L | ~38 TL (×2) | 30 V 4 A P-MOSFET; `Q4`: microSD uyku kesme, `Q5`: mantık/ses/şarj ters polarite koruması |
| `J1` | USB-C 2.0 Konnektör | `USB4105-GF-A` | GCT | SMD/TH 16-pin | ~59 TL | Şarj + USB DFU / Mass Storage (5.1 kΩ CC1/CC2) *(Alt: `UJ20-C-H-G-SMT-2A-P16-TR`)* |
| `J2` | microSD Kart Soketi | `MEM2052-00-195-00-A` | GCT | SMD 8+1 pin | ~87 TL | Ses fontu WAV + config.ini depolama |

> **Tam BOM & Maliyet Tablosu:** Detaylı 27 kalemlik Türkiye BOM listesi [BOM.md](BOM.md) ve [BOM.csv](BOM.csv) dosyalarına işlenmiştir (PCB aktif+koruma+konnektör toplamı: **1.976 TL**; 4× NeoPixel tam sistem tahmini: **~9.166 TL**).

---

## 3. Sistem Blok Diyagramı & Güç Ağacı

```
                  [USB-C 5V] ──► [BQ24075RGTR (1.5A Charger + Power-Path)]
                                              │
          ┌───────────────────────┬───────────┴───────────┬──────────────────────┐
          ▼ (High-Current Direct) ▼ (Direct VBAT)         ▼ (3.3V Clean Rail)    ▼ (Low-Current)
   [4× NeoPixel Blade (+)] [TAS2780RYAR Amp]       [AP2112K-3.3 LDO]      [Status / Crystal LED]
    15–22 A Peak (10-16A)   (2.5–5.5V PVDD)         (3.3V / 600 mA)        (Aux / SOT-23 FET)
          │                 28mm 4Ω 3W Speaker            │
          ▼                                     ┌─────────┼─────────┬────────────┐
   [Q1 // Q2: 2× SIR472ADP]                     ▼         ▼         ▼            ▼
   (Parallel Low-Side)                     [STM32F411] [LSM6DSV] [microSD]  [U6 VCCA]
          │                                 (100 MHz)   (SPI1)    (SPI2)     (3.3V→VBAT)
          ▼                                    │  │                                │
      [PGND Star] ◄────────────────────────────┘  └──── I2S3 + I2C1 ──► [U3 Amp]   └──► 220–330Ω ──► 4× Blade DATA (Paralel)
```

### Kritik Mixed-Signal & Yüksek Akım Kuralları
1. **Ayrık Yüksek Akım Yolu (15–22 A Blade Path):** `VBAT+` → yüksek akımlı bıçak konnektörü (çoklu pogo-pin PCB / 14–16 AWG kablo) ve bıçak `GND` → `Q1 // Q2 (2× SIR472ADP paralel)` → `BATT-` hattı **doğrudan kalın poligonlarla** (2 oz bakırda üst+alt paralel poligon + yoğun via dizisi + lehimle güçlendirilebilir açık bakır bara) taşınmalı; `BQ24075` üzerinden geçirilmemelidir.
2. **Yıldız Topraklama (Star Grounding):** 15–22 A'lik NeoPixel dönüş akımı (`PGND`) ile MCU/IMU/Ses toprak düzlemi (`GND`) yalnızca batarya negatif (`BATT-`) pad'inde birleşir.
3. **4 Şerit Paralel Data & Koruma:** `SN74LVC1T45` çıkışı (±24 mA sürücü, ~60 pF yük için yeterli) tek data hattıyla 4 şeridi paralel sürer (toplam mantıksal piksel 130–144 kalır, yenileme hızı düşmez). Ana kartta seri koruma direnci + ESD diyot, bıçak içi dağıtımda her şerit girişinde 100–220 Ω seri direnç önerilir. `Q1/Q2` kapalıyken data pini `LOW`/Hi-Z çekilerek parazitik besleme (back-powering) önlenir.
4. **Yazılımsal Akım Sınırlama (Thermal & Sag Protection):** 4 şeridin tam beyaz (RGB %100) teorik tüketimi ~30–34 A'dir; firmware içinde toplam parlaklık/akım bütçesi (örn. 18–20 A tepe, 12–15 A sürekli) dinamik olarak sınırlandırılır.
5. **4-Katmanlı PCB Stack-Up (20 mm × 58 mm):**
   - `L1 (Top)`: MCU, IMU, Audio Amp, USB-C, yüksek akım pad'leri (sol/sağ kenar büyük lehim pad'leri — Proffieboard tarzı)
   - `L2`: Kesintisiz Referans Toprak (`Solid GND`)
   - `L3`: `3V3` ve `VBAT` güç poligonları + yüksek akım `PGND` dönüş yolu
   - `L4 (Bottom)`: microSD soketi, MOSFET'ler (`Q1, Q2`), SWD debug pad'leri, pasifler

---

## 4. STM32F411CEU6 Pin Haritası (Taslak)

| Çevre Birimi | Pinler | Bağlı Blok | Notlar |
|---|---|---|---|
| **SPI1** | `PA5 (SCK)`, `PA6 (MISO)`, `PA7 (MOSI)`, `PA4 (CS)` | `LSM6DSV16XTR` (IMU) | + `PB8 (INT1)` donanımsal clash/tap kesmesi |
| **SPI2** | `PB13 (SCK)`, `PB14 (MISO)`, `PB15 (MOSI)`, `PB12 (CS)` | `microSD` Soketi | DMA ile kesintisiz WAV okuma + `PB10 (SD_PWR_EN)` → `Q4 (AO3401A)` derin uyku güç kesme |
| **I2S3** | `PB3 (CK)`, `PB5 (SD)`, `PA15 (WS)` | `TAS2780RYAR` (Audio) | Circular DMA double-buffering (sıfır takılma) |
| **I2C1** | `PB6 (SCL)`, `PB7 (SDA)` | `TAS2780RYAR` + Ops. Mini OLED | Ses kontrolü + kenar pad üzerinden CFX tarzı 128×32 SSD1306 OLED desteği |
| **TIM1_CH1 (DMA)** | `PA8` | `SN74LVC1T45` → Blade DATA | 800 kHz WS2812B PWM+DMA sürücü + `PB0 (ADC1_IN8)` üzerinden **Blade ID** direnç okuma |
| **TIM2_CH2 (DMA)** | `PA1` | Crystal Chamber / Accent LED | Opsiyonel ikinci NeoPixel kanalı |
| **GPIO Out** | `PB1 (BLADE_PWR_EN)`, `PB2 (AUX_PWR_EN)`, `PB10 (SD_PWR_EN)` | `Q1 // Q2`, `Q3 (AO3400A)`, `Q4 (AO3401A)` | `Q1/Q2` için ayrı 22 Ω gate direnci + 100 kΩ pull-down; `Q4` microSD güç kesme |
| **GPIO In (EXTI)** | `PA0 (BTN_MAIN)`, `PA2 (BTN_AUX)` | Ana & Yardımcı Butonlar | Wake-up (`PA0`), ignition/blaster/lockup + kabza içi menü |
| **ADC1** | `PA3 (VBAT_SENSE)`, `PB0 (BLADE_ID)` | Gerilim Bölücü & Blade ID | Batarya yüzdesi + takılı bıçak algılama (10–100 kΩ direnç profili) |
| **USART1 (Ops.)** | `PA9 (TX)`, `PA10 (RX)` | Harici BLE Modül Pad'i | İstenirse kablosuz telefon uygulaması için tak-çalıştır BLE genişleme pad'i |
| **USB OTG FS** | `PA11 (DM)`, `PA12 (DP)` | `USB-C` Konnektörü | DFU bootloader + USB Mass Storage / Seri konsol |
| **SWD** | `PA13 (SWDIO)`, `PA14 (SWCLK)`, `NRST` | Test Pad'leri | ST-Link programlama ve canlı debug |

---

## 5. Kabza (Hilt) & İç Şasi (Chassis) Mekanik Tasarımı

- **Bıçak (Blade):** Dış çap **25 mm (1")**, et kalınlığı **2 mm** (iç çap **21 mm**) şeffaf/buzlu Polikarbonat (PC) boru (uzunluk: 85–90 cm) + **4× 144 LED/m WS2812B şerit** (kare/haç kesitli 360° dizilim, 5–8 mm dar PCB şerit veya ince difüzör filmi + ince PE köpük ile 21 mm iç çapa uyumlu) + 3D baskı uç kapak (tip).
- **Kabza (Hilt) Ölçü Hedefleri:**
  - Toplam uzunluk: **~270–290 mm**
  - Dış çap: **34–38 mm** (ergonomik kavrama)
  - İç kanal çapı: **27–28 mm** (21700 pil: Ø21.5 mm, 18650 pil: Ø18.5 mm; PCB: 20 mm genişlik; hoparlör: Ø28 mm)
  - Emitter (bıçak yuvası): **25.3 mm** iç çap, ≥ 45 mm derinlik + 2× M4 setuskur (retention screw)
  - Pommel (dip kapak): **28 mm bass hoparlör** için akustik ses odası (resonance chamber) + ses çıkış yarıkları
- **Üretim Formatı:** Parametrik Python CAD (`CadQuery` / `OpenSCAD`) veya FreeCAD/Fusion360 ile **STEP + STL** dışa aktarım (tüm parçalar destek gerektirmeden basılabilir toleranslarla: 0.25–0.3 mm boşluk).

---

## 6. Proje Fazları & Yol Haritası

1. **Faz 1 — Mimari & Tedarik Doğrulama (Aktif):** `DESIGN_SPEC.md`, tam Türkiye BOM (aktif + pasif + mekanik + pil/hoparlör/şerit) ve maliyet tablosu.
2. **Faz 2 — Devre Doğrulama (LTspice):** Paralel MOSFET (`Q1 // Q2`) anahtarlama & termal kayıp analizi, VBAT gerilim düşümü (15–22 A darbe altında LDO/MCU kararlılığı), 4 şerit paralel NeoPixel data sinyal bütünlüğü.
3. **Faz 3 — KiCad Şematik & 4-Katmanlı PCB Tasarımı:** `20 × 58 mm` 4-katmanlı kart, DRC/ERC temiz, 3D STEP modeli, JLCPCB/yerel üretim Gerber + Pick&Place paketi.
4. **Faz 4 — Mekanik Kabza & İç Şasi CAD:** Parametrik 3D kabza, çıkarılabilir iç şasi (18650/21700 + PCB + 28 mm hoparlör), bıçak pogo-pin tutucu, STL/STEP çıktıları.
5. **Faz 5 — STM32 Firmware (C/C++):** FreeRTOS veya bare-metal zamanlayıcı, TIM+DMA NeoPixel motoru, SPI+DMA WAV mikseri (hum + smooth-swing + clash), LSM6DSV16X açısal hız entegrasyonu.
6. **Faz 6 — Bring-Up & Demo:** Osiloskop/güç testi, kılıç montajı ve çalışma videosu.
