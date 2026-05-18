#!/usr/bin/env python3
from __future__ import annotations

import time
from pathlib import Path

from capture_simctl_screenshot import capture_simctl_screenshot
from idb_common import idb_api


def capture_screenshot(path: Path, udid: str, retries: int = 2, retry_delay_s: float = 0.2) -> None:
    _ = retry_delay_s
    api = idb_api()
    path.parent.mkdir(parents=True, exist_ok=True)
    attempts = max(1, retries)
    deadline = time.time() + max(1.5, attempts * 0.75)
    attempt = 0
    last_error = ""
    while time.time() < deadline:
        attempt += 1
        try:
            api.screenshot(path, udid=udid)
            if path.exists() and path.stat().st_size > 0:
                return
        except Exception as exc:  # noqa: BLE001
            last_error = str(exc)
        if attempt >= attempts and path.exists() and path.stat().st_size > 0:
            return

    # On some runtimes idb companion returns "No Image available to encode".
    # simctl still captures reliably from the same simulator framebuffer.
    capture_simctl_screenshot(path=path, udid=udid)
    if path.exists() and path.stat().st_size > 0:
        return
    raise RuntimeError(f"Failed to capture screenshot via idb/simctl: {path} ({last_error})")
