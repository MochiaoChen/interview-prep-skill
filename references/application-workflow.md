# Application workflow

Use this workflow for `cover-letter`, application email, or job submission requests. The deterministic script prepares private local state; the agent analyzes the JD, writes the cover letter, previews the email, and calls Gmail.

## 1. Confirm inputs

Require a current resume and the JD. Accept the JD as pasted text or a readable local file. Extract, without inventing:

- primary language
- company and role
- recipient email and named contact
- required subject line
- requested attachment filename
- responsibilities, required qualifications, and preferred qualifications
- explicit cover-letter instructions

Ask only for a missing field that blocks the requested next action. A missing recipient blocks sending but does not block content generation or a recipient-less draft.

## 2. Build an evidence matrix

Map each important JD requirement to exact evidence in `resume.txt`. Classify each row as strong, partial, or gap. Every factual claim must be supported by `resume.txt`. Never convert a gap into a claim; either omit it or address it honestly as transferable experience or learning intent.

## 3. Prepare the application workspace

Detect the JD's primary language as `zh` or `en`, then run:

```bash
python3 <skill-dir>/scripts/job_seeking.py --data-dir .job-seeking prepare-application \
  --jd-file /path/to/jd.txt \
  --company "Company" \
  --role "Role" \
  --language en \
  --requested-filename "Filename requested by the JD"
```

Omit `--requested-filename` when the JD does not specify one. Attachment naming priority is: JD requirement > user request > language-specific fallback. The script preserves the original resume extension and layout, sanitizes unsafe filename characters, and never edits the resume master.

The application directory contains `jd.txt`, `application.json`, `cover-letter.txt`, `email-preview.json`, `delivery.json`, and the copied attachment. Do not move these files outside `.job-seeking/` unless the user asks.

## 4. Write the cover letter

Use the JD's primary language unless the JD or user explicitly requests another language. Write a professional letter with:

1. named greeting, or “Dear Hiring Manager” / “尊敬的招聘负责人”
2. role and application intent
3. two or three strongest evidence-backed matches
4. motivation specific to the company or role when supported by the JD or verified research
5. concise close and signature

Do not restate the whole resume. Do not fabricate enthusiasm based on unverified company facts. Save the final body to `cover-letter.txt`.

## 5. Build and show the email preview

Prefer a JD-required subject. Otherwise use `Application for {Role} - {Name}` for English or `应聘{Role} - {Name}` for Chinese. Populate `email-preview.json` with recipients, subject, `body_source`, and attachment path.

Show the user the exact:

- To, Cc, and Bcc
- subject
- full body
- attachment filename
- intended action

## 6. Use Gmail

**REQUIRED SUB-SKILL:** Use `gmail:gmail`.

- **Create draft:** Default action. Create the Gmail draft, verify the returned identifier, then record `draft`.
- **Send after explicit confirmation:** Ask for confirmation only after the final preview. Send that exact message, verify Gmail success, then record `sent`.
- **Cancel:** Do not call Gmail. Record `cancelled` only when preserving the application state is useful.
- **Failure:** Preserve local artifacts. Record `failed` only for an attempted Gmail action, and report that no draft/send succeeded.

Record a successful Gmail result with:

```bash
python3 <skill-dir>/scripts/job_seeking.py --data-dir .job-seeking record-delivery \
  <application-id> --status draft --gmail-id <returned-id>
```

Use `--status sent` only after a successful send. Never infer Gmail success from a local file or tool-call attempt.

## 7. Hand off to interview preparation

`application.json` exposes the interview interface: current resume text, JD, cover letter, company, role, and language. When the user requests preparation, route to `references/interview-workflow.md` and reuse these artifacts rather than asking for them again.

