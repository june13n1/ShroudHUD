# -*- coding: utf-8 -*-
"""
ShroudHUD v4.0 — Path of Exile 2 (1.0) Tüm 10 Sınıf İçin %100 ToS-Güvenli Ctrl+C Eşya Analizörü
- Seçili sınıfın/build'in arketipine göre (Trap, Dagger/Poison, Melee, Bow, Spear, Crossbow, Spell, Minion/DoT) puanlar
- Yanlış stat tuzaklarını anında yakalar (örn. Trapper/Warrior'da Spell Damage, Büyücüde Attack Damage!)
- 3 İyi + 1 Ölü Modlu Rare eşyalarda Crimson Iron (Fractured Craft) adayı tespiti yapar
"""

import re
from dataclasses import dataclass, field

from class_builds import get_build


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


def analyze_poe_item(
    text: str,
    build_mode: str = "shadow_infiltrator",
    char_level: int = 1,
    lang: str = "tr",
) -> ItemAnalysis:
    res = ItemAnalysis()
    if not looks_like_poe_item(text):
        return res

    en = lang == "en"
    build = get_build(build_mode)
    arch = build["archetype"]
    res.is_poe_item = True

    lines = [ln.strip() for ln in text.replace("\r\n", "\n").split("\n")]
    blocks = [b.strip().split("\n") for b in text.replace("\r\n", "\n").split("--------") if b.strip()]

    for ln in lines[:10]:
        if ln.startswith("Item Class:"):
            res.item_class = ln.split(":", 1)[1].strip()
        elif ln.startswith("Rarity:"):
            res.rarity = ln.split(":", 1)[1].strip()

    header_block = blocks[0] if blocks else []
    name_lines = [l.strip() for l in header_block if not l.startswith("Item Class:") and not l.startswith("Rarity:")]
    res.name = " — ".join(name_lines[:2]) if name_lines else "Bilinmeyen Eşya"

    for ln in lines:
        m_ilvl = re.match(r"Item Level:\s*(\d+)", ln, re.IGNORECASE)
        if m_ilvl:
            res.item_level = int(m_ilvl.group(1))
        m_sock = re.match(r"Sockets:\s*(.+)", ln, re.IGNORECASE)
        if m_sock:
            res.sockets = len(re.findall(r"[SRGBW]", m_sock.group(1)))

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
    is_boots = "boot" in cls_low or "greave" in cls_low or "sandal" in cls_low or "shoe" in cls_low
    is_charm = "charm" in cls_low
    is_caster = arch in ("spell", "minion_dot")
    is_attack = arch in ("dagger_poison", "melee_phys", "melee_ele", "bow", "spear", "crossbow")

    good_mods = 0
    dead_mods = 0
    score = 0
    has_ms = False

    for mod in mod_lines:
        ml = mod.lower()
        nums = [int(n) for n in re.findall(r"\d+", mod)]
        max_num = max(nums) if nums else 0

        # 1. Movement Speed (Universal King)
        if "increased movement speed" in ml:
            has_ms = True
            if max_num >= 25:
                score += 40
                good_mods += 1
                res.pros.append(f"🚀 +{max_num}% Movement Speed (S-Tier!)" if en else f"🚀 %{max_num} Movement Speed (S-Tier!)")
            elif max_num >= 15:
                score += 26
                good_mods += 1
                res.pros.append(f"🏃 +{max_num}% Movement Speed (Great)" if en else f"🏃 %{max_num} Movement Speed (Harika)")
            else:
                score += 14
                good_mods += 1
                res.pros.append(f"🏃 +{max_num}% Movement Speed" if en else f"🏃 %{max_num} Movement Speed")
            continue

        # 2. +Level to Skills (Class-Aware!)
        if re.search(r"\+\d+ to level of all", ml):
            if arch == "trap" and "melee" in ml and "all skill" not in ml:
                dead_mods += 1
                res.warnings.append("⚠️ +Melee Skill levels do NOT scale traps!" if en else "⚠️ +Melee Skill seviyesi tuzaklarını artırmaz!")
            elif is_caster and ("melee" in ml or "projectile" in ml) and "spell" not in ml and "all skill" not in ml:
                dead_mods += 1
                res.warnings.append(f"⚠️ '{mod}' does not fit a caster/minion build!" if en else f"⚠️ '{mod}' büyücü/minion build'ine uymaz!")
            elif is_attack and "spell" in ml and "all skill" not in ml:
                dead_mods += 1
                res.warnings.append(f"⚠️ '{mod}' does not scale attack builds!" if en else f"⚠️ '{mod}' saldırı (attack) build'ini artırmaz!")
            else:
                score += 42
                good_mods += 1
                res.pros.append(f"🌟 Skill Levels: {mod}" if en else f"🌟 Beceri Seviyesi: {mod}")
            continue

        # 3. Cooldown Recovery Rate
        if "cooldown recovery" in ml:
            score += 36 if arch == "trap" else 16
            good_mods += 1
            res.pros.append(f"⚡ Cooldown Recovery Rate ({mod})")
            continue

        # 4. +Spirit
        if "to spirit" in ml:
            score += 38 if arch == "minion_dot" else 30
            good_mods += 1
            res.pros.append(f"👻 +Spirit ({mod}) — Prime stat for reservations!" if en else f"👻 +Spirit ({mod}) — Rezervasyonlar için altın değerinde!")
            continue

        # 5. Trap mods
        if "trap" in ml and any(k in ml for k in ("damage", "speed", "trigger", "cooldown")):
            if arch == "trap":
                score += 30
                good_mods += 1
                res.pros.append(f"💣 Trap Scaling: {mod}" if en else f"💣 Tuzak Güçlendirmesi: {mod}")
            else:
                dead_mods += 1
            continue

        # 6. Spell Damage / Cast Speed
        if "increased spell damage" in ml or "increased cast speed" in ml or "elemental damage with spells" in ml:
            if is_caster:
                score += 30
                good_mods += 1
                res.pros.append(f"🔮 Spell Power: {mod}" if en else f"🔮 Büyü Gücü: {mod}")
            elif arch == "trap":
                dead_mods += 1
                res.warnings.append(f"⚠️ WARNING: '{mod}' does NOT scale traps!" if en else f"⚠️ DİKKAT: '{mod}' tuzağını ETKİLEMEZ!")
            else:
                dead_mods += 1
                res.warnings.append(f"⚠️ WARNING: '{mod}' does NOT scale {build['class_name']} attacks!" if en else f"⚠️ DİKKAT: '{mod}' {build['class_name']} saldırılarını ETKİLEMEZ!")
            continue

        # 7. Minion / Chaos DoT
        if "minion" in ml:
            if arch == "minion_dot":
                score += 30
                good_mods += 1
                res.pros.append(f"💀 Minion Güçlendirmesi: {mod}")
            else:
                dead_mods += 1
            continue

        # 8. Melee Physical / Increased Physical / Attack Speed / Reload / Accuracy
        if "increased melee" in ml or "melee physical damage" in ml:
            if arch in ("melee_phys", "melee_ele", "dagger_poison", "spear"):
                score += 28
                good_mods += 1
                res.pros.append(f"⚔️ Yakın Dövüş Hasarı: {mod}")
            elif arch == "trap":
                dead_mods += 1
                res.warnings.append(f"⚠️ DİKKAT: '{mod}' tuzağını ETKİLEMEZ!")
            else:
                dead_mods += 1
                res.warnings.append(f"⚠️ '{mod}' {build['class_name']} build'ine uymaz!")
            continue

        if "increased physical damage" in ml:
            if is_attack or arch == "trap":
                score += 30 if max_num >= 60 else 22
                good_mods += 1
                res.pros.append(f"⚔️ Fiziksel Hasar: {mod}")
            else:
                dead_mods += 1
            continue

        if "increased attack speed" in ml or "reload speed" in ml:
            if is_attack:
                score += 26
                good_mods += 1
                res.pros.append(f"⚡ Hız Modu: {mod}")
            elif arch == "trap":
                score += 8
            else:
                dead_mods += 1
            continue

        if "accuracy rating" in ml:
            if arch == "spear":
                score += 28
                good_mods += 1
                res.pros.append(f"🎯 Accuracy (Amazon Kritik!): {mod}")
            elif is_attack:
                score += 14
                good_mods += 1
                res.pros.append(f"🎯 Accuracy: {mod}")
            else:
                dead_mods += 1
            continue

        # 9. Flat Added Damage
        if "adds " in ml and " damage" in ml:
            if "to spells" in ml and not is_caster:
                dead_mods += 1
                res.warnings.append("⚠️ 'Adds Damage to Spells' does NOT scale attack/trap weapons!" if en else "⚠️ 'Adds Damage to Spells' saldırı/tuzak silahını etkilemez!")
            elif "to attacks" in ml and is_caster:
                dead_mods += 1
                res.warnings.append("⚠️ 'Adds Damage to Attacks' does NOT scale spells!" if en else "⚠️ 'Adds Damage to Attacks' büyülerini etkilemez!")
            else:
                score += 26
                good_mods += 1
                res.pros.append(f"⚔️ Flat Damage: {mod}" if en else f"⚔️ Düz Hasar (Flat Damage): {mod}")
            continue

        # 10. Universal Offensive Synergies
        if any(k in ml for k in (
            "critical hit chance", "critical damage bonus", "poison", "bleed", "darkness",
            "area of effect", "area damage", "projectile damage", "chaos damage",
            "lightning damage", "cold damage", "fire damage", "elemental damage",
        )):
            score += 20
            good_mods += 1
            res.pros.append(f"🎯 Hasar Sinerjisi: {mod}")
            continue

        # 11. Resistances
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
                score += 12
                good_mods += 1
                res.pros.append(f"🛡️ Direnç: {mod}")
            continue

        # 12. Life / Defenses / Mana
        if "to maximum life" in ml:
            score += 24 if max_num >= 50 else 16
            good_mods += 1
            res.pros.append(f"❤️ Max Life: {mod}")
            continue

        if any(k in ml for k in ("evasion", "energy shield", "armour", "block chance")):
            score += 16
            good_mods += 1
            res.pros.append(f"🛡️ Savunma: {mod}")
            continue

        if any(k in ml for k in ("mana regeneration", "mana on kill", "maximum mana", "flask mana")):
            score += 22 if is_caster else 12
            good_mods += 1
            res.pros.append(f"💧 Mana Desteği: {mod}")
            continue

        if any(k in ml for k in ("light radius", "thorns", "reduced attribute", "stun recovery")):
            dead_mods += 1
            continue

        if len(mod) > 4:
            dead_mods += 1

    # Slot-specific rules
    if is_boots and not has_ms:
        res.warnings.append("❌ No Movement Speed on Boots — skip for leveling!" if en else "❌ Botta Movement Speed YOK — hız koşusunda takma!")
        score = max(0, score - 25)

    if res.sockets >= 2 and (is_trap or is_attack or is_caster):
        score += 12
        res.pros.append(f"💎 {res.sockets} Sockets (Ready for Runes / Soul Cores!)" if en else f"💎 {res.sockets} Soketli (Rune / Soul Core takmaya hazır!)")
    elif is_trap and arch == "trap" and char_level >= 16 and res.sockets == 0 and score >= 35:
        res.craft_hint = (
            "Use Artificer's Orbs for 2 sockets + Flat Physical/Cold Runes!"
            if en else "Artificer's Orb ile 2 soket açıp Flat Physical/Cold Rune ekle!"
        )

    if is_charm:
        res.pros.append(
            "🧿 PoE 2 1.0 gives 6 Charm slots — keep for Anti-Freeze/Stun/Bleed or Boss Res!"
            if en else "🧿 1.0'da 6 Charm slotu var — Anti-Freeze/Stun/Bleed veya Boss Direnci için sakla!"
        )
        score = max(score, 40)

    # Crimson Iron / Fractured Craft candidate detection (ALL classes!)
    if res.rarity.lower() == "rare" and not has_fractured and good_mods >= 2 and dead_mods == 1:
        res.craft_hint = (
            "🔥 CRIMSON IRON CANDIDATE! Good core mods + 1 dead mod → Target the dead mod at the Stronghold Reforging Bench for a permanent FRACTURED roll!"
            if en else
            "🔥 CRIMSON IRON ADAYI! Üzerinde iyi modlar + 1 ölü mod var → Stronghold Reforging Bench'te ölü modu hedefleyip kalıcı FRACTURED dene!"
        )
        res.verdict_level = "CRAFT"

    res.score = min(100, score)

    if res.verdict_level != "CRAFT":
        if res.score >= 65:
            res.verdict = f"🏆 EXCELLENT UPGRADE ({build['class_name']} • {res.score}/100)" if en else f"🏆 MÜKEMMEL EŞYA ({build['class_name']} • {res.score}/100)"
            res.verdict_level = "GREAT"
        elif res.score >= 38:
            res.verdict = f"✅ SOLID UPGRADE ({build['class_name']} • {res.score}/100)" if en else f"✅ KULLANILABİLİR YÜKSELTME ({build['class_name']} • {res.score}/100)"
            res.verdict_level = "GOOD"
        elif res.warnings:
            res.verdict = f"⚠️ STAT MISMATCH ({build['class_name']} • {res.score}/100)" if en else f"⚠️ DİKKAT / UYUMSUZ MOD ({build['class_name']} • {res.score}/100)"
            res.verdict_level = "WARN"
        else:
            res.verdict = f"🗑️ VENDOR / WEAK ({build['class_name']} • {res.score}/100)" if en else f"🗑️ ZAYIF / SATILABİLİR ({build['class_name']} • {res.score}/100)"
            res.verdict_level = "BAD"
    else:
        res.verdict = f"🔥 FRACTURED CRAFT CANDIDATE! ({build['class_name']} • {res.score}/100)" if en else f"🔥 FRACTURED CRAFT ADAYI! ({build['class_name']} • {res.score}/100)"

    top_pro = res.pros[0] if res.pros else ("No major core mod detected" if en else "Belirgin ana mod yok")
    top_warn = res.warnings[0] if res.warnings else ""
    parts = [f"{res.verdict} — {res.name}", top_pro]
    if top_warn:
        parts.append(top_warn)
    if res.craft_hint:
        parts.append(res.craft_hint)
    res.hud_summary = "\n".join(parts)
    return res
