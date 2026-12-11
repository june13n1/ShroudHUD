# -*- coding: utf-8 -*-
"""
ShroudHUD v4.1 — Bilingual Localization Engine (English / Turkish)
Auto-detects Windows locale on first launch (English for international users, Turkish for tr_* locales)
and allows instant 1-click switching via the header button.
"""

import locale


def detect_default_language() -> str:
    try:
        loc = (locale.getdefaultlocale()[0] or "").lower()
        if loc.startswith("tr"):
            return "tr"
    except Exception:
        pass
    return "en"


UI_STRINGS = {
    "en": {
        "win_title": "ShroudHUD v4.1 — Path of Exile 2 (1.0) All-Class Speedrun Companion",
        "header_title": "⚔️ SHROUDHUD v4.1 — PATH OF EXILE 2 (1.0) ALL-CLASS COMPANION",
        "header_sub": "All 10 Classes • Live Client.txt Tracker • Boss Mode • Ctrl+C Item Analyzer • Loot Filter",
        "btn_hud": "🚀 In-Game HUD (F7)",
        "btn_sound_on": "🔔 Sound",
        "btn_sound_off": "🔕 Muted",
        "btn_pin_off": "📌 Stay on Top",
        "btn_pin_on": "📌 Pinned",
        "btn_lang": "🌐 EN",
        "nav": [
            "⚡  Live Speedrun && Splits",
            "🔍  Item Analyzer && Loot Filter",
            "🏰  Conquerors && Timers",
            "🏠  Overview && Milestones",
            "⚔️  Combos, Gems && Uncut",
            "🌟  Ascendancy && Passives",
            "✅  Act 1–6 Checklist",
            "⚙️  Endgame && Troubleshoot",
        ],
        "side_progress_title": "<b>Act 1–6 Progress</b>",
        "side_progress_done": "{done} / {total} completed",
        "side_hotkeys": (
            "<b>Global Hotkeys:</b><br>"
            "• <b>F6</b> / Ctrl+C: Analyze Item<br>"
            "• <b>F7</b>: Live HUD ↔ Full Guide<br>"
            "• <b>F8</b>: Click-Through Lock<br>"
            "• <b>F9</b>: Dynamic Vendor Regex<br>"
            "• <b>F10</b>: Next Route Step"
        ),
        # HUD strings
        "prio_MUST": "🔥 MUST / BONUS",
        "prio_BOSS": "💀 BOSS",
        "prio_TOWN": "🏘️ PIT-STOP",
        "prio_RUN": "🏃 RUN — SKIP",
        "hud_claimed": "✓ Claimed",
        "hud_dir": "🧭 Layout: ",
        "hud_skip": "⚡ Pace: ",
        "hud_next": "➜ Next: ",
        "hud_boss_title": "💀 BOSS MODE: ",
        "hud_boss_dodge": "⚠️ Dodge: ",
        "hud_boss_combo": "⚔️ Combo ({cls}): ",
        "hud_ms_now": "🎯 NOW: ",
        "hud_ms_next": "🎯 (Lv {lv}): ",
        "hud_btn_regex": "📋 F9 Regex",
        "hud_btn_lock": "🔒 F8 Lock",
        "hud_btn_guide": "📖 F7 Guide",
        "hud_footer": "{status} • F6 Item | F7 Guide | F8 Lock | F9 Regex | F10 Next",
        "status_live": "🟢 Client.txt Live",
        "status_wait": "🟡 Waiting for Client.txt",
        # Main Live Page
        "p0_title": "⚡ Live In-Game Speedrun HUD, XP Pace & Act Splits",
        "p0_card_title": "🚀 Quick Start (Set PoE 2 → Windowed Fullscreen)",
        "p0_card_body": (
            "• <b>F7</b>: Toggle compact corner HUD (Zone + XP Delta + Auto Boss Mode). <b>F8</b>: Click-Through lock.<br>"
            "• <b>F9</b>: Copies class & level-aware <b>Dynamic Vendor Regex</b> to clipboard (<code>Ctrl+F → Ctrl+V</code>).<br>"
            "• <b>Ctrl + C (or F6)</b>: Instantly scores any item for your class & detects <b>Crimson Iron Fractured</b> candidates!"
        ),
        "p0_launch_btn": "🚀 LAUNCH IN-GAME LIVE HUD (F7)",
        "p0_timer_run": "Running",
        "p0_timer_pause": "Paused",
        "p0_btn_timer": "▶/⏸ Stopwatch",
        "p0_btn_reset": "↺ Reset",
        "p0_client_title": "📂 Path of Exile 2 Client.txt Connection",
        "p0_btn_browse": "📂 Browse",
        "p0_preview_title": "📍 Active Speedrun Step & Live Simulator",
        "p0_splits_title": "🏁 Act Split Times",
        "p0_deaths_title": "💀 Death Log (Death Tracker)",
        "p0_no_splits": "<i>Act transition splits are recorded automatically.</i>",
        "p0_no_deaths": "🟢 <b>0 Deaths!</b> Clean run in progress.",
        "p0_route_title": "🗺️ Act 1 → Act 6 Full Speedrun Route (Click any zone to sync HUD)",
        # Page 1 Analyzer & Filter
        "p1_title": "🔍 Ctrl+C Item Analyzer & One-Click PoE 2 Loot Filter Installer",
        "p1_filter_title": "🎯 One-Click PoE 2 Loot Filter (.filter) — Active Class: {label}",
        "p1_filter_desc": (
            "<b>Install Folder:</b> <code>{folder}</code><br>"
            "<b>Highlighted for {cls}:</b> {weapons} + <b>Uncut Gems, Runes/Soul Cores, Charms, Crimson Iron, Blood Vials, Waystones & Currency</b>."
        ),
        "p1_btn_f1": "⚡ 1. Act 1–6 Leveling (Recommended)",
        "p1_btn_f2": "🗺️ 2. Early Atlas (Semi-Strict)",
        "p1_btn_f3": "🔥 3. Strict Endgame",
        "p1_filter_hint": "<i>After installing, select the filter in PoE 2 → Options → Game → Item Filter and click Reload!</i>",
        "p1_ana_title": "🧪 Live Ctrl+C Item Analyzer (Class Stat Traps & Crimson Iron Detection)",
        "p1_auto_clip": "Auto-analyze on HUD whenever I press Ctrl+C in-game",
        "p1_btn_s1": "Sample: Crimson Iron Trap",
        "p1_btn_s2": "Sample: Bad Spell Boots",
        "p1_btn_analyze": "🔍 Analyze Pasted Item",
        "p1_ana_hint": "<i>Hover any item in PoE 2 and press <b>Ctrl + C</b> (or <b>F6</b>) — instant verdict shows here and on the HUD.</i>",
        # Toasts
        "toast_regex": "✓ Copied ({title})! Press Ctrl+F → Ctrl+V at vendor",
        "toast_lock_on": "🔒 Click-Through ON — Mouse clicks pass straight into PoE 2 (F8 to unlock)",
        "toast_lock_off": "🔓 Click-Through OFF — Drag HUD anywhere",
        "toast_claimed": "✓ Marked '{zone}' permanent bonus as completed!",
        "toast_town": "🏘️ Town Pit-Stop! Press F9 → Dynamic Vendor Regex (max 20s)!",
        "toast_must": "🔥 {zone}: Permanent bonus / required quest zone!",
    },
    "tr": {
        "win_title": "ShroudHUD v4.1 — Path of Exile 2 (1.0) Tüm 10 Sınıf Speedrun Rehberi",
        "header_title": "⚔️ SHROUDHUD v4.1 — PATH OF EXILE 2 (1.0) ALL-CLASS COMPANION",
        "header_sub": "Tüm 10 Sınıf Desteği • Client.txt Canlı Takip • Boss Modu • Ctrl+C Eşya Analizi • Loot Filter",
        "btn_hud": "🚀 Oyun İçi HUD (F7)",
        "btn_sound_on": "🔔 Ses",
        "btn_sound_off": "🔕 Sessiz",
        "btn_pin_off": "📌 Üstte Tut",
        "btn_pin_on": "📌 Üstte Sabit",
        "btn_lang": "🌐 TR",
        "nav": [
            "⚡  Canlı Speedrun && Split",
            "🔍  Eşya Analizi && Loot Filter",
            "🏰  Conquerors && Sayaçlar",
            "🏠  Genel Bakış && Kırılım",
            "⚔️  Kombo, Gem && Uncut",
            "🌟  Ascendancy && Pasifler",
            "✅  Act 1–6 Kontrol Listesi",
            "⚙️  Endgame && Sorun Giderme",
        ],
        "side_progress_title": "<b>Act 1–6 İlerleme</b>",
        "side_progress_done": "{done} / {total} görev tamamlandı",
        "side_hotkeys": (
            "<b>Kısayollar:</b><br>"
            "• <b>F6</b> / Ctrl+C: Eşya Analizi<br>"
            "• <b>F7</b>: Canlı HUD ↔ Rehber<br>"
            "• <b>F8</b>: Click-Through Kilidi<br>"
            "• <b>F9</b>: Dinamik Vendor Regex<br>"
            "• <b>F10</b>: Sonraki Bölge Adımı"
        ),
        "prio_MUST": "🔥 ZORUNLU",
        "prio_BOSS": "💀 BOSS",
        "prio_TOWN": "🏘️ PİT-STOP",
        "prio_RUN": "🏃 DÜZ KOŞ",
        "hud_claimed": "✓ Ödülü Aldım",
        "hud_dir": "🧭 Yön/İpucu: ",
        "hud_skip": "⚡ Hız: ",
        "hud_next": "➜ Sonraki: ",
        "hud_boss_title": "💀 BOSS MODU: ",
        "hud_boss_dodge": "⚠️ Kaçış: ",
        "hud_boss_combo": "⚔️ Kombo ({cls}): ",
        "hud_ms_now": "🎯 ŞİMDİ: ",
        "hud_ms_next": "🎯 (Lv {lv}): ",
        "hud_btn_regex": "📋 F9 Regex",
        "hud_btn_lock": "🔒 F8 Kilit",
        "hud_btn_guide": "📖 F7 Rehber",
        "hud_footer": "{status} • F6 Eşya | F7 Rehber | F8 Kilit | F9 Regex | F10 İleri",
        "status_live": "🟢 Client.txt Canlı",
        "status_wait": "🟡 Client.txt Bekleniyor",
        "p0_title": "⚡ Canlı Oyun İçi Speedrun HUD, XP Takibi & Bölüm Süreleri",
        "p0_card_title": "🚀 Hızlı Başlatma (PoE 2 → Windowed Fullscreen modunda olmalı)",
        "p0_card_body": (
            "• <b>F7</b>: Sağ üst köşede canlı görev + XP + Boss Modu HUD'unu açar. <b>F8</b>: Tıklama Kilidi (faren direkt oyuna tıklar).<br>"
            "• <b>F9</b>: Mevcut seviyene göre otomatik güncellenen <b>Dinamik Vendor Regex</b>'i kopyalar.<br>"
            "• <b>Ctrl + C (veya F6)</b>: Oyunda eşya üstünde kopyaladığında 1 saniyede HUD'da eşya puanı & Crimson Iron uyarısı çıkar!"
        ),
        "p0_launch_btn": "🚀 OYUN İÇİ CANLI HUD'U BAŞLAT (F7)",
        "p0_timer_run": "Çalışıyor",
        "p0_timer_pause": "Duraklatıldı",
        "p0_btn_timer": "▶/⏸ Kronometre",
        "p0_btn_reset": "↺ Sıfırla",
        "p0_client_title": "📂 Path of Exile 2 Client.txt Bağlantısı",
        "p0_btn_browse": "📂 Seç",
        "p0_preview_title": "📍 Aktif Speedrun Adımı & Canlı Test Simülatörü",
        "p0_splits_title": "🏁 Act Split Süreleri",
        "p0_deaths_title": "💀 Ölüm Günlüğü (Death Tracker)",
        "p0_no_splits": "<i>Act geçişlerinde bölüm süreleri otomatik kaydedilir.</i>",
        "p0_no_deaths": "🟢 <b>0 Ölüm!</b> Temiz koşu devam ediyor.",
        "p0_route_title": "🗺️ Act 1 → Act 6 Tam Speedrun Rotası (Tıklayarak HUD'u O Bölgeye Al)",
        "p1_title": "🔍 Ctrl+C Eşya Analizörü & Tek Tıkla PoE 2 Loot Filter Kurucu",
        "p1_filter_title": "🎯 Tek Tıkla PoE 2 Loot Filter (.filter) — Aktif Sınıf: {label}",
        "p1_filter_desc": (
            "<b>Kurulum Klasörü:</b> <code>{folder}</code><br>"
            "<b>{cls} İçin Vurgulananlar:</b> {weapons} + <b>Uncut Gems, Runes/Soul Cores, Charms, Crimson Iron, Blood Vials, Waystones & Currency</b>."
        ),
        "p1_btn_f1": "⚡ 1. Act 1–6 Hızlı Koşu (Önerilen)",
        "p1_btn_f2": "🗺️ 2. Erken Atlas (Yarı Sıkı)",
        "p1_btn_f3": "🔥 3. Sıkı Endgame",
        "p1_filter_hint": "<i>Kurulumdan sonra PoE 2 içinde: Options → Game → Item Filter listesinden seçip 'Reload' basman yeterli!</i>",
        "p1_ana_title": "🧪 Ctrl+C Anlık Eşya Analizörü (Sınıf Hataları & Crimson Iron Tespiti)",
        "p1_auto_clip": "Oyun içinde Ctrl+C yapınca HUD'da OTOMATİK analiz et",
        "p1_btn_s1": "Örnek: Crimson Iron Adayı Tuzak",
        "p1_btn_s2": "Örnek: Hatalı Spell Damage",
        "p1_btn_analyze": "🔍 Metni Analiz Et",
        "p1_ana_hint": "<i>Oyun içinde herhangi bir eşyanın üstüne gelip <b>Ctrl + C</b> yap (veya <b>F6</b> bas) — sonuç burada ve HUD'da anında görünecek.</i>",
        "toast_regex": "✓ Kopyalandı ({title})! Satıcıda Ctrl+F → Ctrl+V",
        "toast_lock_on": "🔒 Tıklama Kilidi AÇIK — Faren direkt oyuna tıklar (F8 ile aç)",
        "toast_lock_off": "🔓 Tıklama Kilidi KAPALI — HUD'u sürükleyebilirsin",
        "toast_claimed": "✓ '{zone}' kalıcı ödülü işaretlendi!",
        "toast_town": "🏘️ Şehir Pit-Stop! F9 → Seviyene özel Regex kopyala (maks 20 sn)!",
        "toast_must": "🔥 {zone}: Kalıcı ödül/görev bölgesi!",
    },
}


# English translations for key Speedrun steps, Boss Cards & Milestones (used when lang == "en")
STEP_EN = {
    "a1_riverbank": {
        "zone": "The Riverbank",
        "direction": "Follow the upper-right shoreline straight to the boss arena",
        "action": "Shadow Tip: Turn OFF Auto-Equip → grab 1st dagger (don't equip) → ESC 'Respawn at checkpoint' → grab 2nd dagger! Kill boss & enter town.",
        "skip": "Skip white trash once you have your starting weapon; rush straight to town.",
        "next": "Clearfell Encampment (Town)",
    },
    "a1_town": {
        "zone": "Clearfell Encampment (Town)",
        "direction": "Turn in quests → Cut gems → Press F9 at vendor (max 20s)",
        "action": "Fast Pit-Stop: Grab Lv 3 skill gems, press F9 to paste dynamic Vendor Regex for weapon/boots → leave immediately!",
        "skip": "Save Artificer/Regal/Alchemy/Exalt orbs in Act 1 for your Level 16 crafting spike!",
        "next": "Clearfell",
    },
    "a1_clearfell": {
        "zone": "Clearfell",
        "direction": "Hug North / Northeast edge for Beira's camp + Grelwood exit",
        "action": "1) Kill Beira of the Rotten Pack (+10% Cold Res: consume Head of the Winter Wolf). 2) Rescue Varric (Conquerors league).",
        "skip": "Kill only Magic (blue) packs + Supply Caches; skip Mud Burrow.",
        "next": "The Grelwood",
    },
    "a1_grelwood": {
        "zone": "The Grelwood",
        "direction": "Center tree Waypoint → outer ring to Red Vale exit",
        "action": "Touch the tree objective, grab Waypoint → head straight for The Red Vale exit!",
        "skip": "Don't full-clear; follow glowing path/signpost cues straight to Red Vale.",
        "next": "The Red Vale",
    },
    "a1_redvale": {
        "zone": "The Red Vale",
        "direction": "3 Obelisks usually spawn in an outer triangle",
        "action": "Activate 3 Obelisks, grab Clamping Trap (Shadow). Hit Level 5 before fighting The Rust King → collect Runes.",
        "skip": "Portal/Waypoint straight back to Grelwood after Rust King.",
        "next": "The Grim Tangle → Cemetery",
    },
    "a1_grim_tangle": {
        "zone": "The Grim Tangle",
        "direction": "Hug one wall all the way to the Cemetery exit",
        "action": "Pure transition zone! Ignore white packs and sprint straight through to Cemetery.",
        "skip": "Only tap Magic packs and Supply Caches directly in your path.",
        "next": "Cemetery of the Eternals",
    },
    "a1_cemetery": {
        "zone": "Cemetery of the Eternals",
        "direction": "Outer walls for Mausoleum + Tomb of the Consort → Center gate",
        "action": "Clear both side crypts for the keys → burst down Lachlann & enter Hunting Grounds!",
        "skip": "Rush both side tomb bosses without full-clearing corridors.",
        "next": "Hunting Grounds",
    },
    "a1_hunting": {
        "zone": "Hunting Grounds",
        "direction": "Pit arena (The Crowbell) + outer edge to Freythorn",
        "action": "Kill THE CROWBELL in the pit (+2 Passive Points)! Then find the FREYTHORN entrance right away.",
        "skip": "NEVER skip Freythorn (+30 Spirit) — enter directly from Hunting Grounds.",
        "next": "Freythorn (+30 Spirit) → Ogham Farmlands",
    },
    "a1_freythorn": {
        "zone": "Freythorn (+30 Spirit!)",
        "direction": "Follow glowing red ritual trails to the 3 Altars & boss arena",
        "action": "MANDATORY (+30 SPIRIT): Activate 3 Ritual Altars → Kill The King in the Mists → CONSUME Gembloom Skull from inventory!",
        "skip": "Pre-load traps/buffs before clicking the final boss altar.",
        "next": "Hunting Grounds → Ogham Farmlands",
    },
    "a1_farmlands": {
        "zone": "Ogham Farmlands",
        "direction": "Ruined shack (Una's Lute) + main road → Ogham Village",
        "action": "Grab UNA'S LUTE from the ruined shack (+2 Passive Points from Una)! Upgrade weapon/skills around Lv 10–11.",
        "skip": "Keep running into Ogham Village; turn in the Lute at the next Waypoint.",
        "next": "Ogham Village",
    },
    "a1_village": {
        "zone": "Ogham Village",
        "direction": "Climb through burning streets → Executioner square",
        "action": "Defeat The Executioner → push through Manor Ramparts into Ogham Manor.",
        "skip": "Dash past tight street trash straight to the Executioner arena.",
        "next": "Manor Ramparts → Ogham Manor",
    },
    "a1_manor": {
        "zone": "Ogham Manor (Act 1 Final)",
        "direction": "Floor 1 Altar (Candlemass) → Stairs down to Count Geonor",
        "action": "FLOOR 1: Click Candlemass altar (+20 Max Life)! Then defeat Count Geonor — dodge wolf pounce right as his poem line ends!",
        "skip": "Stack Cold Resistance (Beira reward + Thawing Charm) before Count Geonor.",
        "next": "Act 2 → Vastiri Outskirts",
    },
    "a2_outskirts": {
        "zone": "Vastiri Outskirts & Ardura Caravan",
        "direction": "Rathbreaker ridge → Caravan map table",
        "action": "Defeat Rathbreaker & enter Caravan. LEVEL 16 SPIKE: Craft your 6-Mod, 2-Socket weapon/Urn Trap using saved orbs!",
        "skip": "Press F9 at the vendor for Lv 16+ bases & resistances.",
        "next": "Mawdun Quarry → Traitor's Passage",
    },
    "a2_quarry_traitor": {
        "zone": "Mawdun Quarry / Mine / Traitor's Passage",
        "direction": "Follow sealed runes in Traitor's Passage to Balbala's chamber",
        "action": "Kill Rudja in the Mine → defeat BALBALA in Traitor's Passage to unlock Trial of the Sekhemas!",
        "skip": "Skip side dead-ends; focus purely on Balbala's seal.",
        "next": "Keth (+2 Passive & Relic)",
    },
    "a2_keth": {
        "zone": "Keth → Lost City → Buried Shrines",
        "direction": "Outer arena for Kabala → descend into Lost City",
        "action": "Kill KABALA, CONSTRICTOR QUEEN (+2 Passive Points) & loot Kabala Clan Relic! Finish Buried Shrines.",
        "skip": "Dash out of Kabala's closing snake ring.",
        "next": "Valley of the Titans",
    },
    "a2_valley": {
        "zone": "Valley of the Titans / Mastodon / Bone Pits",
        "direction": "Giant Altar near Valley Waypoint + Bone Pits (Sun Relic)",
        "action": "Loot Sun Clan Relic in Bone Pits → place both Relics in Valley Altar (+1 Charm Slot + swappable 30% Charm / 15% Flask Mana).",
        "skip": "Clear Titan Grotto quickly and head to Trial of the Sekhemas (~Lv 22).",
        "next": "Trial of the Sekhemas (~Lv 22)",
    },
    "a2_sekhemas": {
        "zone": "Trial of the Sekhemas (1st Ascendancy!)",
        "direction": "Protect Honour: prefer Escape / Ritual / Hourglass over Gauntlet rooms",
        "action": "MANDATORY (~Lv 22): Defeat Rattlecage from range → Claim your 1st Ascendancy (Shadow: Infiltrator → Expert Planning)!",
        "skip": "Avoid melee lava waves to preserve Honour.",
        "next": "Deshar (+2 Passive)",
    },
    "a2_deshar": {
        "zone": "Deshar → Path of Mourning → Spires of Deshar",
        "direction": "Tower base (Final Letter) → Sisters of Garukhan Shrine in Spires",
        "action": "1) Grab FINAL LETTER (+2 Passive → Shambrin). 2) Click SISTERS OF GARUKHAN SHRINE (+10% Lightning Res)!",
        "skip": "Do NOT enter Jamanra without the +10% Lightning Resistance shrine.",
        "next": "The Dreadnought (Jamanra Boss)",
    },
    "a2_dreadnought": {
        "zone": "The Dreadnought (Act 2 Final)",
        "direction": "Sprint straight across bridges → Jamanra arena",
        "action": "Rush the bridges → Defeat JAMANRA! Stand inside Asala's shield during the sandstorm phase.",
        "skip": "Skip bridge trash mobs and sprint straight to the boss.",
        "next": "Act 3 → Sandswept Marsh / Ziggurat",
    },
    "a3_town_marsh": {
        "zone": "Sandswept Marsh & Ziggurat Encampment",
        "direction": "Head upward through Marsh → Ziggurat gates",
        "action": "Sprint into Ziggurat Encampment. Press F9 for updated Act 3 Vendor Regex & check resistances.",
        "skip": "20-second town pit-stop → head straight into Jungle Ruins.",
        "next": "Jungle Ruins (+2 Passive)",
    },
    "a3_jungle": {
        "zone": "Jungle Ruins",
        "direction": "Stone ruin corridors → Mighty Silverfist + Venom Crypts entrance",
        "action": "Kill MIGHTY SILVERFIST (+2 Passive Points)! Then enter Venom Crypts for your permanent buff.",
        "skip": "Dodge Silverfist's heavy ground slam sideways.",
        "next": "The Venom Crypts → Infested Barrens",
    },
    "a3_venom": {
        "zone": "The Venom Crypts (Permanent Choice!)",
        "direction": "Loot Venom Phial inside → return to Servi",
        "action": "PERMANENT CHOICE (Cannot change later!): Pick +30% Elemental Ailment Threshold (or +25% Mana Regen if mana-starved)!",
        "skip": "Grab the phial and move immediately to Infested Barrens / Azak Bog.",
        "next": "Infested Barrens → Azak Bog (+30 Spirit)",
    },
    "a3_azak": {
        "zone": "The Azak Bog (+30 Spirit!)",
        "direction": "Follow burning effigies/torches straight to Ignagduk",
        "action": "MANDATORY (+30 SPIRIT): Defeat IGNAGDUK, THE BOG WITCH (+30 Spirit → unlocks 60 Spirit reservation setups)!",
        "skip": "Bring Fire Resistance / Fire Charm; dodge her broom fire-wall sideways.",
        "next": "Infested Barrens → Jiquani / Drowned City",
    },
    "a3_barrens_jiquani": {
        "zone": "Infested Barrens / Chimeral / Jiquani",
        "direction": "Soul Core rooms → Jiquani gates → Waterways levers",
        "action": "Collect Soul Cores, unlock Trial of Chaos from Chimeral Wetlands, rush Machinarium, Sanctum & Waterways.",
        "skip": "Only kill Magic packs blocking doorways.",
        "next": "Temple of Chaos (2nd Ascendancy) / Drowned City",
    },
    "a3_trial_chaos": {
        "zone": "The Temple of Chaos (2nd Ascendancy!)",
        "direction": "4 rooms → Boss → Altar of Ascendancy",
        "action": "MANDATORY (Ascendancy Points 3–4): Complete Trial of Chaos (Shadow: Stolen Sight)!",
        "skip": "Pick avoidable ground hazards over raw monster damage modifiers.",
        "next": "The Drowned City → Apex of Filth → Utzaal",
    },
    "a3_utzaal_aggorat": {
        "zone": "Drowned City / Apex / Utzaal / Aggorat / Black Chambers",
        "direction": "Aggorat Altar (Blood Sacrifice) → Black Chambers (Doryani)",
        "action": "1) Aggorat: Sacrificial Heart → BLOOD SACRIFICE (+2 Passive)! 2) Defeat Viper Napuatzi & Doryani → Act 4!",
        "skip": "Grab the +10% Fire Res reward in Act 3 before leaving.",
        "next": "Act 4 → Kingsmarch (Karui Islands)",
    },
    "a4_kingsmarch": {
        "zone": "Kingsmarch (Karui Archipelago Hub)",
        "direction": "Captain Makoru at docks + Ange's Currency Exchange",
        "action": "SPEEDRUN ROUTE: Sail only to mandatory map/weapon-part islands! Use Currency Exchange to cap resistances fast.",
        "skip": "Skip optional islands: prioritize Whakapanu, Halls of the Dead, Abandoned Prison, Shrike Island & Arastas!",
        "next": "Whakapanu / Halls of the Dead / Abandoned Prison",
    },
    "a4_islands": {
        "zone": "Karui Islands (Halls of the Dead / Whakapanu / Prison / Shrike)",
        "direction": "Island coast → inland boss/objective → Waypoint to Kingsmarch",
        "action": "Clear Halls of the Dead (Yama The White → +2 Passive & Tattoos) + mandatory islands (+4 Passive & 5% Mana).",
        "skip": "Prepare your Lv 52+ endgame clear gem transition (Shadow: Cluster Trap).",
        "next": "Arastas (Act 4 Final)",
    },
    "a4_arastas": {
        "zone": "Arastas (Act 4 Final)",
        "direction": "Breach the church gates → Torvian arena",
        "action": "Defeat Torvian, Hand of the Saviour → Enter Act 5 Oriath! Equip 6 Charms & cap resistances.",
        "skip": "Ensure 75% Fire/Cold/Lightning resistances before Act 5 bosses.",
        "next": "Act 5 → Oriath Harbor",
    },
    "a5_oriath": {
        "zone": "Oriath (Harbor / Slums / Estates / Temple / Grand Arena)",
        "direction": "Harbor → Slums → Estates → Temple District → Grand Arena (Thrax)",
        "action": "Sweep Oriath districts → Defeat THRAX, THE CYCLOPS in The Grand Arena! Collect all remaining Spirit & Passive books.",
        "skip": "Skip white trash; focus on Magic packs, Supply Caches & side-boss books.",
        "next": "Act 6 → The Path of Exile",
    },
    "a6_finale": {
        "zone": "Act 6 Final (Path of Exile / Belly / Nexus of the Beast)",
        "direction": "Path of Exile → Belly of the Beast → Nexus of the Beast",
        "action": "FINAL STRETCH: Consume all Passive/Spirit books in inventory (75% Res + 6 Charms) → Defeat The Beast to unlock ATLAS!",
        "skip": "Pre-setup traps/buffs before every boss phase transition.",
        "next": "ENDGAME → Atlas, Stronghold & Castles!",
    },
    "endgame_atlas": {
        "zone": "Atlas / Stronghold / Mapping",
        "direction": "Stronghold → Deploy 3 Commanders → Conquer Castles",
        "action": "1) Join a Faction (Maraketh recommended) & deploy 3 Commanders! 2) Finish 4th Trial! 3) Farm Crimson Iron for Fractured crafting!",
        "skip": "Use Crimson Iron on high-iLvl items with 3 good + 1 dead mod at the Reforging Bench!",
        "next": "Pinnacle Bosses & T15+ Maps",
    },
}


BOSS_EN = {
    "The Rust King (Act 1)": {
        "boss": "The Rust King (Act 1)",
        "resist_charm": "🛡️ Physical / Bleed (Hit Lv 5 before entering!)",
        "lethal": "Circle-strafe when he summons flying swords; never stand center.",
        "rotation": "Shroud → Clamping/Basket Trap → Freezing Trap → Concussive Trap",
    },
    "The King in the Mists (+30 Spirit)": {
        "boss": "The King in the Mists (+30 Spirit)",
        "resist_charm": "🛡️ Chaos / Physical • Anti-Stun or Anti-Freeze Charm",
        "lethal": "Red debuff = KEEP MOVING, Purple debuff = STOP! Break summoned totems fast.",
        "rotation": "Shroud at phase start → Trap grid → Lock with Freezing Trap.",
    },
    "Count Geonor (Act 1 Final)": {
        "boss": "Count Geonor (Act 1 Final)",
        "resist_charm": "❄️ COLD RESISTANCE + Thawing (Anti-Freeze) Charm REQUIRED!",
        "lethal": "During fog wolf phase, roll/Shroud right as his spoken poem line ends (one-shot lunge!).",
        "rotation": "End of fog → Shroud → Shrapnel → Freezing → Concussive Shatter!",
    },
    "Kabala, Constrictor Queen (+2 Passive)": {
        "boss": "Kabala, Constrictor Queen (+2 Passive)",
        "resist_charm": "🛡️ Physical / Poison • Anti-Bleed/Poison Charm",
        "lethal": "Dash through the gap in her closing snake wall before it collapses.",
        "rotation": "Shroud → Urn/Shrapnel Trap → Freezing Trap → Concussive.",
    },
    "Rattlecage (1. Ascendancy — Honour Koruma)": {
        "boss": "Rattlecage (1st Ascendancy — Protect Honour)",
        "resist_charm": "🔥 Fire Resistance + Anti-Stun Charm",
        "lethal": "Ground lava slams shred Honour! Stay at max range and throw traps safely.",
        "rotation": "Shroud (Blind) → Max-range Freezing + Urn/Concussive loop.",
    },
    "Jamanra, The Abomination (Act 2 Final)": {
        "boss": "Jamanra, The Abomination (Act 2 Final)",
        "resist_charm": "⚡ LIGHTNING RESISTANCE (Grab Spires +10%!) + Anti-Shock Charm",
        "lethal": "Stand inside Asala's shield during sandstorm! Dodge red sword shockwaves sideways.",
        "rotation": "After storm → Shroud → Shrapnel → Freezing → Concussive.",
    },
    "Ignagduk, The Bog Witch (+30 Spirit)": {
        "boss": "Ignagduk, The Bog Witch (+30 Spirit)",
        "resist_charm": "🔥 FIRE RESISTANCE + Fire Burst Charm",
        "lethal": "Move perpendicular to her broom fire lines; never stand in burning ground.",
        "rotation": "Shroud → Freezing Trap (interrupts flight!) → Concussive Shatter.",
    },
    "Viper Napuatzi & Doryani (Act 3 Final)": {
        "boss": "Viper Napuatzi & Doryani (Act 3 Final)",
        "resist_charm": "☠️ Chaos/Poison (Viper) • 🔥⚡ Fire+Lightning (Doryani)",
        "lethal": "Step into safe spear gaps on Viper; dash opposite to Doryani's rotating lasers.",
        "rotation": "Shroud → Shrapnel/Urn → Freezing → Concussive (pre-load on phase swaps!).",
    },
    "Torvian, Hand of the Saviour (Act 4 Final)": {
        "boss": "Torvian, Hand of the Saviour (Act 4 Final)",
        "resist_charm": "🛡️ 75% Elemental Resistances + Anti-Stun/Freeze Charm",
        "lethal": "Dash behind him on heavy slam telegraphs instead of rolling backward.",
        "rotation": "Lv 52+ Cluster Trap → Freezing Trap → Concussive Shatter.",
    },
    "Thrax, the Cyclops (Act 5)": {
        "boss": "Thrax, the Cyclops (Act 5)",
        "resist_charm": "🛡️ High Evasion/ES + 75% Resistances + Anti-Stun Charm",
        "lethal": "Never backpedal against his eye beam or ground shatter — dash sideways/behind.",
        "rotation": "Shroud → Cluster Trap (Impale) → Freezing Trap → Concussive.",
    },
    "The Beast (Act 6 Final — Atlas Kapısı)": {
        "boss": "The Beast (Act 6 Final — Atlas Unlock)",
        "resist_charm": "🛡️ 75% ALL Elemental Res + 6 Charms Filled + Chaos Res",
        "lethal": "Pull to arena edges during heavy channel phases & reset with stealth/dash.",
        "rotation": "Pre-load Cluster + Freezing grid → Concussive / Izaro's Prototype.",
    },
}


def t(lang: str, key: str, **kwargs):
    table = UI_STRINGS.get(lang, UI_STRINGS["en"])
    val = table.get(key, UI_STRINGS["en"].get(key, key))
    if isinstance(val, str) and kwargs:
        try:
            return val.format(**kwargs)
        except Exception:
            return val
    return val


def localize_step(step: dict, lang: str) -> dict:
    if lang != "en":
        return step
    ov = STEP_EN.get(step["id"])
    if not ov:
        return step
    merged = dict(step)
    merged.update(ov)
    return merged


def localize_boss(boss_card, lang: str):
    if not boss_card or lang != "en":
        return boss_card
    return BOSS_EN.get(boss_card["boss"], boss_card)


def localize_xp_delta(code: str, char_level: int, area_level: int, lang: str) -> tuple:
    if lang != "en":
        return None
    if code == "UNDER":
        diff = char_level - area_level
        return (
            f"⚠️ {diff} Lv (Area {area_level})",
            f"Area is {abs(diff)} levels higher! Farm Magic (blue) packs to avoid XP penalty.",
        )
    if code == "OVER":
        diff = char_level - area_level
        return (
            f"🏃 +{diff} Lv (Area {area_level})",
            f"You are {diff} levels ahead! Skip mobs and sprint straight to the exit/boss!",
        )
    if code == "IDEAL":
        return (
            f"🟢 IDEAL ({char_level}/{area_level})",
            "Optimal speedrun pace: skip white packs, kill Magic packs + Supply Caches.",
        )
    return (f"Lv {char_level}", "Waiting for area level — focus on Magic packs + Supply Caches.")


def localize_milestone(lv: int, tr_msg: str, build_id: str, lang: str) -> str:
    if lang != "en":
        return tr_msg
    en_map = {
        3: "💎 Lv 3: Grab core starter skills (Shadow: Freezing + Concussive Trap)!",
        5: "⚔️ Lv 5: Upgrade weapon base (Shadow: Red Vale Clamping Trap) & kill Rust King!",
        10: "🔥 Lv 10: Unlock mid-Act 1 core skill (Shadow: Shrapnel Trap Impale setup)!",
        14: "⚡ Lv 14: Press F9 for dynamic Vendor Regex — upgrade weapon & Movement Speed boots!",
        16: "🏆 Lv 16 SPIKE: Craft your 6-Mod, 2-Socket weapon/Urn Trap with saved Act 1 orbs!",
        22: "🌟 Lv 22: Run Trial of the Sekhemas → 1st Ascendancy (Shadow: Expert Planning +30% CDR)!",
        35: "🌟 Lv 35: Act 3 Trial of Chaos → 2nd Ascendancy + 60 Spirit setup!",
        52: "⚡ Lv 52: Endgame clear swap (Shadow: Cluster Trap) + fill all 6 Charm slots!",
        75: "⚙️ Lv 75+: Endgame Pinnacle Engine (Izaro's Prototype + 60 Spirit Defense + Crimson Iron Craft)!",
    }
    return en_map.get(lv, tr_msg)
