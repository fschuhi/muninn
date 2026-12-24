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

- **Understand OBS on Windows:** research session, before any code. _Needs investigation_
    - Installation: which OBS version suits the VM (Windows on ARM), and what will differ on the Lenovo?
    - Settings: what is global, what belongs to a profile, and what to a scene collection? Can they be copied to the Lenovo?
    - Control from Python: OBS WebSocket and `obsws-python`. Start OBS or connect to a running one, select a scene, start and stop the recording, get the path of the finished file.
    - What to record: Window Capture, Display Capture or Browser Source. How to get only the page, without browser controls, window borders or the rest of the desktop.
    - Browser window: how Playwright sets the size and position of a visible Edge window, and whether fullscreen is needed.
    - Recording: MP4, resolution, frame rate, output folder and file name. Does hardware acceleration in Edge lead to black video?
    - Unattended: what happens when the desktop is locked, nobody is logged in, Remote Desktop disconnects, the lid is closed, or Windows restarts?
- **First OBS recording of the camera:** a small experiment, once the questions above are answered well enough. How much is done by hand in OBS, and how much from Python?
- ~~**Run in the Parallels VM.**~~ Done: `make setup` and `make test` in Git Bash; `run.py` starts the installed Edge.
- ~~**Judge the `kamera` recording in daylight.**~~ Done: the quality is good, even in poor light.


## Backlog TODOs

### Recording

- OBS in muninn: does each job choose how its video is recorded? Which settings belong in `jobs.toml`, and which in OBS? _Needs investigation_
- Screenshots at an interval during a run; timelapse built from the screenshots. _Needs investigation_ (which tool assembles the timelapse)
- Optional `channel` field in `jobs.toml` that selects the browser, once a job needs one other than Edge.
- `selector` field: works for screenshots; video would need an extra step such as cropping. _Needs investigation_

### Jobs

- DWD rain radar job: find the page and the film element; check whether a cookie banner appears in a fresh browser. _Needs investigation_

### Lenovo

- Network introduction: how the Mac, the Lenovo and the camera find each other (addresses, names, router), and what Remote Desktop needs. _Needs investigation_
- Can the Lenovo reach the camera at `192.168.178.220`?
- How do later updates of the code get to the Lenovo, and how does `.env` get there? _Needs investigation_
- How do the recordings get from the Lenovo to the Mac? _Needs investigation_
- Setup: Remote Desktop on; lid close does nothing; sleep never; battery charge limit in Lenovo Vantage; Windows Update active hours; Git Bash, GNU Make and Python; clone the repo; `make setup`; OBS.

### Schedule

- Windows Task Scheduler: one task per job? Where are the times described: there or in `jobs.toml`? _Needs investigation_
- Does OBS need a logged-in user, or does "Run whether user is logged on or not" work? _Needs investigation_
- What happens when two runs overlap or a run is missed, and how do I see whether a run worked? _Needs investigation_

### Later

- FastAPI layer that starts runs from the network.
- Copy outputs to the Synology NAS after a run.
