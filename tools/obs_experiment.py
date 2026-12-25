"""Experiment: control OBS from Python. OBS must be running, with its WebSocket server enabled.

Start it in the project folder: .venv-win/Scripts/python tools/obs_experiment.py
"""

import ctypes
import time
from ctypes import wintypes
from pathlib import Path

from dotenv import dotenv_values
from obsws_python import ReqClient
from playwright.sync_api import sync_playwright

from muninn.jobs import load_job
from muninn.run import load_login

RECORDING_SECONDS = 10

# How long OBS may take to show the picture of the window.
PICTURE_TIMEOUT_SECONDS = 10

# If there is no picture after this time, look for the window again: its title may have changed.
SELECT_AGAIN_SECONDS = 2

# Only this window has this title, so OBS can find it among all the others.
WINDOW_TITLE = "muninn kamera"

# The name of the source in OBS, as shown in its Sources list.
SOURCE_NAME = "Window Capture"


def select_window(obs: ReqClient) -> None:
    """Find our window in the window list of OBS and select it in the source."""
    # The same list as in OBS: Properties of the source -> Window.
    windows = obs.get_input_properties_list_property_items(SOURCE_NAME, "window").property_items
    # OBS keeps the window selected last in the list even if it no longer exists, but not as enabled.
    window = next((item for item in windows if item["itemEnabled"] and WINDOW_TITLE in item["itemName"]), None)
    if window is None:
        raise SystemExit(f"OBS does not see a window with the title '{WINDOW_TITLE}'")
    # overlay=True: change only the window and keep the other settings of the source.
    obs.set_input_settings(SOURCE_NAME, {"window": window["itemValue"]}, overlay=True)
    print(f"Window: {window['itemName']}")


def print_window_state(obs: ReqClient) -> None:
    """Print what OBS and Windows know about the Edge windows, to find out why OBS shows no picture."""
    source = obs.get_source_active(SOURCE_NAME)
    selected_window = obs.get_input_settings(SOURCE_NAME).input_settings["window"]
    print("--- Window state ---")
    # !a: print invisible characters in titles as codes, e.g. \u200b.
    print(f"OBS: selected window: {selected_window!a}")
    print(f"OBS: source active: {source.video_active}, showing: {source.video_showing}")

    user32 = ctypes.WinDLL("user32")
    dwmapi = ctypes.WinDLL("dwmapi")
    user32.GetForegroundWindow.restype = wintypes.HWND
    foreground_window = user32.GetForegroundWindow()

    def print_if_relevant(window: int, _: int) -> bool:
        """Print one window if it is in front or may belong to Edge. Return True, so that Windows continues."""
        handle = wintypes.HWND(window)
        text = ctypes.create_unicode_buffer(512)
        user32.GetWindowTextW(handle, text, 512)
        title = text.value
        user32.GetClassNameW(handle, text, 512)
        window_class = text.value
        visible = bool(user32.IsWindowVisible(handle))

        # Edge has many invisible helper windows. OBS ignores them, so only ours is interesting then.
        if window == foreground_window or (
            window_class.startswith("Chrome_WidgetWin") and (visible or WINDOW_TITLE in title)
        ):
            minimized = bool(user32.IsIconic(handle))
            # Cloaked = Windows hides the window although it counts as visible, e.g. on another virtual desktop.
            cloaked = wintypes.DWORD(0)
            dwmwa_cloaked = wintypes.DWORD(14)
            dwmapi.DwmGetWindowAttribute(handle, dwmwa_cloaked, ctypes.byref(cloaked), ctypes.sizeof(cloaked))
            area = wintypes.RECT()
            user32.GetClientRect(handle, ctypes.byref(area))
            print(f"Windows: {title!a} ({window_class})")
            print(
                f"    visible: {visible}, minimized: {minimized}, cloaked: {cloaked.value}, "
                f"in front: {window == foreground_window}, size: {area.right} x {area.bottom}"
            )
        return True

    window_callback = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    user32.EnumWindows(window_callback(print_if_relevant), wintypes.LPARAM(0))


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

            select_window(obs)

            # As long as OBS has no picture of the window, the width of the source is 0.
            scene_name = obs.get_current_program_scene().scene_name
            scene_item_id = obs.get_scene_item_id(scene_name, SOURCE_NAME).scene_item_id
            give_up_at = time.monotonic() + PICTURE_TIMEOUT_SECONDS
            select_again_at = time.monotonic() + SELECT_AGAIN_SECONDS
            while True:
                transform = obs.get_scene_item_transform(scene_name, scene_item_id).scene_item_transform
                if transform["sourceWidth"] > 0:
                    break
                if time.monotonic() > give_up_at:
                    print_window_state(obs)
                    raise SystemExit(f"OBS shows no picture of the window after {PICTURE_TIMEOUT_SECONDS} seconds")
                if time.monotonic() > select_again_at:
                    # OBS compares the whole title, and it contains the name of the Edge profile.
                    # Edge renames the profile shortly after the start, so OBS may look for the old title.
                    select_window(obs)
                    select_again_at = time.monotonic() + SELECT_AGAIN_SECONDS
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
