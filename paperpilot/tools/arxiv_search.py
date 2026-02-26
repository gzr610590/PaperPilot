"""arXiv paper search and retrieval tool.

Wraps the arxiv Python package into a clean interface that agents can call.
Returns structured paper metadata instead of raw API responses.
"""

import arxiv
from dataclasses import dataclass, asdict


@dataclass
class PaperResult:
    title: str
    authors: list[str]
    abstract: str
    published: str
    arxiv_id: str
    pdf_url: str
    categories: list[str]

    def to_context_string(self) -> str:
        authors_str = ", ".join(self.authors[:5])
        if len(self.authors) > 5:
            authors_str += " et al."
        return (
            f"**{self.title}**\n"
            f"Authors: {authors_str}\n"
            f"Published: {self.published}\n"
            f"arXiv ID: {self.arxiv_id}\n"
            f"Categories: {', '.join(self.categories)}\n"
            f"Abstract: {self.abstract}\n"
        )

    def to_dict(self) -> dict:
        return asdict(self)


def search_arxiv(query: str, max_results: int = 10) -> list[PaperResult]:
    """Search arXiv for papers matching the query.

    Args:
        query: Search query string (supports arXiv search syntax).
        max_results: Maximum number of results to return.

    Returns:
        List of PaperResult objects with structured metadata.
    """
    client = arxiv.Client()
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance,
    )

    results = []
    for paper in client.results(search):
        results.append(PaperResult(
            title=paper.title,
            authors=[a.name for a in paper.authors],
            abstract=paper.summary.replace("\n", " "),
            published=paper.published.strftime("%Y-%m-%d"),
            arxiv_id=paper.entry_id.split("/")[-1],
            pdf_url=paper.pdf_url,
            categories=paper.categories,
        ))
    return results


def search_multiple_queries(queries: list[str], max_per_query: int = 5) -> list[PaperResult]:
    """Search arXiv with multiple queries and deduplicate results by arXiv ID."""
    seen_ids: set[str] = set()
    all_results: list[PaperResult] = []

    for q in queries:
        papers = search_arxiv(q, max_results=max_per_query)
        for p in papers:
            if p.arxiv_id not in seen_ids:
                seen_ids.add(p.arxiv_id)
                all_results.append(p)
    return all_results
