# Changelog

All notable changes to **ShroudHUD** are documented here.

## [4.1.0] - 2026-12-12
### Added
- **Bilingual English / Turkish UI (`i18n.py` + `🌐 EN / TR` Toggle):** Automatically launches in **English** on international Windows systems and **Turkish** on Turkish locales, with instant 1-click switching across the Live Corner HUD, Boss Mode cards, XP Delta advisor, Act 1–6 speedrun route, and `Ctrl + C` Item Analyzer.
- **English & Turkish Showcase Screenshots** in `README.md` and `README.tr.md`.

## [4.0.0] - 2026-12-12
### Added
- **Full 10-Class Support (`class_builds.py`):** Instant switching across all 10 *Path of Exile 2 (1.0)* classes (**Shadow [Infiltrator & Assassin], Duelist, Ranger, Huntress, Monk, Mercenary, Warrior, Sorceress, Witch, Druid**) directly from the sidebar or profile creator.
- **Class-Aware `Ctrl + C` Item Analyzer:** Dynamically scores items for Traps, Daggers/Poison, Melee Physical/Elemental, Bows, Spears, Crossbows, Spellcasters, and Minions/DoT — catching build-specific stat traps (e.g., Attack Damage on Sorceress, Spell Damage on Trapper/Warrior/Ranger) while preserving Crimson Iron Fractured Craft detection for all classes.
- **Class-Tailored One-Click `.filter` Loot Filter Generator:** Generates and installs class-specific `Leveling`, `Atlas`, and `Strict Endgame` filters highlighting each class's weapon bases (`Bows/Quivers`, `Crossbows`, `Spears`, `Quarterstaves`, `Swords`, `Maces`, `Wands/Staves/Sceptres/Foci`, `Traps/Daggers`).
- **Class-Aware Dynamic `F9` Vendor Regex, Milestones, Boss Rotations & Uncut Gem Guides.**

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
