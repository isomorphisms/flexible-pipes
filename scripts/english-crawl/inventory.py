from fetch import candidates, urllib, json, Path
import collections


def inventory():
    from opaque import identified

    rows = (
        list(candidates())
        + list(identified())
        + json.loads(Path("british/verified.json").read_text())
    )
    unique = {r["digest"]: r for r in sorted(rows, key=lambda x: x["timestamp"])}
    Path("inventory.json").write_text(json.dumps(list(unique.values())))
    paths = collections.defaultdict(list)
    for r in unique.values():
        paths[urllib.parse.urlparse(r["url"]).netloc].append(r["url"])
    for h, v in sorted(paths.items(), key=lambda x: -len(x[1])):
        if len(v) > 2:
            print(h, len(v), v[0][:125])


if __name__ == "__main__":
    inventory()
