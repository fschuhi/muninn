# muninn -- Goals and Roadmap

(Note: "I" in the following paragraphs refer to the user, "you" to you as the AI model.)

**Charter:** This file answers: where is the project going, in what order, and what happens next. It holds the strategic vision, the phased roadmap, and goals that need a strategy discussion before they are actionable. The _Current Session Pointer_ below is the single canonical "where we are / what's next" -- keep it to a few lines, update it, don't grow it; `FIRST_PROMPT.md` sends the reader here first. Concrete, startable work lives in `TODO.md`; the resolved-work record lives in `HISTORY.md` (on the heap, out of the per-session dump); architecture and contracts live in `README.md`.

---

## 📍 Current Session Pointer

**Where we are:** muninn runs by itself on the T590, the Lenovo laptop meant for the network cabinet: the Windows Task Scheduler starts `kamera` every 30 minutes, day and night, while the T590 is locked, with its lid closed and nobody connected. OBS records the video, and every run writes one line to `output/runs.log`. From the Mac, I look in with VNC. The tests are all green.

**What's next:** More jobs. First a small protection: a run that finds OBS already recording must stop and leave the running video intact (`TODO.md`, "Several recordings at the same time", step 1). Then the second job, the DWD rain radar, which also needs the recording of only one part of a page (`TODO.md`, "Jobs" and "Recording").

---

## 🎯 Strategic vision

muninn records websites as video and screenshots, driven by jobs described in `jobs.toml`. It works with any URL; the only per-site settings are in the job.

The first use is weather observation:

- The Mobotix camera outside (pointed at the ground): a short video every 30 minutes, and screenshots at a fixed interval that are assembled into a timelapse.
- The DWD rain radar film: the film always shows the last two hours, so recording one loop every two hours gives a gapless film.

Other uses, in no order yet:

- Recordings I start by hand, also long ones and with sound, e.g. a rocket launch. They must not disturb the scheduled runs.
- Webcams that show the gas, water and electricity meters. They change slowly, so screenshots may be enough.
- The wildlife camera at the lake.

muninn records websites and nothing else. A device such as a meter does not need to know muninn; it only has to show a web page.

The quality has to be good enough for monitoring: about 720p is enough, and most jobs need no sound.

muninn runs on Windows 11: in the Parallels VM for development and tests, on the T590 in the network cabinet in production.

OBS Studio is the video recorder and writes MP4. Playwright controls the browser (open the page, log in, click) and takes the screenshots. Playwright's own video recording stays available.

### Direction: four parts

They do not call each other. They share only files: `jobs.toml`, the output folders and `output/runs.log`. Each part is built when a job needs it.

| Part | What it does | Today |
|---|---|---|
| Plan | What is recorded, how and when | `jobs.toml`; the times are in the Windows Task Scheduler. With more jobs: the times in `jobs.toml`, too, and a command that enters them into the Task Scheduler |
| Record | One run of one job | Works, one recording at a time |
| Keep | Copy the files to the Synology NAS, delete old ones on the T590 | Not started |
| Look | A small web page: the jobs, their last pictures, errors, a button that starts a run (FastAPI) | Not started; `output/runs.log` |

Monitoring is not a part of muninn. Whether muninn, the T590, the NAS and later machines are running is watched from outside, for all of them together. First candidate: Uptime Kuma, on a machine other than the T590. muninn only sends it a sign of life after each run.

---

## 🗺️ Roadmap

1. ~~**Prototype:** command line, one run of one job (`kamera`), recorded by Playwright in Edge.~~ Done.
2. ~~**OBS research:** understand OBS on Windows and how to control it from Python.~~ Done.
3. ~~**First OBS recording:** the camera, recorded by OBS.~~ Done.
4. ~~**OBS in muninn:** a run uses OBS for the video, and Playwright for the browser and the screenshots.~~ Done.
5. **T590:** ~~set it up (Windows 11 Pro), manage it remotely from the Mac, and run muninn there.~~ Done. Still open: move it into the network cabinet.
6. ~~**Schedule:** the Windows Task Scheduler starts the runs.~~ Done.
7. **Second job:** DWD rain radar, including the recording of only one part of a page.
8. **Several recordings at the same time:** several OBS run side by side, and each run takes a free one.
9. **Screenshots and timelapse:** jobs that only take screenshots; a timelapse built from them.
10. **Monitoring:** Uptime Kuma for all machines in the home network.
11. **Later:** the parts "Keep" and "Look", see "Direction: four parts".

---

## 🧭 Goals that need a strategy discussion

- Where outputs live long term (T590 disk or NAS), and how long they are kept. No hurry: `kamera` writes about 430 MB a day, and 300 GB are free on the T590.
- The T590 beyond muninn: what else can it do for me once I can reach it from the Mac? Ideas: SSH, a backup machine, access to the internet through a VPN. I have more unused machines, so what I learn here counts more than once. I am new to remote access and networking, so this goes in small steps, and understanding it is part of the goal.
- Playwright for integration tests in other projects (`ostara-walks`, the JavaScript apps). A separate arc; muninn is where I learn Playwright first.
