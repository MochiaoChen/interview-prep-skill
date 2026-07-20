import json
import tempfile
import unittest
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from scripts.job_seeking import (
    JobSeekingError,
    ResumeStore,
    extract_text,
    sanitize_filename,
)


FIXED_NOW = datetime(2026, 7, 20, 12, 34, 56, tzinfo=timezone.utc)


def write_docx(path: Path, paragraphs: list[str]) -> None:
    body = "".join(
        f"<w:p><w:r><w:t>{text}</w:t></w:r></w:p>" for text in paragraphs
    )
    document = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{body}</w:body></w:document>"
    )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", document)


class ResumeExtractionTests(unittest.TestCase):
    def test_extracts_utf8_text_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "resume.txt"
            path.write_text("Alice\nData analyst", encoding="utf-8")

            self.assertEqual(extract_text(path), "Alice\nData analyst")

    def test_extracts_docx_paragraphs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "resume.docx"
            write_docx(path, ["Alice", "Data analyst"])

            self.assertEqual(extract_text(path), "Alice\nData analyst")

    def test_rejects_empty_extraction(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "resume.md"
            path.write_text("  \n", encoding="utf-8")

            with self.assertRaisesRegex(JobSeekingError, "no readable text"):
                extract_text(path)


class ResumeStoreTests(unittest.TestCase):
    def make_store(self, root: Path) -> ResumeStore:
        return ResumeStore(root / ".job-seeking", now=lambda: FIXED_NOW)

    def test_new_preserves_original_text_and_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "alice.docx"
            write_docx(source, ["Alice", "Python and SQL"])
            store = self.make_store(root)

            result = store.new(source, candidate_name="Alice")

            current = root / ".job-seeking" / "resume" / "current"
            self.assertEqual((current / "original.docx").read_bytes(), source.read_bytes())
            self.assertEqual(
                (current / "resume.txt").read_text(encoding="utf-8"),
                "Alice\nPython and SQL\n",
            )
            metadata = json.loads((current / "metadata.json").read_text(encoding="utf-8"))
            self.assertEqual(metadata["candidate_name"], "Alice")
            self.assertEqual(metadata["version"], 1)
            self.assertEqual(result["status"], "created")

    def test_new_refuses_to_overwrite_existing_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "resume.txt"
            source.write_text("Alice", encoding="utf-8")
            store = self.make_store(root)
            store.new(source, candidate_name="Alice")

            with self.assertRaisesRegex(JobSeekingError, "already exists"):
                store.new(source, candidate_name="Alice")

    def test_update_archives_previous_version(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = root / "resume-v1.txt"
            second = root / "resume-v2.txt"
            first.write_text("Alice version one", encoding="utf-8")
            second.write_text("Alice version two", encoding="utf-8")
            store = self.make_store(root)
            store.new(first, candidate_name="Alice")

            result = store.update(second, candidate_name="Alice")

            history = root / ".job-seeking" / "resume" / "history" / "20260720-123456-v1"
            self.assertEqual(
                (history / "resume.txt").read_text(encoding="utf-8"),
                "Alice version one\n",
            )
            current = root / ".job-seeking" / "resume" / "current"
            metadata = json.loads((current / "metadata.json").read_text(encoding="utf-8"))
            self.assertEqual(metadata["version"], 2)
            self.assertEqual(result["status"], "updated")

    def test_status_reports_missing_and_current_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = self.make_store(root)
            self.assertEqual(store.status(), {"exists": False})

            source = root / "resume.txt"
            source.write_text("Alice", encoding="utf-8")
            store.new(source, candidate_name="Alice")

            status = store.status()
            self.assertTrue(status["exists"])
            self.assertEqual(status["metadata"]["version"], 1)


class ApplicationWorkspaceTests(unittest.TestCase):
    def make_store(self, root: Path) -> ResumeStore:
        return ResumeStore(root / ".job-seeking", now=lambda: FIXED_NOW)

    def seed_resume(self, root: Path, *, name: str = "Alice") -> ResumeStore:
        source = root / "resume.docx"
        write_docx(source, [name, "Python and SQL"])
        store = self.make_store(root)
        store.new(source, candidate_name=name)
        return store

    def test_prepare_application_requires_resume(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = self.make_store(Path(tmp))

            with self.assertRaisesRegex(JobSeekingError, "use new first"):
                store.prepare_application(
                    jd_text="Data analyst role",
                    company="Acme",
                    role="Data Analyst",
                    language="en",
                )

    def test_uses_language_specific_default_attachment_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = self.seed_resume(root)

            result = store.prepare_application(
                jd_text="We are hiring a data analyst.",
                company="Acme",
                role="Data Analyst",
                language="en",
                application_id="acme-data",
            )

            attachment = Path(result["attachment_path"])
            self.assertEqual(attachment.name, "Alice_Acme_Data_Analyst_Resume.docx")
            self.assertTrue(attachment.is_file())

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = self.seed_resume(root, name="张三")

            result = store.prepare_application(
                jd_text="我们正在招聘产品经理。",
                company="示例科技",
                role="产品经理",
                language="zh",
                application_id="example-pm",
            )

            self.assertEqual(
                Path(result["attachment_path"]).name,
                "张三_示例科技_产品经理_简历.docx",
            )

    def test_requested_attachment_name_has_priority_and_is_sanitized(self) -> None:
        self.assertEqual(
            sanitize_filename(" CV: Alice / Data? .docx"),
            "CV_Alice_Data.docx",
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = self.seed_resume(root)

            result = store.prepare_application(
                jd_text="Attach the file as Candidate CV.",
                company="Acme",
                role="Analyst",
                language="en",
                requested_filename="Candidate CV",
                application_id="requested-name",
            )

            self.assertEqual(Path(result["attachment_path"]).name, "Candidate_CV.docx")

    def test_requested_name_cannot_disguise_the_original_file_format(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = self.seed_resume(root)

            result = store.prepare_application(
                jd_text="Attach the file as Resume.pdf.",
                company="Acme",
                role="Analyst",
                language="en",
                requested_filename="Resume.pdf",
                application_id="preserve-format",
            )

            self.assertEqual(Path(result["attachment_path"]).name, "Resume.docx")

    def test_creates_complete_application_workspace_and_interview_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = self.seed_resume(root)

            result = store.prepare_application(
                jd_text="Data analyst role",
                company="Acme",
                role="Data Analyst",
                language="en",
                application_id="acme-data",
            )

            application_dir = Path(result["application_dir"])
            self.assertEqual((application_dir / "jd.txt").read_text(encoding="utf-8"), "Data analyst role\n")
            self.assertTrue((application_dir / "cover-letter.txt").is_file())
            self.assertTrue((application_dir / "email-preview.json").is_file())
            manifest = json.loads((application_dir / "application.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["interview_prep"]["status"], "ready")
            self.assertEqual(manifest["interview_prep"]["resume_text"], "../../resume/current/resume.txt")
            self.assertEqual(manifest["interview_prep"]["jd"], "jd.txt")

    def test_records_delivery_and_requires_gmail_id_for_sent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = self.seed_resume(root)
            store.prepare_application(
                jd_text="Data analyst role",
                company="Acme",
                role="Data Analyst",
                language="en",
                application_id="acme-data",
            )

            draft = store.record_delivery("acme-data", status="draft", gmail_id="draft-123")
            self.assertEqual(draft["status"], "draft")

            with self.assertRaisesRegex(JobSeekingError, "gmail_id"):
                store.record_delivery("acme-data", status="sent")
            with self.assertRaisesRegex(JobSeekingError, "invalid delivery status"):
                store.record_delivery("acme-data", status="queued")


if __name__ == "__main__":
    unittest.main()
