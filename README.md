# PaperPilot

基于多 Agent 架构的学术论文智能调研系统。

给定一个研究主题，PaperPilot 自动检索 arXiv 论文、分析关键信息、对比方法论，并生成结构化的文献综述报告。

## 架构演进

本项目通过 5 个版本的迭代，展示了从朴素 baseline 到生产级多 Agent 系统的演进过程：

```
V0.1  单次 LLM 调用（无工具）
  │   问题: 幻觉严重、信息过时
  ▼
V0.2  RAG + arXiv 检索
  │   问题: 单次检索不够、单 Agent 职责过重
  ▼
V0.3  多 Agent（Planner → Researcher → Writer）
  │   问题: 无反馈机制、串行瓶颈
  ▼
V0.4  审核迭代（+ Reviewer ↔ Reviser 循环）
  │   问题: Token 消耗高、延迟大
  ▼
V0.5  工程优化（并行研究 + 模型路由 + 成本追踪 + UI）
```

## V0.5 架构图

```
User Query
    │
    ├── PlannerAgent (gpt-4o-mini)
    │   └── 分解为子问题 + 搜索策略
    │
    ├── ResearcherAgent ×N (gpt-4o-mini, 并行)
    │   ├── arXiv 检索
    │   └── 论文分析
    │
    ├── WriterAgent (gpt-4o)
    │   └── 综合生成报告
    │
    └── ReviewerAgent ↔ ReviserAgent (gpt-4o, 最多 3 轮)
        ├── 质量评估 (5 维度打分)
        └── 基于反馈修改 + 补充检索
```

## 快速开始

```bash
# 1. 克隆项目
git clone <repo-url>
cd PaperPilot

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置 API Key
cp .env.example .env
# 编辑 .env 填入你的 OPENAI_API_KEY

# 4. 运行
python main.py "Recent advances in LLM reasoning" --version v05
```

## 使用方式

### CLI

```bash
# V0.1 - Baseline (无工具)
python main.py "your topic" -v v01

# V0.2 - RAG + arXiv
python main.py "your topic" -v v02

# V0.3 - 多 Agent
python main.py "your topic" -v v03

# V0.4 - 审核迭代
python main.py "your topic" -v v04

# V0.5 - 完整优化版
python main.py "your topic" -v v05
```

### Web UI (Streamlit)

```bash
streamlit run app.py
```

### 评估

```bash
# 对比 V0.1 和 V0.5
python -m evaluation.evaluate --versions v01 v05

# 完整评估
python -m evaluation.evaluate --versions v01 v02 v03 v04 v05
```

## 项目结构

```
PaperPilot/
├── main.py                         # CLI 入口
├── app.py                          # Streamlit Web UI
├── paperpilot/
│   ├── config.py                   # 配置管理
│   ├── orchestrator.py             # LangGraph 工作流编排
│   ├── v01_baseline.py             # V0.1 朴素 baseline
│   ├── v02_rag.py                  # V0.2 RAG + 检索
│   ├── v03_multi_agent.py          # V0.3 多 Agent
│   ├── v04_review.py               # V0.4 审核迭代
│   ├── v05_optimized.py            # V0.5 优化版
│   ├── agents/
│   │   ├── planner.py              # 研究计划 Agent
│   │   ├── researcher.py           # 论文检索分析 Agent
│   │   ├── writer.py               # 报告撰写 Agent
│   │   ├── reviewer.py             # 质量审核 Agent
│   │   └── reviser.py              # 报告修改 Agent
│   ├── tools/
│   │   └── arxiv_search.py         # arXiv 搜索工具
│   ├── prompts/
│   │   └── templates.py            # 所有 Prompt 模板
│   └── utils/
│       ├── cost_tracker.py         # API 成本追踪
│       └── output.py               # 输出格式化
├── docs/                           # 每个版本的设计笔记
│   ├── v01_design_notes.md
│   ├── v02_design_notes.md
│   ├── v03_design_notes.md
│   ├── v04_design_notes.md
│   └── v05_design_notes.md
└── evaluation/                     # 评估框架
    ├── test_queries.json
    └── evaluate.py
```

## 技术栈

- **LLM**: OpenAI API (GPT-4o / GPT-4o-mini)
- **Agent 编排**: LangGraph
- **论文检索**: arXiv API
- **Web UI**: Streamlit
- **成本追踪**: 自研 CostTracker

## 设计文档

每个版本的详细设计决策、发现的问题和改进思路，参见 `docs/` 目录。

## License

MIT
