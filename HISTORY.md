# muninn -- History

(Note: "I" in the following paragraphs refer to the user, "you" to you as the AI model.)

- The resolved-work record: what was built and when (note date, or have the points in roughly reverse-chronological order).
- This is the trophy case -- kept in the repo, **often left out of the per-session filesdump** (so it no longer rides along every session).
- For _forward_ work see `TODO.md`; for direction see `GOALS.md`; for the architecture as it stands see `README.md`.
- See "Workflow for the Whole Session (CRITICAL)" in `LLM_INSTRUCTIONS.md` for the interplay between `TODO.md` and this file.

---

### 

- **2026-12-30:** Every run writes one line to `output/runs.log`.
- **2026-12-29:** muninn starts by itself: `kamera` every 30 minutes on the T590.
- **2026-12-28:** The T590 records while locked, with its lid closed.
- **2026-12-27:** OBS records on the T590 with the lid closed and nobody connected.
- **2026-12-27:** First `kamera` recording on the T590 (the Lenovo's new name).
- **2026-12-26:** The Lenovo (ThinkPad T590) can be reached from the Mac: it answers `ping`, and Remote Desktop works, also with the lid closed and after a restart. It no longer sleeps, and the battery charge is limited.
- **2026-12-26:** The Lenovo no longer gets hot: the Dropbox updater was stuck and kept one of its eight logical processors busy all the time. Dropbox is uninstalled.
- **2026-12-26:** `kamera` recording judged in daylight: the quality is good, even in poor light.
- **2026-12-25:** muninn records with OBS: `kamera` as MP4, controlled from Python.
- **2026-12-24:** muninn moved from macOS to Windows: first `kamera` recording in Edge, in the Parallels VM.
- **2026-12-22:** First prototype: `python -m muninn run kamera` records the Mobotix camera on the Mac as video and screenshot.
- **2026-12-21:** Scaffold cleaned up, first job described
