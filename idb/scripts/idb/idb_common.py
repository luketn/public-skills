from __future__ import annotations

import asyncio
import json
import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Awaitable, Callable

try:
    from idb.grpc.management import ClientManager
except Exception:  # noqa: BLE001
    ClientManager = None  # type: ignore[assignment]


class _IdbError(RuntimeError):
    pass


@dataclass
class _Node:
    raw: dict[str, Any]

    @property
    def label(self) -> str:
        return str(self.raw.get("AXLabel") or "")

    @property
    def unique_id(self) -> str:
        return str(self.raw.get("AXUniqueId") or "")

    @property
    def role(self) -> str:
        return str(self.raw.get("role_description") or "")

    @property
    def value(self) -> str:
        return str(self.raw.get("AXValue") or "")

    @property
    def enabled(self) -> bool:
        return bool(self.raw.get("enabled", False))

    @property
    def frame(self) -> dict[str, float] | None:
        frame = self.raw.get("frame")
        if not isinstance(frame, dict):
            return None
        try:
            x = float(frame.get("x", 0))
            y = float(frame.get("y", 0))
            w = float(frame.get("width", 0))
            h = float(frame.get("height", 0))
        except (TypeError, ValueError):
            return None
        return {"x": x, "y": y, "width": w, "height": h}

    def center(self) -> tuple[int, int] | None:
        frame = self.frame
        if not frame:
            return None
        if frame["width"] <= 0 or frame["height"] <= 0:
            return None
        return int(frame["x"] + (frame["width"] / 2)), int(frame["y"] + (frame["height"] / 2))


class _IdbAPI:
    def __init__(self) -> None:
        if ClientManager is None:
            raise _IdbError("idb Python SDK is not installed")
        companion_path = (
            os.environ.get("IDB_COMPANION")
            or shutil.which("idb_companion")
            or shutil.which("idb_companion.exe")
        )
        if not companion_path:
            raise _IdbError("idb_companion executable not found in PATH")
        self._manager = ClientManager(companion_path=companion_path)
        # Some environments take longer to respond to IDB accessibility/screenshot calls.
        timeout_raw = os.environ.get("IDB_TIMEOUT_S", "60")
        try:
            self._timeout_s = max(1.0, float(timeout_raw))
        except ValueError:
            self._timeout_s = 60.0

    def _run(self, coro: Awaitable[Any]) -> Any:
        try:
            return asyncio.run(asyncio.wait_for(coro, timeout=self._timeout_s))
        except TimeoutError as exc:
            raise _IdbError(f"IDB operation timed out after {self._timeout_s:.1f}s") from exc
        except Exception as exc:  # noqa: BLE001
            raise _IdbError(str(exc)) from exc

    @staticmethod
    def _is_booted_simulator(target: Any) -> bool:
        state = str(getattr(target, "state", "") or "").strip().lower()
        target_type = str(getattr(target, "target_type", "") or "").strip().lower()
        return state == "booted" and target_type.endswith("simulator")

    async def _resolve_udid_async(self, requested_udid: str | None) -> str:
        if requested_udid:
            return requested_udid
        targets = await self._manager.list_targets()
        udids = [
            str(getattr(t, "udid", "") or "")
            for t in targets
            if self._is_booted_simulator(t)
        ]
        udids = [u for u in udids if u]
        if len(udids) == 1:
            return udids[0]
        raise _IdbError("No unique booted simulator found. Provide udid explicitly.")

    async def _with_client_async(
        self,
        udid: str | None,
        fn: Callable[[Any], Awaitable[Any]],
    ) -> Any:
        resolved_udid = await self._resolve_udid_async(udid)
        async with self._manager.from_udid(resolved_udid) as client:
            return await fn(client)

    def list_targets(self) -> list[Any]:
        return self._run(self._manager.list_targets())

    def resolve_booted_simulator_udid(self, device_name: str) -> str:
        targets = self.list_targets()
        booted: list[tuple[str, str]] = []
        for target in targets:
            if not self._is_booted_simulator(target):
                continue
            name = str(getattr(target, "name", "") or "")
            udid = str(getattr(target, "udid", "") or "")
            if not udid:
                continue
            booted.append((name, udid))
            if name == device_name:
                return udid
        if len(booted) == 1:
            return booted[0][1]
        raise _IdbError(f"No unique booted simulator found for '{device_name}'.")

    def describe_all(self, *, udid: str | None = None) -> list[dict[str, Any]]:
        payload = self._run(
            self._with_client_async(
                udid,
                lambda client: client.accessibility_info(point=None, nested=True),
            )
        )
        raw_nodes = json.loads(payload.json)
        if not isinstance(raw_nodes, list):
            raise _IdbError("Unexpected accessibility payload: expected list")
        return self._flatten_nodes(raw_nodes)

    def tap(self, x: int, y: int, *, udid: str | None = None) -> None:
        self._run(self._with_client_async(udid, lambda client: client.tap(float(x), float(y))))

    def text(self, value: str, *, udid: str | None = None) -> None:
        self._run(self._with_client_async(udid, lambda client: client.text(value)))

    def screenshot(self, path: str | Path, *, udid: str | None = None) -> None:
        output_path = Path(path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        data = self._run(self._with_client_async(udid, lambda client: client.screenshot()))
        output_path.write_bytes(data)

    def normalize_nodes(self, raw_nodes: list[dict[str, Any]]) -> list[_Node]:
        return [_Node(raw=n) for n in raw_nodes]

    def _flatten_nodes(self, nodes: list[dict[str, Any]]) -> list[dict[str, Any]]:
        flattened: list[dict[str, Any]] = []

        def visit(node: dict[str, Any]) -> None:
            flattened.append(node)
            children = node.get("children")
            if not isinstance(children, list):
                return
            for child in children:
                if isinstance(child, dict):
                    visit(child)

        for node in nodes:
            if isinstance(node, dict):
                visit(node)
        return flattened

    def is_interactive_role(self, role: str) -> bool:
        normalized = role.strip().lower()
        return normalized in {
            "button",
            "pop up button",
            "tab group",
            "radio button",
            "checkbox",
            "switch",
            "text field",
            "secure text field",
        }


_API = _IdbAPI()


def idb_api() -> _IdbAPI:
    return _API
