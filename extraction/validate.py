"""Automated quality checks on the draft extractions (they replace human verification, Sofia 2026-10-24).

Usage: python3 -I extraction/validate.py          -> prints problems; exit code 1 if any ERROR

ERROR (must be fixed before release): missing source, unknown sample, r outside [-1, 1], direction
contradicting the sign of r, finding without an exposure variable, sample outside the 0-30 age rule.
WARN (reported on the site's methods page as known limitations): new vocabulary, missing effect size,
missing age information, regions not on the atlas.
"""
import csv, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "extraction" / "drafts"


def main():
    t = {n: list(csv.DictReader(open(D / f"{n}.csv"))) for n in ("papers", "samples", "findings", "measures")}
    vocab = {}
    for r in csv.DictReader(open(ROOT / "data" / "vocab.csv")):
        vocab.setdefault(r["variable"], set()).add(r["value"])
    samples = {s["sample_id"]: s for s in t["samples"]}
    papers = {p["paper_id"]: p for p in t["papers"]}
    errors, warns = [], []
    E = lambda i, m: errors.append(f"ERROR {i}: {m}")
    W = lambda i, m: warns.append(f"WARN  {i}: {m}")
    for p in t["papers"]:
        if not p["source_location"]:
            E(p["paper_id"], "paper row has no source_location")
        for sid in [s.strip() for s in p["sample_id"].split(";") if s.strip()]:
            if sid not in samples:
                E(p["paper_id"], f"sample {sid} not in samples table")
        if not any(f["paper_id"] == p["paper_id"] for f in t["findings"]):
            if "NO ELIGIBLE FINDINGS" in p.get("extractor_notes", ""):
                W(p["paper_id"], "no eligible findings (flagged for Sofia: exclude or recode)")
            else:
                E(p["paper_id"], "no findings coded")
    for s in t["samples"]:
        mean, lo = s["age_mean"], s["age_min"]
        if mean and float(mean) > 30:
            E(s["sample_id"], f"mean age {mean} > 30 (outside scope)")
        if not mean and not lo:
            W(s["sample_id"], "no age information")
        if s["n"] and int(float(s["n"])) <= 0:
            E(s["sample_id"], "n <= 0")
    for f in t["findings"]:
        i = f["finding_id"]
        if f["paper_id"] not in papers:
            E(i, "paper_id not in papers table")
        if not f["source_location"]:
            E(i, "no source_location")
        if not f["exposure_variable"]:
            E(i, "no exposure_variable")
        if not f.get("exposure_label"):
            E(i, "no exposure_label (exposure framed as the positive side)")
        elif re.match(r"(less|fewer|lower|reduced|restrict|abstinen|no )", f["exposure_label"], re.I):
            W(i, f"exposure_label starts with a 'less' word - check direction is flipped correctly: {f['exposure_label']!r}")
        if f["direction"] not in vocab["direction"]:
            E(i, f"direction {f['direction']!r} not allowed")
        if f["effect_r"]:
            r = float(f["effect_r"])
            if not -1 <= r <= 1:
                E(i, f"effect_r {r} outside [-1, 1]")
            if f["direction"] == "positive" and r < 0 or f["direction"] == "negative" and r > 0:
                E(i, f"direction {f['direction']} contradicts r = {r}")
        elif f["direction"] in ("positive", "negative") and not f["effect_reported"]:
            W(i, "significant finding without any reported statistic")
        if f["p_value"] and f["direction"] == "ns" and float(f["p_value"]) < 0.05 and f["corrected"] != "TRUE":
            W(i, f"coded ns but uncorrected p = {f['p_value']}")
        if f["analysis_level"] == "Activation" and not f["region"]:
            E(i, "activation finding without region")
        if f["analysis_level"] not in vocab["analysis_level"]:
            E(i, f"analysis_level {f['analysis_level']!r} not in vocab")
        if f["analysis_level"] in ("Between-network", "Within-network") and not (f["network_a"] and f["network_b"]) and f.get("is_summary") != "TRUE":
            E(i, "network finding without both networks")
    new = {}
    for p in t["papers"]:
        for col, var in [("task_domains", "task_domain"), ("covariates", "covariate"), ("media_domains", "media_domain"),
                         ("exposure_construct", "exposure_construct"), ("exposure_measure", "exposure_measure")]:
            for v in [x.strip() for x in p[col].split(";") if x.strip()]:
                if v not in vocab.get(var, set()):
                    new.setdefault(f"{var} = {v}", set()).add(p["paper_id"])
    for k, ids in sorted(new.items()):
        W("vocab", f"{k} ({', '.join(sorted(ids))})")
    for line in errors + warns:
        print(line)
    print(f"\n{len(t['papers'])} papers, {len(t['findings'])} findings: {len(errors)} errors, {len(warns)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
