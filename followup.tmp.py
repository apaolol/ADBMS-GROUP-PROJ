import csv
import html
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
TMP = Path("C:/Users/USER/.codex/visualizations/2026/12/23/01a2a169-2b0d-73d1-8864-a5e781668ca8")
CACHE = TMP / "cdo-followup"
CACHE.mkdir(exist_ok=True)
CITY = "https://www.cagayandeoro.gov.ph"
BASE = "/index.php/transparency-report/procurement-transparency/"
PR = re.compile(r"(?<!\d)(2[3-5])\s*[-–]\s*(\d{3,5})(?!\d)")
with (ROOT / "pilot/cdo-catering-office-matches-2025.csv").open(encoding="utf-8-sig") as stream:
    awards = {row["purchase_request"]: row for row in csv.DictReader(stream)
              if row["match_status"] != "matched"}


def fetch(job):
    name, url = job
    path = CACHE / name
    if path.exists():
        return
    try:
        with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0 (procurement research)"}), timeout=20) as response:
            path.write_bytes(response.read())
    except Exception as error:
        print(name, str(error), flush=True)


def batch(jobs):
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(fetch, jobs))


if sys.argv[1] == "download":
    paths = {"bid": "public-bidding/items-to-bid.html",
             "contract": "public-bidding/contract.html",
             "po": "other-alternative-modes/purchase-order.html",
             "rfq": "other-alternative-modes/request-for-quotation.html"}
    offsets = {"bid": range(100, 1100, 100), "contract": range(0, 800, 100),
               "po": range(0, 900, 100), "rfq": range(900, 3800, 100)}
    batch([(f"{kind}-{offset}.html", CITY + BASE + path + f"?limit=100&start={offset}")
           for kind, path in paths.items() for offset in offsets[kind]])
    manifest = {}
    for path in CACHE.glob("*.html"):
        kind = path.name.split("-")[0]
        links = re.findall(r'href="([^"]+download=[^"]+)"', path.read_text(encoding="utf-8", errors="replace"))
        for href in set(map(html.unescape, links)):
            for year, seq in set(PR.findall(href)):
                pr = f"{year}-{seq.zfill(4)}"
                if pr in awards:
                    docid = re.search(r'download=(\d+)', href).group(1)
                    manifest[f"{pr}-{kind}-{docid}.pdf"] = urljoin(CITY, href.split("&start=")[0])
    for name, link in {
        "24-5177-bid-direct.pdf": "/phocadownloadpap/403-2024%20PBD.pdf",
        "24-4628-bid-direct.pdf": "/phocadownloadpap/1.%20SN%20359-2024%20PBD.pdf",
        "24-4497-bid-direct.pdf": "/phocadownloadpap/1.%20SN%20324-2024%20PBD.pdf",
        "25-0540-bid-direct.pdf": "/phocadownloadpap/1.%20SN%2021a%20-%202025%20PBD.pdf",
    }.items():
        manifest[name] = CITY + link
    for id, slug in ((11245, "city-government-of-cagayan-de-oro-submission-of-pmr-for-fy-2025-2nd-sem"),
                     (9361, "procurement-monitoring-report-as-of-06-30-2025"),
                     (7990, "fy-2024-2nd-sem-procurement-monitoring-report")):
        manifest[f"pmr-{id}.pdf"] = CITY + f"/index.php/procurement-monitoring-report.html?download={id}:{slug}"
    (CACHE / "sources.json").write_text(json.dumps(manifest), encoding="utf-8")
    print("Document links", len(manifest), flush=True)
    batch(manifest.items())
elif sys.argv[1] == "scan":
    sys.path.insert(0, str(TMP / "cdo-pmr-pdf-lib"))
    import pymupdf

    manifest = json.loads((CACHE / "sources.json").read_text(encoding="utf-8"))
    found = {}
    for path in sorted(CACHE.glob("*.pdf")):
        if path.open("rb").read(5) != b"%PDF-":
            continue
        with pymupdf.open(path) as document:
            if path.name.startswith("pmr"):
                for page in document:
                    lines = page.get_text().splitlines()
                    for i, line in enumerate(lines):
                        amounts = [pr for pr, row in awards.items() if row["amount_php"] in line.replace(",", "")]
                        if amounts:
                            print(path.name, page.number + 1, amounts, repr(" | ".join(lines[max(0, i-8):i+6])))
                continue
            pr = path.name[:7]
            for page in document:
                if page.number > 2:
                    break
                lines = [line.strip() for line in page.get_text(sort=True).splitlines() if line.strip()]
                for i, line in enumerate(lines):
                    if re.search(r"end\s*[-–]?\s*user\s*unit|requisition\s*office", line, re.I):
                        print(pr, path.name, page.number + 1, repr(" | ".join(lines[max(0, i-4):i+4])),
                              manifest[path.name])
                    ids = {f"{y}-{n.zfill(4)}" for y, n in PR.findall(" ".join(lines))}
                    if (pr in ids and i > 0 and re.fullmatch(r"End\s*[-–]?\s*User\s*Unit", line, re.I)
                            and re.search(r"office|department|division|hospital", lines[i-1], re.I)):
                        office = lines[i-1].upper().replace("’", "'").replace("\ufffd", "'")
                        found.setdefault(pr, []).append({"office": office,
                            "url": manifest[path.name] + f"#page={page.number+1}"})
    (CACHE / "cover-findings.json").write_text(json.dumps(found, indent=2), encoding="utf-8")
