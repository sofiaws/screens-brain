"""Fetch open-access PDFs for included records (Sofia's decision, or Claude's proposal while undecided).

Sources, in order: open-access PDF links listed by Europe PMC, the OpenAlex OA link, then Semantic
Scholar's openAccessPdf link (repository copies, publisher OA, preprints; preprint copies get a
"_preprint" suffix). If no PDF is available but the paper is in PMC, the PMC full-text page is saved
as .html (enough for extraction). Only open-access copies; no publisher scraping. Paywalled papers are listed
in pdfs/needs_manual.csv for Sofia (UZH VPN / Zotero).

Usage: python3 -I pdfs/fetch_oa.py 2026-10-23
"""
import csv, json, pathlib, re, sys, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "pdfs" / "files"
UA = "screens-brain-review/0.1 (systematic map; open-access fetch)"


def get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf,*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.headers.get("Content-Type", "")


def europepmc(doi, pmid):
    """Return (pmcid, [pdf urls]) from Europe PMC's core record."""
    q = f"DOI:{doi}" if doi else (f"EXT_ID:{pmid} AND SRC:MED" if pmid else "")
    if not q:
        return "", []
    try:
        d = json.loads(get("https://www.ebi.ac.uk/europepmc/webservices/rest/search?" +
                           urllib.parse.urlencode({"query": q, "resultType": "core", "format": "json"}))[0])
        res = d["resultList"]["result"]
        if not res:
            return "", []
        r = res[0]
        urls = [u["url"] for u in r.get("fullTextUrlList", {}).get("fullTextUrl", [])
                if u["documentStyle"] == "pdf" and u["availability"] in ("Open access", "Free")]
        return r.get("pmcid", ""), urls
    except Exception:
        return "", []


def same_title(html, title):
    """Guard against Europe PMC returning the wrong PMCID: compare citation_title words."""
    m = re.search(rb'citation_title" content="([^"]*)', html)
    if not m:
        return False
    words = lambda t: set(re.findall(r"[a-z]{4,}", t.lower()))
    a, b = words(m.group(1).decode("utf-8", "ignore")), words(title)
    return bool(b) and len(a & b) / len(b) >= 0.6


def s2_lookup(dois):
    """Semantic Scholar batch lookup: DOI -> open-access PDF url (anonymous rate limit, so small batches)."""
    found = {}
    for k in range(0, len(dois), 40):
        chunk = [f"DOI:{d}" for d in dois[k:k + 40]]
        for attempt in range(5):
            try:
                req = urllib.request.Request("https://api.semanticscholar.org/graph/v1/paper/batch?fields=openAccessPdf",
                                             data=json.dumps({"ids": chunk}).encode(),
                                             headers={"Content-Type": "application/json", "User-Agent": UA})
                with urllib.request.urlopen(req, timeout=60) as resp:
                    res = json.loads(resp.read())
                break
            except Exception:
                res = []
                time.sleep(8 * (attempt + 1))
        for i, r in zip(chunk, res):
            url = ((r or {}).get("openAccessPdf") or {}).get("url")
            if url:
                found[i[4:]] = url
        time.sleep(4)
    return found


PREPRINT_URL = re.compile(r"osf\.io|psyarxiv|biorxiv|medrxiv|ssrn|researchsquare|arxiv|preprints\.org", re.I)


def slug(r):
    # PubMed gives "Liu J", OpenAlex gives "Jun Liu": take the surname either way
    toks = r["authors"].split(";")[0].strip().split(" ") if r["authors"] else ["anon"]
    name = toks[0] if len(toks) > 1 and re.fullmatch(r"[A-Z]{1,3}", toks[-1]) else toks[-1]
    first = re.sub(r"[^A-Za-z]", "", name)
    return f"{r['rec_id']}_{first}_{r['year']}.pdf"


def main(day):
    OUT.mkdir(parents=True, exist_ok=True)
    sheet = ROOT / "screening" / f"screening_{day}.csv"
    rows = list(csv.DictReader(open(sheet)))
    manual, got = [], 0
    have = {p.name.split("_")[0] for p in OUT.iterdir()}
    todo = [r["doi"] for r in rows if (r["decision"] or r["proposal"]) != "exclude" and r["doi"] and r["rec_id"] not in have]
    s2 = s2_lookup(todo) if todo else {}
    for r in rows:
        # Sofia's decision wins; undecided records follow Claude's proposal
        if (r["decision"] or r["proposal"]) == "exclude":
            continue
        r["pdf"] = ""
        dest = OUT / slug(r)
        html = dest.with_suffix(".html")
        pre = dest.with_name(dest.stem + "_preprint.pdf")
        existing = next((f for f in (dest, html, pre) if f.exists()), None)
        if existing:
            r["pdf"] = str(existing.relative_to(ROOT)); got += 1; continue
        epmc_id, tried = europepmc(r["doi"], r["pmid"])
        pmcid = r["pmcid"] or epmc_id
        if r["oa_url"] and r["oa_url"] not in tried:
            tried.append(r["oa_url"])
        if r["doi"] in s2 and s2[r["doi"]] not in tried:
            tried.append(s2[r["doi"]])
        for url in tried:
            try:
                data, ctype = get(url)
                if data[:4] == b"%PDF":
                    target = pre if PREPRINT_URL.search(url) else dest
                    target.write_bytes(data)
                    r["pdf"] = str(target.relative_to(ROOT)); got += 1
                    print(f"ok   {dest.name}  ({len(data)//1024} KB)  {url[:70]}")
                    break
            except Exception as e:
                pass
            time.sleep(0.4)
        if not r["pdf"] and pmcid:
            try:
                data, _ = get(f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/")
                if len(data) > 30000 and same_title(data, r["title"]):
                    html.write_bytes(data)
                    r["pdf"] = str(html.relative_to(ROOT)); got += 1
                    print(f"html {html.name}  ({len(data)//1024} KB)  PMC full text")
            except Exception:
                pass
        if not r["pdf"]:
            manual.append({"rec_id": r["rec_id"], "proposal": r["decision"] or r["proposal"], "authors": r["authors"][:60],
                           "year": r["year"], "title": r["title"], "doi": r["doi"],
                           "doi_url": f"https://doi.org/{r['doi']}" if r["doi"] else ""})
            print(f"miss {r['rec_id']}  {r['title'][:70]}")
    with open(sheet, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(ROOT / "pdfs" / "needs_manual.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["rec_id", "proposal", "authors", "year", "title", "doi", "doi_url"])
        w.writeheader(); w.writerows(manual)
    print(f"\nDownloaded/present: {got}   Need manual download: {len(manual)}")


if __name__ == "__main__":
    main(sys.argv[1])
