"""Load jobs from jobs.toml."""

import tomllib
from dataclasses import dataclass, fields
from pathlib import Path

# The programs that can record the video of a job.
RECORDERS = ("obs", "playwright")


class JobError(Exception):
    """A job cannot be loaded. The message is meant to be shown on the command line as it is."""


@dataclass(frozen=True)
class Job:
    """What to record: one table in jobs.toml."""

    name: str
    url: str
    recorder: str
    duration_seconds: int
    viewport_width: int
    viewport_height: int


def load_job(name: str, jobs_path: Path) -> Job:
    """Return the job called `name`, or raise JobError saying what is wrong."""
    try:
        with jobs_path.open("rb") as jobs_file:
            job_tables = tomllib.load(jobs_file).get("jobs", {})
    except FileNotFoundError:
        raise JobError(f"Jobs file not found: {jobs_path}") from None

    if name not in job_tables:
        known_names = ", ".join(sorted(job_tables)) or "none"
        raise JobError(f"Unknown job '{name}'. Known jobs: {known_names}")
    job_table = job_tables[name]

    # The name comes from the table header [jobs.<name>], so it is not a field inside the table.
    required_fields = {field.name for field in fields(Job)} - {"name"}

    missing_fields = required_fields - job_table.keys()
    if missing_fields:
        raise JobError(f"Job '{name}' is missing: {', '.join(sorted(missing_fields))}")

    # Without this check, a typo or a field that is not supported yet would be ignored silently.
    unknown_fields = job_table.keys() - required_fields
    if unknown_fields:
        raise JobError(f"Job '{name}' has unknown fields: {', '.join(sorted(unknown_fields))}")

    if job_table["recorder"] not in RECORDERS:
        raise JobError(
            f"Job '{name}' has an unknown recorder '{job_table['recorder']}'. Known recorders: {', '.join(RECORDERS)}"
        )

    return Job(name=name, **job_table)
