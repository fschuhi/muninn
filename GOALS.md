# muninn -- Goals and Roadmap

(Note: "I" in the following paragraphs refer to the user, "you" to you as the AI model.)

**Charter:** This file answers: where is the project going, in what order, and what happens next. It holds the strategic vision, the phased roadmap, and goals that need a strategy discussion before they are actionable. The _Current Session Pointer_ below is the single canonical "where we are / what's next" -- keep it to a few lines, update it, don't grow it; `FIRST_PROMPT.md` sends the reader here first. Concrete, startable work lives in `TODO.md`; the resolved-work record lives in `HISTORY.md` (on the heap, out of the per-session dump); architecture and contracts live in `README.md`.

---

## 📍 Current Session Pointer

**Where we are:** `python -m muninn run kamera` works on Windows, in the Parallels VM, and records with OBS: it opens the camera in Edge in full screen, lets OBS record this window, and writes one video (`.mp4`) and one screenshot to `output/kamera/`. The tests for `jobs.py` are all green. The same recording works on the T590, the Lenovo laptop meant for the network cabinet, also while it is locked, with its lid closed and nobody connected. The Windows Task Scheduler starts it there every 30 minutes. From the Mac, I look in with VNC.

**What's next:** Check whether the schedule worked through its first night, then find out how to see whether a run failed. I am new to remote access and networking, so this goes in small steps, and understanding it is part of the goal. The questions are in `TODO.md`, "Schedule". What is left before the T590 moves into the cabinet is in `TODO.md`, "T590".

---

## 🎯 Strategic vision

muninn records websites as video and screenshots, driven by jobs described in `jobs.toml`. It works with any URL; the only per-site settings are in the job.

The first use is weather observation:

- The Mobotix camera outside (pointed at the ground): a short video every 30 minutes, and screenshots at a fixed interval that are assembled into a timelapse.
- The DWD rain radar film: the film always shows the last two hours, so recording one loop every two hours gives a gapless film.

muninn runs on Windows 11: in the Parallels VM for development and tests, on the T590 in the network cabinet in production.

OBS Studio is the video recorder and writes MP4. Playwright controls the browser (open the page, log in, click) and takes the screenshots. Playwright's own video recording stays available.

---

## 🗺️ Roadmap

1. ~~**Prototype:** command line, one run of one job (`kamera`), recorded by Playwright in Edge.~~ Done.
2. ~~**OBS research:** understand OBS on Windows and how to control it from Python.~~ Done.
3. ~~**First OBS recording:** the camera, recorded by OBS.~~ Done.
4. ~~**OBS in muninn:** a run uses OBS for the video, and Playwright for the browser and the screenshots.~~ Done.
5. **T590:** set it up (Windows 11 Pro), manage it remotely from the Mac, and run muninn there.
6. **Schedule:** runs start at a given time, or every so many minutes or hours. First candidate: Windows Task Scheduler.
7. **Screenshots and timelapse:** screenshots at an interval during a run; a timelapse built from them.
8. **Second job:** DWD rain radar. Only after the T590: every new job should be quick to test there.
9. **Later, maybe:** a FastAPI layer to start runs from the network; outputs moved to the Synology NAS.

---

## 🧭 Goals that need a strategy discussion

- Where outputs live long term (T590 disk or NAS), and how long they are kept.
- The T590 beyond muninn: what else can it do for me once I can reach it from the Mac? Ideas: SSH, a backup machine, access to the internet through a VPN. I have more unused machines, so what I learn here counts more than once.
- Playwright for integration tests in other projects (`ostara-walks`, the JavaScript apps). A separate arc; muninn is where I learn Playwright first.
