from __future__ import annotations

import time

from idb_common import idb_api
from tap_by_id import tap_by_id


def select_dropdown_option_by_id(
    *,
    udid: str | None,
    menu_id: str,
    option_id: str,
) -> bool:
    if not tap_by_id(udid=udid, accessibility_id=menu_id):
        return False
    deadline = time.time() + 1.0
    while time.time() < deadline:
        if tap_by_id(udid=udid, accessibility_id=option_id):
            return True
    return False


def select_menu_option(
    *,
    udid: str | None,
    menu_id: str,
    option_prefix: str,
    option_name: str = "",
    option_id: int = 0,
    open_timeout_s: float = 4.0,
    options_timeout_s: float = 4.0,
    expected_value: str = "",
) -> bool:
    expected_normalized = expected_value.strip().lower()

    def menu_selected_value() -> str:
        for node in idb_api().describe_all(udid=udid):
            if str(node.get("AXUniqueId") or "") != menu_id:
                continue
            raw_value = str(node.get("AXValue") or "").strip()
            if raw_value:
                return raw_value
            raw_label = str(node.get("AXLabel") or "").strip()
            if "," in raw_label:
                return raw_label.split(",", 1)[1].strip()
            return raw_label
        return ""

    def is_expected_selected() -> bool:
        if not expected_normalized:
            return False
        return menu_selected_value().strip().lower() == expected_normalized

    if is_expected_selected():
        return True

    open_deadline = time.time() + open_timeout_s
    opened = False
    while time.time() < open_deadline:
        if tap_by_id(udid=udid, accessibility_id=menu_id):
            opened = True
            break
    if not opened:
        return False

    target_option_id = option_id
    if target_option_id <= 0 and option_name.strip():
        needle = option_name.strip().lower()
        options_deadline = time.time() + options_timeout_s
        while time.time() < options_deadline:
            exact: list[int] = []
            partial: list[int] = []
            for node in idb_api().describe_all(udid=udid):
                node_id = str(node.get("AXUniqueId") or "")
                if not node_id.startswith(f"{option_prefix}."):
                    continue
                try:
                    numeric_id = int(node_id.removeprefix(f"{option_prefix}."))
                except ValueError:
                    continue
                label = str(node.get("AXLabel") or "").strip().lower()
                value = str(node.get("AXValue") or "").strip().lower()
                hay = f"{label} {value}".strip()
                if needle == label or needle == value or needle == hay:
                    exact.append(numeric_id)
                elif needle in hay:
                    partial.append(numeric_id)
            if exact:
                target_option_id = sorted(set(exact))[0]
                break
            if partial:
                target_option_id = sorted(set(partial))[0]
                break

    if target_option_id <= 0:
        return False

    select_deadline = time.time() + 2.0
    while time.time() < select_deadline:
        if tap_by_id(udid=udid, accessibility_id=f"{option_prefix}.{target_option_id}"):
            if not expected_normalized:
                return True
            if is_expected_selected():
                return True
    return False
