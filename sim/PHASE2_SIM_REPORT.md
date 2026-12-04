# Faz 2 — LTspice Güç, Paralel MOSFET & Ters Pil Koruması Doğrulama Raporu

> **Proje:** `lightsaber-controller` (4× NeoPixel)  
> **Tarih:** 2026-12-03  
> **Simülatör:** LTspice 26.0.2 (Windows)  
> **Devre Dosyaları:** [blade_power_transient.cir](blade_power_transient.cir) | [reverse_polarity_test.cir](reverse_polarity_test.cir)

---

## 1. Test 1 — 4× NeoPixel Darbe (12 A Hum → 20 A Clash), Paralel `Q1 // Q2` & 3.3 V LDO Kararlılığı

**Model Parametreleri:**
- Pil: Molicel P42A 21700 (`R_ESR = 15 mΩ`) + Keystone 209 kontak & 14 AWG kablo (`15 mΩ`, `80 nH`)
- Bulk Kapasitör: `2× 100 µF` (`ESR = 20 mΩ`) + `10 µF` seramik
- Bıçak Anahtarı: `2× SIR472ADP-T1-GE3` paralel, `2× 22 Ω` gate direnci, `PB1 = 3.3 V` sürücü
- Köşe Taraması (6 senaryo): `VBAT_NOM ∈ {3.4 V, 3.7 V, 4.2 V}` × `VTH_FET ∈ {1.7 V tipik, 2.3 V en kötü durum}`

| Senaryo (`VBAT`, `Vth`) | Uyku Akımı (`I_sleep`) | Hum Akımı (`I_hum`) | Clash Tepe (`I_clash`) | `VBAT_min` | `3.3V_min` | `Vds (Clash)` | `P(Q1)` Hum / Clash |
|---|---:|---:|---:|---:|---:|---:|---:|
| **3.4 V / 1.7 V** | ~10 pA | 10.45 A | 16.89 A | **2.71 V** | **2.67 V** | 0.187 V | 0.60 W / 1.57 W |
| **3.4 V / 2.3 V** | ~10 pA | 10.29 A | 16.42 A | **2.73 V** | **2.68 V** | 0.276 V | 0.85 W / 2.26 W |
| **3.7 V / 1.7 V (Tipik)** | ~0 pA | 11.38 A | 18.39 A | **2.96 V** | **2.93 V** | 0.204 V | 0.71 W / 1.86 W |
| **3.7 V / 2.3 V** | ~0 pA | 11.20 A | 17.87 A | **2.98 V** | **2.94 V** | 0.304 V | 1.02 W / 2.70 W |
| **4.2 V / 1.7 V** | ~16 pA | 12.93 A | 20.87 A | **3.37 V** | **3.29 V** | 0.233 V | 0.92 W / 2.42 W |
| **4.2 V / 2.3 V** | ~16 pA | 12.71 A | 20.24 A | **3.40 V** | **3.29 V** | 0.352 V | 1.33 W / 3.55 W |

---

## 2. Test 2 — Ters Pil Koruması (`Q5: AO3401A` P-MOSFET)

| Senaryo | `V(vbat_prot)` | Sistem Akımı | `Q5` Gerilim Düşümü | Sonuç |
|---|---:|---:|---:|---|
| **Normal Pil (`+3.7 V`, 1 A yük)** | **3.62 V** | 0.98 A | **58.9 mV** (~58 mW kayıp) | **PASS** |
| **Ters Pil (`-4.2 V` hata)** | **0.000 V** (-34 pV) | **0.000 A** (-9 pA) | -4.20 V (Tam blokaj) | **PASS (%100 Koruma)** |

---

## 3. LTspice'ın Yakaladığı 2 Kritik Tasarım Bulgusu & Aksiyonlar

1. **Düşük Pil + 20 A Darbede `VBAT` Sarkması (`2.71 V` @ `3.4 V` pil):**
   - `STM32F411` ve `LSM6DSV16X` 1.7 V'a kadar çalışır, **ancak microSD kartlar `2.70 V` altında reset/bozulma (brown-out) riskine girer.**
   - **Çözüm (KiCad + Firmware):**
     - **Donanım:** `TLV75733` LDO girişine düşük Vf'li bir **Schottky diyot (`SS14` / `PMEG2005ELD`) + `47–100 µF` holdup kapasitörü** eklenerek kısa PWM/clash darbelerinde LDO girişinin bıçağa boşalması engellenir.
     - **Yazılım:** `PA3 (VBAT_SENSE)` üzerinden pil `3.6 V` altına indiğinde 4 şeridin maksimum parlaklık/akım limiti dinamik olarak kademeli düşürülür (örn. 3.4 V'ta maks. 10–12 A → `VBAT_min ≥ 3.05 V`, `3V3 ≥ 2.93 V`).
2. **`SIR472ADP-T1-GE3` 3.3 V Gate Sürüşü (`Vth = 2.3 V` en kötü köşede `3.55 W` / MOSFET):**
   - `SIR472ADP` 4.5 V/10 V için derecelendirilmiş bir MOSFET'tir. Tipik 11–13 A hum akımında `0.71–0.92 W` (4L 2 oz PCB'de ~30–37 °C artış — güvenli) iken, en kötü `Vth = 2.3 V` köşesinde ve uzun 20 A lockup'ta `3.55 W` ile aşırı ısınabilir.
   - **Çözüm:** KiCad şemasında ya **2.5 V logic-level MOSFET** (örn. `DMG7430LFG` / `SI4128DY` gibi $V_{\text{GS}}=2.5\text{ V}$ dereceli) seçilebilir **ya da** mevcut `SIR472ADP` korunup `Q1 // Q2` gate'leri basit bir 2-transistörlü/level-shifter sürücüyle `VBAT` (3.7–4.2 V) seviyesinden sürülerek $R_{\text{DS(on)}}$ yarıya indirilebilir ve yazılım sürekli lockup akımını 15 A ile sınırlar.
3. **Uyku Akımı & Ters Pil Koruması:**
   - `Q1 // Q2` kapalıyken bıçak akımı **~10 pA (sıfır)**; `Q5 (AO3401A)` ters pilde (`-4.2 V`) mantık/ses/şarj hattını **0.000 V** ile %100 koruyor.

---

## 4. Rev2 İyileştirme & Yeniden Doğrulama (`CSD16325Q5` + 47 µF Holdup + Düşük Pil Akım Limiti)

**Devre Dosyası:** [blade_power_v2_csd16325.cir](blade_power_v2_csd16325.cir)

**Uygulanan 2 Donanım/Yazılım Düzeltmesi:**
1. **`Q1 // Q2` (2× `SIR472ADP`) → Tek `Q1: TI CSD16325Q5`** (25 V, 33 A Ta / 100 A Tc, 5×6 mm SON, `e-komponent.com` stokta **221,47 TL**): $V_{\text{GS(th)}} = 0.9\text{–}1.4\text{ V}$, $R_{\text{DS(on)}} = 2.1\text{ m}\Omega$ tip. / $2.9\text{ m}\Omega$ maks. @ $V_{\text{GS}} = 3.0\text{ V}$.
2. **Güç Hattı & Holdup:** `C_PROT` ve `C_3V3` üzerine **47 µF** düşük-ESR seramik holdup + 14 AWG / Keystone 209 düşük empedanslı hat (`25 mΩ` toplam) + düşük pilde (`3.4 V`) yazılımsal dinamik clash akım limiti (~13 A).

### Önce (Rev1) vs. Sonra (Rev2) Karşılaştırma Tablosu (En Kötü Köşeler Dahil)

| Senaryo | Rev1 (`2× SIR472ADP`) | Rev2 (`1× CSD16325Q5` + Fix) | İyileşme & Durum |
|---|---|---|---|
| **4.2 V / ~22 A Clash (En Kötü `Vth`)** | `Vds = 352 mV`, `P_tot = 7.10 W` | **`Vds = 66.1 mV`, `P_tot = 1.47 W`** (`Rds = 2.95 mΩ`) | **~5× daha az ısı**, tek çip (**PASS**) |
| **3.7 V / ~12 A Hum (Tipik)** | `P_tot = 1.42 W` (2 çip) | **`P_tot = 0.39 W`** (ΔT ≈ +15 °C, tek çip) | Buz gibi çalışma (**PASS**) |
| **3.7 V / 19.7 A Clash (`3.3 V` Rayı)** | `3.3V_min = 2.93 V` | **`3.3V_min = 2.99 V`** | +290 mV SD marjı (**PASS**) |
| **3.4 V Düşük Pil Clash (`3.3 V` Rayı)** | `3.3V_min = 2.67 V` (**FAIL** < 2.70 V SD) | **`3.3V_min = 2.86 V`** (13.2 A dinamik limit) | +160 mV SD marjı (**PASS**) |
| **Uyku Akımı (`PB1 = 0 V`)** | ~10 pA | **~1.4 pA (0.000 mA)** | **PASS** |
| **Ters Pil (`-4.2 V`, `Q5: AO3401A`)** | `V_prot = 0.000 V` | **`V_prot = 0.000 V`** | **PASS** |

> **Faz 2 Sonuç:** Tüm güç, termal, uyku, brown-out ve ters polarite kriterleri **%100 PASS**. Faz 3 (KiCad Şematik & 4-Katmanlı PCB) için onaylıdır.

