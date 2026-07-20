# Job Seeking Skill Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Upgrade the repository from an interview-only skill to a unified `job-seeking` skill covering local resume management, evidence-based cover letters, Gmail draft/send delivery, and the existing interview handbook workflow.

**Architecture:** Keep `SKILL.md` as a concise router. Put detailed application and interview workflows in `references/`. Use one Python standard-library CLI for deterministic local state: resume extraction/versioning, application workspace creation, attachment copying/naming, and delivery status recording. Let the agent generate prose and call Gmail; scripts never send mail.

**Tech Stack:** Agent Skills Markdown, Python 3.12 standard library, `pdftotext` for PDF extraction, `unittest`, ZIP packaging.

## Global Constraints

- Skill name is `job-seeking` and covers both application delivery and interview preparation.
- Local data defaults to `<current-project>/.job-seeking/` and must be excluded from Git.
- `new` and `update` preserve both the original resume and UTF-8 plain text; `update` archives the previous current version first.
- Supported resume inputs are PDF, DOCX, TXT, and Markdown; empty or unreadable extraction is a hard failure.
- Cover letters use the JD's language and only claims supported by the stored resume text.
- Resume attachments are copied from the original file, preserve extension and layout, and follow JD naming requirements before fallback naming.
- Gmail defaults to draft. Sending requires a final preview and explicit confirmation for the current message.
- Existing interview handbook capability and its templates/question bank remain available through the `prepare` route.
- The deterministic script uses no third-party Python packages.

---

### Task 1: Resume Store Core

**Files:**
- Create: `tests/test_job_seeking.py`
- Create: `scripts/job_seeking.py`

**Interfaces:**
- Produces: `extract_text(path: Path) -> str`, `ResumeStore.new(path, candidate_name) -> dict`, `ResumeStore.update(path, candidate_name) -> dict`, `ResumeStore.status() -> dict`.

- [ ] **Step 1: Write failing tests** for TXT/DOCX extraction, first `new`, refusal to overwrite with `new`, `update` history creation, and empty-text rejection.
- [ ] **Step 2: Verify RED** with `python3 -m unittest tests.test_job_seeking -v`; expect import failure because `scripts.job_seeking` does not exist.
- [ ] **Step 3: Implement the minimum resume store** using `pathlib`, `zipfile`, `xml.etree.ElementTree`, `subprocess`, JSON metadata, SHA-256, atomic temporary-directory replacement, and timestamped history.
- [ ] **Step 4: Verify GREEN** with `python3 -m unittest tests.test_job_seeking -v`; expect all resume-store tests to pass.
- [ ] **Step 5: Refactor** shared JSON/path helpers while keeping tests green.

### Task 2: Application Workspace and Attachment Naming

**Files:**
- Modify: `tests/test_job_seeking.py`
- Modify: `scripts/job_seeking.py`

**Interfaces:**
- Produces: `prepare_application(jd_text, company, role, language, requested_filename) -> dict` and `record_delivery(application_id, status, gmail_id) -> dict`.

- [ ] **Step 1: Write failing tests** for missing resume, Chinese/English fallback filenames, JD-requested filename priority, unsafe-character cleanup, collision avoidance, workspace files, and delivery-state validation.
- [ ] **Step 2: Verify RED**; expect missing functions or assertions to fail for the new behavior.
- [ ] **Step 3: Implement workspace creation** under `applications/<timestamp>-<company>-<role>/`, copying the current original resume and writing `jd.txt`, `application.json`, `email-preview.json`, `cover-letter.txt`, and `delivery.json` state locations.
- [ ] **Step 4: Implement CLI subcommands** `new`, `update`, `status`, `prepare-application`, and `record-delivery`, all returning machine-readable JSON and non-zero exit codes on failure.
- [ ] **Step 5: Verify GREEN** with the full unit test module and CLI smoke commands.

### Task 3: Unified Skill Routing

**Files:**
- Rewrite: `SKILL.md`
- Create: `references/application-workflow.md`
- Preserve: `references/handbook-template.md`
- Preserve: `references/question-bank.md`

**Interfaces:**
- Consumes: `scripts/job_seeking.py` commands and the existing handbook references.
- Produces: natural-language routing for `new`, `update`, `cover-letter/apply`, and `prepare/interview-prep`.

- [ ] **Step 1: Add static skill-contract tests** asserting the frontmatter name, route keywords, Gmail draft default, explicit send confirmation, local-data rule, and required interview references.
- [ ] **Step 2: Verify RED** against the existing interview-only `SKILL.md`.
- [ ] **Step 3: Write concise router instructions** that dispatch to the application or interview path and never imply that generating local artifacts means Gmail succeeded.
- [ ] **Step 4: Write `application-workflow.md`** covering JD extraction, evidence matrix, language selection, attachment naming priority, email preview, Gmail draft/send behavior, and error recovery.
- [ ] **Step 5: Verify GREEN** with static contract tests and a manual reference-link scan.

### Task 4: Metadata, Packaging, and Documentation

**Files:**
- Create: `agents/openai.yaml`
- Create: `scripts/package_skill.py`
- Modify: `README.md`
- Modify: `README.zh-CN.md`
- Replace: `interview-handbook.skill` with `job-seeking.skill`

**Interfaces:**
- Produces: installable `job-seeking.skill` containing `job-seeking/SKILL.md`, `agents/`, `scripts/`, and `references/` but excluding tests, docs, README files, and user data.

- [ ] **Step 1: Add failing packaging tests** for archive root/name, required files, and exclusion rules.
- [ ] **Step 2: Verify RED** because the packager and new artifact do not exist.
- [ ] **Step 3: Generate `agents/openai.yaml`** with display name `Job Seeking`, a concise description, and a default prompt covering application or interview preparation.
- [ ] **Step 4: Implement deterministic ZIP packaging** and generate `job-seeking.skill`.
- [ ] **Step 5: Update both READMEs** for the unified scope, installation, local privacy model, Gmail dependency, and usage examples.
- [ ] **Step 6: Verify GREEN** with unit tests, archive listing, skill validation, and clean diff checks.

### Task 5: Publish and Merge

**Files:** all intended repository changes only.

- [ ] **Step 1: Run final verification:** `python3 -m unittest discover -s tests -v`, `python3 scripts/package_skill.py --check`, skill validator, `git diff --check`, and archive inspection.
- [ ] **Step 2: Review `git status -sb` and `git diff --stat`** to confirm no unrelated files.
- [ ] **Step 3: Commit** with `feat: add unified job seeking skill`.
- [ ] **Step 4: Push** branch `agent/job-seeking-skill` to origin.
- [ ] **Step 5: Open a pull request** against `master`, confirm checks, merge it, and verify remote `master` contains the merge commit.
