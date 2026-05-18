from __future__ import annotations

import os
import subprocess
from pathlib import Path


def setup_idb_environment(python_bin: str | None = None) -> None:
    selected_python = python_bin or os.environ.get("IDB_PYTHON_BIN") or "python3"
    subprocess.run([selected_python, "-m", "pip", "install", "--upgrade", "fb-idb"], check=True)

    user_bin = Path.home() / ".local" / "bin"
    user_bin.mkdir(parents=True, exist_ok=True)
    wrapper = user_bin / "idb"
    wrapper.write_text(
        f"""#!{selected_python}
import asyncio
from idb.cli.main import main
asyncio.set_event_loop(asyncio.new_event_loop())
raise SystemExit(main())
""",
        encoding="utf-8",
    )
    wrapper.chmod(0o755)

    path = os.environ.get("PATH", "")
    if str(user_bin) not in path.split(":"):
        os.environ["PATH"] = f"{user_bin}:{path}" if path else str(user_bin)

    subprocess.run(["brew", "tap", "facebook/fb"], check=True)
    subprocess.run(["brew", "install", "facebook/fb/idb-companion"], check=False)
