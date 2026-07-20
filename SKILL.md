---
name: job-seeking
description: Use when a user is job seeking and wants to create or update a local resume profile, analyze a JD, write a cover letter, prepare or send a Gmail application, assess resume-to-role fit, predict interview questions, or generate an interview preparation handbook. Trigger on resume/CV, 简历, JD/job description, cover letter/求职信, job application/投递, Gmail draft/send, interview prep/面试准备, mock interview, or questions to ask an interviewer.
---

# Job Seeking

Manage one evidence source across the job-seeking lifecycle: the candidate's current local resume. Route each request to the smallest matching capability and preserve application artifacts so interview preparation can reuse them.

## Route the request

| Route | Trigger | Required action |
|---|---|---|
| `new` | First resume, “记住我的简历”, create profile | Store the original plus UTF-8 text with `scripts/job_seeking.py new`. |
| `update` | New resume version, replace current resume | Archive the current version, then store the new original plus text. |
| `cover-letter` | JD analysis, cover letter, application email, apply | Read `references/application-workflow.md` completely, then prepare local artifacts and use Gmail if requested. |
| `prepare` / `interview-prep` | Interview handbook, mock questions, company or role prep | Read `references/interview-workflow.md` completely and follow its required references. |

If a user asks to apply and prepare for the same role, complete `cover-letter` first. Then use the generated application manifest as the input to `interview-prep`.

## Local resume source of truth

Keep private state in the current project's `.job-seeking/` directory. Ensure `.job-seeking/` is ignored by Git before storing user data. Never place a resume, JD, cover letter, email body, or application manifest in the skill installation directory or a commit.

Resolve `<skill-dir>` to the directory containing this `SKILL.md`, then use:

```bash
python3 <skill-dir>/scripts/job_seeking.py --data-dir .job-seeking new /path/to/resume.pdf --candidate-name "Name"
python3 <skill-dir>/scripts/job_seeking.py --data-dir .job-seeking update /path/to/new-resume.docx
python3 <skill-dir>/scripts/job_seeking.py --data-dir .job-seeking status
```

The script supports PDF, DOCX, TXT, and Markdown. A scanned PDF that produces no readable text is a failure: request an editable resume or OCR; do not save empty text. `new` must not overwrite an existing profile. Use `update` to archive and replace it.

Before `cover-letter` or `interview-prep`, run `status`. If no local resume exists, route through `new`. When the user supplies a resume only for the current request and explicitly declines local storage, use it transiently and do not call `new`.

## Application delivery safety

**REQUIRED SUB-SKILL:** Use `gmail:gmail` for Gmail drafts or sends when it is available. If Gmail is unavailable or unauthorized, finish the local preview and attachment, report the blocker, and preserve the application workspace for retry.

Default to a Gmail draft. Sending requires a final preview of recipients, subject, body, and attachment filename plus explicit confirmation for that exact message. A prior general instruction such as “send applications for me” is not confirmation for a newly generated message.

Never treat local artifact generation as Gmail success. Record `draft` or `sent` only after Gmail returns success, and preserve the returned Gmail message or draft identifier when available.

## Evidence and truthfulness

Use `resume.txt` as the only source for claims about the candidate. Do not invent employers, roles, dates, skills, metrics, education, projects, or personal details. Identify gaps directly. Keep uncertain JD or company fields empty or mark them for confirmation.

For current company facts used in interview preparation, search live sources and cite them. Treat remembered facts as stale.

## References

- `references/application-workflow.md` — required for JD analysis, cover letters, attachment preparation, Gmail drafts, and sends.
- `references/interview-workflow.md` — required for interview preparation and the bridge from an application workspace.
- `references/handbook-template.md` — required before writing an interview handbook.
- `references/question-bank.md` — required when writing the handbook question-bank chapter.
