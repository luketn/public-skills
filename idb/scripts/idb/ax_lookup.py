from __future__ import annotations

from idb_common import idb_api


def find_node_by_id(*, udid: str | None, accessibility_id: str) -> dict | None:
    target_id = accessibility_id.strip()
    if not target_id:
        return None
    for node in idb_api().describe_all(udid=udid):
        if str(node.get("AXUniqueId") or "") == target_id:
            return node
    return None
