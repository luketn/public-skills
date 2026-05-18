#!/usr/bin/env python3
from __future__ import annotations

import time

from idb_common import idb_api


def _is_booted_simulator(target: object) -> bool:
    state = str(getattr(target, "state", "") or "").strip().lower()
    target_type = str(getattr(target, "target_type", "") or "").strip().lower()
    return state == "booted" and target_type.endswith("simulator")


def _candidate_udids(device_name: str) -> tuple[list[str], list[str]]:
    needle = device_name.strip()
    exact: list[str] = []
    fallback: list[str] = []
    for target in idb_api().list_targets():
        if not _is_booted_simulator(target):
            continue
        udid = str(getattr(target, "udid", "") or "").strip()
        if not udid:
            continue
        name = str(getattr(target, "name", "") or "").strip()
        if name == needle:
            exact.append(udid)
        else:
            fallback.append(udid)
    return sorted(set(exact)), sorted(set(fallback))


def resolve_booted_simulator_udid(
    device_name: str,
    timeout_s: float = 20.0,
    poll_interval_s: float = 0.25,
) -> str:
    deadline = time.time() + timeout_s
    last_error: str | None = None
    while time.time() < deadline:
        exact, fallback = _candidate_udids(device_name)
        if len(exact) == 1:
            return exact[0]
        if len(exact) > 1:
            return exact[0]
        if len(fallback) == 1:
            return fallback[0]
        if len(fallback) > 1:
            last_error = f"Multiple booted simulators visible to IDB: {', '.join(fallback)}"
        else:
            last_error = f"No booted simulator visible to IDB for '{device_name}'."
        time.sleep(poll_interval_s)
    raise RuntimeError(last_error or f"Unable to resolve simulator UDID for '{device_name}'.")
