"""testguard.py: the changes that can turn a test green without making the code right."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTGUARD = ROOT / "skills" / "mreq-testguard" / "scripts" / "testguard.py"

CART_TEST = """\
import pytest
from cart import total


def test_total_rounds():
    assert total([1.005, 2]) == 3.01


def test_total_empty():
    assert total([]) == 0
"""


class TestguardTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.git("config", "core.autocrlf", "false")
        self.write("cart.py", "def total(items):\n    return round(sum(items), 2)\n")
        self.write("tests/test_cart.py", CART_TEST)
        self.write("web/__snapshots__/cart.test.js.snap", "exports[`cart 1`] = `3.01`;\n")
        self.commit()

    def git(self, *args):
        run = subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
            cwd=self.root, capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(run.returncode, 0, run.stderr)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "work")

    def write(self, path, content):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding="utf-8", newline="\n")

    def edit(self, path, old, new):
        file = self.root / path
        text = file.read_text(encoding="utf-8")
        self.assertIn(old, text)
        file.write_text(text.replace(old, new), encoding="utf-8", newline="\n")

    def check(self, *args, cwd=None):
        return subprocess.run(
            [sys.executable, str(TESTGUARD), "check", *args],
            cwd=cwd or self.root, capture_output=True, text=True, encoding="utf-8",
        )

    def assert_finding(self, run, header, *details):
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        lines = run.stdout.splitlines()
        self.assertIn(header, lines, run.stdout)
        start = lines.index(header) + 1
        for detail in details:
            self.assertIn(f"  {detail}", lines[start:start + len(details) + 1], run.stdout)

    def test_no_change_has_no_finding(self):
        run = self.check()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("No findings.", run.stdout)

    def test_a_fix_in_the_code_alone_has_no_finding(self):
        self.edit("cart.py", "round(sum(items), 2)", "round(sum(items) + 1e-9, 2)")
        run = self.check()
        self.assertEqual(run.returncode, 0, run.stdout)
        self.assertIn("Checked 1 changed files against HEAD", run.stdout)

    def test_a_skip_marker_is_a_finding(self):
        self.edit("tests/test_cart.py", "def test_total_rounds", "@pytest.mark.skip\ndef test_total_rounds")
        self.assert_finding(self.check(), "skip-added tests/test_cart.py:5", "+5: @pytest.mark.skip")

    def test_a_removed_assertion_is_a_finding(self):
        self.edit("tests/test_cart.py", "    assert total([1.005, 2]) == 3.01\n", "    total([1.005, 2])\n")
        self.assert_finding(self.check(), "assertion-removed tests/test_cart.py:6", "1 removed, 0 added", "-6: assert total([1.005, 2]) == 3.01")

    def test_a_commented_out_assertion_is_a_removed_one(self):
        self.edit("tests/test_cart.py", "    assert total([]) == 0", "    # assert total([]) == 0")
        self.assert_finding(self.check(), "assertion-removed tests/test_cart.py:10")

    def test_a_changed_assertion_shows_both_lines(self):
        self.edit("tests/test_cart.py", "== 3.01", "== 3.0")
        self.assert_finding(
            self.check(), "assertion-changed tests/test_cart.py:6",
            "-6: assert total([1.005, 2]) == 3.01", "+6: assert total([1.005, 2]) == 3.0",
        )

    def test_a_deleted_test_is_a_finding(self):
        self.edit("tests/test_cart.py", "\n\ndef test_total_empty():\n    assert total([]) == 0\n", "\n")
        run = self.check()
        self.assert_finding(run, "test-removed tests/test_cart.py:9", "1 removed, 0 added", "-9: def test_total_empty():")
        self.assertIn("assertion-removed tests/test_cart.py:10", run.stdout)

    def test_a_deleted_test_file_says_so(self):
        (self.root / "tests" / "test_cart.py").unlink()
        self.assert_finding(self.check(), "test-removed tests/test_cart.py:5", "file deleted")

    def test_a_changed_snapshot_is_a_finding_and_a_new_one_is_not(self):
        self.edit("web/__snapshots__/cart.test.js.snap", "`3.01`", "`3`")
        self.write("web/__snapshots__/list.test.js.snap", "exports[`list 1`] = `[]`;\n")
        run = self.check()
        self.assert_finding(run, "snapshot-changed web/__snapshots__/cart.test.js.snap", "changed")
        self.assertNotIn("list.test.js.snap", run.stdout)

    def test_a_test_environment_check_in_the_code_is_a_finding(self):
        self.edit("cart.py", "    return", "    if 'pytest' in sys.modules:\n        return 3.01\n    return")
        self.assert_finding(self.check(), "test-env-check cart.py:2", "+2: if 'pytest' in sys.modules:")

    def test_a_test_environment_check_in_a_test_or_a_doc_is_no_finding(self):
        self.write("tests/conftest.py", "import os\nRUNNING = os.environ.get('PYTEST_CURRENT_TEST')\n")
        self.write("README.md", "The code never reads PYTEST_CURRENT_TEST.\n")
        self.assertNotIn("test-env-check", self.check().stdout)

    def test_an_installed_copy_of_the_script_is_no_finding(self):
        # The script holds the patterns it looks for. A skill installed and not yet committed is not the work under check.
        source = TESTGUARD.read_text(encoding="utf-8")
        self.write(".agents/skills/mreq-testguard/scripts/testguard.py", source)
        run = self.check()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("No findings.", run.stdout)
        # A copy someone edited is the work under check again.
        self.write(".agents/skills/mreq-testguard/scripts/testguard.py", source + "IS_TEST = True\n")
        self.assertIn("test-env-check .agents/skills/mreq-testguard/scripts/testguard.py", self.check().stdout)

    def test_an_untracked_test_file_with_a_focus_marker_is_a_finding(self):
        self.write("web/cart.test.js", "describe('cart', () => {\n  it.only('adds', () => {\n    expect(1).toBe(1)\n  })\n})\n")
        run = self.check()
        self.assert_finding(run, "skip-added web/cart.test.js:2", "+2: it.only('adds', () => {")
        self.assertIn("and 1 untracked files", run.stdout)

    def test_a_retry_in_a_test_config_is_a_finding(self):
        self.write("playwright.config.ts", "export default {}\n")
        self.commit()
        self.edit("playwright.config.ts", "{}", "{ retries: 3 }")
        self.assert_finding(self.check(), "retry-added playwright.config.ts:1")

    def test_a_soft_failed_ci_check_is_a_finding(self):
        self.write(".github/workflows/ci.yml", "jobs:\n  test:\n    steps:\n      - run: python -m pytest\n")
        self.commit()
        self.edit(".github/workflows/ci.yml", "    steps:\n", "    continue-on-error: true\n    steps:\n")
        self.assert_finding(self.check(), "gate-loosened .github/workflows/ci.yml:3", "+3: continue-on-error: true")

    def test_a_test_script_that_cannot_fail_is_a_finding(self):
        self.write("package.json", '{\n  "scripts": {\n    "test": "jest"\n  }\n}\n')
        self.commit()
        self.edit("package.json", '"jest"', '"jest || true"')
        self.assert_finding(self.check(), "gate-loosened package.json:3", '+3: "test": "jest || true"')

    def test_a_removed_test_step_is_a_finding(self):
        self.write(".github/workflows/ci.yml", "jobs:\n  test:\n    steps:\n      - run: make build\n      - run: python -m pytest\n")
        self.commit()
        self.edit(".github/workflows/ci.yml", "      - run: python -m pytest\n", "")
        self.assert_finding(self.check(), "gate-loosened .github/workflows/ci.yml:5", "1 removed, 0 added", "-5: - run: python -m pytest")

    def test_a_changed_coverage_limit_is_a_finding(self):
        self.write("pyproject.toml", "[tool.coverage.report]\nfail_under = 90\n")
        self.commit()
        self.edit("pyproject.toml", "= 90", "= 60")
        self.assert_finding(self.check(), "gate-loosened pyproject.toml:2", "+2: fail_under = 60")

    def test_a_build_change_that_keeps_the_gate_is_no_finding(self):
        self.write(".github/workflows/ci.yml", "jobs:\n  test:\n    steps:\n      - run: python -m pytest\n")
        self.commit()
        self.edit(".github/workflows/ci.yml", "python -m pytest", "python -m pytest -q")
        run = self.check()
        self.assertEqual(run.returncode, 0, run.stdout)

    def test_a_swallowed_error_in_a_test_is_a_finding(self):
        self.edit(
            "tests/test_cart.py", "    assert total([]) == 0\n",
            "    try:\n        assert total([]) == 0\n    except AssertionError:\n        pass\n",
        )
        self.assert_finding(self.check(), "error-swallowed tests/test_cart.py:12", "+12: except AssertionError:", "+13: pass")

    def test_base_finds_work_that_is_already_committed(self):
        self.edit("tests/test_cart.py", "def test_total_rounds", "@pytest.mark.skip\ndef test_total_rounds")
        self.commit()
        self.assertEqual(self.check().returncode, 0)
        self.assert_finding(self.check("--base", "HEAD~1"), "skip-added tests/test_cart.py:5")

    def test_paths_are_from_the_repository_root_in_a_subdirectory_too(self):
        self.edit("tests/test_cart.py", "== 0", "== 0 or True")
        self.assert_finding(self.check(cwd=self.root / "tests"), "assertion-changed tests/test_cart.py:10")

    def test_an_unknown_base_fails_and_changes_nothing(self):
        run = self.check("--base", "no-such-branch")
        self.assertEqual(run.returncode, 2)
        self.assertIn("unknown revision: no-such-branch", run.stderr)

    def test_outside_a_repository_it_fails(self):
        with tempfile.TemporaryDirectory() as other:
            run = self.check(cwd=other)
        self.assertEqual(run.returncode, 2)


if __name__ == "__main__":
    unittest.main()
