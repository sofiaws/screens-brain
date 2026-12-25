"""Build the review workbook Sofia uses to verify draft extractions.

    python3 extraction/build_review.py [paper_id ...]     (default: all drafted papers)
    -> extraction/review/review_<date>.xlsx

One sheet per table (papers, samples, findings, measures) plus 'flags' (every extractor note that asks
for a decision) and 'new_vocab'. Each row has `verified` (dropdown: yes / corrected / no) and `correction`
columns. The full text file for each paper is listed on the papers sheet.
"""
import csv, datetime, pathlib, re, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "extraction" / "drafts"
FLAG = re.compile(r"\b(flag|check|verify|uncertain|inconsistent|implausible|overlap|not available|supplement|unclear|new vocab|reconsider|ask)\b", re.I)
HEAD = PatternFill("solid", fgColor="6B2D5C"); IN = PatternFill("solid", fgColor="FFF7CC")


def sheet(wb, name, rows, cols, widths=None):
    ws = wb.create_sheet(name)
    allc = ["verified", "correction"] + cols
    for j, c in enumerate(allc, 1):
        h = ws.cell(1, j, c); h.font = Font(name="Arial", bold=True, color="FFFFFF"); h.fill = HEAD
        ws.column_dimensions[get_column_letter(j)].width = (widths or {}).get(c, 12 if j <= 2 else 18)
    for i, r in enumerate(rows, 2):
        for j, c in enumerate(allc, 1):
            cell = ws.cell(i, j, r.get(c, "")); cell.font = Font(name="Arial", size=9); cell.alignment = Alignment(wrap_text=True, vertical="top")
            if j <= 2:
                cell.fill = IN
    dv = DataValidation(type="list", formula1='"yes,corrected,no"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(f"A2:A{max(2, len(rows) + 1)}")
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(allc))}{len(rows) + 1}"
    return ws


def main(ids):
    t = {n: list(csv.DictReader(open(D / f"{n}.csv"))) for n in ("papers", "samples", "findings", "measures")}
    if ids:
        t["papers"] = [r for r in t["papers"] if r["paper_id"] in ids]
        t["findings"] = [r for r in t["findings"] if r["paper_id"] in ids]
    pids = {r["paper_id"] for r in t["papers"]}
    sids = {s.strip() for r in t["papers"] for s in r["sample_id"].split(";")}
    t["samples"] = [r for r in t["samples"] if r["sample_id"] in sids]
    files = {f.name.split("_")[0]: f.name for f in (ROOT / "pdfs" / "files").iterdir()}
    for r in t["papers"]:
        r["full_text"] = files.get(r["paper_id"], "MISSING")
    wb = Workbook(); ws = wb.active; ws.title = "README"
    notes = [
        "Review of Claude's draft extractions. Nothing here is verified until you mark it.",
        "For each row: set 'verified' to yes / corrected / no. If corrected, write the correct value(s) in 'correction' (column = value).",
        "Every value cites its source in source_location. Full texts are in pdfs/files/ (file name on the papers sheet).",
        "The 'flags' sheet collects every note that needs a decision (sample overlap, coordinates that don't match labels, missing supplements, new vocabulary).",
        "Coding rules: extraction/CODING_RULES.md. Direction: positive = more use / clinical group / screen condition goes with higher activation or stronger connectivity.",
        f"Papers: {len(t['papers'])}   Findings: {len(t['findings'])}   Samples: {len(t['samples'])}   Built {datetime.date.today()}",
    ]
    for i, n in enumerate(notes, 1):
        c = ws.cell(i, 1, n); c.font = Font(name="Arial", size=11, bold=(i == 1))
    ws.column_dimensions["A"].width = 140
    pc = ["paper_id", "full_text"] + [c for c in t["papers"][0] if c not in ("paper_id",)] if t["papers"] else []
    sheet(wb, "papers", t["papers"], [c for c in pc if c != "full_text"] [:1] + ["full_text"] + [c for c in pc[2:] if c != "full_text"],
          {"title": 40, "extractor_notes": 60, "covariates": 25})
    sheet(wb, "samples", t["samples"], list(t["samples"][0]) if t["samples"] else [], {"extractor_notes": 50, "clinical_criteria": 30})
    sheet(wb, "findings", t["findings"], list(t["findings"][0]) if t["findings"] else [],
          {"extractor_notes": 60, "exposure_variable": 35, "task_contrast": 28, "effect_reported": 30, "source_location": 26})
    sheet(wb, "measures", t["measures"], list(t["measures"][0]) if t["measures"] else [], {"format": 50, "name": 35})
    flags = []
    for n in ("papers", "samples", "findings"):
        for r in t[n]:
            if FLAG.search(r.get("extractor_notes", "")):
                flags.append({"table": n, "id": r.get("finding_id") or r.get("sample_id") or r.get("paper_id"), "note": r["extractor_notes"]})
    sheet(wb, "flags", flags, ["table", "id", "note"], {"note": 120, "id": 22})
    out = ROOT / "extraction" / "review" / f"review_{datetime.date.today()}.xlsx"
    out.parent.mkdir(exist_ok=True); wb.save(out)
    print(f"{len(t['papers'])} papers, {len(t['findings'])} findings, {len(flags)} flags -> {out}")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
