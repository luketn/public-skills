from __future__ import annotations

from idb_common import idb_api


def tap_by_id(
    *,
    udid: str | None,
    accessibility_id: str,
    dry_run: bool = False,
) -> bool:
    target_id = accessibility_id.strip()
    if not target_id:
        return False
    api = idb_api()
    for node in api.describe_all(udid=udid):
        if str(node.get("AXUniqueId") or "") != target_id:
            continue
        frame = node.get("frame")
        if not isinstance(frame, dict):
            return False
        try:
            x = float(frame.get("x", 0))
            y = float(frame.get("y", 0))
            w = float(frame.get("width", 0))
            h = float(frame.get("height", 0))
        except (TypeError, ValueError):
            return False
        if w <= 0 or h <= 0:
            return False
        if dry_run:
            return True
        api.tap(int(x + (w / 2)), int(y + (h / 2)), udid=udid)
        return True
    return False
