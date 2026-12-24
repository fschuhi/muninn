# muninn -- Goals and Roadmap

(Note: "I" in the following paragraphs refer to the user, "you" to you as the AI model.)

**Charter:** This file answers: where is the project going, in what order, and what happens next. It holds the strategic vision, the phased roadmap, and goals that need a strategy discussion before they are actionable. The _Current Session Pointer_ below is the single canonical "where we are / what's next" -- keep it to a few lines, update it, don't grow it; `FIRST_PROMPT.md` sends the reader here first. Concrete, startable work lives in `TODO.md`; the resolved-work record lives in `HISTORY.md` (on the heap, out of the per-session dump); architecture and contracts live in `README.md`.

---

## 📍 Current Session Pointer

**Where we are:** `python -m muninn run kamera` works on Windows, in the Parallels VM: it opens the camera in Edge, records it for `duration_seconds`, and writes one video (`.webm`) and one screenshot to `output/kamera/`. The tests for `jobs.py` are all green.

**What's next:** A research session, before any code: how OBS Studio works on Windows, and how muninn can control it from Python. The goal is to know enough for a small first experiment: record the camera with OBS. The questions are in `TODO.md`, "Understand OBS on Windows".

---

## 🎯 Strategic vision

muninn records websites as video and screenshots, driven by jobs described in `jobs.toml`. It works with any URL; the only per-site settings are in the job.

The first use is weather observation:

- The Mobotix camera outside (pointed at the ground): a short video every 30 minutes, and screenshots at a fixed interval that are assembled into a timelapse.
- The DWD rain radar film: the film always shows the last two hours, so recording one loop every two hours gives a gapless film.

muninn runs on Windows 11: in the Parallels VM for development and tests, on the Lenovo in the network cabinet in production.

OBS Studio is the intended video recorder and writes MP4. Playwright controls the browser (open the page, log in, click) and takes the screenshots. Playwright's own video recording stays available.

---

## 🗺️ Roadmap

1. ~~**Prototype:** command line, one run of one job (`kamera`), recorded by Playwright in Edge.~~ Done.
2. **OBS research:** understand OBS on Windows and how to control it from Python.
3. **First OBS recording:** the camera, recorded by OBS. A small experiment, not yet part of muninn.
4. **OBS in muninn:** a run uses OBS for the video, and Playwright for the browser and the screenshots.
5. **Lenovo:** set it up (Windows 11 Pro), manage it remotely from the Mac, and run muninn there.
6. **Schedule:** runs start at a given time, or every so many minutes or hours. First candidate: Windows Task Scheduler.
7. **Screenshots and timelapse:** screenshots at an interval during a run; a timelapse built from them.
8. **Second job:** DWD rain radar.
9. **Later, maybe:** a FastAPI layer to start runs from the network; outputs moved to the Synology NAS.

---

## 🧭 Goals that need a strategy discussion

- Where outputs live long term (Lenovo disk or NAS), and how long they are kept.
- Playwright for integration tests in other projects (`ostara-walks`, the JavaScript apps). A separate arc; muninn is where I learn Playwright first.
