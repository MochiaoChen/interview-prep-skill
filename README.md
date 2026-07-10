# interview-prep-skill

**[中文版 README](README.zh-CN.md)**

A [Claude Skill](https://www.anthropic.com/news/agent-skills) that turns a resume and a job description into a long, specific, ready-to-rehearse interview preparation handbook. The output is written in Chinese, since the workflow, terminology, and tone are tuned for the Chinese job market — company research, JD breakdown, competitor landscape, and interview conventions all assume a Chinese-language interview.

It does not produce generic advice like "highlight your communication skills." Every recommended talking point is written as a first-person sentence the candidate can say out loud, built from real details pulled out of their actual resume.

## What it produces

A single Markdown handbook (typically 300–700 lines, 10,000–20,000+ Chinese characters) with twelve chapters:

1. Role deep-dive — the JD broken into 4–6 competency modules, each decoded (what it literally says vs. what it's actually testing for)
2. Resume-to-JD matching matrix — every JD module mapped to supporting resume experience, with gaps called out explicitly
3. Company & industry research — recent developments, business unit context, competitive landscape, industry trends (all searched live, not recalled from training data)
4. Weakness handling — the gaps identified in step 2, with a concrete response strategy for each
5. Self-introduction script — a full first-person script the candidate can rehearse
6. Question bank — 15+ questions across six categories (motivation, resume deep-dive, competency, domain knowledge, situational/behavioral, business understanding), each with the real intent behind it and a suggested answer built from the candidate's own experience
7. Domain knowledge crash course — role-specific concepts, workflows, and terminology
8. Scenario drills — situational exercises relevant to the role
9. Questions to ask the interviewer
10. Day-of execution checklist
11–12. Quick-reference cards for last-minute review

Chapter emphasis is adjusted by role type (e.g. product/growth roles get more competitive analysis and product-sense drills; research/analyst roles get more domain-knowledge depth; sales/BD roles get more objection-handling scripts).

## Repository structure

```
interview-prep-skill/
├── interview-handbook.skill          # Packaged skill (zip) — upload this directly to Claude.ai
├── SKILL.md                          # Skill definition: triggers, workflow, writing standards
└── references/
    ├── handbook-template.md          # The 12-chapter template with worked examples
    └── question-bank.md              # Six question categories + answer frameworks (STAR / SCQA / hypothesis tree)
```

## Requirements

This skill needs **web search**. The workflow explicitly requires 8–20 live searches per handbook (recent company news, competitors, industry trends, real interview reports) because it treats the model's training data as out of date by default. Run it in an environment where Claude has search enabled — Claude.ai, Claude Code with web search, or an Agent SDK build with a search tool wired in.

## Installation

**Option 1 — Claude.ai (web or desktop app)**

Settings → Capabilities → Skills → Upload skill → select [`interview-handbook.skill`](interview-handbook.skill) from this repo.

**Option 2 — Claude Code, personal skill (available in every project)**

```bash
git clone https://github.com/MochiaoChen/interview-prep-skill.git
mkdir -p ~/.claude/skills
cp -r interview-prep-skill/SKILL.md interview-prep-skill/references ~/.claude/skills/interview-handbook/
```

**Option 3 — Claude Code, project-scoped skill**

```bash
mkdir -p .claude/skills/interview-handbook
cp -r /path/to/interview-prep-skill/SKILL.md /path/to/interview-prep-skill/references .claude/skills/interview-handbook/
```

**Option 4 — Just ask Claude to install it (prompt-based)**

No manual cloning needed — paste this into Claude Code and let it do the work:

```
Clone https://github.com/MochiaoChen/interview-prep-skill and install the
interview-handbook skill into ~/.claude/skills/interview-handbook/ (personal
skill, available in every project). The folder needs SKILL.md at its root
with references/ alongside it — copy only those, not the README or LICENSE.
```

Swap `~/.claude/skills/` for `.claude/skills/` in the current project if you want it project-scoped instead.

Either way, the folder must be named `interview-handbook/` and must contain `SKILL.md` at its root with `references/` alongside it — that's the layout Claude Code scans for.

## Usage

Just mention a resume and a job description in conversation — no slash command needed, the skill triggers on natural phrasing:

- "帮我准备面试,这是我的简历和 JD"
- "明天要面试了,是字节的产品经理岗"
- "prep me for this interview" (with a resume/JD attached or pasted)

What happens next:

1. The skill confirms it has a resume, a JD, and the candidate's name. If you only give it those two, it proceeds without asking for more — it just covers both an HR-round and a business-round generically.
2. It optionally asks once for interview time, round, format, and referral channel, if you want a more tailored handbook.
3. It runs the research pass (searches company news, competitors, industry trends, role-specific interview reports).
4. It builds the resume-to-JD matching matrix before writing anything.
5. It writes the handbook chapter by chapter, following `references/handbook-template.md`.
6. It delivers a single Markdown file, typically named `{candidate}_{company}{role}面试准备手册.md`.

## License

MIT — see [LICENSE](LICENSE).
