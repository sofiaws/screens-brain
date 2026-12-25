"""Pre-render step: copy the data tables into site/data/ so pages can read them.

Profiles: default = verified tables in ../data/; `dev` = synthetic fixture; `drafts` = unverified
draft extractions from ../extraction/drafts/ (for Sofia's review only, never published).

Real data comes from ../data/ (verified tables only). With the `dev` profile
(`quarto render --profile dev`) the synthetic fixture in dev-data/ is used instead.
Also writes _variables.yml (release, last search date) for use in page text.
"""
import csv, os, pathlib, shutil

SITE = pathlib.Path(__file__).resolve().parent.parent
profiles = os.environ.get("QUARTO_PROFILE", "").split(",")
drafts = "drafts" in profiles or os.environ.get("SBR_DATA") == "drafts"
src = SITE / "dev-data" if "dev" in profiles or os.environ.get("SBR_DATA") == "dev" else SITE.parent / "data"
dst = SITE / "data"
dst.mkdir(exist_ok=True)
for f in dst.glob("*.csv"):
    f.unlink()
for f in src.glob("*.csv"):
    shutil.copy(f, dst / f.name)
if drafts:  # unverified draft extractions replace the main tables; reference tables stay from data/
    for t in ("papers", "samples", "findings", "measures"):
        shutil.copy(SITE.parent / "extraction" / "drafts" / f"{t}.csv", dst / f"{t}.csv")
    # label every draft paper the way released rows are labelled (CLAUDE.md, workflow step 4)
    rows = list(csv.DictReader(open(dst / "papers.csv")))
    cols = list(rows[0].keys()) + [c for c in ("release_added", "verified_by") if c not in rows[0]] if rows else []
    for r in rows:
        r["release_added"] = r.get("release_added") or "draft"
        r["verified_by"] = "Claude (automated checks, not human-verified)"
    with open(dst / "papers.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)
    src = SITE.parent / "extraction" / "drafts"

status = {r["key"]: r["value"] for r in csv.DictReader(open(dst / "status.csv"))}
(SITE / "_variables.yml").write_text(
    "".join(f'{k}: "{v}"\n' for k, v in status.items()) + f'data_source: "{"synthetic" if src.name == "dev-data" else "draft" if drafts else "verified"}"\n')
print(f"prepare_data: copied tables from {src.relative_to(SITE.parent)}")
