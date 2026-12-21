"""scripts/android/screen.py: screenshot sizing, native coordinates, and element parsing."""
import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent

spec = importlib.util.spec_from_file_location("android_screen", ROOT / "scripts" / "android" / "screen.py")
android_screen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(android_screen)

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

SAMPLE_XML = """<hierarchy rotation="0">
  <node class="android.widget.Button" clickable="true" text="Hidden Left Card" bounds="[-900,400][-100,600]" />
  <node class="android.widget.Button" clickable="true" text="Partial Card" bounds="[-200,700][400,900]" />
  <node class="android.widget.Button" clickable="true" text="Invisible Ghost" bounds="[0,0][0,0]" />
  <node class="android.widget.Button" clickable="true" text="Inverted Box" bounds="[500,300][200,400]" />
  <node class="android.widget.Button" clickable="true" content-desc="Send&#10;Tab 2 of 3" bounds="[360,2100][720,2300]" />
  <node class="android.widget.Button" clickable="true" text="Below Fold" bounds="[100,2600][980,2800]" />
  <node class="android.widget.Button" clickable="true" text="Off Right" bounds="[1200,400][1800,600]" />
  <node class="android.widget.Button" clickable="true" text="Above Top" bounds="[100,-500][500,-100]" />
  <node class="android.widget.EditText" clickable="true" text="" bounds="[80,1000][1000,1120]" />
  <node class="android.widget.TextView" clickable="false" text="  Welcome&#13;&#10;  back  " bounds="[80,120][500,200]" />
  <node class="android.widget.Button" clickable="true" text="Continue" bounds="[100,1800][980,1960]" />
</hierarchy>"""

FAKE_ADB = """#!/usr/bin/env bash
if [ "$1" = "exec-out" ] && [ "$2" = "screencap" ]; then
  cat "$FAKE_PNG"
elif [ "$1" = "exec-out" ] && [ "$2" = "cat" ]; then
  cat "$FAKE_XML"
elif [ "$1" = "shell" ] && [ "$2" = "wm" ] && [ "$3" = "density" ]; then
  echo "Physical density: 420"
fi
"""


class AndroidScreenElements(unittest.TestCase):
    def test_negative_offscreen_zero_size_and_multiline_filtering(self):
        lines = android_screen.elements(ET.fromstring(SAMPLE_XML), 1080, 2400)
        self.assertEqual(lines, [
            '- button "Partial Card" centre=(100,800)',
            '- button "Send Tab 2 of 3" centre=(540,2200)',
            '- field "" centre=(540,1060)',
            '- text "Welcome back" centre=(290,160)',
            '- button "Continue" centre=(540,1880)',
        ])

    def test_negative_left_bounds_are_not_parsed_as_positive(self):
        xml = '<hierarchy><node clickable="true" text="Off Left" bounds="[-900,400][-100,600]"/></hierarchy>'
        self.assertEqual(android_screen.elements(ET.fromstring(xml), 1080, 2400), [])

    def test_partially_visible_negative_bounds_keep_true_centre(self):
        xml = '<hierarchy><node clickable="true" text="Peek" bounds="[-200,700][400,900]"/></hierarchy>'
        self.assertEqual(
            android_screen.elements(ET.fromstring(xml), 1080, 2400),
            ['- button "Peek" centre=(100,800)'],
        )

    def test_zero_size_and_inverted_bounds_are_skipped(self):
        xml = (
            '<hierarchy>'
            '<node clickable="true" text="Zero" bounds="[0,0][0,0]"/>'
            '<node clickable="true" text="Flat" bounds="[100,200][100,300]"/>'
            '<node clickable="true" text="Inverted" bounds="[400,200][100,300]"/>'
            '</hierarchy>'
        )
        self.assertEqual(android_screen.elements(ET.fromstring(xml), 1080, 2400), [])

    def test_whitespace_only_text_falls_back_to_content_desc(self):
        xml = '<hierarchy><node clickable="true" text="  &#10;  " content-desc="Open&#10;menu" bounds="[0,0][200,100]"/></hierarchy>'
        self.assertEqual(
            android_screen.elements(ET.fromstring(xml), 1080, 2400),
            ['- button "Open menu" centre=(100,50)'],
        )

    @unittest.skipUnless(HAS_PIL, "Pillow is not installed")
    @unittest.skipIf(os.name == "nt", "POSIX adb stub requires a shell")
    def test_cli_with_stub_adb(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            bin_dir = tmp / "bin"
            bin_dir.mkdir()
            adb_bin = bin_dir / "adb"
            adb_bin.write_text(FAKE_ADB, encoding="utf-8")
            adb_bin.chmod(0o755)
            fake_png = tmp / "in.png"
            Image.new("RGB", (1080, 2400), (240, 240, 240)).save(fake_png)
            fake_xml = tmp / "ui.xml"
            fake_xml.write_text(SAMPLE_XML, encoding="utf-8")
            out_dir = tmp / "out"
            env = dict(
                os.environ,
                PATH=f"{bin_dir}:{os.environ['PATH']}",
                RUNNER_TEMP=str(tmp),
                FAKE_PNG=str(fake_png),
                FAKE_XML=str(fake_xml),
            )
            env.pop("COLOR_FILTER", None)
            env.pop("ECR_ACTION_LOG", None)
            done = subprocess.run(
                [sys.executable, str(ROOT / "scripts/android/screen.py"), str(out_dir), "01"],
                cwd=ROOT,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(done.returncode, 0, done.stderr)
            out_lines = done.stdout.splitlines()
            self.assertEqual(
                out_lines[0],
                f"screenshot: {out_dir}/01.png (screen 1080x2400; image is half size: multiply positions read on it by 2)",
            )
            self.assertEqual(out_lines[1:6], [
                '- button "Partial Card" centre=(100,800)',
                '- button "Send Tab 2 of 3" centre=(540,2200)',
                '- field "" centre=(540,1060)',
                '- text "Welcome back" centre=(290,160)',
                '- button "Continue" centre=(540,1880)',
            ])
            self.assertNotIn("Hidden Left Card", done.stdout)
            self.assertNotIn("Invisible Ghost", done.stdout)
            self.assertNotIn("Below Fold", done.stdout)
            with Image.open(out_dir / "01.png") as saved:
                self.assertEqual(saved.size, (540, 1200))
            self.assertTrue((out_dir / "01.xml").exists())

    def test_parse_tree_strips_prefix_and_parses_valid_xml(self):
        root, body = android_screen.parse_tree("adb warning\n" + SAMPLE_XML)
        self.assertIsNotNone(root)
        self.assertTrue(body.startswith("<hierarchy"))
        self.assertEqual(len(android_screen.elements(root, 1080, 2400)), 5)

    def test_parse_tree_refuses_doctype_entity_nul_and_oversized(self):
        doctype = '<!DOCTYPE x [<!ENTITY a "secret">]><hierarchy><node clickable="true" text="&a;" bounds="[0,0][200,100]"/></hierarchy>'
        root, body = android_screen.parse_tree(doctype)
        self.assertIsNone(root)
        self.assertEqual(body, "")

        entity_only = '<!entity x "y"><hierarchy/>'
        self.assertEqual(android_screen.parse_tree(entity_only), (None, ""))

        nul = '<hierarchy><node text="a\x00b"/></hierarchy>'
        self.assertEqual(android_screen.parse_tree(nul), (None, ""))

        self.assertEqual(android_screen.parse_tree("no xml here"), (None, ""))

        oversized = "<hierarchy>" + ("a" * (5_000_000 + 1)) + "</hierarchy>"
        self.assertEqual(android_screen.parse_tree(oversized), (None, ""))

    @unittest.skipUnless(HAS_PIL, "Pillow is not installed")
    def test_cli_refuses_doctype_xml_from_adb(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            bin_dir = tmp / "bin"
            bin_dir.mkdir()
            adb_bin = bin_dir / "adb"
            adb_bin.write_text(FAKE_ADB, encoding="utf-8")
            adb_bin.chmod(0o755)
            fake_png = tmp / "in.png"
            Image.new("RGB", (1080, 2400), (240, 240, 240)).save(fake_png)
            fake_xml = tmp / "ui.xml"
            fake_xml.write_text(
                '<!DOCTYPE x [<!ENTITY a "Injected">]><hierarchy>'
                '<node class="android.widget.Button" clickable="true" text="&a;" bounds="[100,200][500,400]" />'
                '</hierarchy>',
                encoding="utf-8",
            )
            out_dir = tmp / "out"
            env = dict(
                os.environ,
                PATH=f"{bin_dir}:{os.environ['PATH']}",
                RUNNER_TEMP=str(tmp),
                FAKE_PNG=str(fake_png),
                FAKE_XML=str(fake_xml),
            )
            env.pop("COLOR_FILTER", None)
            env.pop("ECR_ACTION_LOG", None)
            done = subprocess.run(
                [sys.executable, str(ROOT / "scripts/android/screen.py"), str(out_dir), "01"],
                cwd=ROOT,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertNotIn("Injected", done.stdout)
            self.assertEqual((out_dir / "01.xml").read_text(encoding="utf-8"), "")


@unittest.skipUnless(HAS_PIL, "Pillow is not installed")
class AndroidScreenCapture(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.out = self.tmp / "out"
        self.log = self.tmp / "actions.tsv"
        env = mock.patch.dict(os.environ, RUNNER_TEMP=str(self.tmp), ECR_ACTION_LOG=str(self.log))
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("COLOR_FILTER", None)
        adb = mock.patch.object(android_screen, "adb", side_effect=self._adb)
        self.adb = adb.start()
        self.addCleanup(adb.stop)
        self._set_image((1080, 2400))

    def _set_image(self, size):
        self.image = Image.new("RGB", size, (240, 240, 240))
        self.image.paste((200, 30, 80), (0, 0, size[0] // 2, size[1] // 2))
        self.image.paste((20, 130, 220), (size[0] // 2, size[1] // 2, size[0], size[1]))
        png = io.BytesIO()
        self.image.save(png, format="PNG")
        self.png = png.getvalue()

    def _adb(self, *args, raw=False):
        if args == ("exec-out", "screencap", "-p"):
            return b"screencap warning\n" + self.png
        if args == ("exec-out", "cat", "/data/local/tmp/ui.xml"):
            return SAMPLE_XML
        if args == ("shell", "wm", "density"):
            return "Physical density: 420"
        return b"" if raw else ""

    def _capture(self, flags=()):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            android_screen.main([str(self.out), "01", *flags])
        return stdout.getvalue().splitlines()

    def test_default_and_explicit_two_preserve_png_bytes_and_header(self):
        expected = io.BytesIO()
        self.image.convert("RGB").resize((540, 1200)).save(expected, format="PNG")
        for flags in ((), ("--downscale", "2")):
            with self.subTest(flags=flags):
                lines = self._capture(flags)
                self.assertEqual(
                    lines[0],
                    f"screenshot: {self.out}/01.png (screen 1080x2400; image is half size: multiply positions read on it by 2)",
                )
                self.assertEqual((self.out / "01.png").read_bytes(), expected.getvalue())

    def test_downscale_three_resizes_and_reports_exact_axis_ratios(self):
        for size, saved_size in (((1080, 2400), (360, 800)), ((1081, 2401), (360, 800)),
                                 ((1440, 3040), (480, 1013))):
            with self.subTest(size=size):
                self._set_image(size)
                lines = self._capture(("--downscale", "3"))
                with Image.open(self.out / "01.png") as saved:
                    self.assertEqual(saved.size, saved_size)
                w, h = size
                iw, ih = saved_size
                self.assertEqual(
                    lines[0],
                    f"screenshot: {self.out}/01.png (screen {w}x{h}; image {iw}x{ih}; "
                    f"multiply image positions by x={w}/{iw}, y={h}/{ih})",
                )

    def test_downscale_three_preserves_native_elements_xml_trace_and_accessibility(self):
        check = android_screen.a11y.android(ET.fromstring(SAMPLE_XML), 420, 1080, 2400)
        with mock.patch.object(android_screen.a11y, "android", wraps=android_screen.a11y.android) as a11y:
            lines = self._capture(("--downscale", "3"))
        self.assertEqual(lines[1:6], [
            '- button "Partial Card" centre=(100,800)',
            '- button "Send Tab 2 of 3" centre=(540,2200)',
            '- field "" centre=(540,1060)',
            '- text "Welcome back" centre=(290,160)',
            '- button "Continue" centre=(540,1880)',
        ])
        self.assertIn(check, lines)
        self.assertEqual(a11y.call_args.args[1:], (420, 1080, 2400))
        self.assertEqual((self.out / "01.xml").read_text(encoding="utf-8"), SAMPLE_XML)
        self.assertEqual(self.log.read_text(encoding="utf-8"), f"0\tscreen\t{self.out / '01.xml'}\t1080\t2400\n")

    def test_downscale_three_applies_color_filter_before_resize(self):
        os.environ["COLOR_FILTER"] = "deuteranopia"
        self._capture(("--downscale", "3"))
        with Image.open(self.out / "01.png") as saved:
            self.assertEqual(saved.size, (360, 800))
        expected = io.BytesIO()
        android_screen.color_filter.apply(self.image).resize((360, 800)).save(expected, format="PNG")
        self.assertEqual((self.out / "01.png").read_bytes(), expected.getvalue())

    def test_invalid_flags_fail_before_adb_or_output_creation(self):
        for flags in (("--downscale", "0"), ("--downscale", "4"), ("--downscale", "three"),
                      ("--downscale", "-3"), ("--downscale",), ("--unknown", "3")):
            with self.subTest(flags=flags):
                self.adb.reset_mock()
                stderr = io.StringIO()
                with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as error:
                    self._capture(flags)
                self.assertEqual(error.exception.code, 2)
                self.assertIn("error:", stderr.getvalue())
                self.adb.assert_not_called()
                self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
