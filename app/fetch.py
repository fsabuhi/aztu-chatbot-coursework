"""Fetch AzTU website pages into data/raw/aztu_*.txt. Run: python -m app.fetch
These pages are summaries without article numbers, so each page becomes one chunk cited by its name."""
import html, re, urllib.request
from pathlib import Path

BASE = "https://aztu.edu.az/az/telebeler/tedris-teqvimi-ve-qaydalar/"
PAGES = ["bakalavr-ve-magistratura-seviyyelerinde-kredit-sistemi", "qiymetlendirme-ve-imtahan-teskili-qaydalari",
         "2025-2026-tedris-ili-teqvimi", "2026-2027-tedris-ili-teqvimi"]
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def page_text(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    t = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    t = t[t.find("<h1"):t.find("<footer")]  # main content only: from the title to the footer
    t = re.sub(r"(?s)<(script|style|svg)[^>]*>.*?</\1>", "", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"</(p|li|h\d|div|tr)>", "\n", t)))
    return [l for l in (re.sub(r"\s+", " ", x).strip() for x in t.splitlines()) if l]


if __name__ == "__main__":
    for slug in PAGES:
        lines = page_text(BASE + slug)
        out = RAW / f"aztu_{slug}.txt"
        out.write_text(f"# AzTU saytı: {lines[0]}\n" + "\n".join(lines[1:]) + f"\nMənbə: {BASE}{slug}\n", encoding="utf-8")
        print(f"{len(lines):3} sətir → {out.relative_to(RAW.parents[1])}")
