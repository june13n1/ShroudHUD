# -*- coding: utf-8 -*-
"""
ShroudHUD v4.0 — Path of Exile 2 (1.0 - Conquerors of Wraeclast)
Tüm 10 Sınıf İçin Resmi .filter Dosyası Üreticisi & Tek Tıkla Kurucusu
"""

import ctypes
import ctypes.wintypes
import os
from pathlib import Path

from class_builds import get_build


def get_poe2_filter_dir() -> Path:
    """Windows SHGetFolderPathW ile OneDrive yönlendirmeli dahil gerçek Belgeler klasörünü bulur."""
    docs = None
    if os.name == "nt":
        try:
            CSIDL_PERSONAL = 5
            SHGFP_TYPE_CURRENT = 0
            buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
            res = ctypes.windll.shell32.SHGetFolderPathW(
                None, CSIDL_PERSONAL, None, SHGFP_TYPE_CURRENT, buf
            )
            if res == 0 and buf.value:
                docs = Path(buf.value)
        except Exception:
            docs = None
    if docs is None:
        docs = Path.home() / "Documents"
    return docs / "My Games" / "Path of Exile 2"


def _quote_list(items: list) -> str:
    return " ".join(f'"{x}"' for x in items)


def generate_class_filter(strictness: str = "leveling", build_mode: str = "shadow_infiltrator") -> tuple:
    """
    Seçili sınıf ve sıkılık (leveling / atlas / strict) için resmi PoE 2 .filter dosyası üretir.
    Dönüş: (dosya_adı, filtre_metni)
    """
    build = get_build(build_mode)
    cname = build["class_name"]
    cls_str = _quote_list(build["filter_classes"])
    base_str = _quote_list(build["filter_basetypes"])

    # Sınıf bazlı özel silah/taban blokları
    if build["archetype"] == "trap":
        class_block = """
# -----------------------------------------------------------------------------
# 4. SHADOW INFILTRATOR ÖZEL: TUZAK TABANLARI & HANÇERLER
# -----------------------------------------------------------------------------
Show
    BaseType "Urn Trap" "Cluster Trap"
    SetFontSize 42
    SetTextColor 255 235 120 255
    SetBorderColor 255 200 50 255
    SetBackgroundColor 45 32 8 245
    PlayAlertSound 1 250
    PlayEffect Yellow
    MinimapIcon 1 Yellow Kite

Show
    BaseType "Clamping Trap" "Shrapnel Trap" "Trap"
    Rarity >= Magic
    SetFontSize 37
    SetTextColor 255 220 130 255
    SetBorderColor 210 165 55 255
    SetBackgroundColor 28 22 10 235
    PlayEffect Yellow Temp

Show
    Class "Daggers"
    Rarity Rare
    SetFontSize 36
    SetTextColor 180 255 160 255
    SetBorderColor 90 210 110 255
    SetBackgroundColor 15 28 18 235
"""
    else:
        class_block = f"""
# -----------------------------------------------------------------------------
# 4. {cname.upper()} ÖZEL SİLAH & TABAN VURGULARI ({build['short_label']})
# -----------------------------------------------------------------------------
Show
    Class {cls_str}
    Rarity Rare
    SetFontSize 40
    SetTextColor 255 235 120 255
    SetBorderColor 255 200 50 255
    SetBackgroundColor 45 32 8 245
    PlayAlertSound 1 240
    PlayEffect Yellow
    MinimapIcon 1 Yellow Kite

Show
    BaseType {base_str}
    Rarity >= Magic
    SetFontSize 36
    SetTextColor 255 220 130 255
    SetBorderColor 200 160 55 255
    SetBackgroundColor 26 20 10 235
    PlayEffect Yellow Temp
"""

    header = f"""#==============================================================================
# Path of Exile 2 (1.0 - Conquerors of Wraeclast)
# ShroudHUD v4.0 — {build['short_label']} Loot Filter | Mod: {strictness.upper()}
#==============================================================================

# -----------------------------------------------------------------------------
# 1. KRİTİK GÖREV & EN YÜKSEK DEĞERLİ DÜŞÜŞLER (ASLA GİZLENMEZ)
# -----------------------------------------------------------------------------
Show
    Class "Quest"
    SetFontSize 42
    SetTextColor 74 230 58 255
    SetBorderColor 74 230 58 255
    SetBackgroundColor 15 35 15 240
    PlayEffect Green
    MinimapIcon 0 Green Star

Show
    BaseType "Divine Orb" "Mirror" "Perfect Jeweller" "Greater Jeweller" "Fracturing" "Crimson" "Blood Vial" "Omen" "Prospero"
    SetFontSize 45
    SetTextColor 255 0 0 255
    SetBorderColor 255 0 0 255
    SetBackgroundColor 255 255 255 255
    PlayAlertSound 6 300
    PlayEffect Red
    MinimapIcon 0 Red Star

Show
    BaseType "Exalted Orb" "Chaos Orb" "Alchemy" "Regal Orb" "Artificer" "Vaal Orb" "Lesser Jeweller" "Gemcutter" "Essence"
    SetFontSize 42
    SetTextColor 255 215 90 255
    SetBorderColor 255 200 60 255
    SetBackgroundColor 35 24 8 245
    PlayAlertSound 1 300
    PlayEffect Yellow
    MinimapIcon 1 Yellow Circle

Show
    Class "Currency"
    SetFontSize 36
    SetTextColor 240 205 130 255
    SetBorderColor 180 140 65 255
    SetBackgroundColor 20 18 14 235
    PlayAlertSound 2 200
    MinimapIcon 2 Yellow Circle

# -----------------------------------------------------------------------------
# 2. UNCUT GEMS, RUNES, SOUL CORES & CHARMS
# -----------------------------------------------------------------------------
Show
    BaseType "Uncut"
    SetFontSize 42
    SetTextColor 100 240 255 255
    SetBorderColor 60 210 255 255
    SetBackgroundColor 10 30 45 245
    PlayAlertSound 3 260
    PlayEffect Cyan
    MinimapIcon 1 Cyan Triangle

Show
    BaseType "Rune" "Soul Core" "Catalyst" "Distilled" "Relic" "Barya" "Inscribed Ultimatum"
    SetFontSize 38
    SetTextColor 180 230 255 255
    SetBorderColor 100 180 255 255
    SetBackgroundColor 15 24 40 240
    PlayAlertSound 2 220
    PlayEffect Blue
    MinimapIcon 2 Blue Diamond

Show
    BaseType "Charm"
    SetFontSize 35
    SetTextColor 165 255 190 255
    SetBorderColor 70 210 120 255
    SetBackgroundColor 12 30 20 235
    MinimapIcon 2 Green Diamond

# -----------------------------------------------------------------------------
# 3. UNIQUE EŞYALAR, WAYSTONES & JEWELS
# -----------------------------------------------------------------------------
Show
    Rarity Unique
    SetFontSize 44
    SetTextColor 255 150 50 255
    SetBorderColor 255 130 30 255
    SetBackgroundColor 45 18 5 245
    PlayAlertSound 6 300
    PlayEffect Orange
    MinimapIcon 0 Orange Star

Show
    Class "Waystones"
    SetFontSize 40
    SetTextColor 255 255 255 255
    SetBorderColor 230 80 80 255
    SetBackgroundColor 45 14 18 245
    PlayAlertSound 4 260
    PlayEffect Red
    MinimapIcon 1 Red Square

Show
    Class "Jewel"
    SetFontSize 38
    SetTextColor 120 230 255 255
    SetBorderColor 80 190 255 255
    SetBackgroundColor 14 28 42 240
    PlayEffect Blue
    MinimapIcon 2 Blue Diamond
{class_block}"""

    tag_name = f"ShroudHUD_{cname}"
    if strictness == "leveling":
        body = f"""
# -----------------------------------------------------------------------------
# 5. ACT 1–6 HIZLI KOŞU: SINIF TABANLARI, BOTLAR, TAKILAR & RARE
# -----------------------------------------------------------------------------
Show
    BaseType {base_str}
    SetFontSize 34
    SetTextColor 235 210 150 255
    SetBorderColor 160 130 60 255
    SetBackgroundColor 20 18 12 220

Show
    Class "Boots"
    SetFontSize 35
    SetTextColor 150 230 255 255
    SetBorderColor 90 190 240 255
    SetBackgroundColor 14 24 34 230

Show
    Class "Rings" "Amulets" "Belts"
    SetFontSize 35
    SetTextColor 255 230 140 255
    SetBorderColor 200 170 70 255
    SetBackgroundColor 24 20 12 230

Show
    Rarity Rare
    SetFontSize 34
    SetTextColor 255 255 120 255
    SetBorderColor 200 180 60 255
    SetBackgroundColor 24 22 14 230

Show
    BaseType "Flask"
    SetFontSize 30
    SetTextColor 210 230 255 255
    SetBackgroundColor 16 20 28 210

Show
    Rarity Magic
    SetFontSize 25
    SetTextColor 140 175 230 210
    SetBackgroundColor 12 14 20 175

Show
    Rarity Normal
    SetFontSize 20
    SetTextColor 175 175 175 165
    SetBackgroundColor 10 10 12 135
"""
        return (f"{tag_name}_1_Leveling.filter", header + body)

    if strictness == "atlas":
        body = """
# -----------------------------------------------------------------------------
# 5. ERKEN ATLAS (YARI SIKI): DEĞERLİ RARE, TAKI & BOTLAR
# -----------------------------------------------------------------------------
Show
    Class "Rings" "Amulets" "Belts" "Boots"
    Rarity >= Magic
    SetFontSize 35
    SetTextColor 255 230 140 255
    SetBorderColor 180 150 60 255
    SetBackgroundColor 24 20 12 230

Show
    Rarity Rare
    SetFontSize 34
    SetTextColor 255 255 120 255
    SetBorderColor 190 170 60 255
    SetBackgroundColor 24 22 14 230

Hide
    Rarity <= Magic
    SetFontSize 18
"""
        return (f"{tag_name}_2_Atlas.filter", header + body)

    body = f"""
# -----------------------------------------------------------------------------
# 5. SIKI ENDGAME: YÜKSEK DEĞERLİ RARE TAKI / SİLAH / BOT
# -----------------------------------------------------------------------------
Show
    Class "Rings" "Amulets" "Belts" "Boots"
    Rarity Rare
    SetFontSize 36
    SetTextColor 255 230 140 255
    SetBorderColor 220 180 60 255
    SetBackgroundColor 28 22 10 235

Show
    Class {cls_str}
    Rarity Rare
    SetFontSize 38
    SetTextColor 255 235 120 255
    SetBorderColor 240 190 50 255
    SetBackgroundColor 38 26 8 240

Hide
    Rarity <= Rare
    SetFontSize 18
"""
    return (f"{tag_name}_3_StrictEndgame.filter", header + body)


def install_class_filter(strictness: str = "leveling", build_mode: str = "shadow_infiltrator") -> Path:
    target_dir = get_poe2_filter_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    filename, content = generate_class_filter(strictness, build_mode)
    out_path = target_dir / filename
    out_path.write_text(content, encoding="utf-8")
    return out_path


# Geriye dönük uyumluluk sarmalayıcıları
def generate_shadow_filter(strictness: str = "leveling") -> tuple:
    return generate_class_filter(strictness, "shadow_infiltrator")


def install_shadow_filter(strictness: str = "leveling") -> Path:
    return install_class_filter(strictness, "shadow_infiltrator")
