import requests, subprocess, re
from bs4 import BeautifulSoup
from pathlib import Path

sources = {
    "apus.edu": "https://catalog.apus.edu/amu/academic-programs/bachelors/bachelor-arts-english/",
    "utep.edu": "https://catalog.utep.edu/undergrad/college-of-liberal-arts/english/english-american-literature-ba/english-american-literature-ba.pdf",
    "tamusa.edu": "https://catalog.tamusa.edu/undergraduate/arts-sciences/language-literature-arts/english-ba-literature-emphasis/english-ba-literature-emphasis.pdf",
    "dickinson.edu": "https://www.dickinson.edu/download/downloads/id/16608/academic_bulletin_academic_year_2025-2026_as_of_july_1_2025.pdf",
    "msutexas.edu": "https://msutexas.edu/academics/programs/degree-maps/humanities/english-ba.php",
    "mit.edu": "https://catalog.mit.edu/schools/humanities-arts-social-sciences/literature/",
    "sulross.edu": "https://www.sulross.edu/wp-content/uploads/2021/10/2021-LA-BA-English.pdf",
    "sjsu.edu": "https://www.sjsu.edu/english/docs/orientation/2025%20English%20Curriculum%20in%20one%20page.pdf",
    "tamiu.edu": "https://catalog.tamiu.edu/undergraduate-information/arts-sciences/humanities/bachelor-arts-major-english-ba/",
    "ysu.edu": "https://catalog.ysu.edu/undergraduate/colleges-programs/college-liberal-arts-social-sciences-education/department-english/ba-english/",
    "uttyler.edu": "https://uttyler.smartcatalogiq.com/2025-2026/catalog/college-of-arts-and-sciences/department-of-literature-and-languages/english-b-a/",
}
if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor

    def read(item):
        domain, url = item
        if Path(domain + ".txt").exists() and Path(domain + ".txt").stat().st_size:
            return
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

    with ThreadPoolExecutor(4) as pool:
        jobs = [pool.submit(read, entry) for entry in sources.items()]
        for job in jobs:
            if job.exception():
                print(job.exception())
