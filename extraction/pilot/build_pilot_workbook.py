"""Build the blank pilot extraction workbook for hand-coding.

Bibliographic fields (id, authors, year, title, DOI, file) are prefilled from the screening sheet;
every coding field is blank. Dropdowns come from data/vocab.csv plus "Other (specify)".

Usage: python3 extraction/pilot/build_pilot_workbook.py
Output: extraction/pilot/pilot_extraction_blank.xlsx
"""
import csv, pathlib
from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).with_name("pilot_extraction_blank.xlsx")

# rec_id -> why it is in the pilot (covers each study type, design, fMRI context and analysis level)
PILOT = [
    ("R0165", "Social media checking; longitudinal; task activation (Social Incentive Delay); local cohort"),
    ("R0169", "ABCD baseline; video gaming; task activation (SST + n-back); very large N"),
    ("R0160", "ABCD + HCP-D; screen media activity patterns; resting-state network connectivity; two cohorts in one paper"),
    ("R0171", "Small local sample (8-12 y); ScreenQ access/content/frequency; resting-state within/between networks"),
    ("R0036", "ABCD; problematic social media use; connectome-based predictive modelling (edge-level prediction: tests the codebook)"),
    ("R0333", "In-scanner social media 'like' paradigm (Instagram-like task)"),
    ("R0402", "Clinical case-control (internet gaming addiction); resting-state seed-based FC (PCC); hours-of-use correlation"),
    ("R0382", "Clinical case-control (internet gaming addiction); task activation (go/no-go)"),
    ("R0373", "Clinical case-control (internet addiction); resting-state graph metrics"),
    ("R1763", "Exposure experiment: randomised multi-week violent vs non-violent game play, go/no-go fMRI; young adults 18-29 (replaces R0232, full text not yet available)"),
    ("R0144", "Moderation design: neural popularity tracking moderates daily social media time -> affect"),
]

ARIAL = "Arial"
F = Font(name=ARIAL, size=10)
FB = Font(name=ARIAL, size=10, bold=True)
FH = Font(name=ARIAL, size=10, bold=True, color="FFFFFF")
FEX = Font(name=ARIAL, size=10, italic=True, color="808080")
FILL_HEAD = PatternFill("solid", fgColor="6B2D5C")
FILL_IN = PatternFill("solid", fgColor="FFF7CC")   # cells to fill in
FILL_PRE = PatternFill("solid", fgColor="EEF1F5")  # prefilled, do not edit
FILL_EX = PatternFill("solid", fgColor="F2F2F2")   # example row
THIN = Border(bottom=Side(style="thin", color="D6DCE3"))
WRAP = Alignment(wrap_text=True, vertical="top")

vocab = list(csv.DictReader(open(ROOT / "data" / "vocab.csv")))
sheet = {r["rec_id"]: r for r in csv.DictReader(open(ROOT / "screening" / "screening_2026-10-24.csv"))}


def lst(var):
    return [r["value"] for r in vocab if r["variable"] == var] + ["Other (specify)"]


LISTS = {
    "design": lst("design"), "study_type": lst("study_type"), "exposure_construct": lst("exposure_construct"),
    "exposure_measure_type": ["Questionnaire", "Passive sensing", "Experimental", "Other (specify)"],
    "exposure_measure": lst("exposure_measure"), "analysis_approach": lst("analysis_approach"),
    "fmri_context": ["task", "rest"], "task_domain": lst("task_domain"), "analysis_level": lst("analysis_level"),
    "network": lst("network"), "association_type": lst("association_type"),
    "direction": ["positive", "negative", "ns"], "yesno": ["TRUE", "FALSE"],
    "fmri_type": lst("fmri_type"), "covariate": lst("covariate"), "moderator": lst("moderator") + ["None"],
    "clinical_condition": lst("clinical_condition"), "mental_health_measure": lst("mental_health_measure"),
    "respondent": ["Child/adolescent", "Parent", "Device", "In scanner", "Other (specify)"],
}

wb = Workbook()

# ---------- README ----------
ws = wb.active
ws.title = "README"
ws.column_dimensions["A"].width = 22
ws.column_dimensions["B"].width = 110
rows = [
    ("Pilot extraction", "Hand-code these 11 papers before Claude's extraction of the same papers is compared with yours. Do not look at Claude's version first."),
    ("", ""),
    ("Legend", "Yellow cells = fill in.  Grey-blue cells = prefilled from the screening sheet, leave as they are.  Grey italic row = EXAMPLE (fictional), delete or overwrite it."),
    ("Dropdowns", "Single-value fields have dropdowns (built from data/vocab.csv). If nothing fits, pick 'Other (specify)' and write the value in the notes column."),
    ("Multi-value", "fmri_types, task_domains, covariates, moderators, platforms, constructs: type values separated by '; ' using the wording on the 'vocab' sheet."),
    ("One row per test", "findings: one row per TESTED association, including non-significant ones (direction = ns). If a paper reports 'no other region was significant' after a whole-brain test, add one row with region = 'whole-brain (no other clusters)' and direction = ns."),
    ("Direction", "positive = more use goes with higher activation / stronger connectivity. For case-control papers: positive = clinical group > controls. For acute experiments: positive = screen condition > control condition."),
    ("Effect size", "effect_r: standardised r if reported or derivable (note the conversion in notes, e.g. 'from t(40)=3.1'). Leave blank if not derivable."),
    ("Source", "source_location is required for every finding: page, table or figure (e.g. 'Table 2', 'Fig 3B', 'p. 6, para 2', 'eTable 4' for supplements)."),
    ("Regions", "region / seed / target: Desikan-Killiany labels for cortex (e.g. 'rostral middle frontal', 'medial orbitofrontal') and aseg names for subcortex (accumbens, caudate, amygdala, ...). Also copy the paper's own label into notes."),
    ("Networks", "network_a / network_b: closest Gordon-style network from the dropdown; write the paper's own network name in notes."),
    ("Moderation", "association_type = Moderation when the fMRI measure moderates an exposure -> outcome link; name the outcome in moderated_outcome (e.g. 'daily positive affect'). Reporting format is still a draft: note anything that does not fit."),
    ("Clinical", "samples.clinical_condition: any diagnosed group (IGD, depression ...), or 'None (community sample)'. papers.mental_health_measures: symptom scales analysed with the fMRI data (depressive symptoms ...). Both feed the site's clinical filter."),
    ("Samples", "samples: one row per sample (cohort + wave). ABCD baseline and ABCD Y2 are separate rows with cohort = ABCD. Each local sample gets its own sample_id and cohort."),
    ("Time", "papers.minutes_spent: rough time per paper, to plan the full extraction."),
    ("Supplements", "Supplementary files were not downloaded. If a value is only in the supplement, note it and fetch it from the journal page."),
    ("", ""),
    ("Pilot papers", "Full texts are in pdfs/files/ (file name in the papers sheet)."),
]
for i, (a, b) in enumerate(rows, 1):
    ws.cell(i, 1, a).font = FB
    c = ws.cell(i, 2, b); c.font = F; c.alignment = WRAP
ws.cell(1, 1).font = Font(name=ARIAL, size=14, bold=True, color="6B2D5C")
r0 = len(rows) + 1
for j, h in enumerate(["rec_id", "Why it is in the pilot"], 1):
    c = ws.cell(r0, j, h); c.font = FH; c.fill = FILL_HEAD
for i, (rid, why) in enumerate(PILOT, r0 + 1):
    ws.cell(i, 1, rid).font = F
    c = ws.cell(i, 2, f"{sheet[rid]['authors'].split(';')[0]} ({sheet[rid]['year']}): {why}"); c.font = F; c.alignment = WRAP

# ---------- vocab (dropdown sources) ----------
wv = wb.create_sheet("vocab")
for j, (name, values) in enumerate(LISTS.items(), 1):
    col = get_column_letter(j)
    h = wv.cell(1, j, name); h.font = FH; h.fill = FILL_HEAD
    for i, v in enumerate(values, 2):
        wv.cell(i, j, v).font = F
    wv.column_dimensions[col].width = max(14, max(len(v) for v in values) + 2)
    wb.defined_names[f"L_{name}"] = DefinedName(f"L_{name}", attr_text=f"vocab!${col}$2:${col}${len(values) + 1}")


def table(title, cols, prefill=None, example=None, n_blank=0):
    """cols: list of (name, width, list_name or None, comment or None, prefilled?)"""
    w = wb.create_sheet(title)
    for j, (name, width, lname, note, pre) in enumerate(cols, 1):
        c = w.cell(1, j, name); c.font = FH; c.fill = FILL_HEAD; c.alignment = Alignment(wrap_text=True, vertical="center")
        if note:
            c.comment = Comment(note, "Claude")
        w.column_dimensions[get_column_letter(j)].width = width
    w.freeze_panes = "B2"
    r = 2
    if example:
        for j, v in enumerate(example, 1):
            c = w.cell(r, j, v); c.font = FEX; c.fill = FILL_EX
        r += 1
    body = (prefill or []) + [[""] * len(cols)] * n_blank
    for vals in body:
        for j, (name, width, lname, note, pre) in enumerate(cols, 1):
            v = vals[j - 1] if j - 1 < len(vals) else ""
            c = w.cell(r, j, v if v != "" else None)
            c.font = F; c.border = THIN; c.alignment = WRAP
            c.fill = FILL_PRE if pre else FILL_IN
        r += 1
    last = max(r - 1, 2)
    for j, (name, width, lname, note, pre) in enumerate(cols, 1):
        if lname:
            dv = DataValidation(type="list", formula1=f"=L_{lname}", allow_blank=True, showErrorMessage=False)
            w.add_data_validation(dv)
            dv.add(f"{get_column_letter(j)}2:{get_column_letter(j)}{last + 200}")
    return w


P = lambda name, width=16, lname=None, note=None, pre=False: (name, width, lname, note, pre)

papers_cols = [
    P("paper_id", 10, pre=True), P("file", 26, pre=True), P("authors", 22, pre=True), P("year", 7, pre=True),
    P("title", 40, pre=True), P("doi", 22, pre=True),
    P("preprint", 9, "yesno"), P("sample_id", 14, note="One or more sample_ids from the samples sheet, separated by '; '"),
    P("design", 15, "design"), P("fmri_types", 12, note="Task; Rest"), P("task_domains", 22, note="From vocab: task_domain"),
    P("exposure_construct", 20, "exposure_construct"), P("exposure_measure_type", 16, "exposure_measure_type"),
    P("exposure_measure", 18, "exposure_measure"), P("instrument_id", 16, note="Short id; describe the instrument on the measures sheet"),
    P("platforms", 16, note="Apps covered (data donation / device logging), '; '-separated"),
    P("study_type", 20, "study_type"), P("analysis_approach", 14, "analysis_approach"),
    P("covariates", 26, note="From vocab: covariate, '; '-separated"), P("moderators", 18, note="Variables tested as moderators, or None"),
    P("mental_health_measures", 22, note="Symptom dimensions analysed with the fMRI data, from vocab: mental_health_measure, '; '-separated (e.g. 'Depressive symptoms; Anxiety symptoms')"),
    P("exclusion_flag", 14, note="Anything that makes you doubt inclusion after reading the full text (age, modality, no fMRI association...)"),
    P("minutes_spent", 9), P("notes", 40),
]
prefill = []
for rid, _ in PILOT:
    s = sheet[rid]
    prefill.append([rid, s["pdf"].replace("pdfs/files/", ""), s["authors"].split(";")[0] + (" et al." if ";" in s["authors"] else ""),
                    s["year"], s["title"], s["doi"]])
table("papers", papers_cols, prefill=prefill,
      example=["EXAMPLE", "(fictional)", "Example A et al.", 2024, "Fictional example row - delete", "", "FALSE", "EX-LOCAL1", "Cross-sectional",
               "Rest", "", "Social media time", "Questionnaire", "Self-report", "EX-ITEMS", "", "Real-world use", "ROI",
               "Age; Sex; Head motion", "Sex", "Depressive symptoms", "", 45, "Seed = bilateral NAcc"])

samples_cols = [P("sample_id", 14), P("paper_id", 10, note="Paper(s) using this sample"), P("cohort", 16, note="e.g. ABCD, HCP-D; local samples: same as sample_id"),
                P("wave", 12), P("country", 14), P("n", 8, note="N in the fMRI analysis (not the recruited N)"),
                P("n_recruited", 10), P("age_min", 8), P("age_max", 8), P("age_mean", 8, note="Mean age (inclusion rule: mean ≤ 30; youth sample flag: mean < 18)"),
                P("age_sd", 8), P("pct_female", 9), P("clinical_condition", 22, "clinical_condition", note="Diagnosed group in this sample, or 'None (community sample)'. Case-control papers: one samples row per group (cases, controls)."),
                P("clinical_criteria", 18, note="How the group was defined, e.g. 'DSM-5 IGD >=5/9; YIAS > 50'"),
                P("source_location", 14), P("notes", 36)]
table("samples", samples_cols, n_blank=15,
      example=["EX-LOCAL1", "EXAMPLE", "EX-LOCAL1", "", "Switzerland", 62, 70, 12, 16, 14.1, 1.2, 52, "None (community sample)", "", "Table 1", "Fictional example row - delete"])

findings_cols = [
    P("finding_id", 10, note="paper_id + running number, e.g. R0165-01"), P("paper_id", 10), P("sample_id", 12, note="Only if the paper reports results per sample"),
    P("fmri_context", 10, "fmri_context"), P("task_domain", 20, "task_domain"), P("task_contrast", 22, note="The paper's contrast, e.g. 'anticipation reward > neutral'"),
    P("analysis_level", 15, "analysis_level"), P("region", 18, note="Activation: DK / aseg label"), P("hemisphere", 8, note="L / R / bilateral"),
    P("seed", 16), P("target", 16), P("network_a", 16, "network"), P("network_b", 16, "network"), P("metric", 16, note="Global/graph or seed metric, e.g. 'global efficiency', 'ReHo', 'ALFF'"),
    P("exposure_variable", 22, note="Exact exposure variable in this test (e.g. 'checking frequency, continuous'; 'IGD vs HC')"),
    P("association_type", 12, "association_type"), P("moderated_outcome", 18),
    P("direction", 10, "direction"), P("effect_r", 8), P("effect_reported", 18, note="As reported: e.g. 'beta = 0.12', 't(40) = 3.1', 'Z = 4.2'"),
    P("p_value", 9), P("corrected", 9, "yesno"), P("correction_method", 16, note="e.g. FWE cluster, FDR, Bonferroni, none"),
    P("covariates_this_test", 20, note="Only if different from the paper-level covariates"),
    P("source_location", 14, note="Required: page / table / figure"), P("notes", 36),
]
table("findings", findings_cols, n_blank=120,
      example=["EXAMPLE-01", "EXAMPLE", "", "rest", "", "", "Seed-based", "", "L", "accumbens", "medial orbitofrontal", "", "", "seed-to-voxel FC",
               "social media hours/day", "Direct", "", "positive", 0.21, "r = .21", 0.01, "TRUE", "FWE cluster", "", "Table 3", "Fictional example row - delete"])

measures_cols = [P("instrument_id", 14), P("name", 30), P("measure_type", 16, "exposure_measure_type"), P("measure", 16, "exposure_measure"),
                 P("constructs", 22, note="From vocab: exposure_construct, '; '-separated"), P("respondent", 16, "respondent"),
                 P("format", 34, note="Items and response scale"), P("time_frame", 14), P("platforms", 16), P("reference", 24, note="Citation for the instrument, if given"),
                 P("source_location", 14), P("notes", 30)]
table("measures", measures_cols, n_blank=15,
      example=["EX-ITEMS", "Study-specific social media items (fictional)", "Questionnaire", "Self-report", "Social media time", "Child/adolescent",
               "2 items, hours per day on weekdays / weekend days", "Typical week", "", "", "Methods p. 4", "Fictional example row - delete"])

wb.move_sheet("vocab", offset=len(wb.sheetnames))
for w in wb.worksheets:
    w.sheet_view.zoomScale = 110
wb.save(OUT)
print("saved", OUT)
