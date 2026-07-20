# Job Seeking Skill

**[中文说明](README.zh-CN.md)**

An Agent Skill for the full job-seeking workflow: keep a private local resume profile, analyze job descriptions, write evidence-based cover letters, prepare correctly named resume attachments, create Gmail drafts or explicitly confirmed sends, and generate the repository's original long-form interview preparation handbook.

The repository keeps its historical GitHub name, `interview-prep-skill`, but the installable skill is now named `job-seeking`.

## Capabilities

| Capability | What it does |
|---|---|
| `new` | Stores the original resume and a UTF-8 plain-text copy in the current project's private `.job-seeking/` directory. |
| `update` | Archives the current resume version before replacing the original and text copy. |
| `cover-letter` | Maps the JD to resume evidence, writes in the JD's language, copies and renames the original resume, and prepares the email. |
| Gmail delivery | Defaults to a draft. Sending requires a final preview and explicit confirmation for that exact message. |
| `interview-prep` | Reuses the resume, JD, cover letter, company, and role to produce the existing 12-chapter interview handbook. |

## Privacy and safety

- Resume originals, extracted text, JDs, cover letters, and application manifests stay under `.job-seeking/` and are ignored by Git.
- The deterministic script never sends email. Gmail writes are performed by the agent's Gmail capability.
- Local artifact generation is never reported as Gmail success.
- Cover-letter and interview claims must be supported by the stored resume text.

## Requirements

- Python 3.10 or newer
- `pdftotext` for PDF resumes; DOCX, TXT, and Markdown use the Python standard library
- A Gmail skill/connector for draft or send actions
- Web search for current company research during interview preparation

## Install

### Upload the packaged skill

Upload [`job-seeking.skill`](job-seeking.skill) to a product that supports Agent Skill ZIP files.

### Codex personal skill

```bash
git clone https://github.com/MochiaoChen/interview-prep-skill.git
mkdir -p ~/.codex/skills/job-seeking
cp -r interview-prep-skill/SKILL.md interview-prep-skill/agents interview-prep-skill/scripts interview-prep-skill/references ~/.codex/skills/job-seeking/
```

### Claude Code personal skill

```bash
git clone https://github.com/MochiaoChen/interview-prep-skill.git
mkdir -p ~/.claude/skills/job-seeking
cp -r interview-prep-skill/SKILL.md interview-prep-skill/agents interview-prep-skill/scripts interview-prep-skill/references ~/.claude/skills/job-seeking/
```

## Usage

Invoke it naturally:

- “This is my current resume. Save it as my job-seeking profile.”
- “Update my resume with this new DOCX.”
- “Use this JD to write an English cover letter and save a Gmail draft.”
- “Show me the final email and attachment, then send it after I confirm.”
- “Use the application we just prepared to build my interview handbook.”

The local helper is also directly testable:

```bash
python3 scripts/job_seeking.py --data-dir .job-seeking status
python3 -m unittest discover -s tests -v
python3 scripts/package_skill.py --check
```

## Repository layout

```text
SKILL.md                         Unified routing and safety rules
agents/openai.yaml              Skill UI metadata
scripts/job_seeking.py          Local resume and application state
scripts/package_skill.py        Reproducible .skill packager
references/application-workflow.md
references/interview-workflow.md
references/handbook-template.md
references/question-bank.md
tests/                           Deterministic behavior and contract tests
job-seeking.skill                Installable package
```

## License

MIT — see [LICENSE](LICENSE).
