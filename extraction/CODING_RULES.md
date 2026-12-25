# Coding rules

Claude extracts; Sofia verifies every paper before it moves to `data/`. Decisions marked with a date were made by Sofia.

## Where drafts live

`extraction/drafts/` holds the same tables as `data/` (`papers.csv`, `samples.csv`, `findings.csv`, `measures.csv`), plus:
- `source_location` on every row that carries a value from the paper (page / table / figure / supplement)
- `extractor_notes` for anything uncertain, conversions, and the paper's own labels
- `paper_id` = the screening `rec_id` (e.g. R0165), so drafts link back to the screening sheet

`python3 extraction/build_review.py` turns the drafts into a review workbook for Sofia (one sheet per table, with a `verified` and `correction` column). Only rows Sofia marks verified are promoted to `data/`.

## Framing: exposure is always the positive side (Sofia 2026-10-24)

Every finding has an `exposure_label` that names the exposure as the "more" side, so the site can always read
"<exposure_label> → higher / lower <brain measure>":
- continuous use: "More social media checking", "More frequent screen use"
- groups: "Problematic smartphone use vs controls", "Habitual vs non-habitual checking"
- paradigms: "Many vs few likes", "Chatting with an AI vs a human partner"
- experiments: "Screen time vs active play"; a restriction condition is labelled from the use side ("Normal smartphone use vs 72 h restriction") and the direction and r are flipped accordingly
- scales where a higher score means less use are labelled as such ("Less parent-child interaction during screen use") or flipped; never leave the label and direction pointing different ways.

## Unit of coding

- **Findings: one row per tested association**, significant or not. If a whole-brain analysis reports "no other clusters", add one row `region = whole-brain (no other clusters)`, `direction = ns`.
- **Machine-learning / predictive models (CPM, SVM ...): one finding per predictive network** (2026-10-24). E.g. CPM positive network and negative network = two rows, `analysis_level = Predictive model`, `metric = CPM positive network` / `CPM negative network`, `effect_r` = prediction r. Classification accuracy goes in `extractor_notes`.
- **Graph metrics** (`analysis_level = Graph metrics`): network-topology measures, either for the whole brain (global efficiency, modularity, path length, small-worldness) or for one region (nodal degree, betweenness, efficiency - code the region).
- **Clinical case-control**: positive = clinical group > controls. Correlations with severity within the clinical group are separate rows (`exposure_variable` = severity scale).
- **Acute / multi-week exposure experiments**: positive = screen condition > control condition.
- **In-scanner paradigms**: positive = more of the media feature (e.g. many vs few likes, AI vs human partner) goes with higher activation.
- **Moderation** (2026-10-24, reporting still open): `association_type = Moderation`, `moderated_outcome` names the outcome; direction describes the interaction as reported (e.g. stronger exposure-outcome link at higher activation = positive).
- Longitudinal: code each tested exposure → brain path; note lag in `extractor_notes`.

## Large connectivity analyses

- When a paper tests hundreds of connections and lists the significant ones only in a figure or supplement, code every connection named in the text as its own row and add one summary row for the rest with `is_summary = TRUE` (`extractor_notes: n tests, n significant`). Summary rows are kept for the record and the download but are not shown in the site's charts and lists. Flag the supplement as needed for full coding.

## Regions and networks

- Peaks reported as coordinates: label with `extraction/tools/mni_to_dk.py` (Desikan-Killiany cortex, aseg subcortex; Talairach converted). Record the paper's own label and the peak in `extractor_notes`; if the tool reports a distance > 0 mm, note it.
- Regions named but without coordinates: map the paper's label to the closest DK / aseg label by name (e.g. DLPFC → rostral middle frontal; vmPFC → medial orbitofrontal; ventral striatum / NAcc → accumbens; ACC → caudal or rostral anterior cingulate by position; TPJ → supramarginal; dmPFC → superior frontal).
- Networks: closest Gordon-style network (default mode, frontoparietal = central executive / ECN, cingulo-opercular, salience, dorsal attention, ventral attention, visual, sensorimotor, subcortical / reward). Paper's own name in notes.

## Effect sizes (2026-10-24)

Convert to r when possible; leave `effect_r` blank otherwise and copy the reported statistic into `effect_reported`.
- t with df: r = t / √(t² + df)
- F(1, df): r = √(F / (F + df))
- Cohen's d (two groups): r = d / √(d² + 4)
- z (e.g. Wilcoxon, or peak Z with N): r = z / √N
- Standardised β from simple regression: r ≈ β; from multiple regression: copy β, note "β, adjusted", do not convert
- Partial η²: r = √η² (note "partial")
- Peak voxel statistics from whole-brain maps are inflated; still convert, but mark `extractor_notes: peak statistic`

## Samples and cohorts (2026-10-24)

- One `samples` row per group per wave **per paper**: `sample_id = <paper_id>-<label>` (e.g. R0169-ABCD-Y0), because the analytic N differs between papers using the same wave. Papers from one cohort share the `cohort` value, which is what the site counts. Case-control: cases and controls as two rows; `papers.sample_id` lists both, `; `-separated.
- **Same cohort** when papers share lab, recruitment site and recruitment period, unless the paper states otherwise (e.g. the Hangzhou/Dong IGD sample, the Seoul Han IGD sample). Uncertain cases: flag in `extractor_notes: possible overlap with <paper_id>` for Sofia.
- `n` = N in the fMRI analysis, not recruited N.
- `clinical_condition`: detailed value from vocab (e.g. Internet gaming disorder); the site groups it.

## Media domain and exposure

- `media_domains` (several allowed): Social media · Video games · Smartphone · Internet (general) · TV / video · General screen time · AI / chatbots. IGD → Video games; internet addiction → Internet (general); problematic smartphone use → Smartphone.
- AI (2026-10-24): include engagement with AI systems (chatbots, LLM agents, AI companions), measured in real life or in the scanner. AI used only to analyse data is out.

## Sample ages (2026-10-26)
- Record `age_min` and `age_max` when the paper gives a range. When it gives none, record `age_mean` and `age_sd` (with the source location in `extractor_notes`); the site then shows "mean age M (SD)". Record `age_sd` whenever it is reported.
