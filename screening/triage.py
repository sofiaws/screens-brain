"""Keyword triage of search records, to order them for title/abstract screening.

This only sorts records; it never excludes anything. Claude then reads the
high/medium tiers and writes a proposal + reason; Sofia decides.

Usage: python3 -I screening/triage.py search/raw/<date>/records.csv
Output: screening/triage_<date>.csv
"""
import csv, pathlib, re, sys

FMRI = re.compile(r"\bf ?MRI\b|functional magnetic|functional MRI|(?-i:\bBOLD\b)|resting[- ]state|"
                  r"functional connectivity|neuroimaging|magnetic resonance|connectome", re.I)
FMRI_LOOSE = re.compile(r"neural (?:activ|respon)|brain activ|activation (?:in|of)|brain|neural", re.I)
OTHER_MOD = re.compile(r"\bEEG\b|\bERPs?\b|event-related potential|fNIRS|near-infrared|\bDTI\b|diffusion|"
                       r"cortical thickness|gr[ae]y matter volume|surface area|morphometr|white matter|\bMEG\b", re.I)
EXPOSURE = re.compile(r"social media|social network|instagram|facebook|tiktok|snapchat|digital media|"
                      r"screen(?:s\b| time| use| media|-based| exposure| viewing)|"
                      r"media use|smartphone|mobile phone|cell ?phone|internet|video ?gam|gaming|television|\bTV\b|"
                      r"technology use|\blikes?\b|artificial intelligence|generative AI|chatbot|ChatGPT|large language model|"
                      r"conversational agent|AI companion|virtual assistant|voice assistant|recommendation algorithm", re.I)
YOUTH = re.compile(r"child|adolescen|youth|teen|pediatric|paediatric|preschool|toddler|infant|juvenile|"
                   r"\bABCD\b|Adolescent Brain Cognitive|young people|minors|\bkids?\b|school|"
                   r"young adult|emerging adult|college|universit|undergraduate|student", re.I)
REVIEW = re.compile(r"\breview\b|meta-analy|systematic|scoping|commentary|editorial|perspective", re.I)


def tier(r):
    text = f"{r['title']} {r['abstract']}"
    f, o, e, y = (bool(p.search(text)) for p in (FMRI, OTHER_MOD, EXPOSURE, YOUTH))
    rev = bool(REVIEW.search(r["title"]) or REVIEW.search(r.get("pubtypes", "")))
    if not r["abstract"].strip():
        return "no_abstract", f, o, e, y, rev
    if f and e and y and not rev:
        return "high", f, o, e, y, rev
    if (f and e) or (e and y and not o and FMRI_LOOSE.search(text)):
        return "medium", f, o, e, y, rev
    return "low", f, o, e, y, rev


def main(path):
    path = pathlib.Path(path)
    rows = list(csv.DictReader(open(path)))
    out = pathlib.Path(__file__).parent / f"triage_{path.parent.name}.csv"
    order = {"high": 0, "medium": 1, "no_abstract": 2, "low": 3}
    for r in rows:
        r["tier"], r["kw_fmri"], r["kw_other_modality"], r["kw_exposure"], r["kw_youth"], r["kw_review"] = tier(r)
    rows.sort(key=lambda r: (order[r["tier"]], r["kw_review"], r["year"]))
    cols = ["rec_id", "tier", "kw_fmri", "kw_other_modality", "kw_exposure", "kw_youth", "kw_review"] + \
           [c for c in rows[0] if c not in ("tier",) and not c.startswith("kw_") and c != "rec_id"]
    with open(out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader(); w.writerows(rows)
    from collections import Counter
    print(Counter((r["tier"], r["kw_review"]) for r in rows))
    print("->", out)


if __name__ == "__main__":
    main(sys.argv[1])
