"""Experiment: control OBS from Python. OBS must be running, with its WebSocket server enabled.

Start it in the project folder: .venv-win/Scripts/python tools/obs_experiment.py
"""

from pathlib import Path

from playwright.sync_api import sync_playwright

from muninn.jobs import load_job
from muninn.obs import connect_obs, record_video, select_window, wait_for_picture
from muninn.run import load_login

RECORDING_SECONDS = 10

# Only this window has this title, so OBS can find it among all the others.
WINDOW_TITLE = "muninn kamera"


def main() -> None:
    """Open the camera in Edge, record what OBS shows for RECORDING_SECONDS, and print where the video is."""
    job = load_job("kamera", Path("jobs.toml"))

    with sync_playwright() as playwright:
        # headless=False: OBS can only record a window that is visible.
        browser = playwright.chromium.launch(channel="msedge", headless=False)
        # no_viewport=True: the page takes the size of the window.
        context = browser.new_context(no_viewport=True, http_credentials=load_login(job.name))
        page = context.new_page()
        # "commit" = continue once the site starts answering. A camera stream never finishes loading.
        page.goto(job.url, wait_until="commit")
        page.locator("img").wait_for()

        # Full screen, like F11. Playwright has no command for it, so we ask the browser directly.
        browser_session = context.new_cdp_session(page)
        window_id = browser_session.send("Browser.getWindowForTarget")["windowId"]
        browser_session.send(
            "Browser.setWindowBounds", {"windowId": window_id, "bounds": {"windowState": "fullscreen"}}
        )
        page.evaluate("title => { document.title = title }", WINDOW_TITLE)
        # Edge needs a moment to show the new title on the window.
        page.wait_for_timeout(1000)

        with connect_obs() as obs:
            print(f"Connected to OBS {obs.get_version().obs_version}")
            select_window(obs, WINDOW_TITLE)
            wait_for_picture(obs, WINDOW_TITLE)
            print(f"Recording for {RECORDING_SECONDS} seconds ...")
            video_path = record_video(obs, RECORDING_SECONDS)
            print(f"Video: {video_path}")

        browser.close()


if __name__ == "__main__":
    main()
