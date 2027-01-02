import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


class SetupTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.env = {
            **os.environ,
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_COUNT": "3",
            "GIT_CONFIG_KEY_0": "protocol.file.allow", "GIT_CONFIG_VALUE_0": "always",
            "GIT_CONFIG_KEY_1": "user.name", "GIT_CONFIG_VALUE_1": "Test",
            "GIT_CONFIG_KEY_2": "user.email", "GIT_CONFIG_VALUE_2": "test@example.com",
        }
        # A published copy of the working tree, including uncommitted changes.
        self.upstream = self.tmp / "upstream"
        shutil.copytree(REPO, self.upstream, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        self.run_in(self.upstream, "git", "init", "-q", "-b", "main")
        self.commit(self.upstream)
        self.app = self.tmp / "app"
        self.app.mkdir()
        self.run_in(self.app, "git", "init", "-q", "-b", "main")

    def run_in(self, cwd, *cmd, **env):
        r = subprocess.run(cmd, cwd=cwd, env={**self.env, **env}, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def commit(self, repo):
        self.run_in(repo, "git", "add", "-A")
        self.run_in(repo, "git", "commit", "-qm", "x")

    def install(self):
        self.run_in(self.app, "git", "submodule", "add", "-q", str(self.upstream), "sputnik")
        self.setup_app()

    def setup_app(self):
        return self.run_in(self.app, sys.executable, "sputnik/setup.py")

    def settings(self):
        return json.loads((self.app / ".claude/settings.json").read_text())

    def run_hook(self, root):
        command = self.settings()["hooks"]["SessionStart"][-1]["hooks"][0]["command"]
        return self.run_in(root, "sh", "-c", command, CLAUDE_PROJECT_DIR=str(root))

    def snapshot(self):
        return {
            str(p.relative_to(self.app)): p.read_text()
            for p in self.app.rglob("*")
            if p.is_file() and ".git" not in p.relative_to(self.app).parts
        }

    def test_new_app(self):
        self.install()
        self.assertIn("@sputnik/core.md", (self.app / "AGENTS.md").read_text().splitlines())
        self.assertFalse((self.app / "CLAUDE.md").exists())
        for skill in REPO.glob("skills/*"):
            self.assertTrue((self.app / ".claude/skills" / skill.name / "SKILL.md").is_file(), skill.name)
        for f in ["spec.md", "tasks/index.md", "decisions"]:
            self.assertTrue((self.app / f).exists(), f)
        self.assertFalse((self.app / "tasks/done/index.md").exists())

    def test_running_again_changes_nothing(self):
        self.install()
        before = self.snapshot()
        self.setup_app()
        self.assertEqual(before, self.snapshot())

    def test_keeps_existing_files(self):
        (self.app / "AGENTS.md").write_text("# mine\n")
        (self.app / "spec.md").write_text("my spec\n")
        (self.app / "tasks").mkdir()
        (self.app / "tasks/index.md").write_text("my tasks\n")
        (self.app / ".claude").mkdir()
        mine = {"hooks": [{"type": "command", "command": "echo mine"}]}
        (self.app / ".claude/settings.json").write_text(
            json.dumps({"model": "opus", "hooks": {"SessionStart": [mine]}}))
        self.install()
        self.assertTrue((self.app / "AGENTS.md").read_text().endswith("\n# mine\n"))
        self.assertEqual((self.app / "spec.md").read_text(), "my spec\n")
        self.assertEqual((self.app / "tasks/index.md").read_text(), "my tasks\n")
        self.assertEqual(self.settings()["model"], "opus")
        self.assertEqual(self.settings()["hooks"]["SessionStart"][0], mine)
        self.assertEqual(len(self.settings()["hooks"]["SessionStart"]), 2)

    def test_uses_claude_md_when_the_app_does(self):
        (self.app / "CLAUDE.md").write_text("# mine\n")
        self.install()
        self.assertIn("@sputnik/core.md", (self.app / "CLAUDE.md").read_text())
        self.assertFalse((self.app / "AGENTS.md").exists())

    def test_uses_agents_md_when_claude_md_imports_it(self):
        (self.app / "CLAUDE.md").write_text("@AGENTS.md\n")
        (self.app / "AGENTS.md").write_text("# mine\n")
        self.install()
        self.assertEqual((self.app / "CLAUDE.md").read_text(), "@AGENTS.md\n")
        self.assertIn("@sputnik/core.md", (self.app / "AGENTS.md").read_text())

    def test_keeps_the_apps_own_skill_of_the_same_name(self):
        own = self.app / ".claude/skills/update-sputnik"
        own.mkdir(parents=True)
        (own / "SKILL.md").write_text("mine")
        self.install()
        self.assertEqual((own / "SKILL.md").read_text(), "mine")

    def test_update_adds_and_removes_skills(self):
        self.install()
        self.run_in(self.upstream, "git", "mv", "skills/update-sputnik", "skills/renamed")
        self.commit(self.upstream)
        self.run_in(self.app, "git", "submodule", "update", "-q", "--remote", "sputnik")
        self.setup_app()
        links = self.app / ".claude/skills"
        self.assertFalse((links / "update-sputnik").is_symlink())
        self.assertTrue((links / "renamed/SKILL.md").is_file())

    def test_hook_fills_new_clones_and_worktrees(self):
        self.install()
        self.commit(self.app)
        self.assertEqual(self.run_hook(self.app), "")
        clone, worktree = self.tmp / "clone", self.tmp / "worktree"
        self.run_in(self.tmp, "git", "clone", "-q", str(self.app), str(clone))
        self.run_in(self.app, "git", "worktree", "add", "-q", str(worktree))
        for root in (clone, worktree):
            with self.subTest(root.name):
                self.assertFalse((root / "sputnik/core.md").exists())
                out = json.loads(self.run_hook(root))["hookSpecificOutput"]
                self.assertTrue(out["reloadSkills"])
                self.assertIn("Read sputnik/core.md", out["additionalContext"])
                self.assertTrue((root / ".claude/skills/update-sputnik/SKILL.md").is_file())

    def test_hook_reports_when_it_cannot_fetch(self):
        self.install()
        self.commit(self.app)
        clone = self.tmp / "clone"
        self.run_in(self.tmp, "git", "clone", "-q", str(self.app), str(clone))
        shutil.rmtree(self.upstream)
        out = json.loads(self.run_hook(clone))["hookSpecificOutput"]
        self.assertIn("could not be checked out", out["additionalContext"])

    def test_refuses_to_run_outside_an_app(self):
        r = subprocess.run([sys.executable, "setup.py"], cwd=self.upstream, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((self.tmp / "AGENTS.md").exists())


if __name__ == "__main__":
    unittest.main()
