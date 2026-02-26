# V0.4 设计笔记 — 审核迭代机制

## 设计目标
让系统具备"自我反思"能力：自动评估报告质量，发现问题后修正。

## 架构设计

```
... → Writer → Reviewer ──┐
                  ▲        │
                  │    score >= 7?
                  │        │
              Reviser  ◄── No
                           │
                          Yes → Done
```

核心：LangGraph 的条件边（conditional edges）实现"审核-修改"循环。

## 关键设计决策

### 1. 审核维度设计
参考学术同行评审（peer review）设计了 5 个维度：
- **Completeness**: 是否覆盖了研究计划的所有方面
- **Accuracy**: 引用的论文信息是否正确
- **Methodology Coverage**: 方法论对比是否充分
- **Structure**: 报告结构是否清晰、逻辑连贯
- **Citations**: 引用格式是否规范，是否有遗漏

### 2. 质量阈值 vs 固定轮数
采用混合策略：
- 质量阈值: overall_score >= 7 则接受
- 最大轮数: 默认 3 轮，防止无限循环
先到达哪个条件就停止。

### 3. Reviser 的补充检索
如果 Reviewer 发现缺失的主题（missing_topics），Reviser 会先搜索
补充论文，再结合反馈修改报告。这避免了"无米之炊"的问题。

### 4. 反思机制参考
受 Reflexion 论文 (Shinn et al., 2023) 启发：
- Agent 执行 → 评估结果 → 生成反馈 → 改进执行
与传统 ReAct 的区别：ReAct 是 step-level 反思，
我们的 Reviewer 是 report-level 反思。

## 发现的问题

### 1. Token 消耗激增
每轮审核需要 Reviewer（读完整报告） + Reviser（读报告+反馈+写新报告），
3 轮审核比 V0.3 多消耗 ~3x tokens。

### 2. 评分不稳定
同一份报告多次审核可能得到不同分数。
缓解方案：降低 Reviewer 的 temperature 到 0.2。

### 3. 修改可能引入新问题
Reviser 修改某部分时可能破坏原有正确内容。
缓解方案：prompt 中强调"不要删除已有的正确内容"。

## 量化指标（对比 V0.3）
- 首轮 → 终稿的质量提升: 通常 +1-2 分（10 分制）
- 论文命中率: +10-15%（补充检索的贡献）
- API 成本: ~$0.25-0.40（视审核轮数）
- 平均审核轮数: 1.5-2 轮

## 改进方向 → V0.5
并行化、模型路由、成本优化。
