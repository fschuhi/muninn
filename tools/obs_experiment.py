"""Experiment: control OBS from Python. OBS must be running, with its WebSocket server enabled.

Start it in the project folder: .venv-win/Scripts/python tools/obs_experiment.py
"""

from dotenv import dotenv_values
from obsws_python import ReqClient


def main() -> None:
    """Connect to OBS and print its version."""
    # interpolate=False: a password containing ${...} must stay exactly as written.
    password = dotenv_values(".env", interpolate=False)["OBS_WEBSOCKET_PASSWORD"]

    # Without a timeout, Python would wait forever if OBS does not answer.
    with ReqClient(host="localhost", port=4455, password=password, timeout=5) as obs:
        print(f"Connected to OBS {obs.get_version().obs_version}")


if __name__ == "__main__":
    main()
