# muninn -- Goals and Roadmap

(Note: "I" in the following paragraphs refer to the user, "you" to you as the AI model.)

**Charter:** This file answers: where is the project going, in what order, and what happens next. It holds the strategic vision, the phased roadmap, and goals that need a strategy discussion before they are actionable. The _Current Session Pointer_ below is the single canonical "where we are / what's next" -- keep it to a few lines, update it, don't grow it; `FIRST_PROMPT.md` sends the reader here first. Concrete, startable work lives in `TODO.md`; the resolved-work record lives in `HISTORY.md` (on the heap, out of the per-session dump); architecture and contracts live in `README.md`.

---

## 📍 Current Session Pointer

**Where we are:** The prototype works. `python -m muninn run kamera` on the Mac logs in to the camera, records it for `duration_seconds`, and writes one video (`.webm`) and one screenshot to `output/kamera/`. The tests for `jobs.py` are all green.

**What's next:** A research session, before any code: understand how the `kamera` job can be deployed to the Lenovo. Start with an introduction to how the Mac, the Lenovo and the camera are connected in the home network. The questions are in `TODO.md`, "Deploy `kamera` to the Lenovo". The MP4 conversion comes after that.

---

## 🎯 Strategic vision

muninn records websites as video and screenshots, driven by jobs described in `jobs.toml`. It works with any URL; the only per-site settings are in the job.

The first use is weather observation:

- The Mobotix camera outside (pointed at the ground): a short video every 30 minutes, and screenshots at a fixed interval that are assembled into a timelapse.
- The DWD rain radar film: the film always shows the last two hours, so recording one loop every two hours gives a gapless film.

muninn runs headless on Windows: the Parallels VM for testing, the Lenovo in the network cabinet in production. It is developed and tested on the Mac.

---

## 🗺️ Roadmap

1. ~~**Prototype:** command line, one run of one job (`kamera`) on the Mac.~~ Done.
2. **Screenshots and timelapse:** screenshots at an interval during a run; a timelapse built from them.
3. **Second job:** DWD rain radar.
4. **Windows:** run in the Parallels VM from the same working tree via `Y:`; then set up the Lenovo (Windows 11 Pro) and run it there.
5. **Schedule:** Windows Task Scheduler starts runs at fixed times.
6. **Later, maybe:** a FastAPI layer to start runs from the network; outputs moved to the Synology NAS.

---

## 🧭 Goals that need a strategy discussion

- Where outputs live long term (Lenovo disk or NAS), and how long they are kept.
- Playwright for integration tests in other projects (`ostara-walks`, the JavaScript apps). A separate arc; muninn is where I learn Playwright first.
