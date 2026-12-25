"""Merge triage + Claude's proposals into the screening sheet Sofia works in.

Usage: python3 -I screening/build_screening.py 2026-10-23
Output: screening/screening_<date>.csv  (one row per record; Sofia fills `decision`, `decision_reason`)
"""
import csv, pathlib, sys

HERE = pathlib.Path(__file__).parent
REVIEWS_FOR_CHASING = {"R0187", "R0188", "R0152", "R0130", "R0054", "R0104", "R0632", "R0167",
                       "R0206", "R0581", "R0142", "R0017", "R0621", "R0305", "R0381", "R0585"}
ORDER = {"include": 0, "include?": 1, "maybe": 2, "exclude": 3}


def main(day):
    triage = list(csv.DictReader(open(HERE / f"triage_{day}.csv")))
    props = {r["rec_id"]: r for r in csv.DictReader(open(HERE / f"proposals_{day}.tsv"), delimiter="\t")}
    out = []
    for r in triage:
        p = props.get(r["rec_id"])
        if p:
            proposal, cat, reason = p["proposal"], p["category"], p["reason"]
        elif r["rec_id"] in REVIEWS_FOR_CHASING:
            proposal, cat, reason = "exclude", "review", "Review: use reference list for citation chasing"
        else:
            proposal, cat = "exclude", "off_topic"
            reason = f"Off-topic on title/abstract (keyword tier: {r['tier']}); not read in full"
        out.append({"rec_id": r["rec_id"], "proposal": proposal, "category": cat, "reason": reason,
                    "decision": "", "decision_reason": "", "pdf": "",
                    **{k: r[k] for k in ("authors", "year", "title", "journal", "doi", "pmid", "pmcid",
                                         "openalex", "preprint", "is_oa", "oa_url", "sources", "abstract")}})
    # keep any decisions Sofia already made in an earlier sheet
    # (includes today's sheet, read before it is overwritten; backups like *_original.csv are skipped)
    for prev in sorted(HERE.glob("screening_20??-??-??.csv")):
        done = {r["rec_id"]: r for r in csv.DictReader(open(prev)) if r["decision"].strip()}
        for r in out:
            if r["rec_id"] in done and not r["decision"]:
                r["decision"], r["decision_reason"] = done[r["rec_id"]]["decision"], done[r["rec_id"]]["decision_reason"]
    out.sort(key=lambda r: (ORDER[r["proposal"]], r["category"], r["year"]))
    cols = list(out[0])
    with open(HERE / f"screening_{day}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(out)
    from collections import Counter
    print(Counter(r["proposal"] for r in out))


if __name__ == "__main__":
    main(sys.argv[1])
