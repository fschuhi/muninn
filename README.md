# muninn

![Odin with Huginn and Muninn](images/odin.jpg)

Muninn ("memory") is one of Odin's two ravens. Every day he flies out over the world and brings back what he saw.

## 1 What muninn is

muninn records websites headless as video and screenshots. What to record is described in jobs in `jobs.toml`: the URL, how long to record, and the size of the visible page area. muninn works with any website; the first jobs are for weather observation (the Mobotix camera outside, the DWD rain radar).

## 2 Where it is now

The prototype works on Windows 11: `python -m muninn run kamera` opens the camera in Edge, logs in, records it, and writes one video and one screenshot. See `GOALS.md` for what comes next.

## 3 Architecture

```mermaid
flowchart LR
    CLI["command line<br/>python -m muninn run &lt;job&gt;"] --> RUN
    TS["Windows Task Scheduler<br/>(later)"] -.-> CLI
    API["FastAPI<br/>(later)"] -.-> RUN
    JOBS[("jobs.toml")] --> RUN
    ENV[(".env<br/>logins")] --> RUN
    RUN["run(job)"] --> PW["Playwright<br/>headless Edge"]
    PW --> OUT[("output/&lt;job&gt;/<br/>video, screenshots")]
```

Every way of starting a run calls the same core. The core does not know who started it.

| Name | Meaning |
|---|---|
| job | The description of what to record, one table in `jobs.toml` |
| run | One execution of a job: open the page, record, save, done |
| output | The files a run writes, under `output/<job>/` |

| Module in `src/muninn/` | What it does |
|---|---|
| `__main__.py` | Reads the command line, loads the job, starts the run, prints errors, sets the exit code |
| `jobs.py` | Reads `jobs.toml` and returns a checked `Job`, or raises `JobError` |
| `run.py` | Reads the login, opens the page, records, saves the files, or raises `RunError` |

## 4 How to use it

In the project folder, in Git Bash:

```bash
.venv-win/Scripts/python -m muninn run kamera
```

`jobs.toml`, `.env` and `output/` are looked up in the folder muninn is started from. The exit code is 0 if the run worked and 1 if it failed.

## 5 Contracts

These are the boundaries the code relies on.

- **`jobs.toml`:** one table per job, `[jobs.<name>]`. Fields: `url` (required), `duration_seconds` (required), `viewport_width` and `viewport_height` (required, size of the visible page area in pixels), `selector` (planned, optional, CSS selector of the element to capture instead of the whole page). Unknown fields are an error, and so is `selector` until it is implemented.
- **No passwords in `jobs.toml`.** Jobs that need a login read it from `.env` (gitignored): `<JOB>_USERNAME` and `<JOB>_PASSWORD`, with the job name in capitals and the values in single quotes. If either is missing or empty, the page is opened without a login.
- **Outputs** go to `output/<job>/` and are not committed (`output/` is gitignored). A run writes one `.webm` and one `.png`, both named after its start in local time: `YYYY-MM-DD_HH-MM-SS`.

## 6 Running

muninn runs on Windows 11, in the browser installed there: Microsoft Edge. The Mac is for editing, version control and collaboration. The Parallels VM uses the same project folder as the Mac, through `Y:`.

- **Windows (Git Bash):** `make setup` creates `.venv-win`, installs the dependencies and the package in editable mode, and downloads Playwright's `ffmpeg`, which writes the video. `make test` runs the tests.
- **Mac:** `make patch`, `make commit-hash` and `make filesdump`. They need no venv.

`make help` lists the targets for the terminal it runs in.

Known limitations:

- Playwright records video only as WebM (VP8), with 25 frames per second, a target of 1 Mbit/s, and no sound. These values cannot be changed.
- Playwright records video only of the whole visible page, not of a single element.
