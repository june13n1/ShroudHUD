<div align="center">

![ShroudHUD — Path of Exile 2 Shadow Companion](assets/hero_banner.jpg)

# ⚔️ ShroudHUD
### *Path of Exile 2 (1.0 — Conquerors of Wraeclast)* — Tüm 10 Sınıf İçin Canlı Oyun İçi Speedrun HUD & Rehber

**Diller:** [English (README.md)](README.md) | **Türkçe**

</div>

---

**ShroudHUD**, **Path of Exile 2 Versiyon 1.0 (*Conquerors of Wraeclast*)** sezonundaki **tüm 10 sınıf** (*Shadow, Duelist, Ranger, Huntress, Monk, Mercenary, Warrior, Sorceress, Witch, Druid*) için tasarlanmış canlı masaüstü & oyun içi speedrun HUD aracıdır.

Sol menüden sınıfını değiştirdiğin saniye **`F9` Dinamik Vendor Regex**, **`Ctrl + C` Eşya Analizörü**, **Tek Tık `.filter` Loot Filter**, **Uncut Gem Rehberi**, **Boss Rotasyonu** ve **Seviye Kırılımları** seçtiğin sınıfa göre otomatik uyarlanır!

---

## 📸 Uygulama İçi Gerçek Ekran Görüntüleri

<div align="center">

### Kompakt Oyun İçi Köşe HUD (Boss Modu + Canlı `Ctrl + C` Fractured Craft Uyarısı)
<img src="assets/screenshot_hud_boss.png" alt="ShroudHUD Canlı Oyun İçi Boss Modu HUD" width="540" />

| Canlı Speedrun Kontrol Merkezi & Act 1–6 Rotası | `Ctrl + C` Eşya Analizörü & Tek Tık Loot Filter |
| :---: | :---: |
| ![Ana Pencere](assets/screenshot_main.png) | ![Eşya Analizi ve Loot Filter](assets/screenshot_analyzer.png) |

</div>

---

## ✨ Özellikler

- **⚡ Canlı `Client.txt` Bölge & Seviye Takibi:** Steam ve Standalone `Client.txt` dosyasını otomatik bulur; girdiğin her haritada ne yapman gerektiğini, yön ipucunu, Act split sürelerini ve ölüm günlüğünü anlık günceller.
- **🧭 XP Ceza / Tempo Uyarıcısı:** Karakter seviyeni `Generating level XX area` ile karşılaştırır; gerideysen *"Mavi paketleri kes"*, öndeysen *"Her şeyi atla, direkt koş!"* uyarısı verir.
- **💀 Otomatik Boss Arena Modu:** *Count Geonor, Rattlecage, Jamanra, Ignagduk, Doryani, Thrax, The Beast* bölgelerine girdiğin saniye HUD **Boss Moduna** geçer (gerekli Direnç/Charm + tek atan mekanik kaçışı + kombo kartı).
- **🔒 Tıklama Geçirgen Köşe HUD (`F8`):** Çerçevesiz, sürüklenebilir, yarı şeffaf köşe barı; **Click-Through (`WS_EX_TRANSPARENT`)** açıkken faren HUD'ın içinden direkt oyuna tıklar.
- **🔍 `Ctrl + C` Anlık Eşya Analizörü (`F6` veya Otomatik):** Oyunda eşya üstünde `Ctrl + C` yaptığında 1 saniyede puanlar, tuzak stat hatalarını (*"Spell/Melee Damage tuzağını etkilemez!"*) yakalar ve **3 İyi + 1 Ölü Modlu Crimson Iron (Fractured Craft) adaylarını** bildirir.
- **🎯 Tek Tıkla PoE 2 `.filter` Loot Filter Kurucu:** *Act 1–6 Hızlı Koşu*, *Erken Atlas* ve *Sıkı Endgame* filtrelerini OneDrive uyumlu gerçek `Documents\My Games\Path of Exile 2` klasörüne tek tıkla kurar.
- **📋 Seviyeye Özel Dinamik Vendor Regex (`F9`):** Act 1 (`Clamping Trap`) → Lv 16 (`Urn Trap`) → Act 3–4 (`CDR / Spirit`) → Lv 52+ (`Cluster Trap`) için seviyene göre otomatik güncellenen satıcı Regex'ini kopyalar.
- **🏰 Conquerors of Wraeclast Paneli:** 3 Commander görev geri sayım sayaçları, 8 saatlik Faction Cooldown sayacı ve taktik birlik eşleştirme matrisi.
- **👤 Çoklu Profil, Sistem Tepsisi (Tray) & Sesli Uyarılar:** Tüm kayıtların `%APPDATA%\ShroudHUD` altında güvenle saklanır.

---

## ⌨️ Oyun İçi Global Kısayollar

> **Önemli:** HUD'un oyunun üzerinde görünmesi için PoE 2 içinde `Settings → Graphics → Display Mode → Windowed Fullscreen` seçili olmalıdır.

| Kısayol | İşlev |
| :---: | :--- |
| **`F6`** *(veya `Ctrl + C`)* | Panodaki PoE 2 eşyasını anlık analiz et ve HUD'da göster |
| **`F7`** | **Kompakt Oyun İçi Köşe HUD** ↔ **Tam Rehber Penceresi** geçişi |
| **`F8`** | **Click-Through (Tıklama Kilidi)** aç / kapa |
| **`F9`** | Seviyene özel **Dinamik Vendor Regex** kopyala (`Ctrl + F` → `Ctrl + V`) |
| **`F10`** | Bir sonraki Speedrun adımına manuel geç |

---

## 🚀 Kurulum

### Seçenek 1: Hazır `.exe` (Python Gerektirmez)
1. [GitHub Releases](../../releases) sayfasından `ShroudHUD.exe` dosyasını indir.
2. Çift tıkla — ayarların ve profillerin otomatik olarak `%APPDATA%\ShroudHUD` içine kaydedilir.

### Seçenek 2: Kaynak Koddan Çalıştırma (Windows 10/11)
```powershell
git clone https://github.com/june13n1/ShroudHUD.git
cd ShroudHUD
pip install -r requirements.txt
```
- **Hemen Başlat:** `ShroudHUD.bat` dosyasına çift tıkla (veya `pythonw ShroudHUD.pyw`).
- **Masaüstü Kısayolu Oluştur:** `python create_shortcut.py`
- **Kendi `.exe` Dosyanı Üret:** `pip install pyinstaller` ardından `python build_exe.py`

---

## 🛡️ GGG Kurallarına Uyum & Feragatname

- **%100 Ban Riski Yoktur:** ShroudHUD oyun belleğini (RAM) **asla okumaz**, DLL enjekte etmez, oyun dosyalarını değiştirmez ve otomatik tuş/makro basmaz. Yalnızca resmi `logs/Client.txt` metin dosyasını okur, senin `Ctrl + C` ile kopyaladığın eşya metnini analiz eder ve resmi `.filter` dosyalarını oluşturur.
- **Feragatname:** Bu proje topluluk tarafından geliştirilmiş gayriresmî bir araçtır; Grinding Gear Games ile bağlantılı değildir veya desteklenmemektedir.
