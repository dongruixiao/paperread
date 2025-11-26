"""Data models for paper reading bot."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Paper:
    """Represents a paper from arXiv or HuggingFace."""

    arxiv_id: str
    title: str
    abstract: str
    authors: list[str]
    categories: list[str] = field(default_factory=list)
    published_date: Optional[datetime] = None
    pdf_url: Optional[str] = None

    # HuggingFace specific
    hf_upvotes: int = 0
    hf_submitter: Optional[str] = None

    # Source tracking
    source: str = "arxiv"  # "arxiv" or "huggingface" or "both"

    @property
    def arxiv_url(self) -> str:
        return f"https://arxiv.org/abs/{self.arxiv_id}"

    @property
    def arxiv_pdf_url(self) -> str:
        return f"https://arxiv.org/pdf/{self.arxiv_id}.pdf"


@dataclass
class PaperAnalysis:
    """Structured analysis of a paper."""

    paper: Paper

    # Core analysis
    tldr: str = ""
    problem_and_motivation: str = ""
    key_innovations: list[str] = field(default_factory=list)
    methodology: str = ""
    experiments_and_results: str = ""
    limitations: str = ""
    future_directions: str = ""

    # Metadata
    tags: list[str] = field(default_factory=list)  # e.g., ["planning", "tool-use", "multi-agent"]
    difficulty_level: str = ""  # "introductory", "intermediate", "advanced"
    related_papers: list[str] = field(default_factory=list)

    # Code/implementation
    github_urls: list[str] = field(default_factory=list)
    has_code: bool = False
