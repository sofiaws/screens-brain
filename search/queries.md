## Search strings

Version 3, 2026-11-12 (second version 2026-10-24 (first version 2026-10-23; widened to ages 0–30 and AI terms added on 2026-10-24; short-video, WeChat / Weibo, cyberbullying and media-violence terms added on 2026-11-12). "Likes" is not a search term: on its own it mostly matches the verb. Three concept blocks combined with AND: **exposure AND fMRI AND population**.
No date limit. English only. Re-run every two weeks (1st and 15th of each month).
<!-- Internal: run with `python3 -I search/run_search.py`. -->

<!-- Internal: the term lists live in search/run_search.py; keep this file in sync when they change. -->

### Exposure
(Video game and gaming-disorder terms were removed on 2026-10-24: video games are out of scope.)
social media, social networking, social network site(s), Instagram, Facebook, TikTok, Snapchat, Twitter, YouTube,
screen time, screen use, screen media, screen-based, digital media, media use, media multitasking,
smartphone, mobile phone, cell phone, internet use, problematic internet, internet addiction,
television, TV viewing, technology use, digital technology,
short video(s), WeChat, Weibo, cyberbullying, media violence, violent media (added 2026-11-12 after a search audit),
artificial intelligence, generative AI, AI chatbot(s), chatbot(s), ChatGPT, large language model(s), conversational agent(s),
AI companion(s), virtual / voice assistant, recommendation algorithm (added 2026-10-24; bare "AI" is not searched because
in fMRI papers it usually abbreviates anterior insula)

### fMRI
fMRI, functional MRI, functional magnetic resonance, BOLD, resting-state / resting state,
functional connectivity, brain activation, neural activation, neural response(s)

(Broad on purpose: "functional connectivity" also catches EEG/fNIRS papers, which are removed at screening.)

### Population
child, children, childhood, adolescent(s), adolescence, youth, teen(s), teenager(s), pediatric, paediatric,
preschool, toddler(s), infant(s), juvenile, young people, minors, Adolescent Brain Cognitive Development (ABCD),
young adult(s), emerging adult(s), college / university student(s), undergraduate(s) (added 2026-10-24 when the scope widened to ages 0–30)

### Sources
| Source | How | Notes |
|---|---|---|
| PubMed | E-utilities, `[tiab]` + MeSH for exposure/population (incl. Young Adult, Students), `english[la]` | Includes PubMed-indexed preprints |
| OpenAlex | `title_and_abstract.search`, `language:en` | Covers bioRxiv / PsyArXiv / medRxiv preprints and non-PubMed journals |
| Scopus / WoS / PsycINFO | Not used so far; may be added as manual exports | |
<!-- Internal: drop RIS/CSV exports into search/raw/<date>/manual/ -->
