"""Run with python -m unittest discover -s tests."""
import contextlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image, ImageDraw

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))


def card(body, name="01", tag="article"):
    return f"<{tag} data-filename='{name}' class='other card'><div class='frame'>{body}</div></{tag}>"


def document(cards):
    return "<!doctype html><html><head></head><body>" + cards + "</body></html>"


class RegressionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.deck = self.root / "deck.html"

    def run_script(self, script, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPTS / script), *map(str, args)],
            capture_output=True, text=True, encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"},
            check=False, timeout=20,
        )

    def check(self, script, cards, *args):
        self.deck.write_text(document(cards), encoding="utf-8")
        return self.run_script(script, self.deck, *args)

    def test_literal_terms_and_claims(self):
        for phrase in ("退休第一年", "非<em>保證</em>回報", "保證現金價值"):
            with self.subTest(phrase=phrase):
                result = self.check("check-compliance.py", card(phrase), "--mode", "ig", "--strict")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for phrase in ("保證每年回報", "全港第一年金計劃"):
            with self.subTest(phrase=phrase):
                result = self.check("check-compliance.py", card(phrase), "--mode", "ig")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_source_and_disclaimer_on_second_card(self):
        first = card('<div class="src">資料來源：測試機構｜2026.11</div><p>資料僅供參考</p>')
        cards = first + card("第二頁正文", "02", "section")
        self.assertEqual(self.check("check-source.py", first).returncode, 0)
        for script, options in (("check-source.py", []), ("check-compliance.py", ["--mode", "pack"])):
            with self.subTest(script=script):
                result = self.check(script, cards, *options)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn("[02]", result.stdout)

    def test_source_date_belongs_to_source_block(self):
        for body in ('<div class="src">資料來源：測試機構</div><p>2026.11</p>',
                     '<aside class="src">資料來源：待補｜2026.11</aside>',
                     '<aside class="src">資料來源：測試機構｜2026.13</aside>'):
            with self.subTest(body=body):
                self.assertEqual(self.check("check-source.py", card(body)).returncode, 1)

    def test_cardless_documents_fail(self):
        for script in ("check-source.py", "check-compliance.py"):
            result = self.check(script, '<div class="card-wrap">資料來源：測試機構｜2026.11</div>')
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(".card", result.stderr)

    def test_export_requires_new_correct_size_pngs(self):
        spec = importlib.util.spec_from_file_location("export_png", SCRIPTS / "export-png.py")
        export = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(export)
        self.deck.write_text(document(card("測試")), encoding="utf-8")
        out = self.root / "out"
        out.mkdir()
        prior = out / "01.png"
        Image.new("RGB", (1080, 1350), (11, 22, 33)).save(prior)
        before = prior.read_bytes()

        for outcome in ("failure", "missing", "wrong-size", "success"):
            with self.subTest(outcome=outcome):
                def render(command, **kwargs):
                    shot = next(value.split("=", 1)[1] for value in command if value.startswith("--screenshot="))
                    self.assertNotEqual(Path(shot), prior)
                    if outcome in ("wrong-size", "success"):
                        size = (1080, 1350) if outcome == "success" else (1080, 1920)
                        Image.new("RGB", size, (77, 100, 105)).save(shot)
                    return subprocess.CompletedProcess(command, int(outcome == "failure"), "", "")

                argv = [str(spec.origin), str(self.deck), "--out", str(out)]
                with patch.object(sys, "argv", argv), \
                     patch.object(export, "find_browser", return_value="fake-chrome"), \
                     patch.object(export._serve, "serve", return_value=contextlib.nullcontext("http://localhost")), \
                     patch.object(export.subprocess, "run", side_effect=render), \
                     contextlib.redirect_stdout(None):
                    if outcome == "success":
                        export.main()
                        self.assertNotEqual(prior.read_bytes(), before)
                    else:
                        with self.assertRaises(SystemExit):
                            export.main()
                        self.assertEqual(prior.read_bytes(), before)

    def test_export_dimensions_follow_saved_format(self):
        from _formats import dimensions

        self.assertEqual(dimensions("<html>"), (1080, 1350))
        self.assertEqual(dimensions("<html data-dz-format='story'>"), (1080, 1920))
        slide = '<!doctype html>\n<html lang="zh-Hant-HK" data-dz-format="slide">'
        self.assertEqual(dimensions(slide), (1920, 1080))
        self.assertEqual(dimensions(slide, width=960, height=540), (960, 540))

    def test_local_contrast_detects_bright_patch(self):
        out = self.root / "out"
        out.mkdir()
        png = out / "cover.png"
        background = self.root / "background.png"
        image = Image.new("RGB", (220, 280), (20, 35, 26))
        ImageDraw.Draw(image).rectangle([14, 251, 98, 272], fill=(240, 230, 220))
        image.save(background)
        image.save(png)
        manifest = self.root / "contrast.json"
        manifest.write_text(json.dumps({"cover.png": {"background": background.name, "regions": [
            {"label": "主標", "box": [14, 40, 85, 22], "color": "#fffdf8"},
            {"label": "細字", "box": [14, 251, 85, 22], "color": "#fffdf8"},
        ]}}), encoding="utf-8")
        self.assertEqual(self.run_script("check-contrast.py", out).returncode, 0)
        precise = self.run_script("check-contrast.py", out, "--regions", manifest)
        self.assertEqual(precise.returncode, 1, precise.stdout + precise.stderr)
        self.assertIn("✗ cover.png · 細字", precise.stdout)
