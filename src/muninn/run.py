"""Execute a job: open the page, record it, save a video and a screenshot."""

import shutil
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from dotenv import dotenv_values
from playwright.sync_api import BrowserContext
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import HttpCredentials, Page, ViewportSize, sync_playwright

from muninn.jobs import Job
from muninn.obs import connect_obs, record_video, select_window, wait_for_picture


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
    screenshot_path = output_dir / f"{started_at}.png"

    if job.recorder == "obs":
        record_with_obs(job, output_dir / f"{started_at}.mp4", screenshot_path)
    else:
        record_with_playwright(job, output_dir / f"{started_at}.webm", screenshot_path)


def record_with_obs(job: Job, video_path: Path, screenshot_path: Path) -> None:
    """Show the page in a visible full-screen window and let OBS record this window."""
    window_title = f"muninn {job.name}"

    with connect_obs() as obs, sync_playwright() as playwright:
        # headless=False: OBS can only record a window that is visible.
        browser = playwright.chromium.launch(channel="msedge", headless=False)
        # no_viewport=True: the page takes the size of the window.
        context = browser.new_context(no_viewport=True, http_credentials=load_login(job.name))
        page = open_page(context, job)
        show_full_screen(page, window_title)

        select_window(obs, window_title)
        wait_for_picture(obs, window_title)
        obs_video_path = record_video(obs, job.duration_seconds)

        video_path.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=screenshot_path)
        # OBS saves to the folder that is set in OBS, under a name of its own.
        shutil.move(obs_video_path, video_path)
        browser.close()


def record_with_playwright(job: Job, video_path: Path, screenshot_path: Path) -> None:
    """Record the page with Playwright, in an invisible window with the size given in the job."""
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
        page = open_page(context, job)
        page.wait_for_timeout(job.duration_seconds * 1000)

        video_path.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=screenshot_path)

        # Closing the context completes the video file. Only then can it be saved.
        context.close()
        if page.video is None:
            raise RunError("Playwright did not record a video")
        page.video.save_as(video_path)
        browser.close()


def open_page(context: BrowserContext, job: Job) -> Page:
    """Open the job's page, or raise RunError saying why the site did not deliver it."""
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
    return page


def show_full_screen(page: Page, window_title: str) -> None:
    """Switch the window to full screen and give it a title by which OBS can find it."""
    # Full screen, like F11. Playwright has no command for it, so we ask the browser directly.
    browser_session = page.context.new_cdp_session(page)
    window_id = browser_session.send("Browser.getWindowForTarget")["windowId"]
    browser_session.send("Browser.setWindowBounds", {"windowId": window_id, "bounds": {"windowState": "fullscreen"}})

    # The title can only be set once the page has content.
    page.locator("body").wait_for(state="attached")
    page.evaluate("title => { document.title = title }", window_title)
    # Edge needs a moment to show the new title on the window.
    page.wait_for_timeout(1000)
