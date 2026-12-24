"""Run with python tests/test_preview_titles.py. No network calls."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from preview_titles import preview  # noqa: E402


def test_deduplicate_before_filtering():
    jobs = [
        {"job_id": 1, "company": "Acme", "title": "Director"},
        {"job_id": 2, "company": "ACME", "title": "director"},
        {"job_id": 3, "company": "Acme", "title": "Director of Nursing"},
    ]
    config = {"skip_title_keywords": ["director"], "keep_title_keywords": ["nursing"]}
    assert preview(jobs, config) == (2, 1, {"director": 1})
    assert preview(jobs, {}) == (2, 2, {})


if __name__ == "__main__":
    test_deduplicate_before_filtering()
