"""Experiment: control OBS from Python. OBS must be running, with its WebSocket server enabled.

Start it in the project folder: .venv-win/Scripts/python tools/obs_experiment.py
"""

import time

from dotenv import dotenv_values
from obsws_python import ReqClient

RECORDING_SECONDS = 10


def main() -> None:
    """Connect to OBS, record what it shows for RECORDING_SECONDS, and print where the video is."""
    # interpolate=False: a password containing ${...} must stay exactly as written.
    password = dotenv_values(".env", interpolate=False)["OBS_WEBSOCKET_PASSWORD"]

    # Without a timeout, Python would wait forever if OBS does not answer.
    with ReqClient(host="localhost", port=4455, password=password, timeout=5) as obs:
        print(f"Connected to OBS {obs.get_version().obs_version}")

        obs.start_record()
        print(f"Recording for {RECORDING_SECONDS} seconds ...")
        try:
            time.sleep(RECORDING_SECONDS)
        finally:
            # Also after Ctrl+C: otherwise OBS would go on recording.
            video_path = obs.stop_record().output_path
        print(f"Video: {video_path}")


if __name__ == "__main__":
    main()
