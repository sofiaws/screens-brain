# Digital Media & Functional Brain Development — living evidence map

(Site title changed from "Screens & the Developing Brain" by Sofia, 2026-12-25; the folder and repo keep the old short name.)

A public, continuously updated website mapping every fMRI study that links social media use or screen time to brain function in children, adolescents and young adults (0–30; scope widened from 0–18 on 2026-10-24). The site reports how many studies include participants under 18 and lets users filter by age. It is a resource, not a paper: no preregistration, but every method decision is documented on the site's "This review" page.

Owner: Sofia (postdoc, developmental cognitive neuroscience, University of Zurich). She decides on inclusion and verifies every extraction. Claude finds, drafts and builds.

A clickable prototype with fictional data exists (`prototype/screen-brain-atlas.html`). Use it as the reference for structure, views and design. Its data is invented; never copy any of it into real data files.

---

## Scope (inclusion criteria — confirmed 2026-10-23)

| Criterion | Rule |
|---|---|
| Population | Children, adolescents and young adults aged 0–30 (widened from 0–18 by Sofia, 2026-10-24). Samples extending past 30 are included if mean age ≤ 30 or results for ≤ 30-year-olds are reported separately. Every paper is flagged for whether it includes participants under 18 and whether the sample is a youth sample (mean age < 18). |
| Exposure | **Main interest: social media and engagement with AI** (chatbots, AI agents; AI used only to analyse data is out). Also in scope: smartphone use, general screen time / TV, short video (TikTok-style apps, incl. short-video addiction) and cyberbullying (Sofia 2026-12-25). **Internet addiction is excluded** (set aside 2026-10-26; final decision by Sofia 2026-12-25). **Video games and internet gaming disorder are excluded** (Sofia 2026-10-24; 192 papers set aside, list in `screening/included_by_medium_2026-10-24.csv`). Any measurement method. |
| Imaging | **Task fMRI and resting-state fMRI only (BOLD).** No structural MRI, DTI, EEG, fNIRS, MEG, ASL perfusion (decided 2026-10-24). Multimodal papers are included for their fMRI results only. |
| Analysis | Reports an association between the exposure and an fMRI measure (activation or connectivity). |
| Study types | Real-world use measured; in-scanner social media paradigms (e.g. "like" tasks); acute exposure experiments (screen exposure manipulated before/during scanning, e.g. violent vs non-violent game). Flagged as separate study types (decided 2026-10-24). |
| Designs | Cross-sectional, longitudinal, experimental, case-control. Clinical samples (e.g. problematic smartphone, social media or short-video use vs controls; internet gaming disorder and internet addiction are excluded, Sofia 2026-12-25) are included whenever they report fMRI (decided 2026-10-24); coded as design "case-control" so users can filter them. |
| Association type | Direct associations **and** moderation-only designs (fMRI measure moderates an exposure → outcome link) are included (decided 2026-10-24). How to report moderation findings: draft in `findings.association_type`, to be agreed. |
| Publication | Peer-reviewed articles and preprints (preprints flagged, updated when published). English-language only (confirmed by Sofia, 2026-10-23). Registered reports / registered studies without results are kept out of the results but listed on the site (`data/registered_reports.csv`, decision "registered_report"; Sofia 2026-12-25). |

## Workflow and roles

1. **Search.** Claude runs the searches (PubMed and OpenAlex via their APIs; Sofia exports from Scopus / Web of Science / PsycINFO through UZH if wanted) and de-duplicates.
2. **Screening.** Claude proposes candidates with a short reason for each. **Sofia makes every include/exclude decision.** She decides in the Claude conversation, not in the .csv (Sofia 2026-12-25): Claude shows each candidate with a short summary and DOI link, Sofia replies with her decisions, and Claude writes them into `decision` / `decision_reason` of the screening sheet in `screening/`.
3. **Full texts.** Open-access PDFs can be fetched by DOI (e.g. Unpaywall, PMC). Paywalled PDFs: Sofia downloads them (UZH VPN, Zotero "Find Available PDF") into `pdfs/`. Do not bulk-scrape publisher sites.
4. **Extraction.** Claude extracts all papers into `extraction/drafts/`, following `extraction/CODING_RULES.md` and citing the page/table/figure for every value. **Sofia decided (2026-10-24) not to verify extractions.** Instead every extraction must pass `extraction/validate.py` (no errors) before release, released rows get `verified_by = "Claude (automated checks, not human-verified)"`, and the site states this on the methods page and in the download. Never write Sofia's name in `verified_by`. Gaming drafts from the pilot are kept in `extraction/drafts/deferred_gaming/`, out of the data.
5. **Pilot first.** Claude extracts the 11 pilot papers (`extraction/pilot/build_pilot_workbook.py` lists them); Sofia verifies them closely and the codebook is refined before scaling up.
6. **Two-weekly update** (Sofia 2026-11-12). The scheduled task `screens-brain-search` runs on the 1st and 15th of each month: it re-runs the saved searches, proposes include / maybe / exclude for new records in the screening sheet, and notifies Sofia of the candidates. Sofia still decides.
7. **Release.** Each data update is a numbered release (v0.1, v0.2 …) with a changelog.

## Data model

Three linked tables keep papers, cohorts and findings apart, so the same children are never counted twice.

**papers** — one row per paper: `paper_id, authors, year, title, doi, preprint, sample_id, design, fmri_types, task_domains, media_domains, exposure_construct, exposure_measure_type, exposure_measure, instrument_id, platforms, study_type, analysis_approach (whole-brain / atlas-wide / ROI), covariates, moderators, mental_health_measures, release_added, verified_by`

**samples** — `sample_id, cohort, wave, country, n, age_min, age_max, age_mean, age_sd, clinical_condition, clinical_criteria` (ABCD baseline, ABCD Y2 … share cohort "ABCD"; each local sample is its own cohort)

**findings** — one row per **tested** association, including non-significant ones: `finding_id, paper_id, fmri_context (task/rest), task_domain, analysis_level, region, seed, target, network_a, network_b, metric, association_type (direct / moderation), moderated_outcome, direction (positive/negative/ns), effect_r, corrected, source_location`

Plus reference tables:
- **measures** (measures library): `instrument_id, name, measure_type, measure, constructs, respondent, format, time_frame, platforms`
- **datasets**: `name, country, sample, ages_waves, social_media_measures, fmri, access_type (open / application / contact investigators), how_to_access, cohort, sample_type, longitudinal, assessment, n (whole-cohort size, used for sorting)` (curated entries; the Datasets page also lists every cohort from the included papers, derived automatically, in one filterable list)
- **vocab**: controlled values for every coded variable (see below)

### Controlled vocabularies (open)

Every coded variable has an **"Other (specify)"** option. New values are added to `vocab` at the next release and appear automatically in filters/charts/downloads (no "new" tags; Sofia 2026-10-26). Filters and charts must be built from the data, never hard-coded lists. Long lists are grouped via the `group` column in `vocab.csv` (task paradigm, exposure, exposure assessment, associated factors, diagnoses, symptoms); the site shows groups that open into individual values. New values need a group, otherwise they land in "Other".

- Exposure construct: total screen time, social media time, problematic use, checking behaviour, active vs passive use, social feedback (likes)
- Exposure measure (hierarchical): Questionnaire → self-report, parent report · Passive sensing → data donation (record which apps), device logging · Experimental → in-scanner paradigm
- Task domains: reward (MID), inhibitory control (SST), working memory (n-back), emotion processing, social feedback, social media "like" paradigm
- Analysis levels: activation, between-network, within-network, seed-based, global/graph
- Networks: Gordon (2016) networks (default mode, frontoparietal, cingulo-opercular, salience, dorsal attention, ventral attention, visual, sensorimotor, auditory, cingulo-parietal, retrosplenial temporal) + subcortical/reward; the matrix also shows Cerebellar and Multiple networks (Sofia 2026-12-25); anything else (e.g. language) is listed below the matrix. Region names are shown lobe-first ("Parietal (inferior)") so neighbours sort together.
- Covariates: age, sex, SES, puberty, head motion, site/scanner, prior mental health, sleep (+ new as they appear)
- Moderators: sex, age, SES, prior mental health, or none
- Clinical condition (samples; coded in detail, filtered by group): Problematic digital use (problematic smartphone use, problematic social media use, short-video addiction) · Depression · Anxiety · ADHD · Autism · Other · None (community sample). Groups simplified by Sofia 2026-10-24.
- Mental-health measures (papers; coded in detail, filtered by group): depressive symptoms · anxiety symptoms · internalizing · externalizing · ADHD symptoms · problematic digital use symptoms · wellbeing & loneliness · other (sleep, self-harm ...)
- Media domain (papers, multi): social media, video games, smartphone, internet (general), TV / video, general screen time, AI / chatbots (added 2026-10-24 for the topic filter)
- Direction convention: **positive = more use ↔ higher activation / stronger connectivity**. Every finding is framed with the exposure as the positive side ("more screen time → higher activation"; "problematic smartphone use vs controls → lower connectivity"; "many vs few likes → ..."). Each finding has an `exposure_label` written that way; when a paper's scale runs the other way (e.g. higher = less use, or a restriction condition), the direction and r are flipped so they match the label (Sofia 2026-10-24).

### Counting rules
- Toggle between **Papers** and **Independent cohorts** (all papers from one cohort, any wave, count once).
- **One vote per paper** (Sofia 2026-11-12): the brain map, ranked lists and network matrix count each paper (or cohort) once per region / connection / measure, whatever its number of tests: higher or lower if its significant tests agree, mixed if they disagree, no association if none was significant. A "Findings" switch in the filter panel shows every test instead.
- Effect sizes computed from the peak voxel of a whole-brain cluster (`effect_reported` contains "peak") are hidden in the effect-size plot by default and drawn hollow when shown: they overstate the effect.
- Activation views show how often each region was **tested**, not only how often it was significant (ROI-bias and null findings).

## Website structure (Quarto)

Tabs, in groups:
- **At a glance** — "What has been studied" (paired bar charts, every bar clickable to list its papers: fMRI type | design; age band | country; exposure | exposure measure (grouped); adjusted for | moderators), cohort contribution, publications per year, evidence gap map (exposure × analysis level), effect size by sample size, search & screening (PRISMA counts).
- **Findings** — Activation (brain views with clickable regions, task-domain chips, ranked list, finding cards) · Connectivity (Rest / Task / Both toggle; network matrix on top, diagonal = within-network; seed-based and global metrics below) · All findings (searchable, sortable table).
- **Resources** — Datasets (cohorts with fMRI + social media data aged 0–30, access route, papers using them, unused ones flagged) · Measures (library of instruments).
- **This review** — Data & methods (download CSV/Excel, codebook, open-vocabulary rule, search strategy, changelog).

At a glance layout (Sofia 2026-10-26): charts on the left, a sticky "Selected papers" panel on the right that fills from any click (bars, gap-map cells, effect-size dots, years, cohorts).

Global filter rail (grouped, expandable filters; Sofia 2026-10-26; order mirrors At a glance, reset button, Sofia 2026-12-25): fMRI type with task paradigms nested under Task (Sofia 2026-12-25), publication year, media domain, age range, exposure (grouped), exposure assessment (renamed from "exposure measure"; grouped), study type, design, sample / cohort (grouped by country), diagnoses and symptoms (two separate grouped filters), associated factors (covariates and moderators merged; role = either / adjusted for / moderator), country (grouped by world region), include preprints. Every filter starts fully ticked so all findings show (Sofia 2026-10-26); filters where a paper can have no value carry an explicit "none" option (no task (resting state), none/community sample, no symptoms measured, none reported), and a paper passes if any of its values is ticked.

Colours: findings orange = higher, blue = lower, purple = mixed, grey = no association (Sofia 2026-10-26); site accent **blue** on a white page (Sofia 2026-12-25, was forest green), taken from her slides (#78AAD6, #3F7FB8, light fills #E3EEF8 / #C6DCF0, grey links); minimal design with small flat illustrations in her slide style (`site/js/illus.js`); earthy orange #bf6a36, slate blue #457392, plum #7f6189; font Source Sans 3 (Source Sans Pro). Legends read "More use = …".

Deferred: quality / risk-of-bias layer (decide later).

## Tech

- Quarto website with Observable JS for interactivity (static, no server). Data read from CSVs in `data/`.
- Brain views: atlas-based (Desikan-Killiany labels for regions) instead of the prototype's schematic.
- Hosting: **GitHub Pages** (Sofia 2026-12-25). Public site: https://sofiaws.github.io/screens-brain/ · repo: https://github.com/sofiaws/screens-brain (public). `.github/workflows/publish.yml` renders the drafts build (draft data, warning banner) on every push to `main` and deploys it, so publishing = commit + `git push`. `.gitignore` keeps full texts, raw search results and screening sheets (they contain abstracts) out of the repo. GitHub CLI: `extraction/tools/gh/bin/gh` (signed in as sofiaws). Commits use Sofia's GitHub no-reply address. The old Posit Connect Cloud copy is retired (Sofia removing it, 2026-12-25); `site/_publish.yml` deleted.
- Sofia has used Quarto before.

## Suggested folder layout

```
screens-brain-review/
  CLAUDE.md
  prototype/        reference prototype (fictional data)
  search/           saved queries + dated raw results
  screening/        candidates and Sofia's decisions
  pdfs/             full texts (not for publication)
  extraction/       draft extractions awaiting verification
  data/             verified tables (papers, samples, findings, measures, datasets, vocab)
  site/             Quarto project
```

## Next steps

1. ~~Confirm the open scope questions (age rule, language)~~ (done 2026-10-23). Sofia to check the search strings in `search/queries.md`.
2. Searches run 2026-10-23 and 2026-10-24 (ages 0–30, AI terms added; 2,375 unique records). Title/abstract screening done for 1,855 (287 included); 520 AI-term records and 6 maybes open. See `screening/README.md`.
3. Pilot extraction: Claude drafted 11 pilot papers (2026-10-24; 203 findings) in `extraction/drafts/`. Sofia reviews `extraction/review/review_2026-10-24.xlsx` (and the site with `quarto preview site --profile drafts`); codebook refined before the remaining ~276 included papers are extracted.
   Paywalled full texts: Sofia imports `pdfs/needs_manual.ris` into Zotero and runs Find Available PDF; Claude copies them with `python3 -I pdfs/zotero.py collect`.
4. Quarto site scaffolded in `site/` (see `site/README.md`); fills in as verified data lands in `data/`.
