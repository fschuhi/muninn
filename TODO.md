# muninn -- TODO

(Note: "I" in the following paragraphs refer to the user, "you" to you as the AI model.)

## Charter

- Forward-looking only -- concrete, startable work: tasks specified well enough that next-session-me can begin within ten minutes, plus investigation items, test specs, and scratchpad ideas awaiting promotion or deletion.
- Items are unordered within their theme sections; open questions are marked _Needs investigation_ in the bullet.
- When an item is completed, record its durable outcome in `HISTORY.md` during the same session while the evidence and rationale are fresh, then strike it through in `TODO.md` with a concise handover note.
- Retain struck-through items through the next session because `TODO.md` is included in the standard filesdump while `HISTORY.md` normally is not; at the end of that next session, remove the already-archived items from `TODO.md`. Strategic direction, ordering, and milestones live in `GOALS.md` -- anything that needs a strategy discussion before it is actionable goes there.
- Architecture and contracts live in `README.md`.

---

## Prioritized TODOs

- **Deploy `kamera` to the Lenovo:** research session, to understand the options before setting anything up. _Needs investigation_
    - Network introduction: how the Mac, the Lenovo and the camera find each other (addresses, names, router), and what Remote Desktop needs.
    - Can the Lenovo reach the camera at `192.168.178.220`?
    - How do the code and later updates get to the Lenovo, and how does `.env` get there?
    - How do the recordings get from the Lenovo to the Mac?
    - Try it in the Parallels VM first, or go straight to the Lenovo?
- **Judge the `kamera` recording in daylight:** is the quality good enough with Playwright's fixed video settings (see `README.md`, "Known limitations")?
- **Convert the video to MP4 (H.264)** after a run, so it plays on the iPhones. Tool: `ffmpeg`. Measure how long it takes on the Lenovo.
- ~~**First prototype:** `python -m muninn run kamera` records a video and takes one screenshot.~~ Done: `__main__.py`, `jobs.py` and `run.py`; first recording made on the Mac at night.
- ~~**Look at `userimage.html`:** page structure, how the camera image refreshes, which element to capture.~~ Done: `kamera` opens the camera image directly (`faststream.jpg`), so it needs no `selector`. The camera asks for a login, which is in `.env`.
- ~~**First tests:** unit tests for loading `jobs.toml`.~~ Done: `tests/test_jobs.py`.


## Backlog TODOs

### Recording

- Screenshots at an interval during a run; timelapse built from the screenshots. _Needs investigation_ (which tool assembles the timelapse)
- Optional `channel` field in `jobs.toml` that selects the browser (`chrome`, `msedge`; without it, the Chromium bundled with Playwright). For comparing browsers, and for pages whose player needs H.264 or AAC. Chrome is installed on the Mac, Edge is not.
- `selector` field: works for screenshots; video would need an extra step such as cropping. _Needs investigation_

### Jobs

- DWD rain radar job: find the page and the film element; check whether a cookie banner appears in a fresh headless browser. _Needs investigation_
- ~~`python-dotenv` is unused while no job needs a login. Keep or remove.~~ Done: kept, `kamera` needs a login.

### Windows

- Run in the Parallels VM from the same working tree via `Y:` (`.venv-win`; a Windows branch in the `Makefile` only if needed).
- Lenovo setup: Remote Desktop on; lid close does nothing; sleep never; battery charge limit in Lenovo Vantage; Windows Update active hours; Python, venv, `python -m playwright install chromium`.
- Windows Task Scheduler: one task per job, "Run whether user is logged on or not". _Needs investigation_

### Later

- FastAPI layer that starts runs from the network.
- Copy outputs to the Synology NAS after a run.
