# muninn

![Odin with Huginn and Muninn](images/odin.jpg)

Muninn ("memory") is one of Odin's two ravens. Every day he flies out over the world and brings back what he saw.

## 1 What muninn is

muninn records websites headless as video and screenshots. What to record is described in jobs in `jobs.toml`: the URL, how long to record, and optionally which element of the page to capture. muninn works with any website; the first jobs are for weather observation (the Mobotix camera outside, the DWD rain radar).

## 2 Where it is now

Scaffold only: package, `Makefile`, dependencies, and the first job `kamera` in `jobs.toml`. There is no runnable code yet. See `GOALS.md` for what comes next.

## 3 Architecture

```mermaid
flowchart LR
    CLI["command line<br/>python -m muninn run &lt;job&gt;"] --> RUN
    TS["Windows Task Scheduler<br/>(later)"] -.-> CLI
    API["FastAPI<br/>(later)"] -.-> RUN
    JOBS[("jobs.toml")] --> RUN
    RUN["run(job)"] --> PW["Playwright<br/>headless Chromium"]
    PW --> OUT[("output/&lt;job&gt;/<br/>video, screenshots")]
```

Every way of starting a run calls the same core. The core does not know who started it.

| Name | Meaning |
|---|---|
| job | The description of what to record, one table in `jobs.toml` |
| run | One execution of a job: open the page, record, save, done |
| output | The files a run writes, under `output/<job>/` |

## 4 How to use it

Planned for the prototype, not implemented yet:

```bash
python -m muninn run kamera
```

## 5 Contracts

These are the boundaries the code relies on.

- **`jobs.toml`:** one table per job, `[jobs.<name>]`. Fields: `url` (required), `duration_seconds` (required), `viewport_width` and `viewport_height` (required, size of the visible page area in pixels), `selector` (planned, optional, CSS selector of the element to capture instead of the whole page).
- **No passwords in `jobs.toml`.** Jobs that need a login will read their credentials from `.env` (gitignored).
- **Outputs** go to `output/<job>/` and are not committed (`output/` is gitignored).

## 6 Running

- **Mac (development and tests):** `make setup` creates `.venv`, installs the dependencies and the package in editable mode, and downloads Playwright's Chromium. `make test` runs the tests. `make help` lists all targets.
- **Windows (Parallels VM, later the Lenovo):** not set up yet. muninn will run there without `make`.

Known limitations:

- The Chromium bundled with Playwright plays neither H.264 nor AAC, and no DRM-protected content. Installed Microsoft Edge (`channel="msedge"`) covers H.264 and AAC.
