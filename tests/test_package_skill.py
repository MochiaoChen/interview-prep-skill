import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.package_skill import build_archive


ROOT = Path(__file__).resolve().parents[1]


class PackageSkillTests(unittest.TestCase):
    def test_package_contains_runtime_files_under_job_seeking_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "job-seeking.skill"

            build_archive(ROOT, output)

            with zipfile.ZipFile(output) as archive:
                names = set(archive.namelist())
            self.assertIn("job-seeking/SKILL.md", names)
            self.assertIn("job-seeking/agents/openai.yaml", names)
            self.assertIn("job-seeking/scripts/job_seeking.py", names)
            self.assertIn("job-seeking/references/application-workflow.md", names)
            self.assertIn("job-seeking/references/interview-workflow.md", names)
            self.assertIn("job-seeking/references/handbook-template.md", names)
            self.assertIn("job-seeking/references/question-bank.md", names)

    def test_package_excludes_repository_and_user_data(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "job-seeking.skill"

            build_archive(ROOT, output)

            with zipfile.ZipFile(output) as archive:
                names = archive.namelist()
            forbidden = ("tests/", "docs/", ".git/", ".job-seeking/", "README", ".skill")
            for name in names:
                self.assertFalse(any(token in name for token in forbidden), name)

    def test_package_is_reproducible(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "first.skill"
            second = Path(tmp) / "second.skill"

            build_archive(ROOT, first)
            build_archive(ROOT, second)

            self.assertEqual(
                hashlib.sha256(first.read_bytes()).hexdigest(),
                hashlib.sha256(second.read_bytes()).hexdigest(),
            )


if __name__ == "__main__":
    unittest.main()
