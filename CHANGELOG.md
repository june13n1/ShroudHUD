# Changelog

All notable changes to **ShroudHUD** are documented here.

## [3.0.0] - 2026-12-11
### Added
- **Live `Client.txt` Tracker:** Real-time zone entry, area level, character level-up, and death tracking (100% GGG ToS-safe).
- **Compact In-Game Corner HUD:** Frameless, draggable, always-on-top overlay with Win32 Click-Through (`WS_EX_TRANSPARENT`) toggle (`F8`).
- **XP Delta / Pace Warning:** Compares character level against `Generating level XX area` to warn when under-leveled or advise full-skipping when over-leveled.
- **Automatic Boss Arena Mode:** Displays required elemental resistances, Charms, lethal one-shot dodge cues, and Shadow trap rotations for major Act 1–6 & Trial bosses.
- **`Ctrl + C` Clipboard Item Analyzer (`F6` / Auto):** Evaluates traps, daggers, boots, armor, and jewelry for Infiltrator Trapper / Assassin, catches common trap stat traps (Spell/Melee damage), and flags 3-good + 1-dead mod **Crimson Iron Fractured Craft** candidates.
- **One-Click PoE 2 `.filter` Loot Filter Installer:** Generates and installs `Leveling`, `Atlas`, and `Strict Endgame` Shadow Trapper filters directly to the real Windows `Documents\My Games\Path of Exile 2` folder (OneDrive-aware via `SHGetFolderPathW`).
- **Dynamic Level-Aware Vendor Regex (`F9`):** Automatically adjusts vendor search regex for Act 1 (`Clamping Trap`), Lv 16 (`Urn Trap`), Act 3–4 (`CDR / Spirit`), and Lv 52+ (`Cluster Trap`).
- **Conquerors of Wraeclast Panel:** 3 Commander countdown timers, 8-hour Faction swap cooldown timer, and tactical troop counter matrix.
- **Multi-Profile Support & System Tray:** Independent Act 1–6 checklists, split timers, death logs, and optional gentle audio alerts stored cleanly in `%APPDATA%\ShroudHUD`.
- **Packaging & CI:** Added `ShroudHUD.bat`, `create_shortcut.py`, `build_exe.py` (PyInstaller), unit test suite, and GitHub Actions CI/Release workflow.
