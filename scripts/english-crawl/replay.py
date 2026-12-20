"""Read one archived response by its full digest from a private or public manifest."""

from fetch import extract
import csv, json, sys
from pathlib import Path

if __name__ == "__main__":
    path = Path(sys.argv[2] if len(sys.argv) > 2 else "inventory.json")
    with path.open() as file:
        rows = (
            csv.DictReader(file, delimiter="\t")
            if path.suffix == ".tsv"
            else json.load(file)
        )
        (row,) = [r for r in rows if r["digest"] == sys.argv[1]]
    sys.stdout.write(extract(row))
