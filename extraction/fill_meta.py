"""Fill bibliographic fields (authors, year, title, doi) of draft JSONs from the screening sheet when empty or abbreviated.

Usage: python3 -I extraction/fill_meta.py
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
rec = {r["rec_id"]: r for r in csv.DictReader(open(ROOT / "screening" / "screening_2026-10-24.csv"))}
for f in sorted((ROOT / "extraction" / "drafts" / "by_paper").glob("*.json")):
    x = json.load(open(f)); p = x["papers"]; r = rec.get(p["paper_id"])
    if not r:
        continue
    changed = False
    au = ", ".join(a.strip() for a in r["authors"].split(";"))
    for k, v in [("authors", au), ("title", r["title"].rstrip(".")), ("doi", r["doi"]), ("year", int(r["year"]) if r["year"] else "")]:
        if v and (not p.get(k) or (k == "authors" and str(p[k]).endswith("et al."))):
            p[k] = v; changed = True
    if changed:
        json.dump(x, open(f, "w"), indent=1, ensure_ascii=False); print("filled", f.stem)
