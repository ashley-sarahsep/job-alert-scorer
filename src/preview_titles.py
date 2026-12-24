"""Try the title filter on public jobs without loading a candidate profile."""
import argparse
from collections import Counter
from pathlib import Path

import requests
import yaml

from deduplication import dedupe_jobs
from title_filter import matched_skip


def sample_titles():
    params = {"limit": 100}
    seen = set()
    snapshot = None
    while True:
        response = requests.get("https://api.thejobsapi.com/v1/demo/jobs", params=params, timeout=15)
        response.raise_for_status()
        page = response.json()
        sample = page["sample"]
        if snapshot is not None and snapshot != sample["refreshed_at"]:
            raise ValueError("The sample changed. Please try again.")
        snapshot = sample["refreshed_at"]
        before = len(seen)
        for job in page["jobs"]:
            if job["id"] not in seen:
                seen.add(job["id"])
                yield {"job_id": job["id"], "title": job["title"], "company": job["organization"]}
        if len(seen) == sample["size"]:
            return
        if not page["next_cursor"] or len(seen) == before:
            raise ValueError("Incomplete sample. Please try again.")
        params["cursor"] = page["next_cursor"]


def preview(jobs, config):
    unique = dedupe_jobs(jobs)
    skip = config.get("skip_title_keywords") or []
    keep = config.get("keep_title_keywords") or []
    reasons = Counter(matched_skip(job, skip, keep) for job in unique)
    return len(unique), reasons.pop(None, 0), reasons


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path,
                        default=Path(__file__).resolve().parents[1] / "config/config.example.yaml")
    args = parser.parse_args()
    config = yaml.safe_load(args.config.read_text(encoding="utf-8"))
    jobs = list(sample_titles())
    unique, kept, reasons = preview(jobs, config)
    print(f"{len(jobs)} postings, {unique} after deduplication, {kept} would go to scoring")
    for reason, count in reasons.most_common():
        print(f"{count:4} skipped for {reason!r}")
