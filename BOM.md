# Lightsaber Controller (4× NeoPixel) — Tam Türkiye BOM & Maliyet Tablosu

> **Proje:** `lightsaber-controller` (Backlog B1)  
> **Doğrulama Tarihi:** 2026-12-03  
> **Para Birimi:** TL (KDV dahil yaklaşık perakende fiyatlar)  
> **Not:** Aktif yarı iletkenler, koruma elemanları, kristal ve kritik konnektörler `e-komponent.com` canlı kataloğundan doğrulanmıştır. Pasifler, 4× NeoPixel şerit, 21700 pil, hoparlör ve polikarbonat boru Türkiye güncel piyasa ortalamalarıdır.

---

## 1. Maliyet Özeti (Tek Işın Kılıcı — 4× NeoPixel)

| Kategori | Açıklama | Birim Kart / Sistem (TL) | Not |
|---|---|---:|---|
| **A. PCB Aktif IC, Koruma & Konnektörler** | `e-komponent.com` canlı stok doğrulamalı 15 kalem (16 adet) | **2.106 TL** | %100 stokta doğrulandı (7–10 iş günü) |
| **B. PCB Pasifler (0402/0603 R, C, Bulk, LED)** | Direnç/kapasitör seti + 2× 100 µF VBAT + 2× 47 µF holdup | **~240 TL** | Özdisan / Direnc.net / yerel tedarik |
| **C. 4-Katmanlı PCB (20 × 58 mm, 2 oz dış)** | 1 adet birim payı *(5'li sipariş: ~1.600–1.800 TL)* | **~350 TL** | JLCPCB / yerel 4L üretim |
| **Alt Toplam — Kontrol Kartı (Soundboard)** | **1 adet montajlı kart maliyeti** | **~2.696 TL** | *İlk prototip (5'li PCB ile): ~3.950–4.150 TL* |
| **D. 4× NeoPixel Bıçak, Pil, Ses & Kablolama** | 4× 144 LED/m şerit, Molicel P42A, 28 mm hoparlör, 25 mm PC boru | **~6.320 TL** | 4× şerit tek başına ~4.600 TL (~%50 pay) |
| **E. 3D Baskı Kabza, İç Şasi & Bağlantı** | ~280 g PLA+/PETG + M4 setuskur + pirinç insert/vida | **~300 TL** | Kendi 3D yazıcısı ile malzeme maliyeti |
| **GENEL TOPLAM (1× Tam Işın Kılıcı)** | **4× NeoPixel, 21700 Pil, 4L Kart, 3D Kabza** | **~9.316 TL** | *İlk prototip 5'li PCB dahil: ~10.550–10.750 TL* |

> [!TIP]
> **Maliyet Optimizasyon Notu:** 4× 144 LED/m şerit LED (~4.600 TL) toplam proje bütçesinin yarısını oluşturur. İlk donanım/yazılım doğrulaması (Faz 5–6) sırasında önce **2× şerit (~2.300 TL)** ile başlayıp tüm sistemi test ettikten sonra aynı karta (hiçbir donanım değişikliği yapmadan, `Q1 // Q2` zaten 36 A hazır) 4 şeride çıkabilirsiniz.

---

## 2. Kategori A — PCB Aktif IC, Koruma & Konnektörler (`e-komponent.com` Doğrulamalı)

| Ref | Adet | Fonksiyon | MPN (Parça Kodu) | Üretici | Kılıf | Birim (TL) | Toplam (TL) | Stok & Alternatif Notu |
|---|---:|---|---|---|---|---:|---:|---|
| `U1` | 1 | Ana MCU (100 MHz M4F, 512K/128K) | `STM32F411CEU6` | STMicroelectronics | 48-UFQFPN (7×7) | 598,35 | 598,35 | Stokta (2.133 ad.) |
| `U2` | 1 | 6-Eksen IMU (±16g / ±4000 dps) | `LSM6DSV16XTR` | STMicroelectronics | LGA-14L (2.5×3) | 438,66 | 438,66 | Stokta (6.616 ad.) |
| `U3` | 1 | I2S Class-D Mono Ses Amfisi | `TAS2780RYAR` | Texas Instruments | 30-VQFN-HR (4×3.5) | 206,53 | 206,53 | Stokta (2.974 ad.) |
| `U4` | 1 | 1S Li-Ion 1.5 A Power-Path Şarj IC | `BQ24075RGTR` | Texas Instruments | 16-VQFN (3×3) | 172,53 | 172,53 | Stokta (1.499 ad.) |
| `U5` | 1 | 3.3 V / 1 A LDO Regülatör | `TLV75733PDBVR` | Texas Instruments | SOT-23-5 | 24,90 | 24,90 | Stokta! *(Pin uyumlu alt: `AP2112K-3.3TRG1`)* |
| `U6` | 1 | 3.3 V → VBAT Data Level Shifter | `SN74LVC1T45DBVR` | Texas Instruments | SOT-23-6 | 45,41 | 45,41 | Stokta (76.591 ad.) |
| `Q1` | 1 | Ultra-Düşük $R_{\text{DS(on)}}$ Bıçak Low-Side MOSFET (33 A Ta / 100 A Tc) | `CSD16325Q5` | Texas Instruments | 8-VSON-CLIP (5×6) | 221,47 | 221,47 | Stokta (2.1 mΩ @ 3.0 V! LTspice Rev2 onaylı) |
| `Q3` | 1 | Ops. Crystal / Accent LED MOSFET | `AO3400A` | Alpha & Omega | SOT-23-3 | 39,67 | 39,67 | Stokta (30 V 5.7 A) |
| `Q4, Q5` | 2 | microSD Uyku Güç Kesme & Ters Pil Koruması (P-MOSFET) | `AO3401A` | Alpha & Omega | SOT-23-3L | 38,10 | 76,20 | Stokta (30 V 4 A; `Q4`: `SD_PWR_EN`, `Q5`: mantık/ses ters polarite) |
| `J1` | 1 | USB-C 2.0 16-Pin Konnektör | `USB4105-GF-A` | GCT | SMD/TH 16-pin | 58,59 | 58,59 | Stokta! *(Alt: `UJ20-C-H-G-SMT-2A-P16-TR`)* |
| `J2` | 1 | microSD Kart Soketi | `MEM2052-00-195-00-A` | GCT | SMD 8+1 pin | 86,97 | 86,97 | Stokta (4.949 ad.) |
| `Y1` | 1 | 25 MHz ±10 ppm 12 pF Kristal | `Q 25,0-JXS11-12-10/10-FU-LF` | Jauch Quartz | 4-SMD (2016/2520) | 54,20 | 54,20 | Stokta (USB FS PLL için) |
| `D1` | 1 | USB 2.0 DP/DM + VBUS ESD Koruma | `USBLC6-2SC6` | STMicroelectronics | SOT-23-6 | 39,55 | 39,55 | Stokta |
| `D2` | 1 | NeoPixel Data Hattı 5 V TVS Diyot | `PESD5V0S1BAF` | Nexperia | SOD-323 | 30,03 | 30,03 | Stokta |
| `RT1` | 1 | 10 kΩ NTC Termistör (BQ24075 TS) | `NCP18XH103F03RB` | Murata | 0603 | 13,18 | 13,18 | Stokta |
| | | **Kategori A Toplamı** | | | | | **2.106,24 TL** | **Tümü stokta doğrulandı** |

---

## 3. Kategori B — PCB Pasif Komponentler (0402 / 0603 SMD)

> Özdisan, Direnc.net veya e-komponent üzerinden şerit (10–25'li paket) olarak temin edilir; kart başı tahmini toplam **~220 TL**.

| Ref | Adet | Değer / Özellik | Kılıf | Görev |
|---|---:|---|---|---|
| `C1–C16` | 16 | 100 nF 16 V X7R (%10) | 0402 / 0603 | STM32 VDD/VDDA, LSM6DSV16X, TAS2780, microSD, U6 decoupling |
| `C17–C21` | 5 | 1 µF 10 V X5R | 0402 / 0603 | TLV75733 giriş/çıkış, TAS2780 AVDD/IOVDD, BQ24075 |
| `C22–C24` | 3 | 4.7 µF 10 V X5R | 0603 | STM32 `VCAP1` (1×), BQ24075 IN / OUT / BAT |
| `C25–C28` | 4 | 10 µF 10 V X5R | 0603 / 0805 | TAS2780 PVDD yakın bypass, 3V3 rayı, VBAT |
| `C29, C30` | 2 | 22 pF 50 V C0G/NP0 (%5) | 0402 / 0603 | 25 MHz kristal yük kapasitörleri ($C_L = 12\text{ pF}$) |
| `C31, C32` | 2 | **100 µF 10 V Low-ESR** (MLCC 1206/1210 veya Polimer/Tantal B) | 1206 / Case-B | 15–22 A NeoPixel PWM darbesinde VBAT sarkma sönümleme |
| `R1, R2` | 2 | 5.1 kΩ (%1) | 0402 / 0603 | USB-C CC1 / CC2 pull-down (5 V 1.5 A/3 A kaynak algılama) |
| `R3, R4` | 2 | 22 Ω (%1) | 0402 / 0603 | `Q1` ve `Q2` ayrı MOSFET gate dirençleri (osilasyon önleyici) |
| `R5–R8` | 4 | 100 kΩ (%1) | 0402 / 0603 | VBAT ADC gerilim bölücü (2×), MOSFET gate pull-down, BOOT0 |
| `R9, R10` | 2 | 4.7 kΩ (%1) | 0402 / 0603 | I2C1 SCL / SDA pull-up (`TAS2780` kontrol) |
| `R11–R14` | 4 | 10 kΩ (%1) | 0402 / 0603 | microSD CS pull-up, NRST, CHG/PGOOD pull-up |
| `R15–R19` | 5 | 220 Ω – 330 Ω (%1) | 0402 / 0603 | 1× ana kart data seri direnci + 4× bıçak şerit giriş seri dirençleri |
| `R20, R21` | 2 | 590 Ω & 1.18 kΩ (%1) | 0402 / 0603 | `BQ24075` `ISET` (1.5 A şarj) & `ILIM` (1.5–1.8 A giriş) ayar dirençleri |
| `R22, R23` | 2 | 1 kΩ (%5) | 0402 / 0603 | Durum / Şarj LED akım sınırlama |
| `LED1, LED2` | 2 | 0603 SMD LED (Yeşil + Amber/Kırmızı) | 0603 | Güç / Şarj durumu göstergesi |

---

## 4. Kategori D — 4× NeoPixel Bıçak, Pil, Ses & Kablolama (Türkiye Piyasası)

| Kalem | Adet | Spesifikasyon | Tedarik Kanalı (TR) | Birim (TL) | Toplam (TL) | Kritik Mühendislik Notu |
|---|---:|---|---|---:|---:|---|
| **NeoPixel Şerit LED** | 4 m | `WS2812B` / `SK6812`, **144 LED/m**, 5 V, IP30 *(tercihen 5–8 mm dar PCB)* | Trendyol / Hepsiburada / Dora Led / Hazar Led | ~1.150 | ~4.600 | 4× 90 cm (≈520 LED) kare/haç dizilim; 21 mm iç çapa sığması için 5–8 mm dar şerit veya ince difüzör seçilmeli |
| **1S Li-Ion Pil** | 1 | **`Molicel P42A`** (veya `P45B` / `Samsung 40T`), **21700, 45 A CDR** | Pilburada / Pilpaketi / Pilvreni / N11 | ~420 | ~420 | 15–22 A tepe akım için yüksek CDR zorunlu; standart 15 A 18650 kullanılmamalı |
| **Yüksek Akımlı Pil Kontağı** | 2 | `Keystone 209` tipi yaprak yay kontak çifti (veya bakır/nikel yüksek akım kontak) | Özdisan / Yerel pil mağazaları | ~60 | ~120 | Yaylı standart plastik yuvalar >10 A'de erir; mutlaka düşük dirençli yaprak kontak kullanılmalı |
| **Bass Hoparlör** | 1 | **28 mm çap, 4 Ω, 3 W** mini bass hoparlör | Voltaj.net / Görsel Elektronik / Trendyol | ~120 | ~120 | Pommel akustik odasına silikon contayla sıkı oturtulmalı |
| **Bıçak Borusu** | 1 m | **25 mm dış çap × 2 mm et kalınlığı (21 mm iç çap) Polikarbonat (PC) Boru** | Reklammalzemesi / Töreçi / Hepsiburada | ~300 | ~300 | **Akrilik/Pleksi değil, Polikarbonat** olmalı (akrilik darbede kırılır) |
| **Difüzör & Uç Kapak** | 1 set | İnce PE difüzör köpük / difüzör film + 3D baskı şeffaf/beyaz tip | Yapı market / 3D baskı | ~80 | ~80 | 4 şeritte 21 mm iç çap sıkı olduğundan 1–1.5 mm ince difüzör filmi önerilir |
| **Bıçak Konnektörü** | 1 set | Yüksek akımlı çoklu Pogo-Pin adaptör PCB (veya XT30/XT60 + 3-pin JST) | KiCad özel 2L mini PCB + pogo pinler | ~250 | ~250 | 15–22 A için ≥5× paralel VBAT+ ve ≥5× paralel GND pogo-pin (her biri 3–4 A) |
| **Butonlar + microSD** | 1 set | 2× 8–12 mm Momentary Buton + 1× 16/32 GB Class 10 microSD | Yerel elektronik / Pazaryeri | ~250 | ~250 | Ana buton (`PA0` wake-up) + Aux buton (`PA2`) |
| **Kablolama & Sarf** | 1 set | 14–16 AWG silikon kablo (VBAT/BLADE) + 26 AWG sinyal kablosu + makaron | Robotistan / Direnc.net | ~180 | ~180 | 20 A güç yolunda min. 16 AWG (tercihen 14 AWG) silikon kablo |
| | | **Kategori D Toplamı** | | | **~6.320 TL** | |

---

## 5. Kategori E — 3D Baskı Kabza & İç Şasi Mekanik

| Kalem | Adet | Spesifikasyon | Tedarik | Toplam (TL) |
|---|---:|---|---|---:|
| **3D Baskı Filament** | ~280 g | PLA+ veya PETG (Kabza dış gövde + Emitter + Pommel + Çıkarılabilir İç Şasi) | Yerel filament (~700 TL/kg) | ~200 TL |
| **Bağlantı Elemanları** | 1 set | 2× M4×6 mm setuskur (bıçak sabitleme) + M2.5/M3 pirinç heat-set insert + imbus vida | Hırdavat / Pazaryeri | ~100 TL |
| | | **Kategori E Toplamı** | | **~300 TL** |
