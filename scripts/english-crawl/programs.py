import requests, subprocess, re
from bs4 import BeautifulSoup
from pathlib import Path

sources = {
    "sulross.edu": "https://www.sulross.edu/wp-content/uploads/2021/10/2021-LA-BA-English.pdf",
    "sjsu.edu": "https://www.sjsu.edu/english/docs/orientation/2025%20English%20Curriculum%20in%20one%20page.pdf",
    "tamiu.edu": "https://catalog.tamiu.edu/undergraduate-information/arts-sciences/humanities/bachelor-arts-major-english-ba/",
    "ysu.edu": "https://catalog.ysu.edu/undergraduate/colleges-programs/college-liberal-arts-social-sciences-education/department-english/ba-english/",
    "uttyler.edu": "https://uttyler.smartcatalogiq.com/2025-2026/catalog/college-of-arts-and-sciences/department-of-literature-and-languages/english-b-a/",
}
if __name__ == "__main__":
    for domain, url in sources.items():
        if Path(domain + ".txt").exists() and Path(domain + ".txt").stat().st_size:
            continue
        r = requests.get(url, timeout=45)
        r.raise_for_status()
        text = (
            subprocess.run(
                ["pdftotext", "-layout", "-", "-"],
                input=r.content,
                capture_output=True,
                check=True,
            ).stdout.decode()
            if url.endswith(".pdf")
            else BeautifulSoup(r.content, "html.parser").get_text(" ", strip=True)
        )
        Path(domain + ".txt").write_text(text)
