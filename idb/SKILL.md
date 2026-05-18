---
name: idb
description: Drive iOS simulator/device automation with Facebook IDB using bundled Python helper functions.
---

# IDB Python Skill

Use this skill whenever a task needs simulator UI tapping, typing, screenshots, or accessibility tree inspection.

## Source of Truth

- Helpers live in `scripts/idb/*.py`.
- These modules are function-first (no `.sh` wrappers, no helper CLI argument parsing).
- Use Python imports and function calls directly.

## Required Pattern

1. Set `PYTHONPATH=scripts/idb`.
2. Import helper functions/modules.
3. Call functions directly.

Example:

```bash
PYTHONPATH=scripts/idb python3 - <<'PY'
from idb_common import idb_api
api = idb_api()
targets = api.list_targets()
print(targets)
PY
```

## Setup

Use the Python setup helper:

```bash
PYTHONPATH=scripts/idb python3 - <<'PY'
from setup_idb import setup_idb_environment
setup_idb_environment()
PY
```

## Common Operations

List targets and resolve UDID:

```bash
PYTHONPATH=scripts/idb python3 - <<'PY'
from idb_common import idb_api
api = idb_api()
print(api.list_targets())
print(api.resolve_booted_simulator_udid("iPhone 17"))
PY
```

Tap by accessibility identifier:

```bash
PYTHONPATH=scripts/idb python3 - <<'PY'
from tap_by_label import tap_by_accessibility_id
tap_by_accessibility_id(udid=None, accessibility_id="example.primaryButton")
PY
```

Enter text in a field by accessibility identifier:

```bash
PYTHONPATH=scripts/idb python3 - <<'PY'
from enter_text import enter_text_in_field_by_id
enter_text_in_field_by_id(udid=None, field_id="example.nameField", value="Automation 123")
PY
```

Select a menu option by identifier:

```bash
PYTHONPATH=scripts/idb python3 - <<'PY'
from select_dropdown import select_dropdown_option_by_id
select_dropdown_option_by_id(
    udid=None,
    menu_id="example.menu",
    option_id="example.menu.2",
)
PY
```

List controls payload:

```bash
PYTHONPATH=scripts/idb python3 - <<'PY'
from list_controls_json import list_controls_payload
payload = list_controls_payload(udid=None, include_all=True)
print(len(payload["controls"]))
PY
```

Take screenshot:

```bash
PYTHONPATH=scripts/idb python3 - <<'PY'
from pathlib import Path
from capture_screenshot import capture_screenshot
capture_screenshot(Path("/tmp/sim.png"), udid="BOOTED_UDID")
PY
```

## Notes

- Prefer accessibility identifiers/labels over coordinate taps.
- For deterministic automation, inspect the AX tree first, then interact.
- Repo-specific runners should import or reuse these bundled helpers instead of assuming a project-local path.
