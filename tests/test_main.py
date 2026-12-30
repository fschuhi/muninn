"""Tests for the command line: the exit code and the line in the runs log."""

import re
from pathlib import Path

import pytest

from muninn import __main__ as command_line
from muninn.jobs import Job
from muninn.run import RunError

JOBS_FILE = """
[jobs.example]
url = "http://example.com"
recorder = "playwright"
duration_seconds = 5
viewport_width = 800
viewport_height = 600
"""


@pytest.fixture(autouse=True)
def project_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Start muninn in an empty folder with one job, so that no test writes to the real output/."""
    (tmp_path / "jobs.toml").write_text(JOBS_FILE, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.argv", ["muninn", "run", "example"])


def replace_run(monkeypatch: pytest.MonkeyPatch, error: Exception | None = None) -> None:
    """Replace the real run, which needs a browser, by one that does nothing or raises the error."""

    def fake_run(_: Job) -> None:
        if error is not None:
            raise error

    monkeypatch.setattr(command_line, "run", fake_run)


def read_log_lines() -> list[str]:
    """Return the lines of the runs log without the time, after checking that each one starts with it."""
    lines = Path("output/runs.log").read_text(encoding="utf-8").splitlines()
    assert all(re.match(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d  ", line) for line in lines)
    return [line[21:] for line in lines]


def test_successful_run_is_logged(monkeypatch: pytest.MonkeyPatch) -> None:
    replace_run(monkeypatch)

    assert command_line.main() == 0
    assert read_log_lines() == ["example  done"]


def test_known_error_is_logged_on_one_line(monkeypatch: pytest.MonkeyPatch) -> None:
    replace_run(monkeypatch, RunError("Could not open the page:\n  no answer"))

    assert command_line.main() == 1
    assert read_log_lines() == ["example  failed: Could not open the page: no answer"]


def test_unexpected_error_is_logged_and_raised(monkeypatch: pytest.MonkeyPatch) -> None:
    replace_run(monkeypatch, ValueError("surprise"))

    with pytest.raises(ValueError, match="surprise"):
        command_line.main()
    assert read_log_lines() == ["example  failed: ValueError: surprise"]


def test_every_run_adds_a_line(monkeypatch: pytest.MonkeyPatch) -> None:
    replace_run(monkeypatch)

    command_line.main()
    command_line.main()
    assert read_log_lines() == ["example  done", "example  done"]
