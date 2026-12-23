"""Execute a job: open the page, record it, save a video and a screenshot."""

from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from dotenv import dotenv_values
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import HttpCredentials, ViewportSize, sync_playwright

from muninn.jobs import Job


class RunError(Exception):
    """A run failed. The message is meant to be shown on the command line as it is."""


def load_login(job_name: str) -> HttpCredentials | None:
    """Return the login for a job from .env, or None if there is none."""
    # interpolate=False: a password containing ${...} must stay exactly as written.
    env_values = dotenv_values(".env", interpolate=False)
    username = env_values.get(f"{job_name.upper()}_USERNAME")
    password = env_values.get(f"{job_name.upper()}_PASSWORD")
    if not username or not password:
        return None
    return {"username": username, "password": password}


def run(job: Job) -> None:
    """Record the job's page and write one video and one screenshot to output/<job>/."""
    # No colons in the time: Windows does not allow them in file names.
    started_at = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    output_dir = Path("output") / job.name
    video_path = output_dir / f"{started_at}.webm"
    screenshot_path = output_dir / f"{started_at}.png"

    viewport: ViewportSize = {"width": job.viewport_width, "height": job.viewport_height}

    # Playwright chooses the video's file name itself, so it records into a temporary folder first.
    with TemporaryDirectory() as temp_dir, sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge")
        context = browser.new_context(
            viewport=viewport,
            http_credentials=load_login(job.name),
            record_video_dir=temp_dir,
            # Without an explicit size, Playwright scales the video down.
            record_video_size=viewport,
        )
        page = context.new_page()

        try:
            # "commit" = continue once the site starts answering. A camera stream never finishes loading.
            response = page.goto(job.url, wait_until="commit")
        except PlaywrightError as error:
            raise RunError(f"Could not open {job.url}: {error.message}") from error
        if response is not None and response.status == 401:
            raise RunError(f"Login refused by {job.url}. Check the entries for '{job.name}' in .env")
        if response is not None and not response.ok:
            raise RunError(f"{job.url} answered with HTTP status {response.status}")

        page.wait_for_timeout(job.duration_seconds * 1000)

        output_dir.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=screenshot_path)

        # Closing the context completes the video file. Only then can it be saved.
        context.close()
        if page.video is None:
            raise RunError("Playwright did not record a video")
        page.video.save_as(video_path)
        browser.close()
