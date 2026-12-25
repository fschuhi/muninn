"""Control OBS: select the window to record, wait for its picture, record a video."""

import ctypes
import logging
import time
from ctypes import wintypes
from pathlib import Path

from dotenv import dotenv_values
from obsws_python import ReqClient
from obsws_python.error import OBSSDKError

# The name of the source in OBS, as shown in its Sources list.
SOURCE_NAME = "Window Capture"

# How long OBS may take to show the picture of the window.
PICTURE_TIMEOUT_SECONDS = 10

# If there is no picture after this time, look for the window again: its title may have changed.
SELECT_AGAIN_SECONDS = 2

# How long OBS may take to finish the video after the recording has stopped.
VIDEO_TIMEOUT_SECONDS = 30

# obsws_python prints a long report for every error, although it also raises the error. ObsError says it shorter.
logging.getLogger("obsws_python").setLevel(logging.CRITICAL)


class ObsError(Exception):
    """OBS cannot record. The message is meant to be shown on the command line as it is."""


def connect_obs() -> ReqClient:
    """Connect to OBS on this computer. Use it in a with statement, which also closes the connection."""
    # interpolate=False: a password containing ${...} must stay exactly as written.
    password = dotenv_values(".env", interpolate=False).get("OBS_WEBSOCKET_PASSWORD")
    if not password:
        raise ObsError("OBS_WEBSOCKET_PASSWORD is missing in .env")
    try:
        # Without a timeout, Python would wait forever if OBS does not answer.
        return ReqClient(host="localhost", port=4455, password=password, timeout=5)
    except OSError as error:
        raise ObsError("Could not reach OBS. Is it running, with its WebSocket server enabled?") from error
    except OBSSDKError as error:
        raise ObsError("OBS refused the connection. Check OBS_WEBSOCKET_PASSWORD in .env") from error


def select_window(obs: ReqClient, window_title: str) -> None:
    """Select the window in the source. window_title may be a part of the full title."""
    # The same list as in OBS: Properties of the source -> Window.
    windows = obs.get_input_properties_list_property_items(SOURCE_NAME, "window").property_items
    # OBS keeps the window selected last in the list even if it no longer exists, but not as enabled.
    window = next((item for item in windows if item["itemEnabled"] and window_title in item["itemName"]), None)
    if window is None:
        raise ObsError(f"OBS does not see a window with the title '{window_title}'")
    # overlay=True: change only the window and keep the other settings of the source.
    obs.set_input_settings(SOURCE_NAME, {"window": window["itemValue"]}, overlay=True)


def wait_for_picture(obs: ReqClient, window_title: str) -> None:
    """Return as soon as OBS shows the picture of the selected window."""
    scene_name = obs.get_current_program_scene().scene_name
    scene_item_id = obs.get_scene_item_id(scene_name, SOURCE_NAME).scene_item_id
    give_up_at = time.monotonic() + PICTURE_TIMEOUT_SECONDS
    select_again_at = time.monotonic() + SELECT_AGAIN_SECONDS
    while True:
        # As long as OBS has no picture of the window, the width of the source is 0.
        transform = obs.get_scene_item_transform(scene_name, scene_item_id).scene_item_transform
        if transform["sourceWidth"] > 0:
            return
        if time.monotonic() > give_up_at:
            print_window_state(obs, window_title)
            raise ObsError(f"OBS shows no picture of the window after {PICTURE_TIMEOUT_SECONDS} seconds")
        if time.monotonic() > select_again_at:
            # OBS compares the whole title, and it contains the name of the Edge profile.
            # Edge renames the profile shortly after the start, so OBS may look for the old title.
            select_window(obs, window_title)
            select_again_at = time.monotonic() + SELECT_AGAIN_SECONDS
        time.sleep(0.2)


def record_video(obs: ReqClient, duration_seconds: int) -> Path:
    """Record what OBS shows and return the path of the video, in the folder that is set in OBS."""
    obs.start_record()
    try:
        time.sleep(duration_seconds)
    finally:
        # Also after Ctrl+C: otherwise OBS would go on recording.
        video_path = obs.stop_record().output_path

    # OBS answers at once but still writes the end of the video. Only a finished video can be moved.
    give_up_at = time.monotonic() + VIDEO_TIMEOUT_SECONDS
    while obs.get_record_status().output_active:
        if time.monotonic() > give_up_at:
            raise ObsError(f"OBS did not finish the video {video_path} within {VIDEO_TIMEOUT_SECONDS} seconds")
        time.sleep(0.1)
    return Path(video_path)


def print_window_state(obs: ReqClient, window_title: str) -> None:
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
            window_class.startswith("Chrome_WidgetWin") and (visible or window_title in title)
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
