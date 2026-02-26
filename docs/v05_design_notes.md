# V0.5 设计笔记 — 工程优化

## 设计目标
在不损失质量的前提下，优化成本和速度，使系统更接近生产可用。

## 优化策略

### 1. 并行研究（Parallel Research）
**问题**: V0.3/V0.4 中 Researcher 串行处理 N 个子问题，耗时 = N × 单次耗时。
**方案**: 使用 `asyncio.gather` 并行执行所有子问题的搜索和分析。
**效果**: 耗时从 N × T 降为 max(T_1, T_2, ..., T_N) ≈ 1 × T。

为什么用 asyncio 而不是多线程？
- arXiv API 和 OpenAI API 都是 I/O 密集型，async 天然适合
- 无 GIL 问题，无线程安全问题
- 和 LangGraph 的 async 执行模型一致

### 2. 模型路由（Model Routing）
**问题**: 所有 Agent 都用 GPT-4o 太贵，但都用 GPT-4o-mini 质量不够。
**方案**: 按任务复杂度分配模型：
- Planner（查询分解）: gpt-4o-mini — 结构化输出，不需要深度推理
- Researcher（论文分析）: gpt-4o-mini — 摘要提取，相对简单
- Writer（报告撰写）: gpt-4o — 需要综合推理和优质写作
- Reviewer（质量评估）: gpt-4o — 需要判断力
- Reviser（报告修改）: gpt-4o — 需要理解反馈并精确修改

**效果**: 成本降低约 40-50%，质量损失可忽略。

### 3. 成本追踪（Cost Tracking）
每次 API 调用都记录 model、tokens、cost、stage。
提供按 stage 的成本分解，便于识别优化空间。

### 4. Streamlit UI
提供可视化界面：
- 选择 pipeline 版本
- 实时显示研究进度
- 展示最终报告 + 成本摘要
- 一键保存报告

## 数据流总览

```
User Query
    │
    ├── Planner (gpt-4o-mini)
    │   └── Research Plan (JSON)
    │
    ├── Researcher ×N (gpt-4o-mini, parallel)
    │   ├── arXiv Search ×N
    │   └── Paper Analysis ×N
    │
    ├── Writer (gpt-4o)
    │   └── Draft Report
    │
    └── Review Loop (max 3 rounds)
        ├── Reviewer (gpt-4o) → feedback
        └── Reviser (gpt-4o) → improved report
                └── (+ arXiv补充检索)
```

## 性能对比（预估）

| 指标 | V0.1 | V0.2 | V0.3 | V0.4 | V0.5 |
|------|------|------|------|------|------|
| 论文命中率 | ~40% | ~75% | ~80% | ~90% | ~90% |
| 报告字数 | ~1000 | ~1300 | ~1800 | ~2200 | ~2200 |
| 有方法论表 | 不稳定 | 有 | 有 | 有 | 有 |
| 有时间线 | 不稳定 | 有 | 有 | 有 | 有 |
| API 成本 | $0.01 | $0.04 | $0.12 | $0.30 | $0.18 |
| 总耗时 | ~5s | ~15s | ~45s | ~90s | ~50s |

## 未来可能的改进（面试 "如果继续优化" 的回答素材）
1. **Streaming**: Writer 和 Reviser 支持流式输出，提升用户体验
2. **缓存**: 相似查询复用已有检索结果，减少 API 调用
3. **Embedding + 向量检索**: 对已检索论文建向量索引，支持语义搜索
4. **Semantic Scholar API**: 补充 arXiv，获取引用关系图谱
5. **Human-in-the-loop**: 在 Planner 后让用户确认/调整研究计划
