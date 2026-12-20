"""Run in this directory. Keep intermediate files for inspection and restarts."""

import sys, subprocess
from pathlib import Path
from crawl import scan, blocked
from inventory import inventory
from resume import run
from build import build

if __name__ == "__main__":
    for name in (
        "2026-51",
        "2026-39",
        "2026-34",
        "2025-51",
        "2024-51",
        "2023-50",
        "2022-49",
        "2021-49",
        "2020-50",
        "2026-12",
    ):
        scan("CC-MAIN-" + name)
        if blocked.is_set():
            sys.exit("Archive refused a request. Resume later from cache.")
    british = Path("british")
    snapshots = (british / "snapshots.txt").read_text().split()
    subprocess.run([sys.executable, "target.py", *snapshots], cwd=british, check=True)
    assert all((british / f"CC-MAIN-{name}.json").exists() for name in snapshots)
    subprocess.run([sys.executable, "replay_sulross.py"], cwd=british, check=True)
    from opaque import search

    search()
    if blocked.is_set():
        sys.exit("Archive paused")
    inventory()
    run()
    if blocked.is_set():
        sys.exit("Archive refused a request. Resume later from cache.")
    build()
    subprocess.run([sys.executable, "test_data.py"], check=True)
