# -*- coding: utf-8 -*-
"""
Path of Exile 2 (1.0 - Conquerors of Wraeclast)
Act 1 - Act 6 Speedrun Rota Veritabanı, Boss Kartları, Dinamik Regex,
XP Delta Hesaplayıcı, Uncut Gem Rehberi ve Client.txt Algılayıcı (v3.0)
"""

import re
from pathlib import Path

VENDOR_REGEX_FULL = '"Urn Trap|Clamping Trap|movement|adds.*[edgl] damage"'
VENDOR_REGEX_TRAPS = '"Urn Trap|Clamping Trap|Clay Trap|Shrapnel Trap"'

# =============================================================================
# DİNAMİK SEVİYE UYUMLU VENDOR REGEX
# =============================================================================
def get_dynamic_vendor_regex(level: int, build_mode: str = "infiltrator") -> tuple:
    """Karakter seviyesine ve build tipine göre en uygun Ctrl+F satıcı Regex'ini üretir."""
    if build_mode == "assassin":
        if level < 16:
            return (
                "Act 1–2 Assassin (Hançer + Hız + Düz Hasar)",
                '"shank|knife|dagger|movement|adds.*[edgl] damage|attack speed"',
            )
        if level < 52:
            return (
                "Act 2–4 Assassin (Hançer + Direnç + Zehir/Kritik)",
                '"dagger|movement|adds.*[edgl] damage|critical|resistance|evasion|energy shield"',
            )
        return (
            "Act 5–Endgame Assassin (Hançer + Hız + Spirit + Direnç)",
            '"dagger|movement|critical|spirit|all.*skills|resistance|maximum life"',
        )

    # Infiltrator Trapper (Ana Rota)
    if level <= 14:
        return (
            f"Lv {level} — Act 1 Trapper (Clamping/Shrapnel + Hız + Flat Damage)",
            '"Clamping Trap|Shrapnel Trap|Glass Shank|movement|adds.*[edgl] damage"',
        )
    if level <= 28:
        return (
            f"Lv {level} — Lv 16+ Urn Trap & Direnç Avı",
            '"Urn Trap|movement|adds.*[edgl] damage|cold resistance|lightning resistance"',
        )
    if level <= 51:
        return (
            f"Lv {level} — Act 3–4 Orta Oyun (Urn/Cluster + CDR + Spirit + Direnç)",
            '"Urn Trap|Cluster Trap|movement|cooldown|resistance|spirit|evasion|energy shield"',
        )
    return (
        f"Lv {level} — Act 5–Endgame (Cluster Trap + CDR + Spirit + +Skills)",
        '"Cluster Trap|movement|cooldown|spirit|all.*skills|trap|resistance|maximum life"',
    )


# =============================================================================
# XP CEZA / HIZ HESAPLAYICI (Alan Seviyesi vs Karakter Seviyesi)
# =============================================================================
def evaluate_xp_delta(char_level: int, area_level: int) -> tuple:
    """Dönüş: (seviye_kodu, kısa_etiket, detaylı_öneri)
    seviye_kodu: 'UNDER', 'OVER', 'IDEAL', 'NONE'
    """
    if not area_level or area_level <= 0:
        return ("NONE", f"Lv {char_level}", "Alan seviyesi bekleniyor — Mavi paket + Supply Cache odaklı koş.")
    diff = char_level - area_level
    if diff <= -3:
        return (
            "UNDER",
            f"⚠️ {diff} Lv GERİDESİN (Alan Lv {area_level})",
            f"Alan senden {abs(diff)} seviye yüksek! XP cezası/ölüm riski: Yol üstündeki Mavi (Magic) paketleri temizle.",
        )
    if diff >= 4:
        return (
            "OVER",
            f"🏃 +{diff} Lv ÖNDESİN (Alan Lv {area_level})",
            f"Alandan {diff} seviye yükseksin! Yaratık kesme — Shroud + koşu ile direkt çıkışa/boss'a fırlat!",
        )
    return (
        "IDEAL",
        f"🟢 İDEAL TEMPO (Lv {char_level} / Alan {area_level})",
        "Tam speedrun temposundasın: Beyaz mobları atla, sadece Mavi paketleri + Supply Cache'leri al.",
    )


# =============================================================================
# ACT 1 -> ACT 6 SPEEDRUN ROTA VERİTABANI
# =============================================================================
SPEEDRUN_STEPS = [
    # ==================== ACT 1 ====================
    {
        "id": "a1_riverbank",
        "act": "Act 1",
        "act_num": 1,
        "zone": "The Riverbank (Sahil)",
        "patterns": ["riverbank"],
        "priority": "MUST",
        "direction": "Sağ üst kıyı şeridini takip et → boss arenası",
        "action": "Auto-Equip KAPAT! İlk hançeri al ama kuşanma → ESC 'Respawn at checkpoint' → 2. hançeri al! Sonra direkt boss'u kesip şehre gir.",
        "skip": "Çift hançeri aldıktan sonra sahilde oyalanma, Shroud + Basket Trap ile ilerle.",
        "next": "Clearfell Encampment (Şehir)",
        "checklist_key": None,
    },
    {
        "id": "a1_town",
        "act": "Act 1",
        "act_num": 1,
        "zone": "Clearfell Encampment (Şehir)",
        "patterns": ["clearfell encampment"],
        "priority": "TOWN",
        "direction": "Satıcı → Görev NPC → Çıkış (maks 20 sn)",
        "action": "Hızlı Pit-Stop: Görev ver, gem al (Lv 3: Freezing + Concussive Trap), F9 ile satıcıda tuzak/bot kontrol et → çık!",
        "skip": "Act 1'de Artificer/Regal/Alchemy/Exalt HARCAMA — Lv 16 Urn Trap için sakla!",
        "next": "Clearfell",
        "checklist_key": None,
    },
    {
        "id": "a1_clearfell",
        "act": "Act 1",
        "act_num": 1,
        "zone": "Clearfell",
        "patterns": ["clearfell"],
        "priority": "MUST",
        "direction": "Kuzey / Kuzeydoğu duvarını takip et (Beira kampı + Grelwood çıkışı)",
        "action": "1) Beira of the Rotten Pack'i kes (+%10 Cold Res: Head of the Winter Wolf kullan). 2) Varric'i kurtar (Conquerors mekaniği).",
        "skip": "Sadece Mavi (Magic) paketleri + Supply Cache'i kes; Mud Burrow'u atlayabilirsin.",
        "next": "The Grelwood",
        "checklist_key": "a1_beira",
    },
    {
        "id": "a1_grelwood",
        "act": "Act 1",
        "act_num": 1,
        "zone": "The Grelwood",
        "patterns": ["grelwood"],
        "priority": "RUN",
        "direction": "Merkezdeki ağaç/Waypoint → dış çemberden Red Vale çıkışı",
        "action": "Ağaçtaki görev objesine dokun, Waypoint aç → direkt Red Vale çıkışını bul!",
        "skip": "Haritayı %100 temizleme; parlayan yol/tabela işaretlerini takip edip Red Vale'ye geç.",
        "next": "The Red Vale",
        "checklist_key": None,
    },
    {
        "id": "a1_redvale",
        "act": "Act 1",
        "act_num": 1,
        "zone": "The Red Vale",
        "patterns": ["red vale"],
        "priority": "MUST",
        "direction": "3 Obelisk genellikle dış üçgen köşelerde yer alır",
        "action": "3 Obelisk'i aç, Clamping Trap al! The Rust King boss'una girmeden mutlaka Lv 5 ol → Rune'ları topla.",
        "skip": "Rust King sonrası Portal/Waypoint ile direkt Grelwood'a dön.",
        "next": "The Grim Tangle → Cemetery",
        "checklist_key": "a1_clamping",
    },
    {
        "id": "a1_grim_tangle",
        "act": "Act 1",
        "act_num": 1,
        "zone": "The Grim Tangle",
        "patterns": ["grim tangle"],
        "priority": "RUN",
        "direction": "Tek duvar (sağ veya sol) takip et → Cemetery çıkışı",
        "action": "Saf geçiş haritası! Beyaz paketlere hiç durma, Shroud + koşu ile Cemetery çıkışına fırlat.",
        "skip": "Sadece yol üstündeki Mavi paketleri ve Supply Cache'i al.",
        "next": "Cemetery of the Eternals",
        "checklist_key": None,
    },
    {
        "id": "a1_cemetery",
        "act": "Act 1",
        "act_num": 1,
        "zone": "Cemetery of the Eternals",
        "patterns": ["cemetery", "mausoleum", "tomb of the consort"],
        "priority": "BOSS",
        "direction": "Dış duvarlardan 2 yan mezar (Mausoleum + Tomb) → Merkez kapı",
        "action": "Mausoleum + Tomb of the Consort anahtarlarını al → Lachlann'ı Shroud + Freeze + Concussive ile erit!",
        "skip": "İki yan mezar odasını hızlıca bitirip ana kapıdan Hunting Grounds'a geç.",
        "next": "Hunting Grounds",
        "checklist_key": None,
    },
    {
        "id": "a1_hunting",
        "act": "Act 1",
        "act_num": 1,
        "zone": "Hunting Grounds",
        "patterns": ["hunting grounds"],
        "priority": "MUST",
        "direction": "Çukur arena (Crowbell) + dış kenardan Freythorn girişi",
        "action": "Çukur arenada THE CROWBELL'i kes (+2 Passive Point)! Ardından mutlaka FREYTHORN girişini bul.",
        "skip": "Freythorn (+30 Spirit) ATLANMAZ — Hunting Grounds'tan direkt oraya sap.",
        "next": "Freythorn (+30 Spirit) → Ogham Farmlands",
        "checklist_key": "a1_crowbell",
    },
    {
        "id": "a1_freythorn",
        "act": "Act 1",
        "act_num": 1,
        "zone": "Freythorn",
        "patterns": ["freythorn"],
        "priority": "MUST",
        "direction": "Kırmızı ışık/sis izi 3 Ritual Altar'a ve boss arenasına götürür",
        "action": "KRİTİK (+30 SPIRIT): 3 Ritual Altar'ı aktifleştir → The King in the Mists'i kes → Gembloom Skull'u ÇANTANDAN KULLAN!",
        "skip": "Altarları bulduğun gibi aç; boss'a girmeden Shroud ile tuzakları yere döşe.",
        "next": "Hunting Grounds → Ogham Farmlands",
        "checklist_key": "a1_freythorn",
    },
    {
        "id": "a1_farmlands",
        "act": "Act 1",
        "act_num": 1,
        "zone": "Ogham Farmlands",
        "patterns": ["ogham farmlands", "farmlands"],
        "priority": "MUST",
        "direction": "Yıkık kulübeler (Una's Lute) + ana yol → Ogham Village",
        "action": "Yıkık kulübeden UNA'S LUTE'u al (+2 Passive Point için Una'ya ver)! Lv 10-11'de Shrapnel Trap'e geç.",
        "skip": "Lute'u alıp Ogham Village çıkışına devam et; şehre sonraki Waypoint'ten dön.",
        "next": "Ogham Village",
        "checklist_key": "a1_una",
    },
    {
        "id": "a1_village",
        "act": "Act 1",
        "act_num": 1,
        "zone": "Ogham Village",
        "patterns": ["ogham village"],
        "priority": "BOSS",
        "direction": "Yanan köy sokaklarından yukarı tırman → Executioner meydanı",
        "action": "The Executioner'ı kes → Manor Ramparts üzerinden Ogham Manor'a tırman.",
        "skip": "Dar sokaklarda Shroud ile paketleri geçip doğrudan boss meydanına koş.",
        "next": "Manor Ramparts → Ogham Manor",
        "checklist_key": None,
    },
    {
        "id": "a1_manor",
        "act": "Act 1",
        "act_num": 1,
        "zone": "Ogham Manor (Act 1 Final)",
        "patterns": ["ogham manor", "manor ramparts"],
        "priority": "BOSS",
        "direction": "Kat 1 sunak (Candlemass) → Merdivenlerden aşağı Count Geonor",
        "action": "KAT 1: Candlemass sunağını aç (+20 Max Life)! Sonra Count Geonor'a gir: Sis fazında Shroud bas, Freeze → Concussive ile bitir!",
        "skip": "Geonor öncesi Cold Direncin yüksek olsun (Beira ödülü + Cold Charm).",
        "next": "Act 2 → Vastiri Outskirts",
        "checklist_key": "a1_candle",
    },

    # ==================== ACT 2 ====================
    {
        "id": "a2_outskirts",
        "act": "Act 2",
        "act_num": 2,
        "zone": "Vastiri Outskirts & Ardura Caravan",
        "patterns": ["vastiri outskirts", "ardura caravan"],
        "priority": "TOWN",
        "direction": "Rathbreaker tepesi → Caravan harita masası",
        "action": "Rathbreaker'ı indirip Ardura Caravan'a gir. Lv 16 OLDUYSAN: Sakladığın orb'larla 6-Mod, 2-Soket URN TRAP craft'la!",
        "skip": "Lv 16 Urn Trap craft'ı seni Act 4'e kadar taşıyacak — F9 Regex ile taban bul!",
        "next": "Mawdun Quarry → Traitor's Passage",
        "checklist_key": "a2_urn16",
    },
    {
        "id": "a2_quarry_traitor",
        "act": "Act 2",
        "act_num": 2,
        "zone": "Mawdun Quarry / Mine / Traitor's Passage",
        "patterns": ["mawdun", "quarry", "traitor's passage", "traitors passage", "halani gates"],
        "priority": "BOSS",
        "direction": "Traitor's Passage mühür işaretleri Balbala odasını gösterir",
        "action": "Quarry/Mine'da Rudja'yı kes → Traitor's Passage'da BALBALA'yı kes (Trial of the Sekhemas anahtarını açar!).",
        "skip": "Halani Gates kilitliyse Caravan'dan Keth ve Valley rotalarına geç.",
        "next": "Keth (+2 Passive & Relic)",
        "checklist_key": None,
    },
    {
        "id": "a2_keth",
        "act": "Act 2",
        "act_num": 2,
        "zone": "Keth → Lost City → Buried Shrines",
        "patterns": ["keth", "lost city", "buried shrines"],
        "priority": "MUST",
        "direction": "Keth dış arenada Kabala → Lost City inişi",
        "action": "Keth'te KABALA, CONSTRICTOR QUEEN'i kes (+2 Passive Point) ve Kabala Clan Relic düşür! Buried Shrines görevini bitir.",
        "skip": "Kabala'nın yılan fazında Shroud ile kenara kaçıp Freezing Trap at.",
        "next": "Valley of the Titans",
        "checklist_key": "a2_kabala",
    },
    {
        "id": "a2_valley",
        "act": "Act 2",
        "act_num": 2,
        "zone": "Valley of the Titans / Mastodon / Bone Pits",
        "patterns": ["valley of the titans", "titan grotto", "mastodon", "bone pits"],
        "priority": "MUST",
        "direction": "Valley Waypoint yakınındaki devasa sunak + Bone Pits (Sun Relic)",
        "action": "Bone Pits'ten Sun Clan Relic al → Valley sunağına 2 Relic'i tak (+1 Charm Slotu + %30 Charm veya %15 Flask Mana — değişebilir!).",
        "skip": "Titan Grotto boss'unu kesip hemen Trial of the Sekhemas (Lv ~22) yoluna dön.",
        "next": "Trial of the Sekhemas (Lv ~22)",
        "checklist_key": "a2_valley",
    },
    {
        "id": "a2_sekhemas",
        "act": "Act 2",
        "act_num": 2,
        "zone": "Trial of the Sekhemas (1. Ascendancy!)",
        "patterns": ["trial of the sekhemas", "sekhemas"],
        "priority": "MUST",
        "direction": "Honour koru: Gauntlet yerine Escape/Ritual/Hourglass odalarını seç",
        "action": "KRİTİK (Lv ~22): Rattlecage'i tuzaklarla uzaktan erit → INFILTRATOR seç → İLK 2 PUAN: EXPERT PLANNING (+%30 CDR, +1 Şarj)!",
        "skip": "Honour kaybetmemek için her odaya Shroud ile gir, düşmanlar körken tuzak at.",
        "next": "Deshar (+2 Passive)",
        "checklist_key": "a2_trial1",
    },
    {
        "id": "a2_deshar",
        "act": "Act 2",
        "act_num": 2,
        "zone": "Deshar → Path of Mourning → Spires of Deshar",
        "patterns": ["deshar", "path of mourning", "spires of deshar"],
        "priority": "MUST",
        "direction": "Deshar kule dibi (Final Letter) → Spires'ta Garukhan Shrine",
        "action": "1) Deshar kule dibinden FINAL LETTER al (+2 Passive → Shambrin). 2) Spires'ta SISTERS OF GARUKHAN SHRINE (+%10 Lightning Res)!",
        "skip": "Lightning direncini almadan Dreadnought boss'u Jamanra'ya girme.",
        "next": "The Dreadnought (Jamanra Boss)",
        "checklist_key": "a2_spires",
    },
    {
        "id": "a2_dreadnought",
        "act": "Act 2",
        "act_num": 2,
        "zone": "The Dreadnought (Act 2 Final)",
        "patterns": ["dreadnought"],
        "priority": "BOSS",
        "direction": "Vanguard köprülerinden düz ileri → Jamanra arenası",
        "action": "Dar köprülerde Shroud + Freezing Trap ile koş → JAMANRA'yı kes! Fırtına fazında kalkanın arkasında kal, tuzakları önceden kur.",
        "skip": "Dreadnought'ta beyaz mob temizleme, direkt Jamanra arenasına in.",
        "next": "Act 3 → Sandswept Marsh / Ziggurat",
        "checklist_key": None,
    },

    # ==================== ACT 3 ====================
    {
        "id": "a3_town_marsh",
        "act": "Act 3",
        "act_num": 3,
        "zone": "Sandswept Marsh & Ziggurat Encampment",
        "patterns": ["sandswept marsh", "ziggurat encampment", "marsh"],
        "priority": "TOWN",
        "direction": "Marsh boyunca yukarı → Ziggurat kapısı",
        "action": "Marsh'tan hızlıca geçip Ziggurat'a gir. F9 Dinamik Regex ile güncel tuzak/CDR/bot ara, dirençleri kontrol et.",
        "skip": "Şehirde 20 sn pit-stop; hemen Jungle Ruins'e çık.",
        "next": "Jungle Ruins (+2 Passive)",
        "checklist_key": None,
    },
    {
        "id": "a3_jungle",
        "act": "Act 3",
        "act_num": 3,
        "zone": "Jungle Ruins",
        "patterns": ["jungle ruins"],
        "priority": "MUST",
        "direction": "Taş harabe koridorları → Mighty Silverfist + Venom Crypts girişi",
        "action": "MIGHTY SILVERFIST'i kes (+2 Passive Point)! Ardından Venom Crypts'e girip kalıcı buff'ını al.",
        "skip": "Silverfist'in yere vurma saldırısından Shroud ile yanına sıçra.",
        "next": "The Venom Crypts → Infested Barrens",
        "checklist_key": "a3_silverfist",
    },
    {
        "id": "a3_venom",
        "act": "Act 3",
        "act_num": 3,
        "zone": "The Venom Crypts (Kalıcı Seçim!)",
        "patterns": ["venom crypts"],
        "priority": "MUST",
        "direction": "İçerideki cesetten Venom Phial al → Servi'ye götür",
        "action": "DEĞİŞTİRİLEMEZ SEÇİM: Venom Draught → Shadow için +%30 Elemental Ailment Threshold (veya mana sıkıntın varsa +%25 Mana Regen) seç!",
        "skip": "Seçimi yapıp direkt Infested Barrens / Azak Bog'a ilerle.",
        "next": "Infested Barrens → Azak Bog (+30 Spirit)",
        "checklist_key": "a3_venom",
    },
    {
        "id": "a3_azak",
        "act": "Act 3",
        "act_num": 3,
        "zone": "The Azak Bog (+30 Spirit!)",
        "patterns": ["azak bog", "bog"],
        "priority": "MUST",
        "direction": "Meşale/ateş yanan çubuk izleri Ignagduk'a götürür",
        "action": "KRİTİK (+30 SPIRIT): IGNAGDUK, THE BOG WITCH'i kes → +30 Spirit kazan (60 Spirit ile Herald of Ice aç)!",
        "skip": "Ignagduk ateş hasarı vurur — Fire Charm takılı olsun, Freeze ile kilitle.",
        "next": "Infested Barrens → Jiquani / Drowned City",
        "checklist_key": "a3_azak",
    },
    {
        "id": "a3_barrens_jiquani",
        "act": "Act 3",
        "act_num": 3,
        "zone": "Infested Barrens / Chimeral / Jiquani",
        "patterns": ["infested barrens", "chimeral wetlands", "jiquani", "matlan waterways"],
        "priority": "RUN",
        "direction": "Soul Core odaları → Jiquani kapıları → Waterways kolları",
        "action": "Soul Core'ları topla, Chimeral boss'undan Trial of Chaos girişini aç, Machinarium + Sanctum + Waterways'i seri geç.",
        "skip": "Jiquani koridorlarında sadece kapı önündeki Mavi paketleri kes.",
        "next": "Temple of Chaos (2. Ascendancy) / Drowned City",
        "checklist_key": None,
    },
    {
        "id": "a3_trial_chaos",
        "act": "Act 3",
        "act_num": 3,
        "zone": "The Temple of Chaos (2. Ascendancy!)",
        "patterns": ["temple of chaos", "trial of chaos"],
        "priority": "MUST",
        "direction": "4 oda → Boss → Altar of Ascendancy",
        "action": "KRİTİK (3-4. Ascendancy Puanı): Trial of Chaos'u bitir → STOLEN SIGHT al (Kör düşmanlara dev Evasion, Accuracy & Crit)!",
        "skip": "Negatif mod seçerken 'daha fazla hasar' yerine kaçabileceğin alan hazard'larını seç.",
        "next": "The Drowned City → Apex of Filth → Utzaal",
        "checklist_key": "a3_trial2",
    },
    {
        "id": "a3_utzaal_aggorat",
        "act": "Act 3",
        "act_num": 3,
        "zone": "Drowned City / Apex / Utzaal / Aggorat / Black Chambers",
        "patterns": ["drowned city", "apex of filth", "utzaal", "aggorat", "black chambers"],
        "priority": "BOSS",
        "direction": "Aggorat sunağı (Blood Sacrifice) → Black Chambers (Doryani)",
        "action": "1) Aggorat: Sacrificial Heart ile BLOOD SACRIFICE (+2 Passive)! 2) Viper Napuatzi & Doryani'yi kes → Act 4'e geç!",
        "skip": "Act 3 Fire Res yan ödülünü almayı unutma. Doryani lazerlerinde Shroud kullan.",
        "next": "Act 4 → Kingsmarch (Karui Adaları)",
        "checklist_key": "a3_aggorat",
    },

    # ==================== ACT 4 ====================
    {
        "id": "a4_kingsmarch",
        "act": "Act 4",
        "act_num": 4,
        "zone": "Kingsmarch (Karui Adaları Hub)",
        "patterns": ["kingsmarch"],
        "priority": "TOWN",
        "direction": "Rıhtımda Kaptan Makoru + Ange's Currency Exchange",
        "action": "HIZLI ROTA: Sadece ana harita/silah parçası adalarına yelken aç! Ange's Currency Exchange ile eksik direnç/orb tamamla.",
        "skip": "Gereksiz yan adaları atla: Whakapanu, Halls of the Dead, Abandoned Prison, Shrike Island, Arastas!",
        "next": "Whakapanu / Halls of the Dead / Abandoned Prison",
        "checklist_key": None,
    },
    {
        "id": "a4_islands",
        "act": "Act 4",
        "act_num": 4,
        "zone": "Karui Adaları (Halls of the Dead / Whakapanu / Prison / Shrike)",
        "patterns": ["isle of kin", "volcanic warrens", "kedge bay", "journey's end", "whakapanu", "singing caverns", "eye of hinekora", "halls of the dead", "abandoned prison", "armoury", "solitary confinement", "shrike island"],
        "priority": "MUST",
        "direction": "Ada kıyısından iç merkeze → Boss / Parça → Waypoint ile Kingsmarch",
        "action": "Halls of the Dead (Yama The White → +2 Passive & Tattoo) + ana görev adalarından +4 Passive & %5 Mana ödüllerini topla!",
        "skip": "Lv 52'ye yaklaştığında CLUSTER TRAP'e geçiş için Uncut Gem ayır.",
        "next": "Arastas (Act 4 Final)",
        "checklist_key": "a4_passives",
    },
    {
        "id": "a4_arastas",
        "act": "Act 4",
        "act_num": 4,
        "zone": "Arastas (Act 4 Final)",
        "patterns": ["arastas"],
        "priority": "BOSS",
        "direction": "Kilise kapısını yar → Torvian arenası",
        "action": "Torvian, Hand of the Saviour'ı kes → Act 5 Oriath'a geç! Lv 52+ olduysan CLUSTER TRAP kurulumunu aktif et.",
        "skip": "Act 5 öncesi Fire/Cold/Lightning dirençlerini %75'e yaklaştır ve 6 Charm'ı doldur.",
        "next": "Act 5 → Oriath Harbor",
        "checklist_key": "a5_cluster",
    },

    # ==================== ACT 5 & 6 ====================
    {
        "id": "a5_oriath",
        "act": "Act 5",
        "act_num": 5,
        "zone": "Oriath (Harbor / Slums / Estates / Temple / Grand Arena)",
        "patterns": ["oriath", "twisted slums", "rich estates", "temple district", "grand arena"],
        "priority": "BOSS",
        "direction": "Harbor → Slums → Estates → Temple District → Grand Arena (Thrax)",
        "action": "Cluster Trap + Freezing Trap + Herald of Ice ile sokakları hızla süpür → Grand Arena'da THRAX, THE CYCLOPS'u kes! Kalan +Spirit & Passive kitaplarını topla.",
        "skip": "Beyaz yaratıkları atla, Mavi paket + Supply Cache + yan boss kitaplarını al.",
        "next": "Act 6 → The Path of Exile",
        "checklist_key": None,
    },
    {
        "id": "a6_finale",
        "act": "Act 6",
        "act_num": 6,
        "zone": "Act 6 Final (Path of Exile / Belly / Nexus of the Beast)",
        "patterns": ["path of exile", "belly of the beast", "nexus of the beast"],
        "priority": "BOSS",
        "direction": "Path of Exile → Belly of the Beast → Nexus of the Beast",
        "action": "SON DÜZLÜK: Çantandaki tüm Passive/Spirit kitaplarını kullan (%75 Direnç + 6 Charm) → The Beast final savaşını bitirip direkt ATLAS'a çık!",
        "skip": "Final boss'ta her faz öncesi Shroud basıp ızgara tuzak döşe.",
        "next": "ENDGAME → Atlas, Stronghold & Izaro's Prototype!",
        "checklist_key": "a56_final",
    },
    {
        "id": "endgame_atlas",
        "act": "Endgame",
        "act_num": 7,
        "zone": "Atlas / Stronghold / Mapping",
        "patterns": ["hideout", "ziggurat refuge", "stronghold", "atlas", "castle"],
        "priority": "MUST",
        "direction": "Stronghold → 3 Commander Gönder → Kaleleri Fethet",
        "action": "1) Faction seç (Maraketh önerilir) & 3 Commander gönder! 2) Cloak of Darkness (60 Spirit) aç! 3) 4. Trial → IZARO'S PROTOTYPE!",
        "skip": "Kalelerden düşen Crimson Iron'ı 3 iyi + 1 ölü modlu yüksek iLvl eşyada Fractured craft için kullan!",
        "next": "Pinnacle Bosses & T15+ Maps",
        "checklist_key": None,
    },
]

# =============================================================================
# BOSS ARENA KARTLARI (Boss bölgesine girince HUD otomatik Boss Moduna geçer!)
# =============================================================================
BOSS_CARDS = [
    {
        "patterns": ["red vale"],
        "boss": "The Rust King (Act 1)",
        "resist_charm": "🛡️ Fiziksel / Kanama (Lv 5 öncesi girme!)",
        "lethal": "Kılıç çağırıp fırlattığında daire çizerek yürü, ortada durma.",
        "rotation": "Shroud → Clamping/Basket Trap → Freezing Trap → Concussive Trap",
    },
    {
        "patterns": ["freythorn"],
        "boss": "The King in the Mists (+30 Spirit)",
        "resist_charm": "🛡️ Chaos / Fiziksel • Anti-Stun veya Anti-Freeze Charm",
        "lethal": "Kırmızı debuff = HAREKET ET, Mor debuff = DUR! Çağırdığı totemleri hemen kır.",
        "rotation": "Faz başında Shroud → Tuzak ızgarası → Freezing Trap ile kilitle.",
    },
    {
        "patterns": ["ogham manor"],
        "boss": "Count Geonor (Act 1 Final)",
        "resist_charm": "❄️ COLD RESISTANCE + Thawing (Anti-Freeze) Charm ZORUNLU!",
        "lethal": "Sis fazında kurtlar dalarken şiir okur — ses bitince yana yuvarlan/Shroud bas (tek atan atılış!).",
        "rotation": "Sis bitiminde Shroud → Shrapnel → Freezing → Concussive Shatter!",
    },
    {
        "patterns": ["keth"],
        "boss": "Kabala, Constrictor Queen (+2 Passive)",
        "resist_charm": "🛡️ Fiziksel / Poison • Anti-Bleed/Poison Charm",
        "lethal": "Yılan duvarı kapanırken Shroud ile duvarın arkasındaki boşluğa sıçra.",
        "rotation": "Shroud → Urn/Shrapnel Trap → Freezing Trap → Concussive.",
    },
    {
        "patterns": ["trial of the sekhemas", "sekhemas"],
        "boss": "Rattlecage (1. Ascendancy — Honour Koruma)",
        "resist_charm": "🔥 Fire Resistance + Anti-Stun Charm",
        "lethal": "Yere vurduğu lav dalgaları Honour eritir! Asla dibinde durma, uzaktan tuzak at.",
        "rotation": "Shroud (Blind) → Maksimum mesafeden Freezing + Urn/Concussive yağmuru.",
    },
    {
        "patterns": ["dreadnought"],
        "boss": "Jamanra, The Abomination (Act 2 Final)",
        "resist_charm": "⚡ LIGHTNING RESISTANCE (Spires +%10 al!) + Anti-Shock Charm",
        "lethal": "Kum fırtınasında Asala'nın kalkanının içine gir! Kırmızı kılıç şoku yere indiğinde Shroud ile kenara atla.",
        "rotation": "Fırtına biter bitmez Shroud → Shrapnel → Freezing → Concussive.",
    },
    {
        "patterns": ["azak bog", "bog"],
        "boss": "Ignagduk, The Bog Witch (+30 Spirit)",
        "resist_charm": "🔥 FIRE RESISTANCE + Fire Burst Charm",
        "lethal": "Süpürgesiyle ateş hattı çektiğinde dikine (yana) kaç, yanık zeminde bekleme.",
        "rotation": "Shroud → Freezing Trap (uçuşunu böler!) → Concussive Shatter.",
    },
    {
        "patterns": ["utzaal", "aggorat", "black chambers"],
        "boss": "Viper Napuatzi & Doryani (Act 3 Final)",
        "resist_charm": "☠️ Chaos/Poison (Viper) • 🔥⚡ Fire+Lightning (Doryani)",
        "lethal": "Viper mızrak duvarında güvenli aralığa geç; Doryani dönen lazerlerde Shroud ile ters yöne atla.",
        "rotation": "Shroud → Shrapnel/Urn → Freezing → Concussive (faz geçişinde ön kurulum!).",
    },
    {
        "patterns": ["arastas"],
        "boss": "Torvian, Hand of the Saviour (Act 4 Final)",
        "resist_charm": "🛡️ %75 Elemental Direnç + Anti-Stun/Freeze Charm",
        "lethal": "Ağır balyoz/alan patlamalarını Shroud ile arkasına geçerek atlat.",
        "rotation": "Lv 52+ Cluster Trap → Freezing Trap → Concussive Shatter.",
    },
    {
        "patterns": ["grand arena", "oriath"],
        "boss": "Thrax, the Cyclops (Act 5)",
        "resist_charm": "🛡️ Yüksek Evasion/ES + %75 Direnç + Anti-Stun Charm",
        "lethal": "Göz ışını ve zemin parçalama saldırılarında asla düz geri kaçma, yana/arkasına Shroud bas.",
        "rotation": "Shroud → Cluster Trap (Impale) → Freezing Trap → Concussive.",
    },
    {
        "patterns": ["nexus of the beast", "belly of the beast"],
        "boss": "The Beast (Act 6 Final — Atlas Kapısı)",
        "resist_charm": "🛡️ %75 TÜM Elemental Direnç + 6 Charm Dolu + Chaos Direnç",
        "lethal": "Arena karardığında / büyük yükleme başladığında kenarlara çekilip Shroud ile gizlen.",
        "rotation": "Faz başlamadan Cluster + Freezing ızgarası → Concussive / Izaro's Prototype.",
    },
]

# =============================================================================
# UNCUT GEM TIER REHBERİ (Hangi Tier Uncut Gem'den Hangi Taşı Kesmelisin?)
# =============================================================================
UNCUT_GEM_GUIDE = [
    ("Skill Gem — Tier 1 (Lv 1)", "Shroud (Hançer) + Basket/Başlangıç Tuzağı", "Viper Strike + Shroud"),
    ("Skill Gem — Tier 2–3 (Lv 3–6)", "Freezing Trap + Concussive Trap (ZORUNLU!)", "Blade of Night + Pestilent Volley"),
    ("Skill Gem — Tier 4–5 (Lv 10–14)", "Shrapnel Trap (Ana Impale kurulumu)", "Cloak/Stealth + Zehir yükseltmeleri"),
    ("Skill Gem — Tier 9–11 (Lv 45–52)", "Cluster Trap (Lv 52+ Harita temizleme geçişi!)", "Eclipse + yüksek seviye hançer becerileri"),
    ("Support Gem — Tier 1", "Brutality I, Ice Bite I, Magnified Area I, Concentrated Area", "Deadly Poison I, Escalating Poison, Swift Affliction"),
    ("Support Gem — Tier 2–3", "Cooldown Recovery I (EN KRİTİK!), Overabundance / Trap Speed", "Ambush / Darkness & Kritik destekleri"),
    ("Spirit Gem — Erken (Act 1, 30 Spirit)", "Scrap Collector (Cooldown / Rearm akıcılığı)", "Erken Stealth / Evasion rezervasyonu"),
    ("Spirit Gem — Orta (Act 3, 60 Spirit)", "Herald of Ice (Zincirleme buz patlamaları!)", "Herald of Plague / Zehir yayılımı"),
    ("Spirit Gem — Endgame (60–100+ Spirit)", "Cloak of Darkness (60 Spirit → Guard Kalkanı) + Herald of Ice", "Cloak of Darkness + Evasion/Darkness"),
]

# =============================================================================
# CONQUERORS OF WRAECLAST TAKTİK BİRLİK EŞLEŞTİRME TABLOSU
# =============================================================================
CONQUERORS_MATCHUPS = [
    ("Düşman Okçular / Menzilli", "🛡️ Kalkanlı Paralı Askerler (Ezomyte / Shield-Bearers)", "Ön hatta kalkan koy, düşman oklarını emer; arkadan tuzakla temizle."),
    ("Düşman İnsan Piyadeler", "🔥 Ateş Büyücüleri / Alan Hasarı Birlikleri", "Piyadeleri hızla eritir; senin Freezing Trap'in onları ateşte sabitler."),
    ("Düşman Ağır Şövalye / Tank", "🏹 Menzilli Zırh Delici + Senin Impale/Freeze Tuzağın", "Ağır zırhlıları dondurup Concussive + Shrapnel ile kendin indir."),
    ("Açık Kale Kuşatması (Atlas)", "🐎 Maraketh Süvari & Skirmisher (Önerilen Faction)", "Hızlı hareket eder, açık alanda kule/komutanları en seri şekilde düşürür."),
    ("Düşman Komutan / Boss", "⚡ DOĞRUDAN SEN DAL (Shroud + Freeze + Concussive)", "Komutan ölmeden askerlerin ölmesin — komutan anahtarı düşürür!"),
]

LEVEL_MILESTONES = [
    (3, "💎 Lv 3: Freezing Trap + Concussive Trap al! (İlk Freeze → Shatter kombosu)"),
    (5, "⚔️ Lv 5: Red Vale'de Clamping Trap al ve The Rust King'i kes!"),
    (10, "🔥 Lv 10: Shrapnel Trap açıldı! Shroud → Shrapnel → Freezing kombosuna geç!"),
    (11, "🔍 Lv 11: Şehre uğradığında F9 (Dinamik Regex) ile yeni tuzak + hareket hızlı bot bak!"),
    (16, "🏆 ALTIN AN (Lv 16): Sakladığın orb'larla 6-Mod, 2-Soket URN TRAP craft'la!"),
    (22, "🌟 Lv 22: Trial of the Sekhemas zamanı! Infiltrator → EXPERT PLANNING (+%30 CDR, +1 Şarj)!"),
    (35, "🌟 Lv 35: Act 3 Trial of Chaos → STOLEN SIGHT + Herald of Ice hazırla!"),
    (52, "⚡ Lv 52: CLUSTER TRAP harita temizleme geçişi + 6 Charm slotunu tamamla!"),
    (65, "🛡️ Lv 65: Act 6 Final & Atlas öncesi %75 Elemental Direnç + tüm kitapları kontrol et!"),
    (75, "⚙️ Lv 75+: Endgame Zirvesi — Izaro's Prototype + Cloak of Darkness (60 Spirit) + Crimson Iron Craft!"),
]


def detect_client_txt_paths() -> list:
    found = []
    candidates = [
        Path(r"C:\Program Files (x86)\Steam\steamapps\common\Path of Exile 2\logs\Client.txt"),
        Path(r"C:\Program Files\Grinding Gear Games\Path of Exile 2\logs\Client.txt"),
        Path(r"C:\Program Files (x86)\Grinding Gear Games\Path of Exile 2\logs\Client.txt"),
        Path(r"C:\Games\Path of Exile 2\logs\Client.txt"),
        Path(r"D:\Games\Path of Exile 2\logs\Client.txt"),
    ]
    vdf_path = Path(r"C:\Program Files (x86)\Steam\steamapps\libraryfolders.vdf")
    if vdf_path.exists():
        try:
            text = vdf_path.read_text(encoding="utf-8", errors="ignore")
            for match in re.findall(r'"path"\s+"([^"]+)"', text):
                lib = Path(match.replace("\\\\", "\\"))
                candidates.append(lib / "steamapps" / "common" / "Path of Exile 2" / "logs" / "Client.txt")
        except Exception:
            pass

    seen = set()
    for path in candidates:
        key = str(path).lower()
        if key not in seen and path.exists():
            seen.add(key)
            found.append(path)
    return found


def match_zone_to_step(zone_name: str):
    if not zone_name:
        return None, -1
    low = zone_name.strip().lower().rstrip(".")
    best_idx = -1
    best_len = 0
    for idx, step in enumerate(SPEEDRUN_STEPS):
        for pat in step["patterns"]:
            if pat in low and len(pat) > best_len:
                best_len = len(pat)
                best_idx = idx
    if best_idx >= 0:
        return SPEEDRUN_STEPS[best_idx], best_idx
    return None, -1


def match_boss_for_zone(zone_name: str):
    if not zone_name:
        return None
    low = zone_name.strip().lower().rstrip(".")
    for card in BOSS_CARDS:
        for pat in card["patterns"]:
            if pat in low:
                return card
    return None


def get_next_level_milestone(current_level: int):
    for lv, msg in LEVEL_MILESTONES:
        if current_level <= lv:
            return lv, msg
    return 90, "⚙️ Pinnacle Boss'lar, Kale Fetihleri ve Crimson Iron Fractured Craft!"
