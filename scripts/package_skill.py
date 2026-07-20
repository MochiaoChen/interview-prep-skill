#!/usr/bin/env python3
"""Build the installable job-seeking.skill archive."""

from __future__ import annotations

import argparse
import tempfile
import zipfile
from pathlib import Path


RUNTIME_FILES = (
    Path("SKILL.md"),
    Path("agents/openai.yaml"),
    Path("scripts/__init__.py"),
    Path("scripts/job_seeking.py"),
    Path("references/application-workflow.md"),
    Path("references/interview-workflow.md"),
    Path("references/handbook-template.md"),
    Path("references/question-bank.md"),
)


def build_archive(root: Path, output: Path) -> None:
    """Write a deterministic Agent Skill ZIP archive."""

    root = Path(root).resolve()
    output = Path(output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    missing = [str(path) for path in RUNTIME_FILES if not (root / path).is_file()]
    if missing:
        raise FileNotFoundError(f"missing runtime files: {', '.join(missing)}")

    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for relative in sorted(RUNTIME_FILES, key=lambda value: value.as_posix()):
            source = root / relative
            info = zipfile.ZipInfo(f"job-seeking/{relative.as_posix()}")
            info.date_time = (1980, 1, 1, 0, 0, 0)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, source.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the committed archive is current")
    args = parser.parse_args(argv)
    root = Path(__file__).resolve().parents[1]
    output = root / "job-seeking.skill"
    if args.check:
        if not output.is_file():
            parser.error("job-seeking.skill does not exist; run the packager first")
        with tempfile.TemporaryDirectory() as tmp:
            candidate = Path(tmp) / output.name
            build_archive(root, candidate)
            if candidate.read_bytes() != output.read_bytes():
                parser.error("job-seeking.skill is stale; run the packager again")
        print("job-seeking.skill is current")
        return 0
    build_archive(root, output)
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
