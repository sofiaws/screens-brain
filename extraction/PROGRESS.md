# Extraction progress (2026-10-24)

Drafts: `extraction/drafts/by_paper/*.json` → `python3 -I extraction/merge_drafts.py` → `python3 -I extraction/validate.py`.
Status: 70 papers, 977 findings, 0 validation errors (2026-10-26).

Done: all social media, AI, screen time / TV and smartphone papers with full text.

Set aside, not extracted (internet addiction, Sofia 2026-10-26; R0373 draft moved to drafts/deferred_internet/):
R0010, R0148, R0156, R0170, R0191, R0229, R0235, R0245, R0320, R0349, R0353, R0362, R0384, R0387, R0393,
R0405, R0415, R1427, R1432, R1467, R1509, R1579, R1674, R1694, R1706, R1713, R1725.
Excluded 2026-10-26: R2217 (fNIRS), R1861 (no AI vs non-AI comparison; draft in drafts/excluded/). R0442 dropped (no full text).

Flags for Sofia:
- R0574: conference abstract only (SPSP 2014) - excluded by Sofia 2026-12-25 (draft in drafts/excluded/).
- R0146, R0081, R1895, R0114: key results only in figures / supplements - need coding from figures.
- Possible overlapping samples noted in each paper's extractor_notes (Telzer NC, Heidelberg, Seoul St. Mary's, Jiangsu, Dartmouth, Zhejiang, Jilin).

Note: text extraction for PDFs uses a PDFKit Swift tool (scratchpad); pypdf failed on some files.
