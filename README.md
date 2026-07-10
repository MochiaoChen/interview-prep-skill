# interview-handbook

A Claude Code skill that turns a resume + job description into a long, specific, ready-to-rehearse interview prep handbook (in Chinese) — company research, JD breakdown, resume-to-JD matching matrix, self-introduction script, a categorized question bank with answer frameworks, domain crash course, scenario drills, questions to ask the interviewer, a day-of checklist, and quick-reference cards.

一个 Claude Code 技能(skill):把一份简历和一份 JD,变成一份可以直接拿去背、拿去练的长篇《面试准备手册》(中文),覆盖公司研究、JD 逐条拆解、简历匹配矩阵、自我介绍逐字稿、分类问题库与参考话术、专业知识速成、情景题演练、反向提问、当天执行清单与速记卡。

## What's inside / 目录结构

```
interview-handbook/
├── SKILL.md                          # Skill definition & workflow (the entry point)
└── references/
    ├── handbook-template.md          # 12-chapter handbook template with worked examples
    └── question-bank.md              # Categorized interview questions + answer frameworks (STAR/SCQA/hypothesis tree)
```

- **`SKILL.md`** — Defines when the skill triggers, the end-to-end workflow (confirm inputs → research → build a JD-to-resume matching matrix → write chapter by chapter → deliver), and the writing standards the output must follow.
- **`references/handbook-template.md`** — The 12-chapter structure every handbook follows, with a section-by-section writing guide and example output.
- **`references/question-bank.md`** — Six categories of interview questions (motivation, resume deep-dive, competency, domain knowledge, situational/behavioral, business understanding) with what each question is really probing for and how to structure an answer.

## Requirements / 使用要求

This skill is designed for **Claude Code** (or any Claude Agent SDK-based agent) with web search enabled — the workflow explicitly requires 8–20 live searches per handbook (company news, competitors, industry trends, real interview experiences) rather than relying on the model's training data, which is treated as out of date by default.

本技能面向 **Claude Code**(或基于 Claude Agent SDK 的智能体)设计,需要联网搜索能力——工作流要求每份手册进行 8 到 20 次实时检索(公司动态、竞品、行业趋势、真实面经),而不是依赖模型可能过时的训练数据。

## Installation / 安装方式

Copy the `interview-handbook/` directory into your Claude Code skills directory (e.g. `~/.claude/skills/` for personal skills, or a project's `.claude/skills/`), or package it as a plugin skill following Anthropic's skill packaging conventions.

将 `interview-handbook/` 目录复制到你的 Claude Code 技能目录下(例如个人技能目录 `~/.claude/skills/`,或项目内的 `.claude/skills/`),或按 Anthropic 的插件打包规范将其打包为插件技能。

## Usage / 使用方法

Trigger it naturally in conversation by providing (or mentioning) a resume and a job description — for example:

在对话中自然触发即可,提供(或提及)简历和 JD,例如:

- "帮我准备面试,这是我的简历和 JD"
- "明天要面试了,是字节的产品经理岗"
- "prep me for this interview" (with a resume/JD attached or pasted)

The skill will ask for a few optional high-value details (interview time, round, format) once, then produce a single long Markdown document (typically 300–700 lines / 10,000–20,000+ Chinese characters) covering all twelve chapters, tailored to the specific role and candidate.

技能会一次性询问几个可选但能显著提升质量的信息(面试时间、轮次、形式),随后生成一份完整的长篇 Markdown 文档(通常 300 至 700 行、一万到两万余字),覆盖全部十二章内容,并针对具体岗位与候选人定制。

## License

No license specified — all rights reserved by the author unless stated otherwise.

未指定许可协议——除非另有说明,版权归作者所有。
