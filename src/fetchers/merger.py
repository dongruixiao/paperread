"""Merge and filter papers from multiple sources."""
import re
from typing import Optional

from ..models import Paper
from ..config import default_config


def merge_and_filter_papers(
    hf_papers: list[Paper],
    arxiv_papers: list[Paper],
    keywords: Optional[list[str]] = None,
    max_papers: int = 10,
) -> list[Paper]:
    """
    Merge papers from HuggingFace and arXiv, filter by keywords, and rank.

    Strategy:
    1. Merge by arXiv ID (prefer HF data for duplicates as it has upvotes)
    2. Filter by agent-related keywords
    3. Sort by: HF upvotes (desc) > source (HF first) > date

    Args:
        hf_papers: Papers from HuggingFace.
        arxiv_papers: Papers from arXiv.
        keywords: Keywords to filter by. Defaults to config keywords.
        max_papers: Maximum papers to return.

    Returns:
        Merged, filtered, and ranked list of papers.
    """
    if keywords is None:
        keywords = default_config.agent_keywords

    # Build lookup by arXiv ID
    papers_by_id: dict[str, Paper] = {}

    # Add arXiv papers first
    for paper in arxiv_papers:
        papers_by_id[paper.arxiv_id] = paper

    # Merge HF papers (overwrite or merge data)
    for hf_paper in hf_papers:
        if hf_paper.arxiv_id in papers_by_id:
            # Merge: keep arXiv metadata, add HF upvotes
            existing = papers_by_id[hf_paper.arxiv_id]
            existing.hf_upvotes = hf_paper.hf_upvotes
            existing.hf_submitter = hf_paper.hf_submitter
            existing.source = "both"
        else:
            papers_by_id[hf_paper.arxiv_id] = hf_paper

    # Filter by keywords
    filtered_papers = []
    keyword_pattern = re.compile(
        "|".join(re.escape(kw) for kw in keywords),
        re.IGNORECASE
    )

    for paper in papers_by_id.values():
        # Check title and abstract for keywords
        text = f"{paper.title} {paper.abstract}"
        if keyword_pattern.search(text):
            filtered_papers.append(paper)

    # Sort: HF upvotes desc, then source priority, then by ID (newer first)
    def sort_key(p: Paper) -> tuple:
        source_priority = 0 if p.source in ("huggingface", "both") else 1
        return (-p.hf_upvotes, source_priority, p.arxiv_id)

    filtered_papers.sort(key=sort_key, reverse=False)

    return filtered_papers[:max_papers]


async def fetch_and_merge_papers(
    target_date=None,
    keywords: Optional[list[str]] = None,
    max_papers: int = 10,
) -> list[Paper]:
    """
    Fetch from both sources and merge.

    This is the main entry point for fetching papers.
    """
    import asyncio
    from .huggingface import fetch_hf_papers
    from .arxiv import fetch_arxiv_papers

    # Fetch from both sources in parallel
    hf_papers, arxiv_papers = await asyncio.gather(
        fetch_hf_papers(target_date),
        fetch_arxiv_papers(target_date),
    )

    return merge_and_filter_papers(
        hf_papers,
        arxiv_papers,
        keywords=keywords,
        max_papers=max_papers,
    )
