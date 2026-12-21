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

- **First prototype:** `python -m muninn run kamera` reads `jobs.toml` (`tomllib`), launches headless Chromium, opens `url`, records a video for `duration_seconds`, takes one screenshot, and saves both under `output/kamera/` with a timestamp in the file name. Module layout, file names and timestamp format are settled in the step.
- **Look at `userimage.html`:** page structure, how the camera image refreshes, which element to capture. Then set `selector` for `kamera`. _Needs investigation_
- **First tests:** unit tests for loading `jobs.toml` (missing file, unknown job, missing required field). The run itself is tested manually.


## Backlog TODOs

### Recording

- Screenshots at an interval during a run; timelapse built from the screenshots. _Needs investigation_ (which tool assembles the timelapse)
- Playwright `channel="msedge"` for pages whose player needs H.264 or AAC (the Chromium bundled with Playwright has neither).
- Widevine L3 (DRM): needs a branded channel and `--disable-component-update` removed from the default args. Untested.

### Jobs

- DWD rain radar job: find the page and the film element; check whether a cookie banner appears in a fresh headless browser. _Needs investigation_
- `python-dotenv` is unused while no job needs a login. Keep or remove.

### Windows

- Run in the Parallels VM from the same working tree via `Y:` (`.venv-win`; a Windows branch in the `Makefile` only if needed).
- Lenovo setup: Remote Desktop on; lid close does nothing; sleep never; battery charge limit in Lenovo Vantage; Windows Update active hours; Python, venv, `python -m playwright install chromium`.
- Windows Task Scheduler: one task per job, "Run whether user is logged on or not". _Needs investigation_

### Later

- FastAPI layer that starts runs from the network.
- Copy outputs to the Synology NAS after a run.
