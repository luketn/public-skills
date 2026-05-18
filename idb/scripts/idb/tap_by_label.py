from __future__ import annotations

from tap_by_id import tap_by_id


def tap_by_accessibility_id(*, udid: str | None, accessibility_id: str, dry_run: bool = False) -> bool:
    return tap_by_id(udid=udid, accessibility_id=accessibility_id, dry_run=dry_run)
