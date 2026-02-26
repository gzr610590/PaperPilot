# PaperPilot 面试话术准备

## 1. "这个项目是做什么的？"（30 秒电梯演讲）

PaperPilot 是一个基于多 Agent 架构的学术论文调研系统。给定一个研究主题，
它会自动检索 arXiv 论文、分析关键信息、对比方法论，最终生成一份结构化的
文献综述报告。整个系统经历了 5 个版本的迭代，从最初的单次 LLM 调用演进到
多 Agent 协作 + 审核迭代的架构。

---

## 2. "你为什么选择多 Agent 架构？"

这不是一开始就决定的，是演进出来的：

- V0.1 我先试了最简单的方案——直接让 LLM 写报告，发现幻觉严重
- V0.2 加了 arXiv 检索后幻觉解决了，但所有逻辑塞在一个流程里很难调试
- V0.3 借鉴软件工程的单一职责原则，把 planning、research、writing 拆成独立 Agent

选择 LangGraph 而不是 LangChain AgentExecutor 是因为 LangGraph 支持有向图
（包括环），这对 V0.4 的审核循环是必需的。而且 LangGraph 的 state 管理更透明，
调试更友好。

---

## 3. "和 GPT-Researcher 有什么区别？"

我调研了 GPT-Researcher、AutoGPT 等开源方案，在架构思路上有参考，
但做了几个针对学术场景的差异化设计：

1. **垂直领域优化**：专注 arXiv 论文检索，Prompt 针对学术写作风格优化
2. **结构化输出**：自动生成方法论对比表格和时间线，这是通用研究系统不关注的
3. **版本迭代思路**：我的项目重点展示了从 baseline 到最终版本的演进过程，
   每个版本解决上一版本的具体问题

GPT-Researcher 的多 Agent 编排用了 Chief Editor 模式（一个总编排所有 Agent），
我的设计更扁平——用 LangGraph 的图结构直接定义 Agent 之间的数据流和条件路由。

---

## 4. "遇到了什么困难？怎么解决的？"

### 困难 1：LLM 输出格式不稳定
Planner Agent 要求输出 JSON，但 LLM 有时会加 markdown 代码块包裹或附加解释文本。
**解决方案**：增加了 JSON 提取的容错处理，同时降低 temperature 提高确定性。

### 困难 2：审核评分不一致
同一份报告多次审核可能得到不同分数，导致循环行为不稳定。
**解决方案**：Reviewer 的 temperature 设为 0.2，并设置最大轮数兜底。

### 困难 3：Token 消耗控制
V0.4 的审核循环让成本翻了 3 倍。
**解决方案**：V0.5 引入模型路由——简单任务用 4o-mini，复杂任务用 4o，
成本降低了约 40%。

### 困难 4：arXiv 搜索相关性
arXiv API 的搜索结果不总是最相关的。
**解决方案**：让 Planner 生成多个精确的子查询而不是一个宽泛查询，
并在 Reviser 阶段做补充检索。

---

## 5. "如果让你继续优化，你会做什么？"

1. **Embedding + 向量检索**：对已检索论文建立向量索引，支持语义相似度搜索，
   而不是纯关键词匹配
2. **引用图谱分析**：接入 Semantic Scholar API，利用论文引用关系发现
   "高被引但搜索排名不高"的重要论文
3. **Human-in-the-loop**：在 Planner 生成计划后暂停让用户确认/调整，
   避免错误计划浪费后续所有 Agent 的工作
4. **流式输出**：Writer 和 Reviser 支持 streaming，用户能实时看到报告生成过程
5. **缓存机制**：相似主题的检索结果复用，减少重复 API 调用

---

## 6. 常见追问

### Q: LangGraph 和 LangChain 是什么关系？
LangGraph 是 LangChain 团队开发的工作流编排库。LangChain 更偏通用的 LLM 调用链，
LangGraph 专注于有状态的、可能包含循环的 Agent 工作流。可以类比：
LangChain ≈ 函数调用链，LangGraph ≈ 状态机。

### Q: ReAct 是什么？
ReAct = Reasoning + Acting。LLM 交替进行"思考"（生成推理步骤）和
"行动"（调用工具），直到得到最终答案。我在 V0.2 中用了简化版的 ReAct——
LLM 先推理需要什么搜索 query，然后执行搜索，再基于结果生成报告。

### Q: 你怎么评估报告质量？
两层评估：
1. **自动评估**：论文命中率（预期论文被提及的比例）、是否有方法论表格和时间线、字数
2. **Reviewer Agent 评估**：5 个维度打分（completeness, accuracy, methodology, structure, citations）

### Q: 为什么选 arXiv 而不是 Google Scholar？
arXiv 有官方免费 API，返回结构化数据（标题、作者、摘要、分类）。
Google Scholar 没有官方 API，需要爬取，有法律风险和反爬限制。
对于 AI/ML 领域的论文调研，arXiv 覆盖率足够高。
