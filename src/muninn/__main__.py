"""Command line: python -m muninn run <job>."""

import argparse
import sys
from datetime import datetime
from pathlib import Path

from muninn.jobs import JobError, load_job
from muninn.obs import ObsError
from muninn.run import RunError, run

# One line per run, for all jobs. A run started by the Windows Task Scheduler has no one who reads its output.
RUNS_LOG_PATH = Path("output") / "runs.log"


def log_run(started_at: datetime, job_name: str, result: str) -> None:
    """Add one line about a finished run to the runs log."""
    # Some error messages have several lines, but the log has one line per run.
    result = " ".join(result.split())
    RUNS_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with RUNS_LOG_PATH.open("a", encoding="utf-8") as runs_log:
        runs_log.write(f"{started_at:%Y-%m-%d %H:%M:%S}  {job_name}  {result}\n")


def main() -> int:
    """Run the job named on the command line. Return the exit code: 0 = success, 1 = failure."""
    parser = argparse.ArgumentParser(prog="muninn", description="Record websites as video and screenshots.")
    commands = parser.add_subparsers(dest="command", required=True)
    run_command = commands.add_parser("run", help="run one job from jobs.toml")
    run_command.add_argument("job_name", metavar="job", help="name of the job, e.g. kamera")
    arguments = parser.parse_args()

    started_at = datetime.now()
    try:
        job = load_job(arguments.job_name, Path("jobs.toml"))
        print(f"Recording '{job.name}' for {job.duration_seconds} seconds ...")
        run(job)
    except (JobError, ObsError, RunError) as error:
        print(error, file=sys.stderr)
        log_run(started_at, arguments.job_name, f"failed: {error}")
        return 1
    except Exception as error:
        # Not foreseen: log it, then let Python print its full report and set the exit code 1.
        log_run(started_at, arguments.job_name, f"failed: {type(error).__name__}: {error}")
        raise

    log_run(started_at, job.name, "done")
    print(f"Done. Files are in output/{job.name}/")
    return 0


if __name__ == "__main__":
    # The exit code tells whoever started muninn (later: Windows Task Scheduler) whether the run worked.
    sys.exit(main())
