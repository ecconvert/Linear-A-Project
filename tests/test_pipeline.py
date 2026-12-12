"""End-to-end pipeline reproduction and repository deliverables verification tests."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_fetch_corpus_validate_only_succeeds() -> None:
    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "fetch_corpus.py"), "--validate-only"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"fetch_corpus.py failed:\n{proc.stdout}\n{proc.stderr}"


def test_run_analysis_reproduces_committed_results(tmp_path: Path) -> None:
    out_json = tmp_path / "metrics.json"
    out_report = tmp_path / "analysis_report.md"

    proc = subprocess.run(
        [
            sys.executable,
            str(REPO_ROOT / "scripts" / "run_analysis.py"),
            "--permutations",
            "200",
            "--seed",
            "42",
            "--output-json",
            str(out_json),
            "--output-report",
            str(out_report),
        ],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"run_analysis.py failed:\n{proc.stdout}\n{proc.stderr}"
    assert out_json.exists() and out_report.exists()

    committed_json = REPO_ROOT / "results" / "metrics.json"
    committed_report = REPO_ROOT / "results" / "analysis_report.md"
    assert committed_json.exists() and committed_report.exists()

    # Exact deterministic reproduction
    assert json.loads(out_json.read_text(encoding="utf-8")) == json.loads(
        committed_json.read_text(encoding="utf-8")
    )
    assert out_report.read_text(encoding="utf-8") == committed_report.read_text(encoding="utf-8")


def test_literature_deliverables_and_arxiv_urls() -> None:
    license_path = REPO_ROOT / ".licenses" / "literature_search_arxiv_LICENSE.txt"
    refs_path = REPO_ROOT / "docs" / "references.json"
    review_path = REPO_ROOT / "docs" / "literature_review.md"

    assert license_path.exists()
    license_text = license_path.read_text(encoding="utf-8")
    assert "https://info.arxiv.org/help/api/index.html" in license_text

    assert refs_path.exists()
    refs = json.loads(refs_path.read_text(encoding="utf-8"))
    assert refs["count"] == len(refs["papers"])
    assert len(refs["papers"]) >= 10

    assert review_path.exists()
    review_text = review_path.read_text(encoding="utf-8")

    required_fields = {"id", "title", "authors", "published", "url", "pdf_url", "theme", "summary", "relevance"}
    for paper in refs["papers"]:
        assert required_fields.issubset(paper.keys()), f"Missing fields in {paper.get('id')}"
        assert re.fullmatch(r"https://arxiv\.org/abs/\d{4}\.\d{4,5}v\d+", paper["url"]), (
            f"Unexpected arXiv URL format: {paper['url']}"
        )
        assert paper["url"] in review_text, (
            f"arXiv URL {paper['url']} from references.json missing from docs/literature_review.md"
        )
