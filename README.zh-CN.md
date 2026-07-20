# Job Seeking Skill｜求职 Skill

这是一个覆盖“投递 + 面试准备”的统一 Agent Skill。它在本地维护一份简历事实源，读取 JD 后生成有简历证据支撑的 Cover Letter，复制并按要求重命名简历附件，通过 Gmail 保存草稿或在用户明确确认后发送，并继续复用同一份材料生成原仓库已有的深度面试准备手册。

GitHub 仓库保留历史名称 `interview-prep-skill`，安装后的 Skill 名称为 `job-seeking`。

## 能力范围

| 能力 | 说明 |
|---|---|
| `new` | 将原始简历和 UTF-8 纯文本副本保存到当前项目私有目录 `.job-seeking/`。 |
| `update` | 先归档当前版本，再更新简历原件和纯文本。 |
| `cover-letter` | 把 JD 要求映射到简历证据，按照 JD 语言写求职信，并准备重命名后的附件和邮件。 |
| Gmail 投递 | 默认保存草稿；只有展示最终预览并获得本次邮件的明确确认后才能发送。 |
| `interview-prep` | 直接复用简历、JD、Cover Letter、公司和岗位信息，生成原有的 12 章面试准备手册。 |

## 隐私与安全

- 简历原件、纯文本、JD、Cover Letter 和投递记录只保存在 `.job-seeking/`，并默认排除 Git 提交。
- 本地 Python 脚本不会发送邮件；草稿和发送必须通过 Agent 的 Gmail 能力执行。
- 生成本地文件不等于 Gmail 成功。只有 Gmail 返回成功后才能记录为 `draft` 或 `sent`。
- Cover Letter 和面试话术中的候选人事实必须能在 `resume.txt` 中找到依据。

## 环境要求

- Python 3.10 或更高版本
- PDF 简历需要系统安装 `pdftotext`；DOCX、TXT、Markdown 仅使用 Python 标准库
- 草稿或发送邮件需要 Gmail Skill / Connector
- 面试准备中的公司近况研究需要联网搜索

## 安装

### 直接上传

将 [`job-seeking.skill`](job-seeking.skill) 上传到支持 Agent Skill ZIP 的产品。

### 安装到 Codex

```bash
git clone https://github.com/MochiaoChen/interview-prep-skill.git
mkdir -p ~/.codex/skills/job-seeking
cp -r interview-prep-skill/SKILL.md interview-prep-skill/agents interview-prep-skill/scripts interview-prep-skill/references ~/.codex/skills/job-seeking/
```

### 安装到 Claude Code

```bash
git clone https://github.com/MochiaoChen/interview-prep-skill.git
mkdir -p ~/.claude/skills/job-seeking
cp -r interview-prep-skill/SKILL.md interview-prep-skill/agents interview-prep-skill/scripts interview-prep-skill/references ~/.claude/skills/job-seeking/
```

## 使用示例

- “这是我现在的简历，帮我 new 一份本地求职档案。”
- “这是新版简历，帮我 update。”
- “根据这个 JD 写一封英文 Cover Letter，并存成 Gmail 草稿。”
- “先展示最终邮件和附件，我确认后再发送。”
- “用刚才的投递材料生成面试准备手册。”

本地脚本也可以独立验证：

```bash
python3 scripts/job_seeking.py --data-dir .job-seeking status
python3 -m unittest discover -s tests -v
python3 scripts/package_skill.py --check
```

## 仓库结构

```text
SKILL.md                         统一路由与安全规则
agents/openai.yaml              Skill 展示元数据
scripts/job_seeking.py          本地简历与投递状态
scripts/package_skill.py        可复现的 .skill 打包脚本
references/application-workflow.md
references/interview-workflow.md
references/handbook-template.md
references/question-bank.md
tests/                           功能与契约测试
job-seeking.skill                可安装包
```

## 许可证

MIT，详见 [LICENSE](LICENSE)。
