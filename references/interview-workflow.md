# Interview preparation workflow

Turn a resume plus a JD into a specific Chinese interview handbook that the candidate can rehearse. Prefer an existing `.job-seeking/applications/<id>/application.json`; it already points to the resume text, JD, cover letter, company, and role. Otherwise accept a provided resume and JD directly.

## 1. Confirm inputs without blocking useful work

Require a resume, JD, and candidate name. Optional inputs are interview time, round, format, interviewer, and application channel. Ask for optional details once when they materially change the handbook. If only the required inputs exist, proceed with general HR-round and business-round coverage.

When only a company and role are available, search for the public JD. If no reliable JD can be found, reconstruct a clearly labeled inferred JD and keep inferred details visibly marked.

## 2. Research current facts

Live research is mandatory. Search company developments from the last 12 months, the relevant business line, at least three competitors when applicable, industry trends, official culture statements, role-specific knowledge, and real interview reports.

Every number, date, person, financing event, product release, or organizational claim must have a source or be marked `待核实`. Prefer primary company sources, filings, and reputable reporting. Do not rely on model memory for current facts.

## 3. Build the matching matrix first

Split the JD into four to six competency modules. Map resume evidence to every module and identify uncovered gaps. Reinterpret experience only at the capability level; never change what the candidate actually did.

Use the matrix to determine:

- four to six strongest advantages
- every material gap and its honest response strategy
- the three stories that should anchor the interview
- which question categories need the most depth

## 4. Write the handbook chapter by chapter

Read `references/handbook-template.md` completely before writing. Keep its twelve-chapter order while changing emphasis by role:

| Role | Expand | Compress |
|---|---|---|
| Product / operations | competitors, product sense, scenarios | generic domain primer |
| Research / banking | domain primer, macro and market view | competitor feature detail |
| Engineering / data | technical primer, practical tests | culture overview |
| Sales / BD / SDR | scenarios, objections, outreach | generic domain primer |
| HR / corporate functions | process knowledge, data diagnosis | broad industry trends |
| International role | English introduction, bilingual terminology | nothing by default |

Read `references/question-bank.md` before chapter six. Include at least 15 tailored questions across motivation, resume deep dive, competencies, domain knowledge, behavior/scenarios, and business understanding. At least one third must be specific to this candidate and role rather than copied from the reference.

Write every suggested answer in the first person with real resume details. Name gaps directly and pair each gap with a bridge and a speakable response. Do not write generic advice such as “highlight communication skills.”

## 5. Deliver through the reserved application interface

When an application workspace exists, create `interview-prep/` inside it and save the handbook there. Otherwise write to the user's requested output directory; if `/mnt/user-data/outputs/` exists, it remains a compatible fallback.

Use the filename `{Name}_{Company}_{Role}_Interview_Handbook.md` unless the user requests Chinese naming. End the delivery message with the handbook location and the two or three chapters to prioritize, without repeating the handbook.

## Quality rules

- Write for one candidate, not a generic audience.
- Make recommended wording directly speakable.
- Keep Chinese punctuation natural and put spaces between Chinese and Latin text/numbers.
- Use tables for comparisons; do not use ASCII art.
- Treat factual accuracy as more important than apparent completeness.
