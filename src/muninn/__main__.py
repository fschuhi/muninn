"""Command line: python -m muninn run <job>."""

import argparse
import sys
from pathlib import Path

from muninn.jobs import JobError, load_job
from muninn.obs import ObsError
from muninn.run import RunError, run


def main() -> int:
    """Run the job named on the command line. Return the exit code: 0 = success, 1 = failure."""
    parser = argparse.ArgumentParser(prog="muninn", description="Record websites as video and screenshots.")
    commands = parser.add_subparsers(dest="command", required=True)
    run_command = commands.add_parser("run", help="run one job from jobs.toml")
    run_command.add_argument("job_name", metavar="job", help="name of the job, e.g. kamera")
    arguments = parser.parse_args()

    try:
        job = load_job(arguments.job_name, Path("jobs.toml"))
        print(f"Recording '{job.name}' for {job.duration_seconds} seconds ...")
        run(job)
    except (JobError, ObsError, RunError) as error:
        print(error, file=sys.stderr)
        return 1

    print(f"Done. Files are in output/{job.name}/")
    return 0


if __name__ == "__main__":
    # The exit code tells whoever started muninn (later: Windows Task Scheduler) whether the run worked.
    sys.exit(main())
