"""Tests for the two helper scripts. Each test works in a temporary folder and a temporary HOME."""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of the skill folders
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "project-init" / "scripts"))

from link_memory import is_link  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LINK = ROOT / "skills" / "project-init" / "scripts" / "link_memory.py"
GATHER = ROOT / "skills" / "handoff" / "scripts" / "gather_state.py"


def slug(path):
    return re.sub(r"[^A-Za-z0-9-]", "-", str(path))


class LinkMemoryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.home = base / "home"
        self.project = base / "proj"
        (self.project / "sub").mkdir(parents=True)
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))

    def tearDown(self):
        self.tmp.cleanup()

    def run_link(self, *extra):
        return subprocess.run([sys.executable, str(LINK), str(self.project), "--also", "sub", *extra],
                              env=self.env, capture_output=True, text=True)

    def auto(self, folder):
        return self.home / ".claude" / "projects" / slug(os.path.abspath(folder)) / "memory"

    def test_fresh_project_links_both_folders(self):
        r = self.run_link()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for folder in (self.project, self.project / "sub"):
            self.assertTrue(is_link(self.auto(folder)))
            self.assertEqual(self.auto(folder).resolve(), (self.project / "memory").resolve())
        self.assertTrue((self.project / "memory" / "MEMORY.md").exists())

    def test_existing_notes_are_merged_and_backed_up(self):
        auto = self.auto(self.project)
        auto.mkdir(parents=True)
        (auto / "MEMORY.md").write_text("- [Old](old.md) - hook\n")
        (auto / "old.md").write_text("old note\n")
        (auto / "same.md").write_text("auto version\n")
        mem = self.project / "memory"
        mem.mkdir()
        (mem / "same.md").write_text("project version\n")

        r = self.run_link()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((mem / "old.md").read_text(), "old note\n")
        self.assertEqual((mem / "same.md").read_text(), "project version\n")
        self.assertEqual((mem / "same.from-auto.md").read_text(), "auto version\n")
        self.assertIn("- [Old](old.md) - hook", (mem / "MEMORY.md").read_text())
        backups = list(auto.parent.glob("memory.pre-link-*"))
        self.assertEqual(len(backups), 1)
        self.assertTrue((backups[0] / "old.md").exists())

        again = self.run_link()
        self.assertEqual(again.returncode, 0)
        self.assertIn("already points", again.stdout)

    def test_dry_run_changes_nothing(self):
        r = self.run_link("--dry-run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertFalse((self.project / "memory").exists())
        self.assertFalse(self.auto(self.project).exists())

    def test_root_memory_file_is_reported_and_left_alone(self):
        self.assertNotIn("NOTE:", self.run_link("--dry-run").stdout)
        root_file = self.project / "MEMORY.md"
        root_file.write_text("- a fact\n")
        r = self.run_link()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NOTE:", r.stdout)
        self.assertEqual(root_file.read_text(), "- a fact\n")


class GatherStateTest(unittest.TestCase):
    def test_says_how_many_recent_files_were_left_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            for i in range(40):
                (Path(tmp) / f"f{i}.txt").write_text("x")
            cmd = [sys.executable, str(GATHER), tmp]
            self.assertNotIn("not shown", subprocess.run(cmd, capture_output=True, text=True).stdout)
            for i in range(40, 43):
                (Path(tmp) / f"f{i}.txt").write_text("x")
            self.assertIn("3 older files not shown", subprocess.run(cmd, capture_output=True, text=True).stdout)

    def test_reports_uncommitted_file_and_recent_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            repo.mkdir()
            git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "init.defaultBranch=main"]
            subprocess.run(git + ["init", "-q"], cwd=repo, check=True)
            (repo / "a.txt").write_text("a")
            subprocess.run(git + ["add", "."], cwd=repo, check=True)
            subprocess.run(git + ["commit", "-qm", "first"], cwd=repo, check=True)
            (repo / "b.txt").write_text("b")
            (root / "notes.md").write_text("outside git")
            r = subprocess.run([sys.executable, str(GATHER), str(root)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("uncommitted files: 1", r.stdout)
            self.assertIn("last commit:", r.stdout)
            self.assertIn("notes.md", r.stdout)
            self.assertNotIn("b.txt  ", r.stdout.split("outside git")[-1])


class SkillFilesTest(unittest.TestCase):
    def test_skills_have_frontmatter(self):
        for name in ("handoff", "project-init"):
            text = (ROOT / "skills" / name / "SKILL.md").read_text()
            self.assertTrue(text.startswith("---\nname: " + name + "\n"), name)
            self.assertIn("\ndescription: ", text)

    def test_templates_exist(self):
        t = ROOT / "skills" / "project-init" / "templates"
        for f in ("CLAUDE.md", "HANDOFF.md", "PLAN.md", "DECISIONS.md", "LOG.md", "MEMORY.md",
                  "SPEC.md", "WORKFLOW.md"):
            self.assertTrue((t / f).is_file(), f)
        self.assertIn("@HANDOFF.md", (t / "CLAUDE.md").read_text())


if __name__ == "__main__":
    unittest.main()
