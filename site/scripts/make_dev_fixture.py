"""Generate SYNTHETIC test data for developing the site views.

Everything here is invented: ids start with TEST, authors are "Test author", cohorts are
"Test cohort". It lives in site/dev-data/ and is only used with `quarto render --profile dev`.
Never copy it into data/.

Usage: python3 -I site/scripts/make_dev_fixture.py
"""
import csv, pathlib, random, shutil

HERE = pathlib.Path(__file__).resolve().parent.parent
OUT = HERE / "dev-data"
REAL = HERE.parent / "data"
R = random.Random(42)

EXPOSURES = ["Total screen time", "Social media time", "Problematic use", "Checking behaviour",
             "Active vs passive use", "Social feedback (likes)"]
MEASURES = {"Self-report": "Questionnaire", "Parent report": "Questionnaire", "Data donation": "Passive sensing",
            "Device logging": "Passive sensing", "In-scanner paradigm": "Experimental"}
TASKS = {"Reward (MID)": ["accumbens", "caudate", "medial orbitofrontal", "rostral anterior cingulate", "insula", "amygdala"],
         "Inhibitory control (SST)": ["rostral middle frontal", "pars opercularis", "caudal anterior cingulate", "insula"],
         "Working memory (n-back)": ["rostral middle frontal", "superior parietal", "precuneus", "caudal middle frontal"],
         "Emotion processing": ["amygdala", "insula", "fusiform", "medial orbitofrontal", "hippocampus"],
         "Social feedback": ["accumbens", "medial orbitofrontal", "superior frontal", "supramarginal", "amygdala"],
         'Social media "like" paradigm': ["accumbens", "medial orbitofrontal", "superior frontal", "lateral occipital", "precuneus"]}
NETS = ["Default mode", "Frontoparietal", "Cingulo-opercular", "Salience", "Dorsal attention", "Ventral attention",
        "Visual", "Sensorimotor", "Subcortical / reward"]
SEEDS = ["accumbens", "amygdala", "medial orbitofrontal", "insula"]
GLOBALS = ["Modularity", "Global efficiency", "System segregation"]
COVS = ["Age", "Sex", "SES", "Puberty", "Head motion", "Site / scanner", "Prior mental health", "Sleep"]
MODS = ["Sex", "Age", "SES", "Prior mental health"]
COUNTRIES = ["USA", "Netherlands", "China", "South Korea", "Switzerland", "Australia", "Spain"]


def main():
    OUT.mkdir(exist_ok=True)
    samples, papers, findings = [], [], []
    big = [("Test cohort A", "USA", 9, 10, 9000), ("Test cohort B", "Netherlands", 10, 14, 2500)]
    for c, country, a0, a1, n in big:
        for w in range(2):
            samples.append({"sample_id": f"TEST-{c[-1]}-W{w}", "cohort": c, "wave": f"Wave {w}", "country": country,
                            "n": n - w * 1500, "age_min": a0 + 2 * w, "age_max": a1 + 2 * w, "age_mean": round((a0 + a1) / 2 + 2 * w, 1),
                            "clinical_condition": "None (community sample)", "clinical_criteria": ""})
    for i in range(20):
        a0 = R.randint(4, 15) if i < 12 else R.randint(17, 24)
        a1 = min(30, a0 + R.randint(2, 6))
        samples.append({"sample_id": f"TEST-L{i:02d}", "cohort": f"TEST-L{i:02d}", "wave": "", "country": R.choice(COUNTRIES),
                        "n": R.randint(25, 220), "age_min": a0, "age_max": a1, "age_mean": round((a0 + a1) / 2, 1),
                        "clinical_condition": R.choice(["Internet gaming disorder", "Internet gaming disorder", "Problematic smartphone use", "Depression"]) if i % 3 == 0 else "None (community sample)",
                        "clinical_criteria": "synthetic"})
    fid = 0
    for i in range(26):
        s = R.choice(samples)
        large = s["n"] > 1000
        paradigm = not large and R.random() < 0.2
        types = ["Task"] if paradigm else R.choice([["Task"], ["Rest"], ["Rest"], ["Task", "Rest"]])
        tasks = ['Social media "like" paradigm'] if paradigm else (R.sample(list(TASKS)[:5], R.randint(1, 2)) if "Task" in types else [])
        exp = "Social feedback (likes)" if paradigm else R.choice(EXPOSURES[:5])
        meas = "In-scanner paradigm" if paradigm else R.choice(["Self-report", "Self-report", "Parent report", "Data donation", "Device logging"])
        pid = f"TEST{i:02d}"
        papers.append({"paper_id": pid, "authors": f"Test author {chr(65 + i % 26)} et al.", "year": R.randint(2012, 2026),
                       "title": f"[Synthetic] {exp} and {' + '.join(types).lower()} fMRI", "doi": "", "preprint": str(R.random() < 0.1).lower(),
                       "sample_id": s["sample_id"], "design": "Experimental" if paradigm else R.choice(["Cross-sectional", "Longitudinal"]),
                       "fmri_types": ";".join(types), "task_domains": ";".join(tasks), "exposure_construct": exp,
                       "exposure_measure_type": MEASURES[meas], "exposure_measure": meas, "instrument_id": "TEST-INSTR",
                       "platforms": "", "study_type": "In-scanner paradigm" if paradigm else "Real-world use",
                       "analysis_approach": "Atlas-wide" if large else R.choice(["Whole-brain", "ROI"]),
                       "covariates": ";".join(c for c in COVS if R.random() < (0.9 if large else 0.45)),
                       "moderators": ";".join(m for m in MODS if R.random() < 0.2),
                       "mental_health_measures": ";".join(m for m in ["Depressive symptoms", "Anxiety symptoms", "Gaming / internet addiction symptoms", "Internalizing"] if R.random() < 0.3),
                       "media_domains": ";".join(R.sample(["Social media", "Smartphone", "TV / video", "General screen time", "AI / chatbots"], R.randint(1, 2))),
                       "release_added": "v0.0", "verified_by": "SYNTHETIC"})

        def add(**kw):
            nonlocal fid
            fid += 1
            sig = R.random() < (0.25 if large else 0.5)
            r = (R.uniform(0.02, 0.07) if large else R.uniform(0.15, 0.45)) if sig else R.uniform(-0.03, 0.03)
            d = "ns"
            if sig:
                d = "positive" if R.random() < 0.55 else "negative"
                r = abs(r) if d == "positive" else -abs(r)
            row = {k: "" for k in ["finding_id", "paper_id", "fmri_context", "task_domain", "analysis_level", "region", "seed", "target",
                                   "network_a", "network_b", "metric", "direction", "effect_r", "corrected", "source_location"]}
            row.update(finding_id=f"TESTF{fid:04d}", paper_id=pid, direction=d, effect_r=round(r, 3),
                       corrected=str(R.random() < 0.7).lower(), source_location="synthetic", **kw)
            findings.append(row)
        for t in tasks:
            for reg in TASKS[t]:
                add(fmri_context="task", task_domain=t, analysis_level="Activation", region=reg)
        if "Rest" in types:
            for _ in range(R.randint(2, 6)):
                a, b = R.sample(NETS, 2)
                add(fmri_context="rest", analysis_level="Between-network", network_a=a, network_b=b)
            n = R.choice(NETS)
            add(fmri_context="rest", analysis_level="Within-network", network_a=n, network_b=n)
            if R.random() < 0.4:
                sd = R.choice(SEEDS)
                for tg in R.sample(NETS, 2):
                    add(fmri_context="rest", analysis_level="Seed-based", seed=sd, target=tg)
            if R.random() < 0.3:
                add(fmri_context="rest", analysis_level="Graph metrics", metric=R.choice(GLOBALS))
    measures = [{"instrument_id": "TEST-INSTR", "name": "[Synthetic] Test questionnaire", "measure_type": "Questionnaire",
                 "measure": "Self-report", "constructs": "Total screen time;Social media time", "respondent": "Adolescent",
                 "format": "Synthetic test instrument", "time_frame": "Typical week", "platforms": ""}]
    datasets = [{"name": "[Synthetic] Test cohort A", "country": "USA", "sample": "9,000 children", "ages_waves": "9-10, 11-12",
                 "social_media_measures": "Synthetic", "fmri": "Rest; reward task", "access_type": "application",
                 "how_to_access": "Synthetic test entry", "cohort": "Test cohort A"},
                {"name": "[Synthetic] Unused open dataset", "country": "Spain", "sample": "60 adolescents", "ages_waves": "15-18",
                 "social_media_measures": "Synthetic", "fmri": "Rest", "access_type": "open",
                 "how_to_access": "Synthetic test entry", "cohort": "Test cohort Z"}]
    for name, rows in [("samples", samples), ("papers", papers), ("findings", findings), ("measures", measures), ("datasets", datasets)]:
        with open(OUT / f"{name}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for name in ["vocab", "prisma", "releases", "status", "registered_reports"]:  # reference tables are real
        shutil.copy(REAL / f"{name}.csv", OUT / f"{name}.csv")
    print(f"{len(papers)} papers, {len(samples)} samples, {len(findings)} findings -> {OUT}")


if __name__ == "__main__":
    main()
