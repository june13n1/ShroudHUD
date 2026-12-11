# -*- coding: utf-8 -*-
"""
Path of Exile 2 (1.0) — %100 ToS-Güvenli Ctrl+C Pano Eşya Analizörü
Oyun içinde bir eşyanın üstünde Ctrl+C yapıldığında panodaki metni analiz eder:
- Infiltrator Trapper ve Assassin Dagger kurallarına göre puanlar
- Sık yapılan hataları yakalar (örn. Spell Damage'in tuzağı etkilememesi!)
- 3 İyi + 1 Ölü Modlu eşyalarda Crimson Iron (Fractured Craft) adayı uyarısı verir
"""

import re
from dataclasses import dataclass, field


@dataclass
class ItemAnalysis:
    is_poe_item: bool = False
    item_class: str = ""
    rarity: str = ""
    name: str = ""
    item_level: int = 0
    sockets: int = 0
    score: int = 0
    verdict: str = ""
    verdict_level: str = "INFO"  # GREAT, GOOD, WARN, BAD, CRAFT
    pros: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    craft_hint: str = ""
    hud_summary: str = ""


def looks_like_poe_item(text: str) -> bool:
    if not text or len(text) < 25:
        return False
    return ("Rarity:" in text and "--------" in text) or ("Item Class:" in text and "Rarity:" in text)


def analyze_poe_item(text: str, build_mode: str = "infiltrator", char_level: int = 1) -> ItemAnalysis:
    res = ItemAnalysis()
    if not looks_like_poe_item(text):
        return res

    res.is_poe_item = True
    lines = [ln.strip() for ln in text.replace("\r\n", "\n").split("\n")]
    blocks = [b.strip().split("\n") for b in text.replace("\r\n", "\n").split("--------") if b.strip()]

    # Header parsing
    for ln in lines[:10]:
        if ln.startswith("Item Class:"):
            res.item_class = ln.split(":", 1)[1].strip()
        elif ln.startswith("Rarity:"):
            res.rarity = ln.split(":", 1)[1].strip()

    # Name (lines right after Rarity:)
    header_block = blocks[0] if blocks else []
    name_lines = [l.strip() for l in header_block if not l.startswith("Item Class:") and not l.startswith("Rarity:")]
    res.name = " — ".join(name_lines[:2]) if name_lines else "Bilinmeyen Eşya"

    # Item Level & Sockets
    for ln in lines:
        m_ilvl = re.match(r"Item Level:\s*(\d+)", ln, re.IGNORECASE)
        if m_ilvl:
            res.item_level = int(m_ilvl.group(1))
        m_sock = re.match(r"Sockets:\s*(.+)", ln, re.IGNORECASE)
        if m_sock:
            res.sockets = len(re.findall(r"[SRGBW]", m_sock.group(1)))

    # Mod lines (heuristic: blocks after requirements/ilvl, excluding flavor/corrupted/note lines)
    skip_prefixes = (
        "Item Class:", "Rarity:", "Requirements:", "Level:", "Str:", "Dex:", "Int:",
        "Item Level:", "Sockets:", "Quality:", "Physical Damage:", "Elemental Damage:",
        "Critical Hit Chance:", "Attacks per Second:", "Armour:", "Evasion Rating:",
        "Energy Shield:", "Reload Time:", "Place", "Corrupted", "Unidentified", "Mirrored",
        "Note:", "Right click",
    )
    mod_lines = []
    has_fractured = False
    for blk in blocks[1:]:
        cleaned = [l.strip() for l in blk if l.strip()]
        if not cleaned:
            continue
        if any(cleaned[0].startswith(p) for p in ("Requirements:", "Item Level:", "Sockets:", "Physical Damage:", "Evasion Rating:", "Armour:", "Energy Shield:")):
            continue
        for l in cleaned:
            if "(fractured)" in l.lower():
                has_fractured = True
            if l.startswith(skip_prefixes) or l.startswith('"') or l.startswith("Place into"):
                continue
            mod_lines.append(l)

    cls_low = (res.item_class + " " + res.name).lower()
    is_trap = "trap" in cls_low
    is_dagger = "dagger" in cls_low or "shank" in cls_low or "knife" in cls_low
    is_boots = "boot" in cls_low or "greave" in cls_low or "sandal" in cls_low
    is_armor = any(k in cls_low for k in ("body armour", "helmet", "glove", "shield", "buckler", "focus")) or is_boots
    is_jewelry = any(k in cls_low for k in ("ring", "amulet", "belt"))
    is_charm = "charm" in cls_low

    good_mods = 0
    dead_mods = 0
    score = 0
    has_ms = False
    ms_val = 0

    for mod in mod_lines:
        ml = mod.lower()
        nums = [int(n) for n in re.findall(r"\d+", mod)]
        max_num = max(nums) if nums else 0

        # Movement Speed
        if "increased movement speed" in ml:
            has_ms = True
            ms_val = max_num
            if ms_val >= 25:
                score += 40
                good_mods += 1
                res.pros.append(f"🚀 %{ms_val} Movement Speed (S-Tier!)")
            elif ms_val >= 15:
                score += 25
                good_mods += 1
                res.pros.append(f"🏃 %{ms_val} Movement Speed (Harika)")
            else:
                score += 12
                good_mods += 1
                res.pros.append(f"🏃 %{ms_val} Movement Speed")
            continue

        # Cooldown Recovery Rate (GOLD for Infiltrator!)
        if "cooldown recovery" in ml:
            score += 35 if build_mode == "infiltrator" else 18
            good_mods += 1
            res.pros.append(f"⚡ Cooldown Recovery Rate ({mod})")
            continue

        # +Level to Skills
        if re.search(r"\+\d+ to level of all.*(trap|skill|cold|physical|projectile|melee|chaos)", ml):
            if build_mode == "infiltrator" and "melee" in ml and "all skill" not in ml:
                dead_mods += 1
                res.warnings.append("⚠️ +Melee Skill seviyesi tuzaklarını artırmaz!")
            else:
                score += 42
                good_mods += 1
                res.pros.append(f"🌟 Beceri Seviyesi: {mod}")
            continue

        # +Spirit
        if "to spirit" in ml:
            score += 32
            good_mods += 1
            res.pros.append(f"👻 +Spirit ({mod}) — Herald/Cloak için altın değerinde!")
            continue

        # Trap specific mods
        if "trap" in ml and ("damage" in ml or "speed" in ml or "trigger" in ml or "cooldown" in ml):
            if build_mode == "infiltrator":
                score += 30
                good_mods += 1
                res.pros.append(f"💣 Tuzak Güçlendirmesi: {mod}")
            else:
                dead_mods += 1
            continue

        # Flat Added Damage
        if "adds " in ml and " damage" in ml:
            if "to spells" in ml and build_mode == "infiltrator":
                dead_mods += 1
                res.warnings.append("⚠️ 'Adds Damage to Spells' tuzak silahını etkilemez!")
            else:
                score += 26
                good_mods += 1
                res.pros.append(f"⚔️ Düz Hasar (Flat Damage): {mod}")
            continue

        # Trap trap-mistake detector: Spell Damage / Melee Damage
        if build_mode == "infiltrator" and ("increased spell damage" in ml or "melee physical damage" in ml or "increased melee damage" in ml):
            dead_mods += 1
            res.warnings.append(f"⚠️ DİKKAT: '{mod}' tuzağını ETKİLEMEZ!")
            continue

        # Poison / Crit / Darkness / Attack Speed (Assassin + Crit Infiltrator)
        if any(k in ml for k in ("critical hit chance", "critical damage bonus", "poison", "darkness", "area of effect", "area damage")):
            score += 18
            good_mods += 1
            res.pros.append(f"🎯 Hasar Sinerjisi: {mod}")
            continue

        if "increased attack speed" in ml:
            if build_mode == "assassin":
                score += 25
                good_mods += 1
                res.pros.append(f"⚡ Saldırı Hızı: {mod}")
            else:
                score += 8
            continue

        # Resistances
        if "resistance" in ml:
            if "chaos resistance" in ml:
                score += 22
                good_mods += 1
                res.pros.append(f"☠️ Chaos Direnci: {mod}")
            elif "all elemental resistances" in ml or max_num >= 20:
                score += 22
                good_mods += 1
                res.pros.append(f"🛡️ Güçlü Direnç: {mod}")
            else:
                score += 11
                good_mods += 1
                res.pros.append(f"🛡️ Direnç: {mod}")
            continue

        # Life / Evasion / Energy Shield
        if "to maximum life" in ml:
            score += 24 if max_num >= 50 else 15
            good_mods += 1
            res.pros.append(f"❤️ Max Life: {mod}")
            continue

        if "evasion" in ml or "energy shield" in ml:
            score += 16
            good_mods += 1
            res.pros.append(f"🛡️ Evasion / ES: {mod}")
            continue

        if "mana regeneration" in ml or "mana on kill" in ml or "flask mana" in ml:
            score += 12
            good_mods += 1
            res.pros.append(f"💧 Mana Desteği: {mod}")
            continue

        # Dead / low-value mods for Shadow
        if any(k in ml for k in ("light radius", "thorns", "reduced attribute", "stun recovery", "minion", "totem elemental")):
            dead_mods += 1
            continue

        # Neutral unrecognized mod
        if len(mod) > 4:
            dead_mods += 1

    # Slot specific checks
    if is_boots and not has_ms:
        res.warnings.append("❌ Botta Movement Speed YOK — hız koşusunda takma!")
        score = max(0, score - 25)

    if is_trap and res.sockets >= 2:
        score += 15
        res.pros.append(f"💎 {res.sockets} Soketli Tuzak (Rune takmaya hazır!)")
    elif is_trap and char_level >= 16 and res.sockets == 0 and score >= 35:
        res.craft_hint = "Artificer's Orb ile 2 soket açıp Flat Physical/Cold Rune ekle!"

    if is_charm:
        res.pros.append("🧿 1.0'da 6 Charm slotu var — Anti-Freeze/Stun/Bleed veya Boss Direnci için sakla!")
        score = max(score, 40)

    # Crimson Iron / Fractured Craft candidate detection!
    if res.rarity.lower() == "rare" and not has_fractured and good_mods >= 2 and dead_mods == 1:
        res.craft_hint = (
            "🔥 CRIMSON IRON ADAYI! Üzerinde iyi modlar + 1 ölü mod var → "
            "Stronghold Reforging Bench'te ölü modu hedefleyip kalıcı FRACTURED dene!"
        )
        res.verdict_level = "CRAFT"

    res.score = min(100, score)

    if res.verdict_level != "CRAFT":
        if res.score >= 65:
            res.verdict = f"🏆 MÜKEMMEL EŞYA (Puan: {res.score}/100)"
            res.verdict_level = "GREAT"
        elif res.score >= 38:
            res.verdict = f"✅ KULLANILABİLİR YÜKSELTME (Puan: {res.score}/100)"
            res.verdict_level = "GOOD"
        elif res.warnings:
            res.verdict = f"⚠️ DİKKAT / UYUMSUZ MOD (Puan: {res.score}/100)"
            res.verdict_level = "WARN"
        else:
            res.verdict = f"🗑️ ZAYIF / SATILABİLİR (Puan: {res.score}/100)"
            res.verdict_level = "BAD"
    else:
        res.verdict = f"🔥 FRACTURED CRAFT ADAYI! (Puan: {res.score}/100)"

    # Build concise HUD toast/card summary
    top_pro = res.pros[0] if res.pros else "Belirgin ana mod yok"
    top_warn = res.warnings[0] if res.warnings else ""
    parts = [f"{res.verdict} — {res.name}"]
    parts.append(top_pro)
    if top_warn:
        parts.append(top_warn)
    if res.craft_hint:
        parts.append(res.craft_hint)
    res.hud_summary = "\n".join(parts)
    return res
