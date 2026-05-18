#!/usr/bin/env python3
from __future__ import annotations

import subprocess
from pathlib import Path


def capture_simctl_screenshot(path: Path, udid: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        ["xcrun", "simctl", "io", udid, "screenshot", str(path)],
        text=True,
        capture_output=True,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise RuntimeError(detail or f"simctl screenshot failed for {udid}")
    if not path.exists() or path.stat().st_size <= 0:
        raise RuntimeError("simctl screenshot produced no output")
