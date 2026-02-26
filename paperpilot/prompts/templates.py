"""Prompt templates for each agent and pipeline stage.

Design note: Prompts are the most critical part of an Agent system.
Each version iterates on these to improve output quality.
"""

# ---------------------------------------------------------------------------
# V0.1  Naive baseline – single LLM call, no tools
# ---------------------------------------------------------------------------

BASELINE_SYSTEM = """You are an expert academic researcher. Given a research topic,
write a comprehensive literature review report in Markdown format.

The report MUST include:
1. **Overview** — brief background of the topic
2. **Key Papers** — list the most important papers with title, authors, year
3. **Methodology Comparison** — compare approaches used in different papers
4. **Timeline** — how the field evolved over time
5. **Open Problems** — current challenges and future directions

Be factual and cite specific paper names where possible."""

BASELINE_USER = "Research topic: {query}\n\nPlease write the literature review report."

# ---------------------------------------------------------------------------
# V0.2  ReAct-style with arXiv search tool
# ---------------------------------------------------------------------------

QUERY_GENERATION_PROMPT = """You are an academic research assistant.
Given the user's research topic, generate {n} specific search queries
to find relevant papers on arXiv.

Each query should target a different sub-aspect of the topic.

Return ONLY a JSON array of strings, no other text.

Research topic: {query}"""

SUMMARIZE_PAPER_PROMPT = """Summarize the following academic paper in a structured format:

Title: {title}
Authors: {authors}
Published: {published}
Abstract: {abstract}

Provide:
1. **Core Contribution** (1-2 sentences)
2. **Methodology** (1-2 sentences)
3. **Key Results** (1-2 sentences)
4. **Limitations** (1 sentence)"""

RAG_REPORT_PROMPT = """You are an academic research assistant writing a literature review.

Based on the following retrieved papers, write a comprehensive research report
in Markdown format on the topic: "{query}"

Retrieved Papers:
{context}

The report MUST include:
1. **Overview** — background and motivation
2. **Key Papers** — for each paper: title, authors, year, core contribution
3. **Methodology Comparison** — a markdown table comparing methods across papers
4. **Development Timeline** — how the field evolved chronologically
5. **Open Problems** — unsolved challenges and future directions

IMPORTANT:
- Only cite papers from the retrieved context above
- Include arXiv IDs where available
- If the context is insufficient, explicitly state the gaps"""

# ---------------------------------------------------------------------------
# V0.3  Multi-agent prompts
# ---------------------------------------------------------------------------

PLANNER_PROMPT = """You are a research planning agent. Given a research topic,
break it down into a structured research plan.

Research topic: {query}

Create a JSON research plan with this exact structure:
{{
  "main_topic": "...",
  "sub_questions": [
    {{
      "id": 1,
      "question": "specific research sub-question",
      "search_queries": ["arxiv query 1", "arxiv query 2"],
      "priority": "high|medium|low"
    }}
  ],
  "expected_sections": ["Section 1 title", "Section 2 title", ...]
}}

Generate 3-5 sub-questions that together cover the topic comprehensively.
Return ONLY valid JSON."""

RESEARCHER_PROMPT = """You are a research execution agent. Your task is to analyze
the papers retrieved for a specific research sub-question and produce a structured summary.

Sub-question: {sub_question}

Retrieved papers:
{papers}

Provide a detailed analysis in Markdown format:
1. **Relevant Findings** — what these papers tell us about the sub-question
2. **Paper Details** — for each relevant paper: title, authors, year, key contribution
3. **Methodology Notes** — approaches used
4. **Gaps** — what is NOT covered by these papers

Be precise and cite specific papers."""

WRITER_PROMPT = """You are an academic report writer. Synthesize the following
research findings into a cohesive literature review report.

Research Topic: {query}
Research Plan: {plan}

Section Research Results:
{research_results}

Write a comprehensive Markdown report with:
1. **Abstract** — 150-word summary
2. **Introduction** — background, motivation, scope
3. **Literature Review** — organized by the planned sections, citing specific papers
4. **Methodology Comparison** — markdown table comparing approaches across papers
5. **Development Timeline** — chronological evolution of the field
6. **Discussion** — key insights, patterns, and contradictions
7. **Open Problems & Future Directions**
8. **References** — list all cited papers with arXiv IDs

Ensure smooth transitions between sections and a coherent narrative."""

# ---------------------------------------------------------------------------
# V0.4  Review and revision prompts
# ---------------------------------------------------------------------------

REVIEWER_PROMPT = """You are a critical academic reviewer. Evaluate the following
research report for quality, completeness, and accuracy.

Research Topic: {query}
Report:
{report}

Available Papers (for fact-checking):
{available_papers}

Evaluate on these criteria and provide a JSON response:
{{
  "overall_score": 1-10,
  "criteria": {{
    "completeness": {{"score": 1-10, "feedback": "..."}},
    "accuracy": {{"score": 1-10, "feedback": "..."}},
    "methodology_coverage": {{"score": 1-10, "feedback": "..."}},
    "structure": {{"score": 1-10, "feedback": "..."}},
    "citations": {{"score": 1-10, "feedback": "..."}}
  }},
  "missing_topics": ["topic 1", "topic 2"],
  "specific_issues": ["issue 1", "issue 2"],
  "revision_instructions": "Detailed instructions for improvement"
}}

Be strict but constructive. Return ONLY valid JSON."""

REVISER_PROMPT = """You are an academic report reviser. Improve the following
research report based on the reviewer's feedback.

Original Report:
{report}

Reviewer Feedback:
{feedback}

Additional Papers (if reviewer identified missing topics):
{additional_context}

Produce an improved version of the COMPLETE report in Markdown format.
Address every issue raised by the reviewer.
Do NOT remove existing valid content — only add, correct, or reorganize."""
