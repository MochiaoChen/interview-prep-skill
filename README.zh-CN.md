# interview-prep-skill

**[English README](README.md)**

一个 [Claude Skill](https://www.anthropic.com/news/agent-skills):把一份简历和一份 JD,变成一份可以直接拿去背、拿去练的长篇《面试准备手册》。手册本身用中文写成——因为整套工作流的研究方式、术语体系、面试惯例都是按中文求职市场设计的。

它不产出「建议展示沟通能力」这类空泛建议。手册里每一条参考话术都写成候选人可以原样开口说出来的第一人称完整句子,并且带上从简历里挖出来的真实细节。

## 手册包含什么

一份完整的 Markdown 手册(通常 300 至 700 行、一万到两万余字),十二章结构:

1. 岗位深度解析——把 JD 拆成 4 到 6 个能力模块,逐条拆解字面意思与真实考察点
2. 简历匹配矩阵——每个 JD 模块对应哪段简历经历,没覆盖到的短板直接点出来
3. 公司与行业研究——近期动态、业务线背景、竞品格局、行业趋势(全部实时检索,不依赖模型的训练数据)
4. 短板应对——针对第二步找出的 gap,给出具体应对策略
5. 自我介绍逐字稿——一份可以直接背诵的第一人称脚本
6. 问题库——覆盖六大类共 15 道以上问题(动机类、简历深挖类、能力考察类、专业知识类、情景行为类、业务理解类),每题标注真实考察意图,并给出基于候选人自身经历的参考话术
7. 专业知识速成——岗位相关的核心概念、工作流、术语
8. 情景题演练——与岗位相关的场景化练习
9. 反向提问——面试官提问环节可以问的问题
10. 当天执行清单
11–12. 速记卡,供临场前快速复习

章节权重会根据岗位类型调整(例如产品 / 运营岗会加强竞品分析和产品 sense 演练;投研岗会加强专业知识深度;销售 / BD 岗会加强异议处理话术)。

## 仓库结构

```
interview-prep-skill/
├── interview-handbook.skill          # 打包好的 skill(zip 格式)——可直接上传到 Claude.ai
├── SKILL.md                          # 技能定义:触发条件、工作流、写作规范
└── references/
    ├── handbook-template.md          # 十二章模板与写作示范
    └── question-bank.md              # 六类面试问题题库与答题框架(STAR / SCQA / 假设树)
```

## 使用要求

这个技能需要**联网搜索**能力。工作流明确要求每份手册进行 8 到 20 次实时检索(公司近期动态、竞品、行业趋势、真实面经),因为它默认模型的训练数据已经过时。请在支持搜索的环境中运行——Claude.ai、开启了联网搜索的 Claude Code,或接入了搜索工具的 Agent SDK 应用。

## 安装方式

**方式一——Claude.ai(网页版或桌面客户端)**

设置 → Capabilities → Skills → Upload skill → 选择本仓库中的 [`interview-handbook.skill`](interview-handbook.skill)。

**方式二——Claude Code,个人技能(所有项目均可用)**

```bash
git clone https://github.com/MochiaoChen/interview-prep-skill.git
mkdir -p ~/.claude/skills
cp -r interview-prep-skill/SKILL.md interview-prep-skill/references ~/.claude/skills/interview-handbook/
```

**方式三——Claude Code,项目级技能**

```bash
mkdir -p .claude/skills/interview-handbook
cp -r /path/to/interview-prep-skill/SKILL.md /path/to/interview-prep-skill/references .claude/skills/interview-handbook/
```

**方式四——直接叫 Claude 帮你装(prompt 安装)**

不用自己动手 clone,把下面这段话粘给 Claude Code 就行:

```
帮我把 https://github.com/MochiaoChen/interview-prep-skill 这个仓库 clone 下来,
把 interview-handbook 技能装到 ~/.claude/skills/interview-handbook/ 目录下
(个人技能,所有项目都能用)。这个目录下只需要根目录的 SKILL.md 和旁边的
references/,不要把 README 和 LICENSE 也拷过去。
```

如果想装成项目级技能,把 `~/.claude/skills/` 换成当前项目下的 `.claude/skills/` 就行。

无论哪种方式,文件夹都必须命名为 `interview-handbook/`,根目录下要有 `SKILL.md`,旁边放 `references/`——这是 Claude Code 扫描技能时认的目录结构。

## 使用方法

在对话中提到简历和 JD 即可自然触发,不需要任何斜杠命令:

- "帮我准备面试,这是我的简历和 JD"
- "明天要面试了,是字节的产品经理岗"
- "prep me for this interview"(附上或粘贴简历/JD)

触发之后会发生什么:

1. 技能会确认拿到了简历、JD、候选人姓名。如果只给了前两样,它不会停下来追问,直接开工,对轮次做「HR 面 + 业务面」的通用覆盖。
2. 它会一次性询问几个可选信息(面试时间、轮次、形式、投递渠道),用来让手册更贴合具体场景。
3. 进入研究阶段(检索公司动态、竞品、行业趋势、该岗位的真实面经)。
4. 在动笔前先构建简历与 JD 的匹配矩阵。
5. 按照 `references/handbook-template.md` 的章节顺序逐章撰写。
6. 交付一份 Markdown 文件,通常命名为 `{候选人姓名}_{公司}{岗位}面试准备手册.md`。

## 许可协议

MIT——详见 [LICENSE](LICENSE)。
