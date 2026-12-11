# -*- coding: utf-8 -*-
"""
ShroudHUD — Otomatik Birim ve Entegrasyon Test Paketi
Çalıştırma: python -m unittest discover -s tests -v
"""

import importlib.machinery
import importlib.util
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import class_builds as cb
import i18n
import item_analyzer as ia
import loot_filter as lf
import speedrun_data as sd


def _load_shroudhud_module():
    path = ROOT / "ShroudHUD.pyw"
    loader = importlib.machinery.SourceFileLoader("shroudhud_app", str(path))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


class TestSpeedrunData(unittest.TestCase):
    def test_zone_matching_precision_and_no_collision(self):
        cases = {
            "The Riverbank": "a1_riverbank",
            "Clearfell Encampment": "a1_town",
            "Clearfell": "a1_clearfell",
            "The Red Vale": "a1_redvale",
            "Freythorn": "a1_freythorn",
            "Ogham Manor": "a1_manor",
            "Ardura Caravan": "a2_outskirts",
            "Keth": "a2_keth",
            "Valley of the Titans": "a2_valley",
            "Trial of the Sekhemas": "a2_sekhemas",
            "The Spires of Deshar": "a2_deshar",
            "The Dreadnought": "a2_dreadnought",
            "Jungle Ruins": "a3_jungle",
            "The Venom Crypts": "a3_venom",
            "The Azak Bog": "a3_azak",
            "The Temple of Chaos": "a3_trial_chaos",
            "Kingsmarch": "a4_kingsmarch",
            "Arastas": "a4_arastas",
            "The Grand Arena": "a5_oriath",
            "The Nexus of the Beast": "a6_finale",
        }
        for zone_name, expected_id in cases.items():
            step, idx = sd.match_zone_to_step(zone_name)
            self.assertIsNotNone(step, f"Eşleşmeyen bölge: {zone_name}")
            self.assertEqual(step["id"], expected_id, f"{zone_name} yanlış eşleşti: {step['id']}")
            self.assertGreaterEqual(idx, 0)

    def test_xp_delta_thresholds(self):
        self.assertEqual(sd.evaluate_xp_delta(10, 14)[0], "UNDER")
        self.assertEqual(sd.evaluate_xp_delta(18, 13)[0], "OVER")
        self.assertEqual(sd.evaluate_xp_delta(15, 14)[0], "IDEAL")
        self.assertEqual(sd.evaluate_xp_delta(5, 0)[0], "NONE")

    def test_all_10_classes_registered_and_complete(self):
        builds = cb.list_all_builds()
        class_names = {b["class_name"] for b in builds}
        expected_10 = {
            "Shadow", "Duelist", "Ranger", "Huntress", "Monk",
            "Mercenary", "Warrior", "Sorceress", "Witch", "Druid",
        }
        self.assertEqual(class_names, expected_10)
        for b in builds:
            rx_title, rx_str = sd.get_dynamic_vendor_regex(20, b["id"])
            self.assertTrue(rx_title and rx_str)
            fname, content = lf.generate_class_filter("leveling", b["id"])
            self.assertTrue(fname.endswith(".filter"))
            self.assertIn("Show", content)
            self.assertNotIn("ItemClass", content)

    def test_english_localization_hud_and_analyzer(self):
        step, _ = sd.match_zone_to_step("Ogham Manor")
        loc_step = i18n.localize_step(step, "en")
        self.assertIn("Count Geonor", loc_step["action"])
        boss = i18n.localize_boss(sd.match_boss_for_zone("Ogham Manor"), "en")
        self.assertIn("COLD RESISTANCE", boss["resist_charm"])

        sample = (
            "Item Class: Traps\nRarity: Rare\nDoom Urn\nUrn Trap\n--------\n"
            "Item Level: 78\nSockets: S S\n--------\n"
            "Adds 28 to 49 Physical Damage\n24% increased Trap Damage\n"
            "18% increased Cooldown Recovery Rate\n12% increased Light Radius\n"
        )
        res = ia.analyze_poe_item(sample, "shadow_infiltrator", 75, lang="en")
        self.assertIn("FRACTURED CRAFT CANDIDATE", res.verdict)
        self.assertIn("CRIMSON IRON CANDIDATE", res.craft_hint)

    def test_sorceress_and_ranger_item_analyzer_rules(self):
        wand = (
            "Item Class: Wands\nRarity: Rare\nStorm Spire\nBone Wand\n--------\n"
            "Item Level: 45\n--------\n"
            "+2 to Level of all Lightning Spell Skills\n"
            "48% increased Spell Damage\n"
            "16% increased Cast Speed\n"
        )
        r_sorc = ia.analyze_poe_item(wand, "sorceress", 45)
        self.assertEqual(r_sorc.verdict_level, "GREAT")
        self.assertEqual(len(r_sorc.warnings), 0)

        r_rng = ia.analyze_poe_item(wand, "ranger", 45)
        self.assertGreaterEqual(len(r_rng.warnings), 1)

    def test_dynamic_vendor_regex_progression(self):
        self.assertIn("Clamping Trap", sd.get_dynamic_vendor_regex(7, "shadow_infiltrator")[1])
        self.assertIn("Urn Trap", sd.get_dynamic_vendor_regex(16, "shadow_infiltrator")[1])
        self.assertIn("cooldown", sd.get_dynamic_vendor_regex(38, "shadow_infiltrator")[1])
        self.assertIn("Cluster Trap", sd.get_dynamic_vendor_regex(56, "shadow_infiltrator")[1])
        self.assertIn("dagger", sd.get_dynamic_vendor_regex(20, "shadow_assassin")[1])
        self.assertIn("bow", sd.get_dynamic_vendor_regex(20, "ranger")[1])
        self.assertIn("wand", sd.get_dynamic_vendor_regex(20, "sorceress")[1])

    def test_boss_cards_match(self):
        self.assertIn("Count Geonor", sd.match_boss_for_zone("Ogham Manor")["boss"])
        self.assertIn("Jamanra", sd.match_boss_for_zone("The Dreadnought")["boss"])
        self.assertIn("Rattlecage", sd.match_boss_for_zone("Trial of the Sekhemas")["boss"])
        self.assertIsNone(sd.match_boss_for_zone("Clearfell Encampment"))


class TestItemAnalyzer(unittest.TestCase):
    def test_non_item_text_ignored(self):
        res = ia.analyze_poe_item("Merhaba dünya, bu bir eşya değil")
        self.assertFalse(res.is_poe_item)

    def test_crimson_iron_fractured_candidate_detection(self):
        sample = (
            "Item Class: Traps\nRarity: Rare\nDoom Urn\nUrn Trap\n--------\n"
            "Item Level: 78\nSockets: S S\n--------\n"
            "Adds 28 to 49 Physical Damage\n"
            "24% increased Trap Damage\n"
            "18% increased Cooldown Recovery Rate\n"
            "12% increased Light Radius\n"
        )
        res = ia.analyze_poe_item(sample, "infiltrator", 75)
        self.assertTrue(res.is_poe_item)
        self.assertEqual(res.verdict_level, "CRAFT")
        self.assertIn("CRIMSON IRON", res.craft_hint)
        self.assertGreaterEqual(res.score, 80)

    def test_spell_damage_and_no_movement_speed_warnings(self):
        sample = (
            "Item Class: Boots\nRarity: Rare\nSlow Stride\nHunting Shoes\n--------\n"
            "Item Level: 24\n--------\n"
            "32% increased Spell Damage\n"
            "+18 to Maximum Life\n"
        )
        res = ia.analyze_poe_item(sample, "infiltrator", 22)
        self.assertTrue(res.is_poe_item)
        joined = " ".join(res.warnings)
        self.assertIn("ETKİLEMEZ", joined)
        self.assertIn("Movement Speed", joined)


class TestLootFilter(unittest.TestCase):
    def test_all_strictness_presets_valid_syntax(self):
        for preset in ("leveling", "atlas", "strict"):
            fname, content = lf.generate_shadow_filter(preset)
            self.assertTrue(fname.endswith(".filter"))
            self.assertIn("Show", content)
            self.assertIn('Class "Currency"', content)
            self.assertIn('BaseType "Urn Trap" "Cluster Trap"', content)
            self.assertNotIn("ItemClass", content)

    def test_poe2_filter_dir_resolution(self):
        p = lf.get_poe2_filter_dir()
        self.assertTrue(str(p).endswith(os.path.join("My Games", "Path of Exile 2")))


class TestGuiIntegration(unittest.TestCase):
    def test_watcher_boss_mode_splits_and_commanders(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PyQt5.QtWidgets import QApplication

        app = QApplication.instance() or QApplication([])
        mod = _load_shroudhud_module()

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_path = Path(tmpdir)
            # İzole test ortamı (gerçek kullanıcı profiline dokunma!)
            mod.DATA_DIR = tmp_path
            mod.PROFILES_FILE = tmp_path / "profiles.json"
            mod.SETTINGS_FILE = tmp_path / "settings.json"
            mod.LEGACY_PROGRESS_FILE = tmp_path / "checklist_progress.json"

            win = mod.PoE2ShadowGuideWindow()
            win.sound_enabled = False

            log_file = tmp_path / "Client.txt"
            log_file.write_text(
                "2026/12/11 23:00:00 100 abc [INFO Client 10] : You have entered The Riverbank.\n",
                encoding="utf-8",
            )
            win.watcher.set_path(str(log_file))
            win.prof["run_seconds"] = 300

            with open(log_file, "a", encoding="utf-8") as f:
                f.write('2026/12/11 23:05:00 200 abc [INFO Client 10] : Generating level 15 area "Act1_OghamManor"\n')
                f.write("2026/12/11 23:05:01 201 abc [INFO Client 10] : You have entered Ogham Manor.\n")
                f.write("2026/12/11 23:05:10 210 abc [INFO Client 10] : TestShadow has been slain.\n")
                f.write("2026/12/11 23:05:20 220 abc [INFO Client 10] : TestShadow has been slain.\n")
                f.write("2026/12/11 23:06:00 260 abc [INFO Client 10] : TestShadow is now level 16\n")
                f.write("2026/12/11 23:07:00 320 abc [INFO Client 10] : You have entered Ardura Caravan.\n")
            win.watcher._poll()

            self.assertEqual(win.prof["level"], 16)
            self.assertEqual(win.area_level, 15)
            self.assertIn("Act 1 Bitiş", win.prof["act_splits"])
            self.assertEqual(len(win.prof["deaths"]), 2)

            win._on_zone_entered("Ogham Manor", 15)
            win.toggle_hud_mode()
            self.assertTrue(win.hud.isVisible())
            self.assertTrue(win.hud.boss_frame.isVisible())

            win._start_commander_timer(0, 15)
            self.assertGreater(win.prof["commanders"][0]["end_ts"], 0)

            win._really_quit = True
            win.hud.close()
            win.tray.hide()
            win.close()


if __name__ == "__main__":
    unittest.main()
