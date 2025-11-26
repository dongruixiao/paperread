#!/usr/bin/env python3
"""
Paper Reading Bot - Main Entry Point

This script fetches today's agent-related papers from HuggingFace and arXiv,
and generates a daily report.

Usage:
    python main.py                    # Fetch today's papers
    python main.py --date 2025-11-24  # Fetch papers for specific date
    python main.py --max-papers 5     # Limit number of papers
    python main.py --notify-lark      # Send to Lark group
"""
import argparse
import asyncio
import os
from datetime import date, datetime
from pathlib import Path

from src.fetchers.merger import fetch_and_merge_papers
from src.generators.markdown import generate_daily_report, generate_paper_prompt_for_agent
from src.notifiers.lark import send_to_lark
from src.config import default_config


def load_env():
    """Load environment variables from .env file."""
    env_file = Path(__file__).parent / ".env"
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ.setdefault(key.strip(), value.strip())


async def main(
    target_date: date | None = None,
    max_papers: int = 10,
    output_dir: Path | None = None,
    generate_prompts: bool = False,
    notify_lark: bool = False,
) -> dict:
    """
    Main pipeline for fetching and processing papers.

    Args:
        target_date: Date to fetch papers for.
        max_papers: Maximum number of papers to process.
        output_dir: Directory for output files.
        generate_prompts: If True, also output analysis prompts for each paper.
        notify_lark: If True, send report to Lark group.

    Returns:
        Dict with results including papers and report path.
    """
    if target_date is None:
        target_date = date.today()

    if output_dir is None:
        output_dir = default_config.output_dir

    print(f"Fetching papers for {target_date.isoformat()}...")

    # Fetch and merge papers
    papers = await fetch_and_merge_papers(
        target_date=target_date,
        max_papers=max_papers,
    )

    print(f"Found {len(papers)} agent-related papers")

    if not papers:
        print("No papers found for the specified criteria.")
        return {"papers": [], "report_path": None}

    # Print quick summary
    print("\nTop papers:")
    for i, paper in enumerate(papers[:5], 1):
        upvotes = f"({paper.hf_upvotes} upvotes)" if paper.hf_upvotes > 0 else ""
        print(f"  {i}. {paper.title[:70]}... {upvotes}")

    # Generate report (without analysis for now - that's done by Claude)
    report_path = generate_daily_report(
        papers=papers,
        target_date=target_date,
        output_dir=output_dir,
    )

    print(f"\nReport saved to: {report_path}")

    # Optionally generate prompts for subagent analysis
    prompts = {}
    if generate_prompts:
        prompts_dir = Path(output_dir) / "prompts"
        prompts_dir.mkdir(parents=True, exist_ok=True)

        for paper in papers:
            prompt = generate_paper_prompt_for_agent(paper)
            prompts[paper.arxiv_id] = prompt

            # Save prompt to file
            prompt_file = prompts_dir / f"{paper.arxiv_id.replace('/', '_')}_prompt.md"
            with open(prompt_file, "w", encoding="utf-8") as f:
                f.write(prompt)

        print(f"Analysis prompts saved to: {prompts_dir}")

    # Send to Lark if requested
    lark_sent = False
    if notify_lark:
        webhook_url = os.environ.get("LARK_WEBHOOK_URL")
        if webhook_url:
            print("\nSending to Lark...")
            lark_sent = await send_to_lark(
                webhook_url=webhook_url,
                papers=papers,
                target_date=target_date,
                use_card=True,
            )
            if lark_sent:
                print("✅ Successfully sent to Lark!")
            else:
                print("❌ Failed to send to Lark")
        else:
            print("⚠️  LARK_WEBHOOK_URL not set in .env file")

    return {
        "papers": papers,
        "report_path": report_path,
        "prompts": prompts,
        "lark_sent": lark_sent,
    }


def cli():
    """Command line interface."""
    parser = argparse.ArgumentParser(
        description="Paper Reading Bot - Fetch and analyze agent-related papers"
    )
    parser.add_argument(
        "--date",
        type=str,
        help="Date to fetch papers for (YYYY-MM-DD). Defaults to today.",
    )
    parser.add_argument(
        "--max-papers",
        type=int,
        default=10,
        help="Maximum number of papers to process (default: 10)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="output",
        help="Output directory for reports (default: output)",
    )
    parser.add_argument(
        "--generate-prompts",
        action="store_true",
        help="Generate analysis prompts for each paper",
    )
    parser.add_argument(
        "--notify-lark",
        action="store_true",
        help="Send report to Lark group via webhook",
    )

    args = parser.parse_args()

    # Load environment variables
    load_env()

    # Parse date if provided
    target_date = None
    if args.date:
        target_date = datetime.strptime(args.date, "%Y-%m-%d").date()

    # Run main pipeline
    result = asyncio.run(main(
        target_date=target_date,
        max_papers=args.max_papers,
        output_dir=Path(args.output_dir),
        generate_prompts=args.generate_prompts,
        notify_lark=args.notify_lark,
    ))

    return result


if __name__ == "__main__":
    cli()
