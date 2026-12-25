# Screening

> **Status 2026-10-24 (afternoon).** Sofia screened all 1,855 records: **287 include, 1,566 exclude** at title/abstract stage (her calls are in `decision`; she originally typed them into `proposal`, kept as `screening_2026-10-24_sofia_original.csv`). Still open: R1673, R0258.
> AI-tool terms added to the search: 520 new records, almost all AI-as-analysis-method papers. Proposals: 4 maybe (R1861 ChatGPT dialogue in scanner, R1895 LLM instructor, R2216 humanoid robot, R2217 AI agent with children), 516 exclude.
> AI rule (Sofia 2026-10-24): include studies of people engaging with AI (real-world use or in-scanner interaction); exclude AI used only to analyse data (514 records excluded by this rule, see decision_reason). Open: 'belief' paradigms (R2214, R2187, partly R2216), where participants are told a partner is a computer.
> **Open records to decide: `to_review_2026-10-24.xlsx`** (8 records, decision dropdown). Claude reads it back with `python3 screening/review_open.py read 2026-10-24`.


> **Scope widened to ages 0–30 on 2026-10-24.** Work in `screening_2026-10-24.csv` (supersedes the 2026-10-23 sheet; record ids are unchanged and any decisions are carried over).
> Second search with young-adult terms: PubMed 879, OpenAlex 1,248 → 1,855 unique records across both runs (432 new).
> Proposals: **267 include, 49 maybe, 1,539 exclude**. 48 records excluded on age yesterday are re-opened (reason ends "re-opened 2026-10-24").
> Full text: 150 of 316 candidates in `pdfs/files/`; 166 listed in `pdfs/needs_manual.csv`.
> New open question: IGD **treatment trials** (category `C_treatment`, 15 records): include only when they report IGD vs controls or a severity–fMRI association? Also: is online shopping addiction (R1509) in the exposure scope?


## First search: 2026-10-23

| Step | n |
|---|---|
| PubMed | 557 |
| OpenAlex | 1,061 |
| Unique after de-duplication | 1,423 |
| Claude proposes **include** | 82 |
| Claude proposes **maybe** (age, design or language to check) | 32 |
| Claude proposes **exclude** | 1,309 |

`screening_2026-10-23.csv` is the sheet to work in. One row per record, sorted include → include? → maybe → exclude.
Fill in `decision` (include / exclude) and, for excludes, `decision_reason`. Columns `proposal`, `category` and `reason` are Claude's suggestion only.

How the proposals were made:
- `triage.py` sorted all records by keywords (fMRI term + exposure term + youth term). It does not exclude anything.
- Claude read the titles of all records and the abstracts of ~220 plausible ones, and wrote a reason for each.
- 1,108 records were only judged on title ("Off-topic on title/abstract"): OpenAlex's full-text matching pulls in many unrelated records. A quick skim of those titles is worthwhile.

Categories:
- `A_realworld`: real-world use measured in a general or community sample
- `B_paradigm`: in-scanner social media paradigm
- `C_clinical`: clinical group (internet gaming disorder, internet addiction, problematic smartphone use) vs controls
- `D_experimental`: screen exposure manipulated before or during scanning
- `*_age`, `*_language`, `*_modality`, `A_moderation`: check that one point in the full text

## Decisions (Sofia, 2026-10-24)

1. Clinical IGD / internet-addiction / problematic-smartphone case-control studies: **include** whenever they report fMRI. Coded as design "case-control".
2. Moderation-only designs: **include**. Reporting still to be agreed (draft: `findings.association_type` = moderation, plus `moderated_outcome`).
3. ASL perfusion: **exclude** (not BOLD fMRI).
4. Acute exposure experiments: **include** as their own study type, "Acute exposure experiment".
5. Video games / internet gaming disorder: **set aside for now** (192 papers, `included_by_medium_2026-10-24.csv`). Main interest is social media and AI; smartphone and general screen time stay in.
6. Internet addiction (29 papers): kept in scope on 2026-10-24, then **set aside for now** (Sofia 2026-10-26): not extracted, not on the site. The pilot draft R0373 moved to `extraction/drafts/deferred_internet/`.
7. R2217 (Kim 2026, AI): **exclude**, fNIRS not fMRI. R1861 (Horowitz-Kraus 2026, ChatGPT): **exclude**, no AI vs non-AI comparison (Sofia 2026-10-26).
8. Overlapping samples across papers are fine; they are flagged in extractor_notes and share a cohort label so the site can count independent cohorts.

Proposals after these decisions: 82 include, 32 maybe, 1,309 exclude.
Still open: video games used only as training tools, and TV/ads used only as scanner stimuli (both proposed exclude).

## Author check: Crone and van den Bos labs (2026-10-26)

Sofia asked whether papers from Eveline Crone's and Wouter van den Bos's groups were missed. Checked PubMed (author + media terms) and OpenAlex (all works by both authors, including preprints, searched for social media / screen / smartphone / online / likes / media):
- Crone: the only fMRI paper on social media use is Peters et al. 2021 (R0201, included). Achterberg et al. 2022 (R0176) is structural MRI (excluded). Her social-evaluation fMRI studies (Social Judgment Paradigm, Social Network Aggression Task) use simulated peer feedback but do not measure or manipulate media use; similar records were excluded at screening (e.g. R0713, R0652, R0617).
- Not found by the search: van der Meulen et al. 2017 (thin-ideal media images + peer feedback, fMRI) → added as R2376, proposal **maybe**.
- van den Bos: da Silva Pinho et al. 2024 (Sci Adv; Instagram feedback sensitivity) relates feedback sensitivity to brain volumes, not fMRI → added as R2377, proposal exclude. No fMRI paper on social media from his group was found.

## Full texts

`pdfs/files/` holds 73 of the 114 candidate full texts (open-access PDFs, or the PMC full-text page saved as .html).
`pdfs/needs_manual.csv` lists the 41 that need UZH access (VPN / Zotero "Find Available PDF"). Save them into `pdfs/files/` named `<rec_id>_<Surname>_<year>.pdf`.
Re-run `python3 -I pdfs/fetch_oa.py 2026-10-23` after screening decisions to refresh both lists.

## Still to do before calling the search complete

- Citation chasing: reference lists of the 16 reviews flagged in the sheet, and forward citations of included papers.
- Optional: Scopus / Web of Science / PsycINFO exports (drop into `search/raw/<date>/manual/`).
