"""Configuration for paper reading bot."""
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Config:
    """Bot configuration."""

    # API endpoints
    hf_api_url: str = "https://huggingface.co/api/daily_papers"
    arxiv_api_url: str = "https://export.arxiv.org/api/query"

    # arXiv categories to search
    arxiv_categories: list[str] = field(default_factory=lambda: [
        "cs.AI",   # Artificial Intelligence
        "cs.CL",   # Computation and Language (NLP/LLM)
        "cs.LG",   # Machine Learning
        "cs.MA",   # Multi-Agent Systems
    ])

    # Keywords for filtering agent-related papers
    agent_keywords: list[str] = field(default_factory=lambda: [
        "agent",
        "agents",
        "agentic",
        "multi-agent",
        "autonomous",
        "tool use",
        "tool-use",
        "planning",
        "reasoning",
        "llm",
        "large language model",
    ])

    # Output settings
    output_dir: Path = field(default_factory=lambda: Path("output"))
    max_papers: int = 10  # Max papers to process per run

    # Fetcher settings
    hf_limit: int = 50
    arxiv_max_results: int = 100


# Default config instance
default_config = Config()
