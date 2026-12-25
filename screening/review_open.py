"""Small review workbook for records still undecided in the screening sheet, and read-back of Sofia's answers.

    python3 screening/review_open.py make 2026-10-24    -> screening/to_review_<date>.xlsx
    python3 screening/review_open.py read 2026-10-24    -> copies decisions into screening_<date>.csv
"""
import csv, pathlib, sys
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

HERE = pathlib.Path(__file__).parent
COLS = [("rec_id", 9), ("decision", 11), ("decision_reason", 30), ("title", 50), ("authors", 22), ("year", 6),
        ("journal", 24), ("claude_note", 50), ("link", 30), ("abstract", 90)]


def make(day):
    rows = [r for r in csv.DictReader(open(HERE / f"screening_{day}.csv")) if not r["decision"].strip()]
    wb = Workbook(); ws = wb.active; ws.title = "to_review"
    for j, (c, w) in enumerate(COLS, 1):
        h = ws.cell(1, j, c); h.font = Font(name="Arial", bold=True, color="FFFFFF"); h.fill = PatternFill("solid", fgColor="6B2D5C")
        ws.column_dimensions[h.column_letter].width = w
    for i, r in enumerate(rows, 2):
        link = f"https://doi.org/{r['doi']}" if r["doi"] else (f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/" if r["pmid"] else "")
        vals = [r["rec_id"], "", "", r["title"], r["authors"].split(";")[0] + (" et al." if ";" in r["authors"] else ""), r["year"],
                r["journal"], r["reason"], link, r["abstract"][:3000]]
        for j, v in enumerate(vals, 1):
            c = ws.cell(i, j, v); c.font = Font(name="Arial", size=10); c.alignment = Alignment(wrap_text=True, vertical="top")
            if j in (2, 3):
                c.fill = PatternFill("solid", fgColor="FFF7CC")
        ws.row_dimensions[i].height = 120
    dv = DataValidation(type="list", formula1='"include,exclude"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(f"B2:B{len(rows) + 1}")
    ws.freeze_panes = "D2"
    out = HERE / f"to_review_{day}.xlsx"; wb.save(out)
    print(f"{len(rows)} records -> {out}")


def read(day):
    ws = load_workbook(HERE / f"to_review_{day}.xlsx").active
    answers = {r[0]: (r[1], r[2]) for r in ws.iter_rows(min_row=2, values_only=True) if r[0] and r[1]}
    p = HERE / f"screening_{day}.csv"
    rows = list(csv.DictReader(open(p)))
    for r in rows:
        if r["rec_id"] in answers:
            d = str(answers[r["rec_id"]][0]).strip().lower()
            r["decision"] = "include" if d.startswith("inc") or d.startswith("inl") else "exclude" if d.startswith("ex") else d  # tolerate typos
            r["decision_reason"] = answers[r["rec_id"]][1] or "Sofia (review file)"
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"{len(answers)} decisions copied into {p.name}")


if __name__ == "__main__":
    {"make": make, "read": read}[sys.argv[1]](sys.argv[2])
