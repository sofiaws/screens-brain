"""Get paywalled full texts through Sofia's Zotero (UZH access), without scraping publisher sites.

    python3 -I pdfs/zotero.py export     -> pdfs/needs_manual_dois.txt and pdfs/needs_manual.ris
    (in Zotero: import the RIS file, or paste the DOI list into "Add Item(s) by Identifier";
     select the new items -> right-click -> "Find Available PDF", with the UZH VPN on)
    python3 -I pdfs/zotero.py collect    -> copies matching PDFs from Zotero storage into pdfs/files/

`collect` reads a temporary copy of zotero.sqlite (read-only) and matches items on DOI.
"""
import csv, pathlib, re, shutil, sqlite3, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
ZOTERO = pathlib.Path.home() / "Zotero"
OUT = ROOT / "pdfs" / "files"
sys.path.insert(0, str(ROOT / "pdfs"))
from fetch_oa import slug  # noqa: E402  same file naming as the open-access fetcher


def needed():
    return list(csv.DictReader(open(ROOT / "pdfs" / "needs_manual.csv")))


def export():
    rows = needed()
    (ROOT / "pdfs" / "needs_manual_dois.txt").write_text("\n".join(r["doi"] for r in rows if r["doi"]) + "\n")
    sheet = {r["rec_id"]: r for r in csv.DictReader(open(sorted((ROOT / "screening").glob("screening_20??-??-??.csv"))[-1]))}
    lines = []
    for r in rows:
        s = sheet.get(r["rec_id"], r)
        lines += ["TY  - JOUR", f"TI  - {s['title']}"]
        lines += [f"AU  - {a.strip()}" for a in s.get("authors", "").split(";") if a.strip()]
        lines += [f"PY  - {s['year']}", f"JO  - {s.get('journal', '')}", f"DO  - {s['doi']}",
                  f"N1  - screens-brain-review {r['rec_id']}", "ER  - ", ""]
    (ROOT / "pdfs" / "needs_manual.ris").write_text("\n".join(lines))
    print(f"{len(rows)} records -> pdfs/needs_manual.ris and pdfs/needs_manual_dois.txt")


def zotero_pdfs():
    """DOI (lower case) -> list of PDF paths in Zotero storage."""
    tmp = pathlib.Path(tempfile.mkdtemp())
    for f in ZOTERO.glob("zotero.sqlite*"):
        if not f.name.endswith(".bak"):
            shutil.copy(f, tmp / f.name)
    con = sqlite3.connect(tmp / "zotero.sqlite")
    q = """
      SELECT lower(v.value), att.path, ai.key
      FROM items i
      JOIN itemData d ON d.itemID = i.itemID
      JOIN fields f ON f.fieldID = d.fieldID AND f.fieldName = 'DOI'
      JOIN itemDataValues v ON v.valueID = d.valueID
      JOIN itemAttachments att ON att.parentItemID = i.itemID AND att.contentType = 'application/pdf'
      JOIN items ai ON ai.itemID = att.itemID
      WHERE att.path LIKE 'storage:%'"""
    found = {}
    for doi, path, key in con.execute(q):
        p = ZOTERO / "storage" / key / path.split(":", 1)[1]
        if p.exists():
            found.setdefault(re.sub(r"^https?://(dx\.)?doi\.org/", "", doi.strip()), []).append(p)
    con.close()
    shutil.rmtree(tmp)
    return found


def collect():
    have = zotero_pdfs()
    sheet = {r["rec_id"]: r for r in csv.DictReader(open(sorted((ROOT / "screening").glob("screening_20??-??-??.csv"))[-1]))}
    got, missing = 0, []
    for r in needed():
        pdfs = have.get(r["doi"].lower())
        if not pdfs:
            missing.append(r["rec_id"]); continue
        s = sheet[r["rec_id"]]
        dest = OUT / slug(s)
        shutil.copy(max(pdfs, key=lambda p: p.stat().st_size), dest)  # largest PDF = main article, not a cover page
        got += 1
    print(f"copied {got} PDFs from Zotero; {len(missing)} still missing")
    return missing


if __name__ == "__main__":
    {"export": export, "collect": collect}[sys.argv[1]]()
