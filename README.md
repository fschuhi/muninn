# muninn

![Odin with Huginn and Muninn](images/odin.jpg)

Muninn ("memory") is one of Odin's two ravens. Every day he flies out over the world and brings back what he saw.

## 1 What muninn is

muninn records websites as video and screenshots. What to record is described in jobs in `jobs.toml`: the URL, who records the video (OBS Studio or Playwright), and how long to record. muninn works with any website; the first jobs are for weather observation (the Mobotix camera outside, the DWD rain radar).

## 2 Where it is now

The prototype works on Windows 11, in the Parallels VM and on the T590 (a Lenovo laptop that will run in the network cabinet): `python -m muninn run kamera` opens the camera in Edge, logs in, lets OBS record it, and writes one video and one screenshot. On the T590, this happens every 30 minutes. See `GOALS.md` for what comes next.

## 3 Architecture

```mermaid
flowchart LR
    CLI["command line<br/>python -m muninn run &lt;job&gt;"] --> RUN
    TS["Windows Task Scheduler"] --> CLI
    API["FastAPI<br/>(later)"] -.-> RUN
    JOBS[("jobs.toml")] --> RUN
    ENV[(".env<br/>logins")] --> RUN
    RUN["run(job)"] --> PW["Playwright<br/>controls Edge"]
    RUN --> OBS["OBS Studio<br/>records the Edge window"]
    PW --> OUT[("output/&lt;job&gt;/<br/>video, screenshot")]
    OBS --> OUT
    CLI --> LOG[("output/runs.log")]
```

Every way of starting a run calls the same core. The core does not know who started it.

| Name | Meaning |
|---|---|
| job | The description of what to record, one table in `jobs.toml` |
| run | One execution of a job: open the page, record, save, done |
| recorder | The program that records the video of a job: `obs` or `playwright` |
| output | The files a run writes, under `output/<job>/` |

| Module in `src/muninn/` | What it does |
|---|---|
| `__main__.py` | Reads the command line, loads the job, starts the run, prints errors, writes the line in `output/runs.log`, sets the exit code |
| `jobs.py` | Reads `jobs.toml` and returns a checked `Job`, or raises `JobError` |
| `run.py` | Reads the login, opens the page, has it recorded by OBS or Playwright, saves the files, or raises `RunError` |
| `obs.py` | Controls OBS: selects the window, waits for its picture, records the video, or raises `ObsError` |

## 4 How to use it

OBS must be running (see "Setting up OBS"). In the project folder, in Git Bash:

```bash
.venv-win/Scripts/python -m muninn run kamera
```

`jobs.toml`, `.env` and `output/` are looked up in the folder muninn is started from. The exit code is 0 if the run worked and 1 if it failed.

## 5 Contracts

These are the boundaries the code relies on.

- **`jobs.toml`:** one table per job, `[jobs.<name>]`. Fields: `url` (required), `recorder` (required, `"obs"` or `"playwright"`), `duration_seconds` (required), `viewport_width` and `viewport_height` (required, size of the visible page area in pixels; no effect with `obs`, where the page fills the screen), `selector` (planned, optional, CSS selector of the element to capture instead of the whole page). Unknown fields are an error, and so is `selector` until it is implemented.
- **No passwords in `jobs.toml`.** Jobs that need a login read it from `.env` (gitignored): `<JOB>_USERNAME` and `<JOB>_PASSWORD`, with the job name in capitals and the values in single quotes. If either is missing or empty, the page is opened without a login.
- **OBS password:** `OBS_WEBSOCKET_PASSWORD` in `.env`, also in single quotes.
- **Window title:** with `obs`, the Edge window gets the title `muninn <job>`. This is how OBS finds it.
- **Outputs** go to `output/<job>/` and are not committed (`output/` is gitignored). A run writes one video (`.mp4` with `obs`, `.webm` with `playwright`) and one `.png`, both named after its start in local time: `YYYY-MM-DD_HH-MM-SS`.
- **`output/runs.log`:** one line per run, for all jobs: start in local time, job, and `done` or `failed: <reason>`. The time may differ by a second from the one in the file names. A missing line means that the run never started or was stopped from outside, e.g. by the Task Scheduler after 5 minutes.

## 6 Running

muninn runs on Windows 11, in the browser installed there: Microsoft Edge. The Mac is for editing, version control and collaboration. The Parallels VM uses the same project folder as the Mac, through `Y:`.

- **Windows (Git Bash):** `make setup` creates `.venv-win`, installs the dependencies and the package in editable mode, and downloads Playwright's `ffmpeg`, which writes the video for `playwright`. `make test` runs the tests.
- **Mac:** `make patch`, `make commit-hash` and `make filesdump`. They need no venv.

`make help` lists the targets for the terminal it runs in.

### Setting up a new machine

The machine needs Git with Git Bash, GNU Make, and Python 3.11 or newer. Then, in Git Bash:

```bash
winget install --id OBSProject.OBSStudio -e
cd ~/Projects
git clone https://github.com/fschuhi/muninn.git
cd muninn
make setup
make test
```

`.env` is not in the repo: copy its content from the Mac through the clipboard. Then set up OBS as described below. Later updates of the code come with `git pull`.

### Setting up OBS

muninn controls OBS, but these settings are made once by hand, on every machine:

1. **Settings -> Video:** Base (Canvas) Resolution and Output (Scaled) Resolution both `1920x1080`. If they differ, the video is scaled down and gets blurred.
2. **Tools -> WebSocket Server Settings:** enable the server, keep port `4455` and authentication. The password goes into `.env`.
3. **Sources -> + -> Window Capture:** keep the name `Window Capture`, muninn looks for it. Select any Edge window; muninn selects the right one in every run. Tick Capture Audio, untick Capture Cursor.
4. **Edit -> Transform -> Fit to Screen,** with the source selected and an Edge window in full screen.
5. **Audio Mixer:** mute Desktop Audio and Mic/Aux. Otherwise the sound of the website is recorded twice, and the microphone as well.
6. **Preview:** when everything is set up, right-click the preview and untick Enable Preview. OBS then has less to do and still records.

The recording folder in OBS does not matter: muninn moves the finished video to `output/<job>/`.

### Reaching the T590

The address of the T590 in the home network is `192.168.178.116`. There are two ways to use it from the Mac:

- **VNC (the normal way)** shows a copy of the T590's own screen. The desktop stays where it is, so OBS goes on recording during and after a visit. With the lid closed, this needs the HDMI dummy plug, which pretends to be a monitor; without it, the picture is black.
- **Remote Desktop (only for emergencies)** moves the desktop to the Mac. After disconnecting, OBS gets no picture until someone signs in at the T590 itself.

The T590 can stay locked with its lid closed: muninn still records. It must be signed in, with OBS running.

For VNC, run this in the Mac terminal. It opens Screen Sharing, which is part of macOS:

```bash
open vnc://192.168.178.116
```

The arrow symbol at the top of the Screen Sharing window decides whether shortcuts such as Cmd+Tab go to the T590 or stay on the Mac.

For Remote Desktop, install Windows App (by Microsoft, from the App Store) and add a PC with the address above. The login is the email address and password of the Microsoft account; the PIN does not work. Set the resolution to `1920x1080`, the same as on the T590's own screen: with a smaller one, Windows rearranges the desktop icons.

If a connection fails, check in the Mac terminal:

```bash
ping -c 4 192.168.178.116          # is the T590 awake and in the network?
nc -vz -G 5 192.168.178.116 5900   # does VNC accept connections?
nc -vz -G 5 192.168.178.116 3389   # does Remote Desktop accept connections?
```

These settings are made once, on the T590:

1. **Settings -> Network & internet -> Wi-Fi -> properties of the Wi-Fi:** Private network.
2. **Answer to `ping`:** in a terminal opened as administrator, run `Set-NetFirewallRule -Name "CoreNet-Diag-ICMP4-EchoRequest-In" -Profile Private -Enabled True`.
3. **Settings -> System -> Power & battery:** when plugged in, sleep and hibernate never, and closing the lid does nothing.
4. **VNC:** run `winget install --id GlavSoft.TightVNC -e -i`. Choose Typical, keep the service and the firewall exception, and set a password for Remote Access. VNC uses only its first 8 characters.
5. **Settings -> System -> Remote Desktop:** On. Windows opens the firewall for it.

6. **Settings -> Windows Update -> Advanced options -> Active hours:** Manually, from 17:00 to 11:00. If the pause (see below) runs out unnoticed, a restart after an update should then only happen between 11:00 and 17:00.

Never create a port forwarding (Portfreigabe) in the FRITZ!Box for VNC or Remote Desktop.

### Schedule on the T590

The Windows Task Scheduler starts `kamera` every 30 minutes, at :00 and :30. The task is called `kamera`, like the job, and is in the folder `muninn` of the Task Scheduler Library. Do not call a task `muninn <job>`: OBS finds the Edge window by this title. Settings of the task:

- **General:** Run only when user is logged on. The T590 may be locked.
- **Triggers:** One time, at a full or half hour; repeat every 30 minutes, indefinitely.
- **Actions:** Start a program.
    - Program: `C:\Users\fschu\Projects\muninn\.venv-win\Scripts\python.exe`
    - Arguments: `-m muninn run kamera`
    - Start in: `C:\Users\fschu\Projects\muninn`
- **Settings:** stop the task if it runs longer than 5 minutes; do not start a new instance if it is already running.

### Monthly maintenance of the T590

Windows updates are paused, because after a restart nothing is recorded until someone signs in. The pause lasts at most 5 weeks. Before it ends, through VNC:

1. **Settings -> Windows Update:** resume the updates, install them, restart.
2. Sign in and start OBS.
3. Pause the updates again, until the last date offered.
4. Lock the T590.

### Known limitations

- With `obs`, only one run at a time: a second one switches OBS to its own window and spoils the first recording.
- With `obs`, Windows must be drawing the desktop: a run fails while the desktop belongs to a disconnected Remote Desktop session.
- With `obs`, Edge opens in full screen and must not be minimized during the recording. The video shows the whole page, including empty space beside a picture such as the camera's.
- Playwright records video only as WebM (VP8), with 25 frames per second, a target of 1 Mbit/s, and no sound. These values cannot be changed.
- Playwright records video only of the whole visible page, not of a single element.
