import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


class SkillsTest(unittest.TestCase):
    def test_every_skill_can_be_loaded(self):
        folders = [p for p in (REPO / "skills").iterdir() if p.is_dir()]
        self.assertTrue(folders)
        for folder in folders:
            with self.subTest(folder.name):
                text = (folder / "SKILL.md").read_text()
                header = re.match(r"---\n(.*?)\n---\n", text, re.S)
                self.assertIsNotNone(header, "no frontmatter")
                fields = dict(line.split(": ", 1) for line in header[1].splitlines())
                self.assertEqual(fields["name"], folder.name)
                # Claude Code's limit is 1024 characters.
                self.assertTrue(0 < len(fields["description"]) <= 1024)
                # Unquoted YAML can't contain these.
                self.assertNotRegex(fields["description"], r": | #")


if __name__ == "__main__":
    unittest.main()
