#!/usr/bin/env python3
"""Deterministic local storage helpers for the job-seeking skill."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from zipfile import BadZipFile, ZipFile


class JobSeekingError(RuntimeError):
    """Raised when a requested local job-seeking operation is unsafe or invalid."""


def _clean_text(text: str) -> str:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not normalized:
        raise JobSeekingError("resume contains no readable text")
    return normalized


def _extract_docx(path: Path) -> str:
    try:
        with ZipFile(path) as archive:
            xml = archive.read("word/document.xml")
    except (BadZipFile, KeyError) as exc:
        raise JobSeekingError(f"invalid DOCX file: {path}") from exc

    try:
        root = ET.fromstring(xml)
    except ET.ParseError as exc:
        raise JobSeekingError(f"invalid DOCX XML: {path}") from exc

    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs: list[str] = []
    for paragraph in root.findall(".//w:p", namespace):
        value = "".join(node.text or "" for node in paragraph.findall(".//w:t", namespace))
        if value.strip():
            paragraphs.append(value.strip())
    return "\n".join(paragraphs)


def _extract_pdf(path: Path) -> str:
    executable = shutil.which("pdftotext")
    if not executable:
        raise JobSeekingError("PDF extraction requires the pdftotext executable")
    completed = subprocess.run(
        [executable, "-layout", str(path), "-"],
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if completed.returncode != 0:
        detail = completed.stderr.strip() or "unknown pdftotext error"
        raise JobSeekingError(f"could not extract PDF text: {detail}")
    return completed.stdout


def extract_text(path: Path) -> str:
    """Extract normalized UTF-8 text from a supported resume file."""

    path = Path(path).expanduser().resolve()
    if not path.is_file():
        raise JobSeekingError(f"resume file does not exist: {path}")

    suffix = path.suffix.lower()
    if suffix in {".txt", ".md", ".markdown"}:
        try:
            text = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError as exc:
            raise JobSeekingError("text resume must be UTF-8 encoded") from exc
    elif suffix == ".docx":
        text = _extract_docx(path)
    elif suffix == ".pdf":
        text = _extract_pdf(path)
    else:
        raise JobSeekingError(
            f"unsupported resume format '{suffix or '<none>'}'; use PDF, DOCX, TXT, or Markdown"
        )
    return _clean_text(text)


def _write_json(path: Path, value: dict) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def sanitize_filename(filename: str) -> str:
    """Return a cross-platform safe filename without changing its extension."""

    value = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "_", filename.strip())
    value = re.sub(r"\s+", "_", value)
    value = re.sub(r"_+", "_", value)
    value = re.sub(r"_+\.", ".", value).strip(" ._")
    if not value:
        raise JobSeekingError("attachment filename is empty after sanitization")
    return value[:180]


def _slug(value: str) -> str:
    result = re.sub(r"[^\w.-]+", "-", value.strip(), flags=re.UNICODE)
    result = re.sub(r"-+", "-", result).strip("-._")
    return result.lower() or "application"


class ResumeStore:
    """Manage the private resume archive rooted at a .job-seeking directory."""

    def __init__(
        self,
        data_dir: Path,
        *,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        self.data_dir = Path(data_dir).expanduser().resolve()
        self.resume_dir = self.data_dir / "resume"
        self.current_dir = self.resume_dir / "current"
        self.history_dir = self.resume_dir / "history"
        self._now = now or (lambda: datetime.now(timezone.utc))

    def _timestamp(self) -> str:
        return self._now().astimezone(timezone.utc).strftime("%Y%m%d-%H%M%S")

    def _build_metadata(
        self,
        source: Path,
        text: str,
        candidate_name: str,
        version: int,
    ) -> dict:
        timestamp = self._now().astimezone(timezone.utc).isoformat()
        return {
            "candidate_name": candidate_name.strip(),
            "content_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "created_at": timestamp,
            "original_filename": source.name,
            "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "source_suffix": source.suffix.lower(),
            "updated_at": timestamp,
            "version": version,
        }

    def _write_current(self, source: Path, text: str, metadata: dict) -> None:
        self.resume_dir.mkdir(parents=True, exist_ok=True)
        stage = self.resume_dir / f".current-{uuid.uuid4().hex}"
        stage.mkdir()
        try:
            shutil.copy2(source, stage / f"original{source.suffix.lower()}")
            (stage / "resume.txt").write_text(text + "\n", encoding="utf-8")
            _write_json(stage / "metadata.json", metadata)
            if self.current_dir.exists():
                shutil.rmtree(self.current_dir)
            stage.replace(self.current_dir)
        finally:
            if stage.exists():
                shutil.rmtree(stage)

    def new(self, source: Path, *, candidate_name: str) -> dict:
        source = Path(source).expanduser().resolve()
        if self.current_dir.exists():
            raise JobSeekingError("a resume already exists; use update instead of new")
        text = extract_text(source)
        metadata = self._build_metadata(source, text, candidate_name, version=1)
        self._write_current(source, text, metadata)
        return {"status": "created", "metadata": metadata, "data_dir": str(self.data_dir)}

    def update(self, source: Path, *, candidate_name: str | None = None) -> dict:
        source = Path(source).expanduser().resolve()
        if not self.current_dir.exists():
            raise JobSeekingError("no current resume exists; use new first")
        text = extract_text(source)
        previous = json.loads((self.current_dir / "metadata.json").read_text(encoding="utf-8"))
        version = int(previous["version"]) + 1
        history_path = self.history_dir / f"{self._timestamp()}-v{previous['version']}"
        if history_path.exists():
            raise JobSeekingError(f"history version already exists: {history_path.name}")
        self.history_dir.mkdir(parents=True, exist_ok=True)
        shutil.copytree(self.current_dir, history_path)
        metadata = self._build_metadata(
            source,
            text,
            candidate_name if candidate_name is not None else previous.get("candidate_name", ""),
            version=version,
        )
        metadata["created_at"] = previous.get("created_at", metadata["created_at"])
        try:
            self._write_current(source, text, metadata)
        except Exception:
            if not self.current_dir.exists():
                shutil.copytree(history_path, self.current_dir)
            raise
        return {
            "status": "updated",
            "metadata": metadata,
            "archived_to": str(history_path),
            "data_dir": str(self.data_dir),
        }

    def status(self) -> dict:
        if not self.current_dir.exists():
            return {"exists": False}
        metadata = json.loads((self.current_dir / "metadata.json").read_text(encoding="utf-8"))
        originals = sorted(self.current_dir.glob("original.*"))
        return {
            "exists": True,
            "metadata": metadata,
            "original_path": str(originals[0]) if originals else None,
            "text_path": str(self.current_dir / "resume.txt"),
        }

    def prepare_application(
        self,
        *,
        jd_text: str,
        company: str,
        role: str,
        language: str,
        requested_filename: str | None = None,
        application_id: str | None = None,
    ) -> dict:
        """Create a local application workspace and copy the current resume."""

        if not self.current_dir.exists():
            raise JobSeekingError("no current resume exists; use new first")
        jd_text = jd_text.strip()
        if not jd_text:
            raise JobSeekingError("JD contains no readable text")
        if language not in {"zh", "en"}:
            raise JobSeekingError("language must be 'zh' or 'en'")
        metadata = json.loads((self.current_dir / "metadata.json").read_text(encoding="utf-8"))
        originals = sorted(self.current_dir.glob("original.*"))
        if len(originals) != 1:
            raise JobSeekingError("current resume original is missing or ambiguous")
        original = originals[0]

        identifier = application_id or (
            f"{self._timestamp()}-{_slug(company)}-{_slug(role)}"
        )
        if Path(identifier).name != identifier or identifier in {"", ".", ".."}:
            raise JobSeekingError("application_id must be a single safe path segment")
        applications_dir = self.data_dir / "applications"
        application_dir = applications_dir / identifier
        if application_dir.exists():
            raise JobSeekingError(f"application already exists: {identifier}")

        candidate = metadata.get("candidate_name", "").strip() or "Candidate"
        if requested_filename:
            requested = sanitize_filename(requested_filename)
            requested_path = Path(requested)
            requested_stem = requested_path.stem if requested_path.suffix else requested
            attachment_name = sanitize_filename(requested_stem + original.suffix.lower())
        else:
            label = "简历" if language == "zh" else "Resume"
            attachment_name = sanitize_filename(
                "_".join([candidate, company.strip(), role.strip(), label])
                + original.suffix.lower()
            )

        applications_dir.mkdir(parents=True, exist_ok=True)
        stage = applications_dir / f".{identifier}-{uuid.uuid4().hex}"
        attachment_dir = stage / "attachment"
        attachment_dir.mkdir(parents=True)
        try:
            attachment_path = attachment_dir / attachment_name
            shutil.copy2(original, attachment_path)
            (stage / "jd.txt").write_text(jd_text + "\n", encoding="utf-8")
            (stage / "cover-letter.txt").write_text("", encoding="utf-8")
            _write_json(
                stage / "email-preview.json",
                {
                    "attachment": f"attachment/{attachment_name}",
                    "bcc": [],
                    "body_source": "cover-letter.txt",
                    "cc": [],
                    "status": "pending",
                    "subject": "",
                    "to": [],
                },
            )
            _write_json(
                stage / "delivery.json",
                {"gmail_id": None, "status": "prepared", "updated_at": self._now().isoformat()},
            )
            manifest = {
                "application_id": identifier,
                "candidate_name": candidate,
                "company": company.strip(),
                "created_at": self._now().isoformat(),
                "interview_prep": {
                    "application": "application.json",
                    "cover_letter": "cover-letter.txt",
                    "jd": "jd.txt",
                    "resume_text": "../../resume/current/resume.txt",
                    "status": "ready",
                },
                "language": language,
                "resume_attachment": f"attachment/{attachment_name}",
                "resume_version": metadata["version"],
                "role": role.strip(),
            }
            _write_json(stage / "application.json", manifest)
            stage.replace(application_dir)
        finally:
            if stage.exists():
                shutil.rmtree(stage)

        return {
            "application_dir": str(application_dir),
            "application_id": identifier,
            "attachment_path": str(application_dir / "attachment" / attachment_name),
            "status": "prepared",
        }

    def record_delivery(
        self,
        application_id: str,
        *,
        status: str,
        gmail_id: str | None = None,
    ) -> dict:
        """Record the outcome returned by Gmail without sending any mail."""

        allowed = {"draft", "sent", "cancelled", "failed"}
        if status not in allowed:
            raise JobSeekingError(f"invalid delivery status '{status}'")
        if status == "sent" and not gmail_id:
            raise JobSeekingError("gmail_id is required when status is sent")
        application_dir = self.data_dir / "applications" / application_id
        if not application_dir.is_dir():
            raise JobSeekingError(f"application does not exist: {application_id}")
        delivery = {
            "gmail_id": gmail_id,
            "status": status,
            "updated_at": self._now().astimezone(timezone.utc).isoformat(),
        }
        _write_json(application_dir / "delivery.json", delivery)
        return delivery


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path.cwd() / ".job-seeking",
        help="private data directory (default: ./.job-seeking)",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    for command in ("new", "update"):
        child = subparsers.add_parser(command)
        child.add_argument("resume", type=Path)
        child.add_argument("--candidate-name")
    subparsers.add_parser("status")

    prepare = subparsers.add_parser("prepare-application")
    jd = prepare.add_mutually_exclusive_group(required=True)
    jd.add_argument("--jd-file", type=Path)
    jd.add_argument("--jd-text")
    prepare.add_argument("--company", required=True)
    prepare.add_argument("--role", required=True)
    prepare.add_argument("--language", choices=("zh", "en"), required=True)
    prepare.add_argument("--requested-filename")
    prepare.add_argument("--application-id")

    delivery = subparsers.add_parser("record-delivery")
    delivery.add_argument("application_id")
    delivery.add_argument("--status", choices=("draft", "sent", "cancelled", "failed"), required=True)
    delivery.add_argument("--gmail-id")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    store = ResumeStore(args.data_dir)
    try:
        if args.command == "new":
            if not args.candidate_name:
                raise JobSeekingError("--candidate-name is required for new")
            result = store.new(args.resume, candidate_name=args.candidate_name)
        elif args.command == "update":
            result = store.update(args.resume, candidate_name=args.candidate_name)
        elif args.command == "status":
            result = store.status()
        elif args.command == "prepare-application":
            jd_text = (
                args.jd_file.read_text(encoding="utf-8-sig")
                if args.jd_file
                else args.jd_text
            )
            result = store.prepare_application(
                jd_text=jd_text,
                company=args.company,
                role=args.role,
                language=args.language,
                requested_filename=args.requested_filename,
                application_id=args.application_id,
            )
        else:
            result = store.record_delivery(
                args.application_id,
                status=args.status,
                gmail_id=args.gmail_id,
            )
    except (JobSeekingError, OSError, UnicodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps({"ok": True, "data": result}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
