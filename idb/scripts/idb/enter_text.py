from __future__ import annotations

from ax_lookup import find_node_by_id
from idb_common import idb_api


def enter_text_in_field_by_id(*, udid: str | None, field_id: str, value: str) -> bool:
    node = find_node_by_id(udid=udid, accessibility_id=field_id)
    if node is None:
        return False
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

    api = idb_api()
    api.tap(int(x + (w / 2)), int(y + (h / 2)), udid=udid)
    api.text(value, udid=udid)
    return True
