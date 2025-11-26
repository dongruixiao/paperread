"""Fetch papers from arXiv API."""
import httpx
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from typing import Optional

from ..models import Paper
from ..config import default_config


ARXIV_NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
}


async def fetch_arxiv_papers(
    target_date: Optional[date] = None,
    categories: Optional[list[str]] = None,
    max_results: int = 100,
) -> list[Paper]:
    """
    Fetch papers from arXiv API.

    Args:
        target_date: Date to fetch papers for. Defaults to today.
        categories: List of arXiv categories. Defaults to config categories.
        max_results: Maximum number of results to fetch.

    Returns:
        List of Paper objects from arXiv.
    """
    if target_date is None:
        target_date = date.today()

    if categories is None:
        categories = default_config.arxiv_categories

    # Build date range for query (arXiv uses YYYYMMDDHHMM format)
    date_start = target_date.strftime("%Y%m%d") + "0000"
    date_end = target_date.strftime("%Y%m%d") + "2359"

    # Build category query: cat:cs.AI OR cat:cs.CL OR ...
    cat_query = " OR ".join(f"cat:{cat}" for cat in categories)

    # Full query with date range
    # Note: arXiv submittedDate query can be unreliable for very recent papers
    # So we also fetch recent papers and filter by date
    search_query = f"({cat_query})"

    params = {
        "search_query": search_query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.get(default_config.arxiv_api_url, params=params)
        response.raise_for_status()

    # Parse XML response
    root = ET.fromstring(response.text)
    papers = []

    for entry in root.findall("atom:entry", ARXIV_NS):
        # Extract arXiv ID from the id URL
        id_url = entry.find("atom:id", ARXIV_NS)
        if id_url is None:
            continue

        arxiv_id = id_url.text.split("/abs/")[-1]

        # Extract other fields
        title_elem = entry.find("atom:title", ARXIV_NS)
        title = title_elem.text.strip().replace("\n", " ") if title_elem is not None else ""

        summary_elem = entry.find("atom:summary", ARXIV_NS)
        abstract = summary_elem.text.strip() if summary_elem is not None else ""

        # Authors
        authors = []
        for author in entry.findall("atom:author", ARXIV_NS):
            name_elem = author.find("atom:name", ARXIV_NS)
            if name_elem is not None:
                authors.append(name_elem.text)

        # Categories
        categories_found = []
        for cat in entry.findall("arxiv:primary_category", ARXIV_NS):
            categories_found.append(cat.get("term", ""))
        for cat in entry.findall("atom:category", ARXIV_NS):
            term = cat.get("term", "")
            if term and term not in categories_found:
                categories_found.append(term)

        # Published date
        published_elem = entry.find("atom:published", ARXIV_NS)
        published_date = None
        if published_elem is not None:
            try:
                published_date = datetime.fromisoformat(
                    published_elem.text.replace("Z", "+00:00")
                )
            except ValueError:
                pass

        # PDF link
        pdf_url = None
        for link in entry.findall("atom:link", ARXIV_NS):
            if link.get("title") == "pdf":
                pdf_url = link.get("href")
                break

        paper = Paper(
            arxiv_id=arxiv_id,
            title=title,
            abstract=abstract,
            authors=authors,
            categories=categories_found,
            published_date=published_date,
            pdf_url=pdf_url,
            source="arxiv",
        )
        papers.append(paper)

    return papers


def sync_fetch_arxiv_papers(
    target_date: Optional[date] = None,
    categories: Optional[list[str]] = None,
    max_results: int = 100,
) -> list[Paper]:
    """Synchronous wrapper for fetch_arxiv_papers."""
    import asyncio
    return asyncio.run(fetch_arxiv_papers(target_date, categories, max_results))
