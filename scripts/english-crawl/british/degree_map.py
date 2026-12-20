"""Check the 2021–22 BA requirement directly against its published degree map."""

import hashlib
from pathlib import Path
import re
import subprocess
import requests

URL = "https://www.sulross.edu/wp-content/uploads/2021/10/2021-LA-BA-English.pdf"
EXPECTED = "a126a91e24816d2a610a55bc7d1199c44bfcb9a10b828c275b9800a11308cc0e"


def check():
    doc = Path(URL.rsplit("/", 1)[-1])
    if doc.exists():
        body = doc.read_bytes()
    else:
        response = requests.get(URL, timeout=45)
        response.raise_for_status()
        body = response.content
    if hashlib.sha256(body).hexdigest() != EXPECTED:
        raise ValueError("The source PDF differs from the verified 2021–22 map")
    if not doc.exists():
        doc.write_bytes(body)
    text = subprocess.check_output(["pdftotext", "-layout", str(doc), "-"]).decode()
    Path("degree.txt").write_text(text)
    for line in text.split("\f")[2].splitlines():
        if re.search("British Literature", line):
            print(" ".join(line.split()))


if __name__ == "__main__":
    check()
