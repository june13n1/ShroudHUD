<div align="center">

![ShroudHUD — Path of Exile 2 Shadow Companion](assets/hero_banner.jpg)

# ⚔️ ShroudHUD
### Live Speedrun HUD, Act 1–6 Tracker & All-10-Class Companion for *Path of Exile 2 (1.0 — Conquerors of Wraeclast)*

[![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6?style=flat-square&logo=windows)](#installation)
[![Classes](https://img.shields.io/badge/PoE%202%201.0-All%2010%20Classes-8a6d2b?style=flat-square)](#supported-classes-10--all-10-classes)
[![License: MIT](https://img.shields.io/badge/License-MIT-d4af37?style=flat-square)](LICENSE)
[![ToS Safe](https://img.shields.io/badge/GGG%20ToS-100%25%20Safe%20(Log%20Only)-22c55e?style=flat-square)](#tos-compliance--disclaimer)

**Languages:** English | [Türkçe (README.tr.md)](README.tr.md)

</div>

---

**ShroudHUD** is a lightweight, dark-fantasy desktop companion and live in-game corner HUD built for **all 10 classes** in **Path of Exile 2 Version 1.0 (*Conquerors of Wraeclast*)** — with deep built-in guides, class-aware item analysis, dynamic vendor regex, and one-click `.filter` generation.

It watches the official `Client.txt` log file in real time to guide you through **Acts 1–6** at maximum speed without missing a single permanent passive point, Spirit boss, resistance bonus, or Ascendancy trial — and carries straight into **Atlas Endgame** (`Izaro's Prototype`, 6 Charm slots, 3 Commanders, and *Crimson Iron* Fractured crafting).

---

## 🎭 Supported Classes (1.0 — All 10 Classes)

Switch classes anytime from the sidebar — **HUD milestones, Boss rotations, `F9` Dynamic Vendor Regex, `Ctrl + C` Item Analyzer, Uncut Gem tiers, and One-Click `.filter` Loot Filters** adapt instantly:

| Class | Starter Archetype | Ascendancies (1.0) |
| :--- | :--- | :--- |
| **Shadow** | Infiltrator (Traps) & Assassin (Dagger/Poison) | Infiltrator, Assassin |
| **Duelist** | Cyclone Whirlcutter / Sword Physical | Knight, Weapon Master |
| **Ranger** | Lightning Arrow + Lightning Rod | Deadeye, Pathfinder |
| **Huntress** | Lightning Spear / Frenzy | Amazon, Spirit Walker, Ritualist |
| **Monk** | Ice Strike + Tempest Bell | Invoker, Martial Artist, Acolyte of Chayula |
| **Mercenary** | Galvanic Shards / Shockburst Crossbow | Tactician, Witchhunter, Gemling Legionnaire |
| **Warrior** | Rolling Slam / Boneshatter / Earthquake | Titan, Warbringer, Smith of Kitava |
| **Sorceress** | Spark + Flame Wall / Comet | Stormweaver, Chronomancer, Disciple of Varashta |
| **Witch** | Essence Drain + Contagion / Minions | Infernalist, Blood Mage, Lich |
| **Druid** | Werewolf Shred / Nature & Storm | Shaman, Oracle |

---

## 📸 Real In-App Screenshots

<div align="center">

### Compact In-Game Corner HUD (Boss Mode + Live `Ctrl + C` Fractured Craft Alert)
<img src="assets/screenshot_hud_boss_en.png" alt="ShroudHUD Live In-Game Boss Mode HUD (English)" width="540" />

| Live Speedrun Control Center & Act 1–6 Tracker | `Ctrl + C` Item Analyzer & One-Click Loot Filter |
| :---: | :---: |
| ![Main Window](assets/screenshot_main_en.png) | ![Item Analyzer & Loot Filter](assets/screenshot_analyzer_en.png) |

</div>

---

## ✨ Key Features

- **⚡ Real-Time `Client.txt` Zone & Level Tracker:** Auto-detects Steam and Standalone `Client.txt` paths; updates your active zone instructions, compass direction tips, Act split times, and death log automatically.
- **🧭 Live XP Delta / Pace Advisor:** Compares your character level against `Generating level XX area` and tells you instantly whether to farm Magic packs (`⚠️ Under-leveled`) or sprint straight to the exit (`🏃 Over-leveled`).
- **💀 Automatic Boss Arena Mode:** Entering major campaign/trial boss zones (*Count Geonor, Rattlecage, Jamanra, Ignagduk, Doryani, Thrax, The Beast*) switches the HUD into **Boss Mode** with required Resistances/Charms, lethal one-shot dodge cues, and Shadow trap rotations.
- **🔒 Click-Through Corner Overlay (`F8`):** Frameless, draggable, semi-transparent always-on-top HUD using Win32 `WS_EX_TRANSPARENT` so mouse clicks pass straight through into Path of Exile 2 during combat.
- **🔍 `Ctrl + C` Clipboard Item Analyzer (`F6` / Auto):** Press `Ctrl + C` on any item in-game to score it for Shadow in 1 second — catches trap stat mistakes (*"Spell/Melee Damage does not scale traps!"*) and flags **3-Good + 1-Dead Mod Crimson Iron (Fractured Craft) candidates**.
- **🎯 One-Click PoE 2 `.filter` Loot Filter Installer:** Installs custom Shadow Trapper `.filter` presets (*Leveling*, *Atlas*, *Strict Endgame*) directly into your real Windows `Documents\My Games\Path of Exile 2` folder (including OneDrive-redirected folders).
- **📋 Dynamic Level-Aware Vendor Regex (`F9`):** Copies the optimal vendor `Ctrl + F` regex for your current level (*Act 1 Clamping Trap → Lv 16 Urn Trap → Act 3–4 CDR/Spirit → Lv 52+ Cluster Trap*).
- **🏰 Conquerors of Wraeclast Panel:** 3 Commander mission countdown timers, 8-hour Faction swap cooldown tracker, and tactical troop counter matrix.
- **👤 Multi-Profile, Bilingual UI (`🌐 EN / TR`), System Tray & Audio Chimes:** Automatically opens in **English** on international Windows systems (or **Turkish** on `tr` locales) with a 1-click header toggle; all profiles and settings are saved cleanly in `%APPDATA%\ShroudHUD`.

---

## 🎨 Built-In Visual Guides

<details>
<summary><b>Click to preview included tactical infographics</b></summary>

| 4-Step Infiltrator Trap Combo | Endgame `Izaro's Prototype` Engine |
| :---: | :---: |
| ![Combo Infographic](assets/combo_infographic.jpg) | ![Izaro's Prototype Blueprint](assets/izaros_blueprint.jpg) |

</details>

---

## ⌨️ In-Game Global Hotkeys

> **Important:** Set Path of Exile 2 to `Settings → Graphics → Display Mode → Windowed Fullscreen` so the HUD renders above the game.

| Hotkey | Action |
| :---: | :--- |
| **`F6`** *(or `Ctrl + C`)* | Analyze copied Path of Exile 2 item from clipboard & show HUD verdict |
| **`F7`** | Toggle between **Compact In-Game Corner HUD** and **Full Guide Window** |
| **`F8`** | Toggle **Click-Through Lock** (mouse clicks pass straight through HUD to the game) |
| **`F9`** | Copy level-aware **Dynamic Vendor Regex** to clipboard (`Ctrl + F` → `Ctrl + V` at vendor) |
| **`F10`** | Manually advance to the next Speedrun route step |

---

## 🚀 Installation

### Option 1: Standalone `.exe` (No Python Required)
1. Download `ShroudHUD.exe` from the [GitHub Releases](../../releases) page.
2. Double-click `ShroudHUD.exe` (your profiles and settings are saved automatically in `%APPDATA%\ShroudHUD`).

### Option 2: Run from Python Source (Windows 10/11)
```powershell
git clone https://github.com/june13n1/ShroudHUD.git
cd ShroudHUD
pip install -r requirements.txt
```
- **Run immediately:** Double-click `ShroudHUD.bat` (or run `pythonw ShroudHUD.pyw`).
- **Create Desktop Shortcut:** Run `python create_shortcut.py`.
- **Build your own `.exe`:**
  ```powershell
  pip install pyinstaller
  python build_exe.py
  ```

---

## 🧪 Running Tests

```powershell
python -m unittest discover -s tests -v
```

---

## 🛡️ ToS Compliance & Disclaimer

- **100% Grinding Gear Games ToS-Safe:** ShroudHUD **never** reads game memory (RAM), never injects DLLs, never modifies game files, and never automates inputs or macros. It strictly reads the official plain-text `logs/Client.txt` file, evaluates text you manually copy with `Ctrl + C`, and writes standard `.filter` files to `Documents\My Games\Path of Exile 2`.
- **Disclaimer:** This project is an unofficial fan-made companion tool and is **not affiliated with, endorsed by, or sponsored by Grinding Gear Games**. *Path of Exile 2* and all related assets and trademarks belong to Grinding Gear Games.

---

## 📄 License

Licensed under the [MIT License](LICENSE).
