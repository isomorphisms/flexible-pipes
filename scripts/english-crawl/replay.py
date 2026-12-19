"""Read one indexed response by full payload digest, preserving extracted layout."""

from fetch import extract
import json
import sys

if __name__ == "__main__":
    rows = json.load(open("inventory.json"))
    (row,) = [r for r in rows if r["digest"] == sys.argv[1]]
    sys.stdout.write(extract(row))
