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

- **Check the first night of the schedule:** is there a video and a screenshot in `output/kamera/` for every half hour since 2026-12-29, 11:00, and does the picture move in the late ones, too?
- ~~**The schedule.**~~ Done: the Windows Task Scheduler starts `kamera` every 30 minutes. See `README.md`, "Schedule on the T590".
- **Maintenance of the T590 before 2027-02-01:** the pause of the Windows updates ends then. See `README.md`, "Monthly maintenance of the T590".
- ~~**Test the HDMI dummy plug.**~~ Done: with the lid closed, VNC shows the desktop and `kamera` records.
- ~~**Test OBS on the T590 without anyone watching.**~~ Done: it records with the lid closed and nobody connected, as long as the last visit was with VNC and not with Remote Desktop.
- ~~**Prepare the T590 for muninn.**~~ Done: how to do it is in `README.md`, "Setting up a new machine".
- ~~**First recording on the T590.**~~ Done: `kamera`, while connected with Remote Desktop.
- ~~**Reach the T590 from the Mac.**~~ Done: it answers `ping`, and Remote Desktop shows its desktop on the Mac. How to do it is in `README.md`, "Reaching the T590".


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

### T590

One step at a time, each explained before it is done:

1. ~~Network: how the Mac, the T590 and the camera find each other.~~ Done: the T590 has the address `192.168.178.116` (Wi-Fi) and reaches the camera at `192.168.178.220`.
2. Remote access: see and use the T590 from the Mac.
    - ~~Remote Desktop, for everything that needs the desktop.~~ Done: it also works with the lid closed, after a restart and after a night.
    - ~~VNC, to look in without disturbing OBS.~~ Done: how to do it is in `README.md`, "Reaching the T590".
    - SSH, for a command line on the T590. Later, once muninn runs there.
3. Setup:
    - ~~Lid close does nothing; sleep never; battery charge limit in Lenovo Vantage.~~ Done: charging starts below 40% and stops at 45%.
    - ~~Git Bash, GNU Make and Python; clone the repo; `make setup`; `.env`; OBS.~~ Done: the repo is in `C:\Users\fschu\Projects\muninn`.
    - ~~Windows Update.~~ Done: updates are paused, active hours are set. See `README.md`, "Monthly maintenance of the T590".
4. ~~The first recording on the T590.~~ Done.
5. Before it moves into the network cabinet:
    - Have the battery replaced or removed: it has 1988 charge cycles. The model is a ThinkPad T590, product number `20N4CTO1WW`.
    - Cable or Wi-Fi? With a cable, the T590 gets another address. Then let the FRITZ!Box always assign the same one.
    - ~~The HDMI dummy plug, so that VNC works with the lid closed.~~ Done.
    - Let it record for many hours without anyone there.

Open questions:

- ~~Does OBS get a picture while the lid is closed?~~ Yes.
- Does a recording still work after hours without anyone there? Windows may switch off the screen by then. _Needs investigation_
- ~~Does OBS still get a picture after Remote Desktop disconnects?~~ No. That is why VNC is the normal way.
- ~~Does a recording also start while the T590 is locked?~~ Yes.
- Only if restarts become a nuisance: let the T590 sign itself in after a restart, lock itself right away, and start OBS.
- ~~How do later updates of the code get to the T590, and how does `.env` get there?~~ Done: `git pull` in its own clone; `.env` by hand, through the clipboard.
- Dropbox is uninstalled, because its updater kept the processor busy and the T590 hot. After installing it again: does the updater stay quiet?
- NAS: how does the T590 access it, and does a run save there directly or copy its files there afterwards? _Needs investigation_
- VPN: if the T590 is connected to a VPN, can the Mac still reach it, and can it still reach the camera and the NAS? Can muninn switch the VPN on and off for a job? _Needs investigation_

### Schedule

- ~~Windows Task Scheduler: one task per job? Where are the times described?~~ Done: one task per job, with the times in the Task Scheduler.
- ~~Does OBS need a logged-in user?~~ Yes, but the T590 may be locked.
- What happens when two runs overlap or a run is missed, and how do I see whether a run worked? _Needs investigation_

### Later

- FastAPI layer that starts runs from the network.
