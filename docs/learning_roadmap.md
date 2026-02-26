# PaperPilot 学习路线图

> 策略：先理论后运行。通读代码 + 理解概念 → 有了 API Key 后再实际运行验证。
> 每一步遇到不懂的概念，直接问 Cursor 讲解，递归学习。

---

## 第一步：V0.1 — OpenAI API 与 Prompt 基础

**目标：** 理解"用 LLM 做事"的最基本方式

**阅读文件：**
- [ ] `paperpilot/v01_baseline.py` — 整个文件只有几十行，逐行读
- [ ] `paperpilot/prompts/templates.py` — 只看 `BASELINE_SYSTEM` 和 `BASELINE_USER` 部分
- [ ] `paperpilot/config.py` — 理解配置是怎么管理的
- [ ] `docs/v01_design_notes.md` — 理解这个版本**发现了什么问题**

**需要掌握的概念：**
- [ ] OpenAI Chat Completions API 格式（messages 列表、role: system/user/assistant）
- [ ] temperature 参数的作用（控制输出随机性）
- [ ] Prompt Engineering 基础（system prompt 定义角色，user prompt 给任务）
- [ ] 什么是 LLM 幻觉（hallucination），为什么会出现

**学完的标志：**
能回答"V0.1 有什么问题？为什么需要 V0.2？"

---

## 第二步：V0.2 — RAG、检索增强生成

**目标：** 理解"让 LLM 基于真实数据回答"的核心模式

**阅读文件：**
- [ ] `paperpilot/tools/arxiv_search.py` — arXiv 搜索工具的封装
- [ ] `paperpilot/v02_rag.py` — 完整的 RAG 流程
- [ ] `paperpilot/prompts/templates.py` — 看 `QUERY_GENERATION_PROMPT` 和 `RAG_REPORT_PROMPT`
- [ ] `docs/v02_design_notes.md` — 设计决策和发现的问题

**需要掌握的概念：**
- [ ] RAG 三步流程：Retrieve（检索）→ Augment（增强上下文）→ Generate（生成）
- [ ] Query 分解：为什么不直接用用户的问题搜索，而是让 LLM 先生成子查询
- [ ] Function Calling / Tool Use：LLM 如何"调用工具"（输出 JSON → 程序解析 → 执行 → 结果回传）
- [ ] ReAct 模式：Reasoning（思考）+ Acting（行动）交替的范式
- [ ] arXiv API 基本用法

**对比学习（可选）：**
- [ ] 浏览 GPT-Researcher 的 `gpt_researcher/retrievers/arxiv/` 看它怎么做的
- [ ] 浏览 `gpt_researcher/actions/query_processing.py` 看它的 query 生成方式

**学完的标志：**
能回答"RAG 解决了什么问题？ReAct 和普通 RAG 有什么区别？为什么单 Agent 模式有局限？"

---

## 第三步：V0.3 — 多 Agent 架构与 LangGraph（核心重点）

**目标：** 理解多 Agent 系统的设计原理和 LangGraph 工作流编排

> 这一步是整个项目的核心，花最多时间在这里。

**阅读文件（按顺序）：**
- [ ] `paperpilot/agents/planner.py` — Planner Agent 的实现
- [ ] `paperpilot/agents/researcher.py` — Researcher Agent 的实现
- [ ] `paperpilot/agents/writer.py` — Writer Agent 的实现
- [ ] `paperpilot/orchestrator.py` — **最重要**，LangGraph 工作流编排
  - 重点看 `ResearchState` 类型定义（Agent 间共享状态）
  - 重点看 `build_v03()` 方法（图的构建方式）
- [ ] `paperpilot/v03_multi_agent.py` — V0.3 入口
- [ ] `docs/v03_design_notes.md` — 架构设计决策

**需要掌握的概念：**
- [ ] LangGraph 核心概念：
  - StateGraph：有状态的有向图
  - Node（节点）：每个 Agent 就是一个节点
  - Edge（边）：定义执行顺序
  - State（状态）：用 TypedDict 定义，所有节点读写同一个状态
  - `set_entry_point` / `add_edge` / `END`
- [ ] 多 Agent 设计原则：
  - 单一职责（每个 Agent 只做一件事）
  - 状态传递（Agent 之间通过共享状态通信）
  - 编排模式（线性 pipeline vs 条件路由 vs 循环）
- [ ] LangGraph vs LangChain AgentExecutor 的区别和选型理由
- [ ] Planner 输出 JSON schema 设计（结构化输出的重要性）

**对比学习（推荐）：**
- [ ] 精读 GPT-Researcher 的 `multi_agents/agents/orchestrator.py`
  - 对比它的 ChiefEditorAgent 模式和我们的扁平图模式
- [ ] 浏览 `multi_agents/memory/research.py` — 它的 ResearchState 怎么定义的

**学完的标志：**
能画出 V0.3 的工作流图，并解释"为什么用 LangGraph 而不是简单函数调用链"

---

## 第四步：V0.4 — 审核迭代与自我反思

**目标：** 理解 Agent 系统如何自我评估和改进

**阅读文件：**
- [ ] `paperpilot/agents/reviewer.py` — 审核 Agent（5 维度评分）
- [ ] `paperpilot/agents/reviser.py` — 修改 Agent（基于反馈改进）
- [ ] `paperpilot/orchestrator.py` — 重点看 `build_v04()`：
  - `add_conditional_edges` 如何实现"接受 or 修改"的分支
  - `_should_revise` 条件函数的逻辑
- [ ] `paperpilot/prompts/templates.py` — 看 `REVIEWER_PROMPT` 和 `REVISER_PROMPT`
- [ ] `docs/v04_design_notes.md` — 审核机制的设计决策

**需要掌握的概念：**
- [ ] LangGraph 条件边（conditional edges）：根据状态动态选择下一个节点
- [ ] LangGraph 有环图（循环）：Reviewer → Reviser → Reviewer 的循环结构
- [ ] Reflexion 机制：执行 → 评估 → 反馈 → 改进的循环
- [ ] 质量评估维度设计（completeness, accuracy, methodology, structure, citations）
- [ ] 停止条件设计：质量阈值 vs 最大轮数（为什么需要两个条件）

**对比学习（可选）：**
- [ ] 浏览 GPT-Researcher 的 `multi_agents/agents/reviewer.py` 和 `reviser.py`

**学完的标志：**
能解释"审核循环是怎么工作的？如果 Reviewer 评分一直不达标怎么办？"

---

## 第五步：V0.5 — 工程优化

**目标：** 理解从 demo 到"接近生产可用"需要做什么

**阅读文件：**
- [ ] `paperpilot/orchestrator.py` — 看 `build_v05()` 和 `_research_parallel()`
- [ ] `paperpilot/utils/cost_tracker.py` — 成本追踪的实现
- [ ] `app.py` — Streamlit UI
- [ ] `docs/v05_design_notes.md` — 优化策略和性能对比

**需要掌握的概念：**
- [ ] asyncio.gather 并行执行：为什么适合 I/O 密集的 Agent 任务
- [ ] 模型路由策略：哪些任务用便宜模型、哪些用贵模型、为什么
- [ ] Token 成本计算：prompt_tokens vs completion_tokens、不同模型的定价
- [ ] Streamlit 基本用法（快速出 UI 的能力）

**学完的标志：**
能解释"V0.5 相比 V0.4 在成本和速度上优化了多少？怎么做到的？"

---

## 第六步：评估框架 + 面试准备

**阅读文件：**
- [ ] `evaluation/test_queries.json` — 测试用例设计
- [ ] `evaluation/evaluate.py` — 评估指标和对比方式
- [ ] `docs/interview_prep.md` — **面试话术模板，反复看**

**需要掌握的概念：**
- [ ] Agent 系统怎么评估（自动指标 + LLM 评估）
- [ ] 各版本的预估性能对比（设计笔记里有表格）

**面试核心话术：**
- [ ] 30 秒电梯演讲
- [ ] "为什么选多 Agent？" — 从 V0.1 到 V0.3 的演进故事
- [ ] "和 GPT-Researcher 有什么区别？"
- [ ] "遇到了什么困难？" — 每个版本的具体问题
- [ ] "如果继续优化？" — V0.5 设计笔记最后一节

---

## 第七步（有 API Key 后）：实际运行验证

- [ ] 配置 `.env`，安装依赖
- [ ] 逐个版本运行同一个查询，对比输出差异
- [ ] 运行评估脚本 `python -m evaluation.evaluate --versions v01 v05`
- [ ] 用 Streamlit 跑一下 UI，截图放到 README

---

## 学习过程中的提问模板

遇到不懂的概念，直接用这个格式问我：

> "我在读 [文件名] 的时候，看到 [具体代码/概念]，不太理解 [你的问题]"

我会按照你 `learning/` 目录的风格给出：
1. 概念讲解（从原理到代码）
2. 和项目的关系（在 PaperPilot 中怎么用的）
3. 面试可能被问到的问题

---

## 预估时间

| 步骤 | 预估时间 | 核心产出 |
|------|---------|---------|
| 第一步 V0.1 | 2-3 小时 | 理解 LLM API 基础 |
| 第二步 V0.2 | 4-5 小时 | 理解 RAG + ReAct |
| 第三步 V0.3 | 6-8 小时 | 理解多 Agent + LangGraph |
| 第四步 V0.4 | 3-4 小时 | 理解审核迭代 |
| 第五步 V0.5 | 2-3 小时 | 理解工程优化 |
| 第六步 面试 | 2-3 小时 | 面试话术 |
| 第七步 运行 | 2-3 小时 | 实际验证 |
| **总计** | **~25 小时** | |
