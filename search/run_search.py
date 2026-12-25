"""Run the saved PubMed + OpenAlex searches, de-duplicate, and write dated results.

Usage:  python3 -I search/run_search.py
Output: search/raw/<YYYY-MM-DD>/{pubmed.json, openalex.json}
        search/raw/<YYYY-MM-DD>/records.csv   (de-duplicated, one row per record)
Stdlib only, so it runs on a plain macOS python3.
"""
import csv, datetime, json, os, pathlib, re, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent
MAILTO = "screens-brain-review@uzh.ch"  # contact sent to NCBI; change if wanted
# OpenAlex: set OPENALEX_API_KEY (free, openalex.org/settings/api) for a private daily budget.

EXPOSURE = ["social media", "social networking", "social network site", "social network sites",
            "Instagram", "Facebook", "TikTok", "Snapchat", "Twitter", "YouTube",
            "screen time", "screen use", "screen media", "screen-based", "digital media", "media use",
            "media multitasking", "smartphone", "smartphones", "mobile phone", "cell phone",
            "internet use", "problematic internet", "internet addiction",
            # video game / gaming disorder terms removed 2026-10-24 (out of scope, Sofia)
            "television", "TV viewing", "technology use",
            # added 2026-11-12 after the search audit (records these terms found were included by Sofia)
            "short video", "short-video", "short videos", "WeChat", "Weibo", "cyberbullying", "media violence", "violent media",
            "digital technology",
            # AI tools (added 2026-10-24). Bare "AI" is left out: in fMRI papers it usually means anterior insula.
            "artificial intelligence", "generative AI", "AI chatbot", "AI chatbots", "chatbot", "chatbots", "ChatGPT",
            "large language model", "large language models", "conversational agent", "conversational agents",
            "AI companion", "AI companions", "virtual assistant", "voice assistant", "recommendation algorithm"]
FMRI = ["fMRI", "functional MRI", "functional magnetic resonance", "BOLD", "resting-state",
        "resting state", "functional connectivity", "brain activation", "neural activation",
        "neural response", "neural responses"]
POPULATION = ["child", "children", "childhood", "adolescent", "adolescents", "adolescence", "youth",
              "teen", "teens", "teenager", "teenagers", "pediatric", "paediatric", "preschool",
              "toddler", "toddlers", "infant", "infants", "juvenile", "young people", "minors",
              "Adolescent Brain Cognitive Development",
              # young adults (scope widened to 0-30 on 2026-10-24)
              "young adult", "young adults", "emerging adult", "emerging adults", "college student",
              "college students", "university student", "university students", "undergraduate", "undergraduates"]


def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": f"screens-brain-review ({MAILTO})"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:  # rate limits / transient errors
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))


# ---------- PubMed ----------
def pubmed_query():
    tiab = lambda terms: "(" + " OR ".join(f'"{t}"[tiab]' for t in terms) + ")"
    exp = tiab(EXPOSURE)[:-1] + ' OR "Social Media"[mh] OR "Screen Time"[mh] OR "Video Games"[mh] OR "Internet Use"[mh] OR "Television"[mh] OR "Smartphone"[mh])'
    fmri = tiab(FMRI)[:-1] + ' OR "Magnetic Resonance Imaging"[mh])'
    pop = tiab(POPULATION)[:-1] + ' OR "Child"[mh] OR "Adolescent"[mh] OR "Infant"[mh] OR "Child, Preschool"[mh] OR "Young Adult"[mh] OR "Students"[mh])'
    return f"{exp} AND {fmri} AND {pop} AND english[la]"


def run_pubmed():
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    q = pubmed_query()
    r = json.loads(get(base + "esearch.fcgi?" + urllib.parse.urlencode(
        {"db": "pubmed", "term": q, "retmax": 10000, "retmode": "json", "email": MAILTO})))
    ids = r["esearchresult"]["idlist"]
    recs = []
    for i in range(0, len(ids), 200):
        xml = get(base + "efetch.fcgi?" + urllib.parse.urlencode(
            {"db": "pubmed", "id": ",".join(ids[i:i + 200]), "retmode": "xml", "email": MAILTO}))
        for art in ET.fromstring(xml).iter("PubmedArticle"):
            g = lambda path: art.find(path)
            doi = next((a.text for a in art.iter("ArticleId") if a.get("IdType") == "doi"), "") or ""
            pmcid = next((a.text for a in art.iter("ArticleId") if a.get("IdType") == "pmc"), "") or ""
            authors = [f"{a.findtext('LastName') or ''} {a.findtext('Initials') or ''}".strip()
                       for a in art.iter("Author") if a.findtext("LastName")]
            year = (art.findtext(".//PubDate/Year") or art.findtext(".//ArticleDate/Year")
                    or (art.findtext(".//PubDate/MedlineDate") or "")[:4])
            recs.append({
                "pmid": art.findtext(".//PMID"), "doi": doi.lower(), "pmcid": pmcid,
                "title": "".join(g(".//ArticleTitle").itertext()) if g(".//ArticleTitle") is not None else "",
                "abstract": " ".join("".join(x.itertext()) for x in art.iter("AbstractText")),
                "authors": "; ".join(authors), "year": year,
                "journal": art.findtext(".//Journal/Title") or "",
                "pubtypes": "; ".join(p.text for p in art.iter("PublicationType")),
            })
        time.sleep(0.4)
    return q, recs


# ---------- OpenAlex ----------
def openalex_query():
    block = lambda terms: "(" + " OR ".join(f'"{t}"' for t in terms) + ")"
    return f"{block(EXPOSURE)} AND {block(FMRI)} AND {block(POPULATION)}"


def inverted_to_text(inv):
    if not inv:
        return ""
    pos = sorted((p, w) for w, ps in inv.items() for p in ps)
    return " ".join(w for _, w in pos)


def run_openalex():
    q = openalex_query()
    # page= paging (cursor paging needs an API key; page paging works to 10,000 results)
    recs, page = [], 1
    while True:
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({
            "filter": f"title_and_abstract.search:{q},language:en",
            "per-page": 200, "page": page,
            **({"api_key": os.environ["OPENALEX_API_KEY"]} if os.environ.get("OPENALEX_API_KEY") else {})})
        d = json.loads(get(url))
        for w in d["results"]:
            loc = w.get("primary_location") or {}
            src = (loc.get("source") or {})
            oa = w.get("open_access") or {}
            recs.append({
                "openalex": w["id"].rsplit("/", 1)[-1],
                "doi": (w.get("doi") or "").replace("https://doi.org/", "").lower(),
                "pmid": ((w.get("ids") or {}).get("pmid") or "").rsplit("/", 1)[-1],
                "title": w.get("title") or "", "abstract": inverted_to_text(w.get("abstract_inverted_index")),
                "authors": "; ".join(a["author"]["display_name"] for a in w.get("authorships", [])),
                "year": str(w.get("publication_year") or ""), "journal": src.get("display_name") or "",
                "type": w.get("type") or "", "source_type": src.get("type") or "",
                "is_oa": oa.get("is_oa"), "oa_url": oa.get("oa_url") or "",
            })
        if not d["results"] or page * 200 >= d["meta"]["count"]:
            break
        page += 1
        time.sleep(0.2)
    return q, recs


# ---------- Merge ----------
def norm_title(t):
    return re.sub(r"[^a-z0-9]", "", (t or "").lower())[:120]


PREPRINT_HOSTS = ("biorxiv", "medrxiv", "psyarxiv", "osf", "research square", "ssrn", "arxiv", "preprints")


def merge(pm, oa):
    out, by_doi, by_pmid, by_title = [], {}, {}, {}
    def add(r, src):
        key = None
        for idx, val in ((by_doi, r.get("doi")), (by_pmid, r.get("pmid")), (by_title, norm_title(r.get("title")))):
            if val and val in idx:
                key = idx[val]; break
        if key is None:
            key = len(out); out.append({"sources": set()})
        row = out[key]; row["sources"].add(src)
        for k, v in r.items():
            if v and not row.get(k):
                row[k] = v
        for idx, val in ((by_doi, row.get("doi")), (by_pmid, row.get("pmid")), (by_title, norm_title(row.get("title")))):
            if val:
                idx.setdefault(val, key)
    for r in pm: add(r, "pubmed")
    for r in oa: add(r, "openalex")
    for i, row in enumerate(out):
        row["sources"] = "; ".join(sorted(row["sources"]))
        j = (row.get("journal") or "").lower()
        row["preprint"] = row.get("type") == "preprint" or row.get("source_type") == "repository" and any(h in j for h in PREPRINT_HOSTS) or any(h in j for h in PREPRINT_HOSTS)
    return out


def assign_ids(rows, outdir):
    """Keep record ids stable across runs: reuse the id of a record seen in an earlier run
    (matched on DOI, then PMID, then normalised title); new records get the next free id.
    Includes an earlier run on the same day, which is read before it is overwritten."""
    known, top = {}, 0
    for prev in sorted((ROOT / "raw").glob("*/records.csv")):
        for r in csv.DictReader(open(prev)):
            top = max(top, int(r["rec_id"][1:]))
            for k in (r.get("doi"), r.get("pmid"), norm_title(r.get("title"))):
                if k:
                    known.setdefault(k, r["rec_id"])
    new = 0
    for r in rows:
        rid = next((known[k] for k in (r.get("doi"), r.get("pmid"), norm_title(r.get("title"))) if k and k in known), None)
        if rid is None:
            top += 1; new += 1
            rid = f"R{top:04d}"
        r["rec_id"] = rid
    print(f"Records new since previous runs: {new}")


def remerge(day):
    """Rebuild records.csv for a dated run from its saved raw JSON (no new API calls)."""
    outdir = ROOT / "raw" / day
    pm = json.load(open(outdir / "pubmed.json"))["records"]
    oa = json.load(open(outdir / "openalex.json"))["records"]
    write_records(merge(pm, oa), outdir)


def main():
    day = datetime.date.today().isoformat()
    outdir = ROOT / "raw" / day
    outdir.mkdir(parents=True, exist_ok=True)
    pq, pm = run_pubmed()
    print(f"PubMed: {len(pm)} records")
    oq, oa = run_openalex()
    print(f"OpenAlex: {len(oa)} records")
    (outdir / "pubmed.json").write_text(json.dumps({"query": pq, "records": pm}, indent=1))
    (outdir / "openalex.json").write_text(json.dumps({"query": oq, "records": oa}, indent=1))
    write_records(merge(pm, oa), outdir)


def write_records(rows, outdir):
    assign_ids(rows, outdir)
    cols = ["rec_id", "sources", "doi", "pmid", "pmcid", "openalex", "authors", "year", "title", "journal",
            "type", "preprint", "is_oa", "oa_url", "pubtypes", "abstract"]
    with open(outdir / "records.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in sorted(rows, key=lambda r: r["rec_id"]):
            w.writerow(r)
    print(f"Merged, de-duplicated: {len(rows)} records -> {outdir/'records.csv'}")


if __name__ == "__main__":
    import sys
    remerge(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "--remerge" else main()
