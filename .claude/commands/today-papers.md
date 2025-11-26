# 获取今日 Agent 论文

请执行以下任务：

1. **运行论文获取脚本（包含飞书推送）**
   ```bash
   source .venv/bin/activate && python main.py --generate-prompts --max-papers 5 --notify-lark
   ```

2. **并行分析论文**
   读取 `output/prompts/` 目录下生成的 prompt 文件，为每篇论文启动一个 subagent 进行深度分析。

   使用 Task tool 并行启动多个 subagent，每个 subagent 负责分析一篇论文。

3. **汇总分析结果**
   将所有 subagent 的分析结果汇总，更新 `output/daily_papers_*.md` 报告文件。

4. **生成最终报告**
   在终端展示今日论文的摘要，包括：
   - 论文数量
   - Top 5 论文标题和一句话总结
   - 主要趋势/主题
   - 飞书推送状态
