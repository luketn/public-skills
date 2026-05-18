from __future__ import annotations

from typing import Any

from idb_common import idb_api


def list_controls_payload(
    *,
    udid: str | None,
    include_all: bool = False,
    role: str = "",
    contains: str = "",
) -> dict[str, Any]:
    api = idb_api()

    def to_record(node: Any) -> dict[str, Any] | None:
        frame = node.frame
        if frame is None:
            return None
        node_role = node.role
        role_lower = node_role.strip().lower()
        interactive = api.is_interactive_role(node_role)

        if not include_all and not interactive:
            return None
        if not include_all and not node.enabled:
            return None

        if role_lower in {"text field", "secure text field"}:
            kind = "text_enterable"
        elif interactive:
            kind = "clickable"
        else:
            kind = "non_interactive"

        return {
            "id": node.unique_id,
            "enabled": node.enabled,
            "kind": kind,
            "role": node_role,
            "type": str(node.raw.get("type") or ""),
            "label": node.label,
            "help": str(node.raw.get("help") or ""),
            "frame": {
                "x": frame["x"],
                "y": frame["y"],
                "width": frame["width"],
                "height": frame["height"],
                "centerX": frame["x"] + (frame["width"] / 2),
                "centerY": frame["y"] + (frame["height"] / 2),
            },
        }

    role_filter = role.strip().lower()
    contains_filter = contains.strip().lower()
    nodes = api.normalize_nodes(api.describe_all(udid=udid or None))

    controls: list[dict[str, Any]] = []
    for node in nodes:
        record = to_record(node)
        if record is None:
            continue
        if role_filter and record["role"].strip().lower() != role_filter:
            continue
        if contains_filter:
            hay = (record["label"] + " " + record["id"]).lower()
            if contains_filter not in hay:
                continue
        controls.append(record)
    return {"controls": controls}
