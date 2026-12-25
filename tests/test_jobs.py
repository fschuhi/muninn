"""Tests for loading jobs from jobs.toml."""

from pathlib import Path

import pytest

from muninn.jobs import Job, JobError, load_job

VALID_JOB = """
[jobs.example]
url = "http://example.com"
recorder = "playwright"
duration_seconds = 5
viewport_width = 800
viewport_height = 600
"""


def write_jobs_file(folder: Path, content: str) -> Path:
    """Write a small jobs.toml for one test and return its path."""
    jobs_path = folder / "jobs.toml"
    jobs_path.write_text(content, encoding="utf-8")
    return jobs_path


def test_valid_job_loads(tmp_path: Path) -> None:
    jobs_path = write_jobs_file(tmp_path, VALID_JOB)

    assert load_job("example", jobs_path) == Job(
        name="example",
        url="http://example.com",
        recorder="playwright",
        duration_seconds=5,
        viewport_width=800,
        viewport_height=600,
    )


def test_missing_jobs_file(tmp_path: Path) -> None:
    with pytest.raises(JobError, match="not found"):
        load_job("example", tmp_path / "jobs.toml")


def test_unknown_job_lists_known_jobs(tmp_path: Path) -> None:
    jobs_path = write_jobs_file(tmp_path, VALID_JOB)

    with pytest.raises(JobError, match="Unknown job 'typo'. Known jobs: example"):
        load_job("typo", jobs_path)


def test_missing_required_field(tmp_path: Path) -> None:
    jobs_path = write_jobs_file(tmp_path, VALID_JOB.replace("duration_seconds = 5\n", ""))

    with pytest.raises(JobError, match="missing: duration_seconds"):
        load_job("example", jobs_path)


def test_unknown_field(tmp_path: Path) -> None:
    jobs_path = write_jobs_file(tmp_path, VALID_JOB + 'selector = "img"\n')

    with pytest.raises(JobError, match="unknown fields: selector"):
        load_job("example", jobs_path)


def test_unknown_recorder(tmp_path: Path) -> None:
    jobs_path = write_jobs_file(tmp_path, VALID_JOB.replace('"playwright"', '"typo"'))

    with pytest.raises(JobError, match="unknown recorder 'typo'. Known recorders: obs, playwright"):
        load_job("example", jobs_path)
