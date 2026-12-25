"""Experiment: control OBS from Python. OBS must be running, with its WebSocket server enabled.

Start it in the project folder: .venv-win/Scripts/python tools/obs_experiment.py
"""

import time
from pathlib import Path

from dotenv import dotenv_values
from obsws_python import ReqClient
from playwright.sync_api import sync_playwright

from muninn.jobs import load_job
from muninn.run import load_login

RECORDING_SECONDS = 10

# How long OBS may take to show the picture of the window.
PICTURE_TIMEOUT_SECONDS = 10

# Only this window has this title, so OBS can find it among all the others.
WINDOW_TITLE = "muninn kamera"

# The name of the source in OBS, as shown in its Sources list.
SOURCE_NAME = "Window Capture"


def main() -> None:
    """Open the camera in Edge, record what OBS shows for RECORDING_SECONDS, and print where the video is."""
    job = load_job("kamera", Path("jobs.toml"))

    # interpolate=False: a password containing ${...} must stay exactly as written.
    password = dotenv_values(".env", interpolate=False)["OBS_WEBSOCKET_PASSWORD"]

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

        # Without a timeout, Python would wait forever if OBS does not answer.
        with ReqClient(host="localhost", port=4455, password=password, timeout=5) as obs:
            print(f"Connected to OBS {obs.get_version().obs_version}")

            # The same list as in OBS: Properties of the source -> Window.
            windows = obs.get_input_properties_list_property_items(SOURCE_NAME, "window").property_items
            window = next((item for item in windows if WINDOW_TITLE in item["itemName"]), None)
            if window is None:
                raise SystemExit(f"OBS does not see a window with the title '{WINDOW_TITLE}'")
            # overlay=True: change only the window and keep the other settings of the source.
            obs.set_input_settings(SOURCE_NAME, {"window": window["itemValue"]}, overlay=True)
            print(f"Window: {window['itemName']}")

            # As long as OBS has no picture of the window, the width of the source is 0.
            scene_name = obs.get_current_program_scene().scene_name
            scene_item_id = obs.get_scene_item_id(scene_name, SOURCE_NAME).scene_item_id
            give_up_at = time.monotonic() + PICTURE_TIMEOUT_SECONDS
            while True:
                transform = obs.get_scene_item_transform(scene_name, scene_item_id).scene_item_transform
                if transform["sourceWidth"] > 0:
                    break
                if time.monotonic() > give_up_at:
                    raise SystemExit(f"OBS shows no picture of the window after {PICTURE_TIMEOUT_SECONDS} seconds")
                time.sleep(0.2)
            print(f"Picture: {transform['sourceWidth']:.0f} x {transform['sourceHeight']:.0f}")

            obs.start_record()
            print(f"Recording for {RECORDING_SECONDS} seconds ...")
            try:
                time.sleep(RECORDING_SECONDS)
            finally:
                # Also after Ctrl+C: otherwise OBS would go on recording.
                video_path = obs.stop_record().output_path
            print(f"Video: {video_path}")

        browser.close()


if __name__ == "__main__":
    main()
