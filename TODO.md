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

- **Reach the Lenovo from the Mac:** first step of the "Lenovo" section below. Find out its address in the home network and whether the Mac gets an answer from it. _Needs investigation_
- ~~**Understand OBS on Windows.**~~ Done: muninn uses Window Capture and controls OBS through its WebSocket server. The OBS settings are in `README.md`, "Setting up OBS".
- ~~**First OBS recording of the camera.**~~ Done, by hand and from Python.
- ~~**OBS in muninn.**~~ Done: the field `recorder` in `jobs.toml` says for each job who records the video.
- ~~**Run in the Parallels VM.**~~ Done: `make setup` and `make test` in Git Bash; `run.py` starts the installed Edge.
- ~~**Judge the `kamera` recording in daylight.**~~ Done: the quality is good, even in poor light.


## Backlog TODOs

### Recording

- Three ways to show a page to OBS. Only the first one works so far; the other two are needed at the latest for the DWD rain radar. _Needs investigation_
    - Full screen: the page fills the screen, as for `kamera`.
    - Fixed size: the page has the size given by `viewport_width` and `viewport_height`. With `recorder = "obs"`, these fields have no effect yet.
    - One part of the page, e.g. the film on the DWD page: Playwright asks the page where the element is, and OBS crops everything else. This is the planned `selector` field.
- File size: OBS records 60 frames per second, the camera delivers far fewer. How low can the frame rate go? Pictures taken in the dark are noisy and make the file about three times as large.
- OBS crashed once while the output resolution was changed in its settings. Watch whether it happens again.
- Screenshots at an interval during a run; timelapse built from the screenshots. _Needs investigation_ (which tool assembles the timelapse)
- Optional `channel` field in `jobs.toml` that selects the browser, once a job needs one other than Edge.

### Jobs

- DWD rain radar job: find the page and the film element; check whether a cookie banner appears in a fresh browser. _Needs investigation_

### Lenovo

One step at a time, each explained before it is done:

1. Network: how the Mac, the Lenovo and the camera find each other (addresses, names, router). Can the Lenovo reach the camera at `192.168.178.220`? _Needs investigation_
2. Remote access: see and use the Lenovo from the Mac. Remote Desktop shows the desktop, SSH gives a command line. Which one for what? _Needs investigation_
3. Setup: lid close does nothing; sleep never; battery charge limit in Lenovo Vantage; Windows Update active hours; Git Bash, GNU Make and Python; clone the repo; `make setup`; `.env`; OBS as described in `README.md`, "Setting up OBS".
4. The first recording on the Lenovo.

Open questions:

- Does OBS still get a picture after Remote Desktop disconnects? Windows may stop drawing the desktop then. If so, we need another way to look at the Lenovo. _Needs investigation_
- Locked screen: in the VM, a running recording goes on while Windows is locked. Does a recording also start while it is locked, and how does the Lenovo behave? _Needs investigation_
- How do later updates of the code get to the Lenovo, and how does `.env` get there? _Needs investigation_
- NAS: how does the Lenovo access it, and does a run save there directly or copy its files there afterwards? _Needs investigation_
- VPN: if the Lenovo is connected to a VPN, can the Mac still reach it, and can it still reach the camera and the NAS? Can muninn switch the VPN on and off for a job? _Needs investigation_

### Schedule

- Windows Task Scheduler: one task per job? Where are the times described: there or in `jobs.toml`? _Needs investigation_
- Does OBS need a logged-in user, or does "Run whether user is logged on or not" work? _Needs investigation_
- What happens when two runs overlap or a run is missed, and how do I see whether a run worked? _Needs investigation_

### Later

- FastAPI layer that starts runs from the network.
