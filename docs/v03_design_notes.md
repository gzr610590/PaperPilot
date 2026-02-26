# V0.3 设计笔记 — 多 Agent 架构

## 设计目标
参考软件工程"单一职责原则"，将研究流程拆分为专职 Agent。

## 架构设计

```
User Query
    │
    ▼
┌─────────────┐
│ Planner     │  分解研究问题，生成子问题和搜索策略
└──────┬──────┘
       │ research plan (JSON)
       ▼
┌─────────────┐
│ Researcher  │  对每个子问题执行 arXiv 搜索 + 论文分析
└──────┬──────┘
       │ findings per sub-question
       ▼
┌─────────────┐
│ Writer      │  综合所有发现，生成最终报告
└──────┬──────┘
       │
       ▼
   Final Report
```

## 关键设计决策

### 1. 为什么用 LangGraph 而不是简单的函数调用链？
对比了三种方案：
- **纯函数调用**: 简单但无法支持条件路由和循环（V0.4 需要）
- **LangChain AgentExecutor**: 功能多但抽象太重，调试困难
- **LangGraph**: 支持有向图（包括环），状态管理清晰，调试友好

选择 LangGraph 是为了 V0.4 的扩展性——它原生支持条件边和循环。

### 2. Agent 之间的状态传递
使用 TypedDict 定义 ResearchState，所有 Agent 读写同一个状态对象。
优点：简单直观，无需消息队列。
缺点：Agent 之间有隐式耦合（都依赖 state schema）。

### 3. Planner 的输出格式
要求 Planner 输出 JSON 而不是自由文本，便于下游 Agent 解析。
JSON schema 包含 sub_questions、search_queries、priority。

### 4. 差异化设计（vs GPT-Researcher）
- 论文结构化输出: 每篇论文提取 title/authors/year/method/contribution/limitation
- 方法论对比表格: Writer 被要求生成 markdown 表格对比不同方法
- 发展时间线: Writer 按时间排列论文展示领域演进

## 发现的问题

### 1. 无反馈机制
Writer 生成的报告可能遗漏 Planner 计划中的某些方面，但没有检查环节。

### 2. 串行瓶颈
Researcher 按顺序处理每个子问题，3-5 个子问题需要 3-5 次 arXiv 搜索 + LLM 调用。

### 3. 错误传播
如果 Planner 的计划不合理（如子问题粒度太粗），后续 Agent 无法纠正。

## 量化指标（对比 V0.2）
- 报告结构更清晰（有明确的 section 划分）
- 覆盖面更广（多子问题 → 更全面的检索）
- API 成本: ~$0.10-0.15（多次 LLM 调用）

## 改进方向 → V0.4
加入 Reviewer + Reviser 形成审核循环，让系统能自我评估和改进。
