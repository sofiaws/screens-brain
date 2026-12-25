"""Merge per-paper draft extractions (extraction/drafts/by_paper/<paper_id>.json) into the draft tables.

Each JSON file has keys: papers (one dict), samples (list), measures (list), findings (list), and optional
finding_defaults (dict applied to every finding unless overridden). finding_id is assigned as <paper_id>-NN.
Values outside data/vocab.csv are reported, so new vocabulary is visible before release.

Usage: python3 -I extraction/merge_drafts.py
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "extraction" / "drafts"
VOCAB_CHECK = {  # table, column, vocab variable, multi-valued?
    ("papers", "design", "design", False), ("papers", "fmri_types", "fmri_type", True), ("papers", "task_domains", "task_domain", True),
    ("papers", "media_domains", "media_domain", True), ("papers", "exposure_construct", "exposure_construct", False),
    ("papers", "exposure_measure", "exposure_measure", False), ("papers", "study_type", "study_type", False),
    ("papers", "analysis_approach", "analysis_approach", False), ("papers", "covariates", "covariate", True),
    ("papers", "moderators", "moderator", True), ("papers", "mental_health_measures", "mental_health_measure", True),
    ("samples", "clinical_condition", "clinical_condition", True), ("findings", "task_domain", "task_domain", False),
    ("findings", "analysis_level", "analysis_level", False), ("findings", "network_a", "network", False),
    ("findings", "network_b", "network", False), ("findings", "association_type", "association_type", False),
    ("findings", "direction", "direction", False),
}


def main():
    cols = {t: next(csv.reader(open(D / f"{t}.csv"))) for t in ("papers", "samples", "findings", "measures")}
    out = {t: {} for t in cols}
    for f in sorted((D / "by_paper").glob("*.json")):
        x = json.load(open(f))
        pid = x["papers"]["paper_id"]
        out["papers"][pid] = x["papers"]
        for s in x.get("samples", []):
            out["samples"][s["sample_id"]] = s
        for m in x.get("measures", []):
            out["measures"][m["instrument_id"]] = m
        for i, r in enumerate(x.get("findings", []), 1):
            row = {**x.get("finding_defaults", {}), **r, "paper_id": pid, "finding_id": f"{pid}-{i:02d}"}
            out["findings"][row["finding_id"]] = row
    for t, rows in out.items():
        extra = sorted({k for r in rows.values() for k in r} - set(cols[t]))
        if extra:
            print(f"!! {t}: unknown columns {extra}")
        with open(D / f"{t}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols[t], extrasaction="ignore"); w.writeheader()
            w.writerows({k: ("" if v is None else v) for k, v in r.items()} for r in rows.values())
    vocab = {}
    for r in csv.DictReader(open(ROOT / "data" / "vocab.csv")):
        vocab.setdefault(r["variable"], set()).add(r["value"])
    new = {}
    for t, c, var, multi in sorted(VOCAB_CHECK):
        for r in out[t].values():
            vals = [v.strip() for v in str(r.get(c, "")).split(";")] if multi else [str(r.get(c, "")).strip()]
            for v in vals:
                if v and v not in vocab.get(var, set()):
                    new.setdefault((var, v), set()).add(r.get("paper_id") or r.get("sample_id"))
    for (var, v), ids in sorted(new.items()):
        print(f"new vocab? {var} = {v!r} ({', '.join(sorted(ids))})")
    print({t: len(r) for t, r in out.items()})


if __name__ == "__main__":
    main()
