# 📰 Paper Reading Bot

一个 AI Agent 论文阅读机器人，自动从 HuggingFace Daily Papers 和 arXiv 获取最新论文，并使用 Claude Code 的 Subagent 能力进行并行深度解读。

## ✨ 功能特性

- 🔍 **双数据源**: HuggingFace Daily Papers + arXiv API
- 🤖 **并行分析**: 利用 Claude Code Subagent 并行解读多篇论文
- 📊 **结构化报告**: 生成 Markdown 日报，包含 TL;DR、创新点、方法论等
- 📱 **飞书推送**: 自动发送论文日报到飞书群
- ⚡ **Slash Commands**: 一键触发 `/today-papers`

## 🚀 快速开始

### 1. 安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 配置（可选）

如果需要飞书推送，复制配置模板并填入你的 Webhook URL：

```bash
cp .env.example .env
# 编辑 .env 文件，填入 LARK_WEBHOOK_URL
```

### 3. 运行

```bash
# 获取今日论文
python main.py --max-papers 5

# 生成分析 prompts
python main.py --max-papers 5 --generate-prompts

# 发送到飞书
python main.py --max-papers 5 --notify-lark
```

## 🎮 Claude Code 集成

### Slash Commands

在 Claude Code 中使用以下命令：

| 命令 | 说明 |
|------|------|
| `/today-papers` | 获取今日论文 + 并行解读 + 飞书推送 |
| `/analyze-paper <id>` | 深度分析指定 arXiv ID 的论文 |
| `/weekly-summary` | 生成本周论文周报 |

### 使用示例

```
> /today-papers

📰 今日 Agent 论文日报 (2025-11-26)
共 5 篇论文

1. GAM: General Agentic Memory (115⬆️)
   TL;DR: JIT 记忆范式，运行时动态检索替代静态压缩

2. AutoEnv: Cross-Environment Learning (75⬆️)
   TL;DR: 低成本自动生成异构环境，揭示跨环境学习局限
...
```

## 📁 项目结构

```
paperread/
├── main.py                 # 主入口
├── src/
│   ├── fetchers/           # 数据获取
│   │   ├── huggingface.py  # HF Daily Papers API
│   │   ├── arxiv.py        # arXiv API
│   │   └── merger.py       # 合并去重
│   ├── readers/            # 论文解读
│   │   └── analyzer.py     # 分析 prompt 生成
│   ├── generators/         # 报告生成
│   │   └── markdown.py     # Markdown 日报
│   ├── notifiers/          # 通知推送
│   │   └── lark.py         # 飞书 Webhook
│   ├── models.py           # 数据模型
│   └── config.py           # 配置
├── .claude/
│   └── commands/           # Slash Commands
│       ├── today-papers.md
│       ├── analyze-paper.md
│       └── weekly-summary.md
├── output/                 # 生成的报告
├── .env.example            # 配置模板
└── requirements.txt
```

## 🔧 自定义配置

编辑 `src/config.py` 可以修改：

- `agent_keywords`: Agent 相关关键词过滤
- `arxiv_categories`: arXiv 分类（cs.AI, cs.CL, cs.LG, cs.MA）
- `max_papers`: 默认处理论文数量

## 📝 License

MIT
