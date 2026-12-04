"""mreq.py: the life of one task document, from new to delete."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Every task skill holds a copy of the script; only mreq-define holds the templates "new" reads.
MREQ = ROOT / "skills" / "mreq-define" / "scripts" / "mreq.py"


class MreqTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # Not a git repository, so the script takes this directory as the project root.
        self.root = Path(tmp.name)

    def run_mreq(self, *args):
        return subprocess.run(
            [sys.executable, str(MREQ), *args], cwd=self.root, capture_output=True, text=True, encoding="utf-8"
        )

    def new_document(self, schema="issue"):
        run = self.run_mreq("new", "--schema", schema, "--slug", "fix-it", "--title=輸入 1,000 時當掉", "--desc=One sentence.")
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_new_writes_a_draft_from_the_template(self):
        created = self.new_document()
        path = Path(created["path"])
        self.assertEqual(path.parent.resolve(), (self.root / ".mreq").resolve())
        self.assertEqual(created["status"], "draft")
        text = path.read_text(encoding="utf-8")
        self.assertIn("# 輸入 1,000 時當掉", text)
        self.assertIn("## Root Cause", text)

    def test_new_without_the_templates_names_the_skill_that_has_them(self):
        other = ROOT / "skills" / "mreq-apply" / "scripts" / "mreq.py"
        run = subprocess.run(
            [sys.executable, str(other), "new", "--schema", "task", "--slug", "fix-it", "--title=T", "--desc=D"],
            cwd=self.root, capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(run.returncode, 1)
        self.assertIn("run the mreq.py in the mreq-define skill", run.stderr)
        self.assertFalse((self.root / ".mreq").exists())

    def test_every_printed_path_uses_forward_slashes(self):
        path = self.new_document()["path"]
        outputs = [path]
        for args in (("list",), ("update", path), ("setting", "orch", "--on"), ("progress", path), ("delete", path), ("delete", path)):
            run = self.run_mreq(*args)
            outputs.append(run.stdout + run.stderr)
        for output in outputs:
            self.assertNotIn("\\", output)

    def test_list_reports_progress_and_open_skips_done(self):
        path = self.new_document()["path"]
        listed = json.loads(self.run_mreq("list").stdout)
        self.assertEqual([item["path"] for item in listed], [path])
        self.assertEqual(listed[0]["tasks"], {"done": 0, "total": 4})
        self.run_mreq("update", path, "--status", "done")
        self.assertEqual(json.loads(self.run_mreq("list", "--open").stdout), [])
        self.assertEqual(len(json.loads(self.run_mreq("list").stdout)), 1)

    def test_update_changes_only_the_front_matter(self):
        path = self.new_document()["path"]
        before = Path(path).read_text(encoding="utf-8").split("\n---\n", 1)[1]
        updated = json.loads(self.run_mreq("update", path, "--status", "active").stdout)
        self.assertEqual(updated["status"], "active")
        self.assertEqual(Path(path).read_text(encoding="utf-8").split("\n---\n", 1)[1], before)

    def test_progress_names_the_first_unchecked_task(self):
        path = Path(self.new_document()["path"])
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("- [ ] 1. Reproduce", "- [x] 1. Reproduce"), encoding="utf-8")
        lines = self.run_mreq("progress", str(path)).stdout.splitlines()
        self.assertEqual(lines[0], f"Using: {path.as_posix()}")
        self.assertEqual(lines[1], "issue: 1/4 tasks done. Next: 2. Confirm the root cause")
        self.assertEqual(lines[2:], ["Status: draft"])

    def test_progress_counts_the_tasks_under_phase_headings(self):
        path = Path(self.new_document(schema="feature")["path"])
        text = path.read_text(encoding="utf-8")
        tasks = (
            "### Phase 1: find it\n"
            "- [x] 1. First step\n"
            "- [ ] 2. Second step\n\n"
            "### Phase 2: fix it\n"
            "- [ ] 3. Third step\n"
            "- [ ] 4. Fourth step"
        )
        path.write_text(text.replace("- [ ] 1. <!-- One small, verifiable step per item; say how each is checked. -->", tasks), encoding="utf-8")
        lines = self.run_mreq("progress", str(path)).stdout.splitlines()
        self.assertEqual(lines[1], "feature: 1/4 tasks done. Next: 2. Second step")

    def test_progress_warns_about_a_status_it_does_not_know(self):
        path = Path(self.new_document()["path"])
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace('status: "draft"', 'status: "finished"'), encoding="utf-8")
        lines = self.run_mreq("progress", str(path)).stdout.splitlines()
        self.assertEqual(lines[2], "Status: finished")
        self.assertEqual(lines[3], "Warning: status 'finished' is not one of draft, active, done")

    def test_a_setting_is_off_until_it_is_turned_on(self):
        settings = self.root / ".mreq" / "settings.json"
        shown = json.loads(self.run_mreq("setting", "orch").stdout)
        self.assertEqual(Path(shown["path"]).resolve(), settings.resolve())
        self.assertIs(shown["orch"], False)
        # Showing a setting writes nothing.
        self.assertFalse((self.root / ".mreq").exists())
        self.assertTrue(json.loads(self.run_mreq("setting", "orch", "--on").stdout)["orch"])
        self.assertEqual(json.loads(settings.read_text(encoding="utf-8")), {"orch": True})
        self.assertTrue(json.loads(self.run_mreq("setting", "orch").stdout)["orch"])
        self.assertFalse(json.loads(self.run_mreq("setting", "orch", "--off").stdout)["orch"])
        self.assertEqual(json.loads(settings.read_text(encoding="utf-8")), {"orch": False})

    def test_the_settings_file_is_kept_out_of_version_control(self):
        # The settings are one user's choice: the documents in .mreq/ are committed, this file is not.
        ignore = self.root / ".mreq" / ".gitignore"
        self.run_mreq("setting", "orch", "--on")
        self.assertEqual(ignore.read_bytes(), b"settings.json\n")
        # A second write adds no second line.
        self.run_mreq("setting", "orch", "--off")
        self.assertEqual(ignore.read_bytes(), b"settings.json\n")

    def test_a_gitignore_that_is_there_keeps_its_lines(self):
        ignore = self.root / ".mreq" / ".gitignore"
        ignore.parent.mkdir()
        # No newline at the end: the new line must not join the last one.
        ignore.write_bytes(b"how/\ngraph/")
        self.run_mreq("setting", "orch", "--on")
        self.assertEqual(ignore.read_bytes(), b"how/\ngraph/\nsettings.json\n")
        ignore.write_bytes(b"/settings.json\nhow/\n")
        self.run_mreq("setting", "orch", "--off")
        self.assertEqual(ignore.read_bytes(), b"/settings.json\nhow/\n")

    def test_git_ignores_the_settings_file(self):
        if subprocess.run(["git", "init", "-q"], cwd=self.root, capture_output=True).returncode != 0:
            self.skipTest("git cannot make a repository here")
        self.run_mreq("setting", "orch", "--on")
        status = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all"], cwd=self.root, capture_output=True, text=True, encoding="utf-8"
        )
        self.assertEqual(status.stdout.split(), ["??", ".mreq/.gitignore"])

    def test_a_setting_takes_one_switch_and_a_name_it_knows(self):
        for args in (("orch", "--on", "--off"), ("other", "--on"), ()):
            run = self.run_mreq("setting", *args)
            self.assertEqual(run.returncode, 2, args)
        self.assertFalse((self.root / ".mreq").exists())

    def test_progress_says_when_orchestrate_is_the_default(self):
        path = self.new_document()["path"]
        self.run_mreq("setting", "orch", "--on")
        self.assertEqual(self.run_mreq("progress", path).stdout.splitlines()[2:], ["Status: draft", "Orchestrate: on"])
        self.run_mreq("setting", "orch", "--off")
        self.assertEqual(self.run_mreq("progress", path).stdout.splitlines()[2:], ["Status: draft"])

    def test_the_settings_file_is_no_document(self):
        path = self.new_document()["path"]
        settings = json.loads(self.run_mreq("setting", "orch", "--on").stdout)["path"]
        self.assertEqual([item["path"] for item in json.loads(self.run_mreq("list").stdout)], [path])
        run = self.run_mreq("delete", settings)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("not a task document", run.stderr)
        self.assertTrue(Path(settings).exists())

    def test_a_settings_file_that_cannot_be_read_is_kept(self):
        path = self.new_document()["path"]
        # The path as the script prints it: a temporary directory can have two spellings.
        shown = json.loads(self.run_mreq("setting", "orch").stdout)["path"]
        settings = Path(shown)
        for broken, why in (("{", "not valid JSON"), ("[true]", "not a JSON object")):
            settings.write_text(broken, encoding="utf-8")
            run = self.run_mreq("setting", "orch", "--on")
            self.assertEqual(run.returncode, 1, broken)
            self.assertIn(f"{shown}: {why}; fix the file or delete it", run.stderr)
            self.assertEqual(settings.read_text(encoding="utf-8"), broken)
            # The work goes on with the setting off, and the user is told why.
            lines = self.run_mreq("progress", path).stdout.splitlines()
            self.assertEqual(lines[2:], ["Status: draft", f"Warning: {shown}: {why}; the orch setting is read as off"])

    def test_delete_refuses_a_file_outside_the_documents_folder(self):
        other = self.root / "notes.md"
        other.write_text("# Notes\n", encoding="utf-8")
        run = self.run_mreq("delete", str(other))
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("not a task document", run.stderr)
        self.assertTrue(other.exists())

    def test_delete_removes_the_document(self):
        path = self.new_document()["path"]
        self.assertEqual(json.loads(self.run_mreq("delete", path).stdout), {"path": path, "deleted": True})
        self.assertFalse(Path(path).exists())


if __name__ == "__main__":
    unittest.main()
