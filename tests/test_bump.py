"""tools/bump.py: the next version goes in three files, one line in each."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = {
    "plugin.json": '{\n  "name": "mreq",\n  "version": "0.26.0",\n  "description": "說明."\n}\n',
    ".claude-plugin/marketplace.json": '{\n  "plugins": [\n    {\n      "name": "mreq",\n      "version": "0.26.0"\n    }\n  ]\n}\n',
    "CHANGELOG.md": "# Changelog\n\n## Unreleased\n\n### Added\n\n- 新功能.\n\n## 0.26.0\n\n### Changed\n\n- 舊功能.\n",
}


class BumpTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # The script takes the directory above tools/ as the repository, so a copy of it works on this one.
        self.root = Path(tmp.name)
        self.script = self.root / "tools" / "bump.py"
        self.script.parent.mkdir()
        shutil.copyfile(ROOT / "tools" / "bump.py", self.script)
        for name, text in FILES.items():
            self.write(name, text)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def read(self) -> dict:
        # Bytes, so a changed line ending is a difference.
        return {name: (self.root / name).read_bytes().decode("utf-8") for name in FILES}

    def run_bump(self, *args):
        return subprocess.run([sys.executable, str(self.script), *args], capture_output=True, text=True, encoding="utf-8")

    def assert_released(self, run, old, new):
        """Each file differs from the one in FILES by its one line only."""
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout.strip(), f"{old} -> {new}")
        expected = {name: text.replace('"0.26.0"', f'"{new}"') for name, text in FILES.items()}
        expected["CHANGELOG.md"] = FILES["CHANGELOG.md"].replace("## Unreleased", f"## {new}")
        self.assertEqual(self.read(), expected)

    def assert_refused(self, *args):
        before = self.read()
        run = self.run_bump(*args)
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertTrue(run.stderr.strip())
        self.assertEqual(self.read(), before)

    def test_no_argument_raises_the_minor_version(self):
        self.assert_released(self.run_bump(), "0.26.0", "0.27.0")

    def test_the_patch_number_goes_back_to_zero(self):
        for name in ("plugin.json", ".claude-plugin/marketplace.json"):
            self.write(name, FILES[name].replace("0.26.0", "0.26.3"))
        self.assert_released(self.run_bump(), "0.26.3", "0.27.0")

    def test_a_given_version_is_used(self):
        self.assert_released(self.run_bump("0.26.1"), "0.26.0", "0.26.1")

    def test_nothing_to_release_without_an_unreleased_heading(self):
        self.write("CHANGELOG.md", FILES["CHANGELOG.md"].replace("## Unreleased\n\n### Added\n\n- 新功能.\n\n", ""))
        self.assert_refused()

    def test_a_version_that_is_not_after_the_current_one_is_refused(self):
        for version in ("0.26.0", "0.25.9"):
            with self.subTest(version):
                self.assert_refused(version)

    def test_text_that_is_not_a_version_is_refused(self):
        for version in ("0.27", "v0.27.0", "next"):
            with self.subTest(version):
                self.assert_refused(version)

    def test_manifests_that_disagree_are_refused(self):
        self.write("plugin.json", FILES["plugin.json"].replace("0.26.0", "0.25.0"))
        self.assert_refused()


if __name__ == "__main__":
    unittest.main()
