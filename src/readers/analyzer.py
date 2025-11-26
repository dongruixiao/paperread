"""Paper analysis using LLM."""
from ..models import Paper, PaperAnalysis


def build_analysis_prompt(paper: Paper) -> str:
    """
    Build a prompt for analyzing a paper.

    This prompt is designed to be used with Claude to generate
    a structured analysis of the paper.
    """
    return f"""请对以下论文进行深度解读和分析。

## 论文信息

**标题**: {paper.title}

**作者**: {", ".join(paper.authors[:5])}{"..." if len(paper.authors) > 5 else ""}

**arXiv ID**: {paper.arxiv_id}

**分类**: {", ".join(paper.categories)}

**摘要**:
{paper.abstract}

---

## 请按以下结构进行分析

### 1. TL;DR (一句话总结)
用一句话概括这篇论文的核心贡献。

### 2. 研究问题与动机
- 这篇论文试图解决什么问题？
- 为什么这个问题重要？
- 现有方法有什么不足？

### 3. 核心创新点
列出 2-4 个主要创新点，每个用一句话概括。

### 4. 方法论
详细解释论文提出的方法：
- 整体框架/架构
- 关键技术细节
- 与现有方法的区别

### 5. 实验与结果
- 使用了哪些数据集/基准？
- 主要实验结果如何？
- 与 baseline 相比的提升

### 6. 局限性与未来方向
- 论文自身提到的局限性
- 你认为的潜在问题
- 可能的改进方向

### 7. 标签
从以下标签中选择适用的（可多选）：
- planning（规划）
- tool-use（工具使用）
- multi-agent（多智能体）
- memory（记忆机制）
- reasoning（推理）
- code-generation（代码生成）
- RAG（检索增强）
- evaluation（评估/基准）
- safety（安全）
- efficiency（效率优化）
- other（其他）

### 8. 推荐指数
给这篇论文一个推荐指数（1-5星），并简要说明理由。

---

请用中文回答，保持专业但易懂的语言风格。"""


def parse_analysis_response(paper: Paper, response: str) -> PaperAnalysis:
    """
    Parse LLM response into structured PaperAnalysis.

    This is a simple parser - in production you might want
    to use more robust parsing or structured output.
    """
    analysis = PaperAnalysis(paper=paper)

    # Simple section extraction (can be improved with regex or structured output)
    sections = response.split("###")

    for section in sections:
        section = section.strip()
        lower_section = section.lower()

        if "tl;dr" in lower_section or "一句话" in lower_section:
            # Extract content after the header
            lines = section.split("\n", 1)
            if len(lines) > 1:
                analysis.tldr = lines[1].strip()

        elif "研究问题" in section or "动机" in section:
            lines = section.split("\n", 1)
            if len(lines) > 1:
                analysis.problem_and_motivation = lines[1].strip()

        elif "创新" in section:
            lines = section.split("\n", 1)
            if len(lines) > 1:
                content = lines[1].strip()
                # Extract bullet points as innovations
                innovations = []
                for line in content.split("\n"):
                    line = line.strip()
                    if line.startswith(("-", "*", "•")) or (len(line) > 2 and line[0].isdigit() and line[1] in ".）)"):
                        innovations.append(line.lstrip("-*•0123456789.）) "))
                analysis.key_innovations = innovations if innovations else [content]

        elif "方法" in section:
            lines = section.split("\n", 1)
            if len(lines) > 1:
                analysis.methodology = lines[1].strip()

        elif "实验" in section or "结果" in section:
            lines = section.split("\n", 1)
            if len(lines) > 1:
                analysis.experiments_and_results = lines[1].strip()

        elif "局限" in section or "未来" in section:
            lines = section.split("\n", 1)
            if len(lines) > 1:
                analysis.limitations = lines[1].strip()

        elif "标签" in section:
            lines = section.split("\n", 1)
            if len(lines) > 1:
                content = lines[1].strip()
                # Extract tags
                possible_tags = [
                    "planning", "tool-use", "multi-agent", "memory",
                    "reasoning", "code-generation", "RAG", "evaluation",
                    "safety", "efficiency", "other"
                ]
                tags = [tag for tag in possible_tags if tag.lower() in content.lower()]
                analysis.tags = tags

    return analysis


def analyze_paper(paper: Paper) -> str:
    """
    Get the analysis prompt for a paper.

    The actual analysis should be done by calling Claude with this prompt.
    This function just returns the prompt.
    """
    return build_analysis_prompt(paper)
