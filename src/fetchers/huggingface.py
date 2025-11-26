"""Fetch papers from HuggingFace Daily Papers API."""
import httpx
from datetime import date
from typing import Optional

from ..models import Paper
from ..config import default_config


async def fetch_hf_papers(
    target_date: Optional[date] = None,
    limit: int = 50,
) -> list[Paper]:
    """
    Fetch papers from HuggingFace Daily Papers.

    Args:
        target_date: Date to fetch papers for. Defaults to today.
        limit: Maximum number of papers to fetch.

    Returns:
        List of Paper objects from HuggingFace.
    """
    if target_date is None:
        target_date = date.today()

    params = {
        "date": target_date.isoformat(),
        "limit": limit,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(default_config.hf_api_url, params=params)
        response.raise_for_status()
        data = response.json()

    papers = []
    for item in data:
        # Extract paper info from HF response
        paper_data = item.get("paper", {})
        arxiv_id = paper_data.get("id", "")

        if not arxiv_id:
            continue

        paper = Paper(
            arxiv_id=arxiv_id,
            title=paper_data.get("title", ""),
            abstract=paper_data.get("summary", ""),
            authors=[a.get("name", "") for a in paper_data.get("authors", [])],
            hf_upvotes=item.get("paper", {}).get("upvotes", 0),
            hf_submitter=item.get("submittedBy", {}).get("name"),
            source="huggingface",
        )
        papers.append(paper)

    return papers


def sync_fetch_hf_papers(
    target_date: Optional[date] = None,
    limit: int = 50,
) -> list[Paper]:
    """Synchronous wrapper for fetch_hf_papers."""
    import asyncio
    return asyncio.run(fetch_hf_papers(target_date, limit))
