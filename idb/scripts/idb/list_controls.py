from __future__ import annotations

from list_controls_json import list_controls_payload


def list_controls_table(
    *,
    udid: str | None,
    include_all: bool = False,
    role: str = "",
    contains: str = "",
    limit: int = 200,
) -> str:
    if limit < 1:
        raise ValueError("limit must be a positive integer")

    payload = list_controls_payload(
        udid=udid,
        include_all=include_all,
        role=role,
        contains=contains,
    )
    controls = payload.get("controls", [])[:limit]

    lines = ["\t".join(["idx", "kind", "role", "enabled", "id", "label", "center"])]
    for idx, control in enumerate(controls, start=1):
        frame = control.get("frame", {})
        center_x = int(float(frame.get("centerX", 0)))
        center_y = int(float(frame.get("centerY", 0)))
        lines.append(
            "\t".join(
                [
                    str(idx),
                    str(control.get("kind", "")),
                    str(control.get("role", "")),
                    str(control.get("enabled", False)).lower(),
                    str(control.get("id", "")),
                    str(control.get("label", "")),
                    f"({center_x},{center_y})",
                ]
            )
        )
    return "\n".join(lines)
