"""The page checks that all challenges share, normal input only, no exploits,
and the page helpers their solution tests build on (tests/solution.py).
See README.md."""
import html
import json
import re

from container import Challenge, engine

KINDS = r"(?:Warning|Notice|Deprecated|(?:Recoverable fatal|Fatal|Parse) error)"
PAGE_MESSAGE = re.compile(rf"<b>{KINDS}</b>:.*")
# The second half is Apache reporting that a PHP process died without a message.
LOG_MESSAGE = re.compile(rf".*(?:PHP {KINDS}:|exit signal).*")


class PageChecks(Challenge):
    """The page helpers of a challenge, with no test methods of their own:
    WebChallenge below runs the page checks on them, tests/solution.py runs the
    checks of a documented solution on them."""

    critical = "critical.php"

    @classmethod
    def tearDownClass(cls):
        engine("stop", "-t", "5", cls.container)   # so that the log is complete
        found = LOG_MESSAGE.findall(engine("logs", cls.container))
        if found:
            raise AssertionError("PHP messages in the container log:\n" + "\n".join(found))

    def page(self, url, form=None, level=0):
        """Load a page (POST if a form is given) and check what holds for every page."""
        if level:
            url += ("&" if "?" in url else "?") + f"debug={level}"
        text = self.fetch(url, form).decode()
        self.assertIsNone(PAGE_MESSAGE.search(text), f"PHP message in {url}")
        self.assertTrue(text.rstrip().endswith("</html>"), f"{url} is cut off: {text[-300:]}")
        return text

    def shows(self, expected, url, form=None, level=0):
        text = self.page(url, form, level)
        self.assertIn(expected, text)
        return text

    def lint(self, code):
        return json.loads(self.fetch("lint.php", {"code": code}))

    def shipped(self, name):
        return (self.folder / name).read_text()

    def editor(self, url="fix.php", form=None, level=0):
        """The code the Fix editor holds."""
        text = self.page(url, form, level)
        self.assertIn("codemirror-bundle.js", text)
        return html.unescape(re.search(r'<textarea name="content"[^>]*>(.*?)</textarea>', text, re.S)[1])

    def fix_fields(self):
        return {}


class WebChallenge(PageChecks):
    """Set `pages`: every page of the challenge with a text it must show."""

    comment = "<!-- edited -->"
    syntax_error = "<?php\n$x = ;\n"
    undefined_function = "<?php\n\nnot_defined_anywhere();\n"

    def test_pages_load_at_every_debug_level(self):
        files = {file.name for file in self.folder.glob("*.php")}
        self.assertEqual(files - {"critical.php", "glassbox.php"}, set(self.pages),
                         "`pages` must name every page of the challenge")
        self.assertEqual(engine("exec", self.container, "find", "/var/www", "-name", "test_*"), "",
                         "test files must not end up in the image")
        assets = set()
        for name, expected in {**self.pages, "fix.php": "Edit the critical code"}.items():
            for level in 0, 1, 2:
                with self.subTest(page=name, level=level):
                    text = self.shows(expected, name, level=level)
                    if "gb-debug-dial" in text:
                        self.assertIn(f'<option value="{level}" selected>', text)
                    assets.update(re.findall(r'(?:src|href)="([^"]+\.(?:js|css))"', text))
        for asset in sorted(assets):
            with self.subTest(asset=asset):
                text = self.fetch(asset).decode()
                marker = ("cm-editor" if asset.startswith("codemirror") else
                          "--pico-" if asset.startswith("pico") else "function")
                self.assertIn(marker, text)

    def test_fix_editor_saves_and_restores(self):
        shipped = self.shipped(self.critical)
        self.assertEqual(self.editor(), shipped)
        edited = f"{shipped}\n{self.comment}\n"
        form = {"content": edited, "save": "Save", **self.fix_fields()}
        self.shows("Saved and rebuilt successfully.", "fix.php", form)
        self.assertEqual(self.editor(), edited)
        self.page("index.php")
        self.shows("Original code restored.", "fix.php", {"restore": "Restore Original"})
        self.assertEqual(self.editor(), shipped)

    def test_lint(self):
        self.assertEqual(self.lint(self.shipped(self.critical)), [])
        [found] = self.lint(self.syntax_error)
        self.assertEqual((found["line"], found["severity"]), (2, "error"))
        # Valid syntax: only an analysis of the code (Psalm for PHP) can report this.
        self.assertIn(3, [found["line"] for found in self.lint(self.undefined_function)
                          if "not_defined_anywhere" in found["message"]])


class NativeChallenge(WebChallenge):
    """The same for the C family: the binary is named like the folder."""

    critical = "critical.c"
    comment = "// edited"
    syntax_error = "void vuln(void) {\nint x = ;\n}\n"
    undefined_function = "void vuln(void)\n{\nnot_defined_anywhere();\n}\n"

    def fix_fields(self):
        return {"fields[build.flags]": self.shipped("build.flags")}

    def test_short_input_returns_normally(self):
        name = self.folder.name
        self.assertEqual(self.fetch(name)[:4], b"\x7fELF")   # the download
        form = {"payload_hex": b"short".hex()}
        for level in 0, 1, 2:
            with self.subTest(level=level):
                text = self.shows("The program returned normally.", "", form, level)
                self.assertIn(f"{name}: ", text)   # the program's own greeting
                if level >= 1:
                    self.assertIn("73 68 6f 72 74", text)
                    self.assertIn("&lt;vuln&gt;:", text)
        if "Live capture is unavailable" in text:
            self.skipTest("gdb cannot capture the live frame in this environment")
        self.assertIn("captured from the running binary", text)
