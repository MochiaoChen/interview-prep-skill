import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SkillContractTests(unittest.TestCase):
    def test_root_skill_routes_all_job_seeking_capabilities(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")

        self.assertIn("name: job-seeking", skill)
        for token in ("new", "update", "cover-letter", "prepare", "interview-prep"):
            self.assertIn(f"`{token}`", skill)
        self.assertIn("gmail:gmail", skill)
        self.assertIn("references/application-workflow.md", skill)
        self.assertIn("references/interview-workflow.md", skill)

    def test_skill_requires_local_privacy_and_explicit_send_confirmation(self) -> None:
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")

        self.assertIn("`.job-seeking/`", skill)
        self.assertIn("Default to a Gmail draft", skill)
        self.assertIn("explicit confirmation", skill)
        self.assertIn("Never treat local artifact generation as Gmail success", skill)

    def test_application_reference_captures_cover_letter_and_naming_contract(self) -> None:
        workflow = (ROOT / "references" / "application-workflow.md").read_text(
            encoding="utf-8"
        )

        self.assertIn("JD requirement > user request > language-specific fallback", workflow)
        self.assertIn("Every factual claim must be supported by `resume.txt`", workflow)
        self.assertIn("Create draft", workflow)
        self.assertIn("Send after explicit confirmation", workflow)

    def test_interview_references_remain_available(self) -> None:
        for relative in (
            "references/interview-workflow.md",
            "references/handbook-template.md",
            "references/question-bank.md",
        ):
            self.assertTrue((ROOT / relative).is_file(), relative)


if __name__ == "__main__":
    unittest.main()
