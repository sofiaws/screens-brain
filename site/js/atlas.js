// Shared data preparation and view helpers for the Explore dashboard.
// Every option list is built from vocab.csv plus the values that actually occur in the data,
// so new "Other (specify)" values show up in filters and charts without code changes.

export const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));
export const fmtN = n => Number(n).toLocaleString("en-US");
// What the extraction was based on, shown on paper and finding cards when it is less than the full article
export const accessTag = p => p.fulltext_access && p.fulltext_access !== "Full text"
  ? `<span class="sbr-tag t-access" title="${esc(p.access_note || "")}">${p.fulltext_access === "Abstract only" ? "⚠ Abstract only" : "⚠ Supplement not read"}</span>` : "";
// "ages 9–12"; without a range "mean age 21.5 (SD 1.2)"
export const ageText = p => !isNaN(p.age_min) && !isNaN(p.age_max) && isFinite(p.age_min) && isFinite(p.age_max) ? `ages ${p.age_min}–${p.age_max}`
  : !isNaN(p.age_mean) ? `mean age ${+p.age_mean.toFixed(1)}${!isNaN(p.age_sd) ? ` (SD ${+p.age_sd.toFixed(2)})` : ""}` : "ages not reported";
export const fmtR = r => r === "" || r == null || isNaN(r) ? "r n/a" : `r = ${r < 0 ? "−" : "+"}${Math.abs(r).toFixed(2).replace(/^0/, "")}`;
const split = s => (s ?? "").split(";").map(x => x.trim()).filter(Boolean);
// "unclear" = significant but direction not reported: drawn as mixed (purple)
const DIR = {positive: "pos", negative: "neg", ns: "null", unclear: "mixed"};

// The OJS inspector only renders a DOM node that has no parent, so detach it from the scratch div
function el(htmlString) {
  const d = document.createElement("div");
  d.innerHTML = htmlString.trim();
  const node = d.firstElementChild;
  node.remove();
  return node;
}

// ---------- Data ----------
// Labels of the "none" option in filters where a paper can have no value
export const NONE = {task: "No task (resting state)", dx: "None (community sample)", sx: "No symptoms measured", factor: "None reported"};
// Countries grouped by world region for the country filter (unlisted countries go to "Other")
const REGION = {"USA": "North America", "Canada": "North America", "Mexico": "Latin America", "Brazil": "Latin America", "Chile": "Latin America",
  "China": "East Asia", "Japan": "East Asia", "South Korea": "East Asia", "Taiwan": "East Asia", "Malaysia": "South & Southeast Asia", "Singapore": "South & Southeast Asia",
  "India": "South & Southeast Asia", "Thailand": "South & Southeast Asia", "Indonesia": "South & Southeast Asia", "Iran": "Middle East", "Israel": "Middle East", "Turkey": "Middle East",
  "Germany": "Europe", "Spain": "Europe", "France": "Europe", "Finland": "Europe", "Netherlands": "Europe", "Hungary": "Europe", "United Kingdom": "Europe", "UK": "Europe",
  "Italy": "Europe", "Switzerland": "Europe", "Sweden": "Europe", "Norway": "Europe", "Denmark": "Europe", "Belgium": "Europe", "Austria": "Europe", "Poland": "Europe", "Ireland": "Europe",
  "Australia": "Oceania", "New Zealand": "Oceania"};
// distinct values, most frequent first
const d3count = list => { const m = new Map(); list.forEach(x => m.set(x, (m.get(x) || 0) + 1)); return [...m].sort((a, b) => b[1] - a[1]).map(x => x[0]); };
export function prep(raw) {
  const vocab = raw.vocab;
  const release = (raw.status.find(r => r.key === "release") || {}).value || "";
  const num = v => v === "" || v == null ? NaN : +v;
  const samples = new Map(raw.samples.map(s => [s.sample_id, {...s, n: +s.n, age_min: num(s.age_min), age_max: num(s.age_max), age_mean: num(s.age_mean), age_sd: num(s.age_sd)}]));
  const papers = raw.papers.map(p => {
    // A paper can use several samples (cases + controls, or two cohorts): combine them
    const ss = split(p.sample_id).map(id => samples.get(id)).filter(Boolean);
    const sum = ss.reduce((a, x) => a + (x.n || 0), 0);
    const wmean = ss.every(x => !isNaN(x.age_mean)) && sum ? ss.reduce((a, x) => a + x.age_mean * x.n, 0) / sum : NaN;
    const s = ss.length ? {
      cohort: [...new Set(ss.map(x => x.cohort))].join(" + "), cohorts: [...new Set(ss.map(x => x.cohort))],
      wave: [...new Set(ss.map(x => x.wave).filter(Boolean))].join(", "), country: [...new Set(ss.map(x => x.country))].join(", "),
      n: sum, age_min: Math.min(...ss.map(x => x.age_min)), age_max: Math.max(...ss.map(x => x.age_max)), age_mean: wmean,
      // pooled SD across samples (within- plus between-sample spread)
      age_sd: ss.every(x => !isNaN(x.age_sd) && !isNaN(x.age_mean)) && sum > 1 ? Math.sqrt(ss.reduce((a, x) => a + (x.n - 1) * x.age_sd ** 2 + x.n * (x.age_mean - wmean) ** 2, 0) / (sum - 1)) : NaN,
      // span for the age-band chart: each sample's range, or its mean when only mean ± SD is reported
      band_lo: Math.min(...ss.map(x => isFinite(x.age_min) ? x.age_min : x.age_mean).filter(isFinite)),
      band_hi: Math.max(...ss.map(x => isFinite(x.age_max) ? x.age_max : x.age_mean).filter(isFinite)),
      clinical_condition: ss.map(x => x.clinical_condition || "").join(";")
    } : {};
    return {
      ...p, year: +p.year, preprint: String(p.preprint).toLowerCase() === "true",
      fmri_types: split(p.fmri_types), task_domains: split(p.task_domains), covariates: split(p.covariates),
      moderators: split(p.moderators), platforms: split(p.platforms), mh: split(p.mental_health_measures), media: split(p.media_domains),
      conditions: split(s.clinical_condition).filter(c => !/^none/i.test(c)),
      cohort: s.cohort || p.sample_id, cohorts: s.cohorts || [p.sample_id], wave: s.wave || "", country: s.country || "Not reported",
      countries: s.country ? s.country.split(", ") : ["Not reported"],
      n: s.n || 0, age_min: s.age_min ?? NaN, age_max: s.age_max ?? NaN, age_mean: s.age_mean ?? NaN, age_sd: s.age_sd ?? NaN,
      band_lo: isFinite(s.band_lo) ? s.band_lo : NaN, band_hi: isFinite(s.band_hi) ? s.band_hi : NaN
    };
  });
  // Age flags reported on the site: any participant under 18, and youth sample (mean age under 18)
  papers.forEach(p => {
    p.under18 = isNaN(p.age_min) ? null : p.age_min < 18;
    p.youth = !isNaN(p.age_mean) ? p.age_mean < 18 : isNaN(p.age_max) ? null : p.age_max < 18;
  });
  // Clinical condition and mental-health measures roll up to short groups (vocab `group`) for charts and the filter tree
  const groupOf = v => Object.fromEntries(vocab.filter(r => r.variable === v && r.group).map(r => [r.value, r.group]));
  const condGroup = groupOf("clinical_condition"), mhGroup = groupOf("mental_health_measure");
  papers.forEach(p => {
    p.condGroups = [...new Set(p.conditions.map(c => condGroup[c] || "Other"))];
    p.mhGroups = [...new Set(p.mh.map(m => mhGroup[m] || "Other"))];
  });
  const byId = new Map(papers.map(p => [p.paper_id, p]));
  const findings = raw.findings.map(f => ({
    ...f, paper: byId.get(f.paper_id), effect_r: f.effect_r === "" ? NaN : +f.effect_r,
    dir: DIR[f.direction] || "null", context: (f.fmri_context || "").toLowerCase(),
    regionKey: normRegion(f.region), is_summary: String(f.is_summary).toUpperCase() === "TRUE"
  })).filter(f => f.paper);

  const inVocab = v => vocab.filter(r => r.variable === v).map(r => r.value);
  const union = (v, fromData) => {
    const base = inVocab(v);
    const extra = [...new Set(fromData)].filter(x => x && !base.includes(x)).sort();
    return [...base, ...extra];
  };
  const measGroup = Object.fromEntries(vocab.filter(r => r.variable === "exposure_measure").map(r => [r.value, r.group]));
  papers.forEach(p => { if (!measGroup[p.exposure_measure]) measGroup[p.exposure_measure] = p.exposure_measure_type || "Other"; });
  const opt = {
    fmri_type: union("fmri_type", papers.flatMap(p => p.fmri_types)),
    exposure_construct: union("exposure_construct", papers.map(p => p.exposure_construct)),
    exposure_measure: union("exposure_measure", papers.map(p => p.exposure_measure)),
    study_type: union("study_type", papers.map(p => p.study_type)),
    design: union("design", papers.map(p => p.design)),
    covariate: union("covariate", papers.flatMap(p => p.covariates)),
    moderator: union("moderator", papers.flatMap(p => p.moderators)),
    task_domain: union("task_domain", findings.map(f => f.task_domain)),
    analysis_level: union("analysis_level", findings.map(f => f.analysis_level)),
    network: union("network", findings.flatMap(f => [f.network_a, f.network_b])),
    year: [...new Set(papers.map(p => p.year).filter(isFinite))].sort((a, b) => a - b),
    clinical_group: [...new Set([...vocab.filter(r => r.variable === "clinical_condition" && r.group && r.group !== "None").map(r => r.group), ...papers.flatMap(p => p.condGroups)])],
    mental_health_group: [...new Set([...vocab.filter(r => r.variable === "mental_health_measure" && r.group).map(r => r.group), ...papers.flatMap(p => p.mhGroups)])],
    media_domain: union("media_domain", papers.flatMap(p => p.media)),
    cohort: [...new Set(papers.flatMap(p => p.cohorts))].sort(),
    country: [...new Set(papers.flatMap(p => p.countries))].sort()
  };
  // Network matrix: Gordon networks (vocab group). The nine core networks are always drawn; other Gordon networks only when a finding uses them.
  // Networks outside these (e.g. language) are listed below the matrix instead.
  const netGroup = groupOf("network"), CORE = 9, gordon = inVocab("network").filter(n => netGroup[n] === "Gordon networks");
  const usedNets = new Set(findings.flatMap(f => [f.network_a, f.network_b]).filter(Boolean));
  // after them: cerebellar and "multiple networks" (several networks pooled by the paper), when used (Sofia 2026-12-25)
  const extra = inVocab("network").filter(n => netGroup[n] === "Additional matrix networks" && usedNets.has(n));
  opt.networkMatrix = [...gordon.filter((n, i) => i < CORE || usedNets.has(n) || n === "Subcortical / reward"), ...extra];
  opt.networkOutside = opt.network.filter(n => !opt.networkMatrix.includes(n));
  // Exposure measures ordered by group so the grouped checkbox reads Questionnaire › … first
  const groups = [...new Set(opt.exposure_measure.map(m => measGroup[m]))];
  opt.exposure_measure.sort((a, b) => groups.indexOf(measGroup[a]) - groups.indexOf(measGroup[b]));
  // "Other" last in both lists
  for (const k of ["clinical_group", "mental_health_group"]) opt[k] = [...opt[k].filter(x => x !== "Other"), ...opt[k].filter(x => x === "Other")];

  // Two-level option trees for the grouped filters and charts: [{name, items}], groups in vocab order, "Other" last.
  // Only values that occur in the data are listed.
  const tree = (values, gmap, groupOrder = []) => {
    const g = new Map(groupOrder.map(x => [x, []]));
    for (const v of values) { const k = gmap[v] || "Other"; if (!g.has(k)) g.set(k, []); g.get(k).push(v); }
    return [...g].filter(([k, items]) => items.length && k !== "Other").concat(g.has("Other") && g.get("Other").length ? [["Other", g.get("Other")]] : [])
      .map(([name, items]) => ({name, items}));
  };
  const vgroups = v => [...new Set(vocab.filter(r => r.variable === v && r.group).map(r => r.group))];
  const used = list => [...new Set(list)].filter(Boolean);
  const factorGroup = {...groupOf("covariate"), ...groupOf("moderator")};
  const cohortCountry = new Map(raw.samples.map(s => [s.cohort, (s.country || "Not reported").split(/[,;]/)[0].trim()]));
  // Cohorts grouped by country (largest groups first); within a country, cohorts with more papers first
  const cohortTree = (() => {
    const nPapers = c => papers.filter(p => p.cohorts.includes(c)).length;
    const cs = [...opt.cohort].sort((a, b) => nPapers(b) - nPapers(a) || a.localeCompare(b)), g = {};
    cs.forEach(c => { g[c] = cohortCountry.get(c) || "Not reported"; });
    return tree(cs, g, d3count(cs.map(c => g[c])));
  })();
  const trees = {
    task_domain: tree(opt.task_domain.filter(t => papers.some(p => p.task_domains.includes(t))), groupOf("task_domain"), vgroups("task_domain")),
    exposure_construct: tree(used(papers.map(p => p.exposure_construct)), groupOf("exposure_construct"), vgroups("exposure_construct")),
    exposure_measure: tree(used(papers.map(p => p.exposure_measure)), measGroup, vgroups("exposure_measure")),
    factor: tree(used([...opt.covariate, ...opt.moderator].filter(v => papers.some(p => p.covariates.includes(v) || p.moderators.includes(v)))), factorGroup, vgroups("covariate")),
    covariate: tree(used(papers.flatMap(p => p.covariates)), factorGroup, vgroups("covariate")),
    moderator: tree(used(papers.flatMap(p => p.moderators)), factorGroup, vgroups("covariate")),
    diagnosis: tree(used(papers.flatMap(p => p.conditions)), condGroup, vgroups("clinical_condition").filter(x => x !== "None")),
    symptom: tree(used(papers.flatMap(p => p.mh)), mhGroup, vgroups("mental_health_measure")),
    cohort: cohortTree
  };
  // Every filter starts fully ticked. Papers without a value (no task, no clinical group, ...) are matched by an explicit "none" option,
  // so unticking everything but one value narrows the map to that value.
  const noneItem = (t, label) => { t.push({name: label, items: [label]}); return t; };
  noneItem(trees.task_domain, NONE.task); noneItem(trees.diagnosis, NONE.dx); noneItem(trees.symptom, NONE.sx); noneItem(trees.factor, NONE.factor);
  // regions and their countries ordered by number of papers
  const region = c => REGION[c.replace(/ \(.*\)$/, "")] || "Other";
  const byPapers = [...opt.country].sort((a, b) => papers.filter(p => p.countries.includes(b)).length - papers.filter(p => p.countries.includes(a)).length);
  trees.country = tree(byPapers, Object.fromEntries(opt.country.map(c => [c, region(c)])), d3count(papers.flatMap(p => [...new Set(p.countries.map(region))])));
  // Papers per value, shown next to each option
  const counts = {};
  const add = v => { counts[v] = (counts[v] || 0) + 1; };
  papers.forEach(p => new Set([...p.task_domains, p.exposure_construct, p.exposure_measure, ...p.covariates, ...p.moderators, ...p.conditions, ...p.mh, ...p.cohorts, ...p.countries,
    ...(p.task_domains.length ? [] : [NONE.task]), ...(p.conditions.length ? [] : [NONE.dx]), ...(p.mh.length ? [] : [NONE.sx]),
    ...(p.covariates.length || p.moderators.length ? [] : [NONE.factor])]).forEach(add));
  return {papers, samples, findings, opt, trees, counts, measGroup, condGroup, factorGroup, release, raw};
}

export function passFilters(p, F) {
  // age: the paper's span (range, or mean when only mean ± SD is reported) must overlap the chosen ages; papers without any age pass
  const ageOk = isNaN(p.band_lo) || (p.band_hi >= F.ageMin && p.band_lo <= F.ageMax);
  const yearOk = !isFinite(p.year) || (p.year >= F.yearMin && p.year <= F.yearMax);
  return p.fmri_types.some(t => F.types.includes(t)) && ageOk && yearOk &&
    // "No task (resting state)" also keeps papers that have task data next to their resting-state data
    (p.task_domains.some(t => F.tasks.includes(t)) || (F.tasks.includes(NONE.task) && (!p.task_domains.length || p.fmri_types.includes("Rest")))) &&
    (!p.media.length || p.media.some(m => F.media.includes(m))) &&
    F.exposure.includes(p.exposure_construct) && F.measure.includes(p.exposure_measure) &&
    F.studyType.includes(p.study_type) && F.design.includes(p.design) && p.cohorts.some(c => F.cohort.includes(c)) &&
    factorOk(p, F) &&
    p.countries.some(c => F.country.includes(c)) && (F.preprints || !p.preprint) &&
    (!F.under18Only || p.under18 === true) &&
    anyOf(p.conditions, F.dx, NONE.dx) && anyOf(p.mh, F.sx, NONE.sx);
}
// A paper passes a multi-value filter if any of its values is ticked, or it has none and the "none" option is ticked
const anyOf = (values, ticked, none) => values.length ? values.some(v => ticked.includes(v)) : ticked.includes(none);
// Associated factors: the paper adjusted for and/or tested as a moderator (F.role) at least one ticked factor
function factorOk(p, F) {
  const vals = [...(F.role !== "Tested as moderator" ? p.covariates : []), ...(F.role !== "Adjusted for" ? p.moderators : [])];
  return anyOf(vals, F.factors, NONE.factor);
}

// Papers vs independent cohorts: all papers from one cohort (any wave) count once;
// participants = largest N reported per cohort, so the same children are not counted twice.
export function units(ps) {
  const maxN = new Map();
  ps.forEach(p => p.cohorts.forEach(c => maxN.set(c, Math.max(maxN.get(c) || 0, p.n / p.cohorts.length))));
  return {papers: ps.length, cohorts: maxN.size, participants: [...maxN.values()].reduce((a, b) => a + b, 0),
    under18: ps.filter(p => p.under18).length, youth: ps.filter(p => p.youth).length};
}
export const count = (ps, unit) => unit === "Papers" ? ps.length : new Set(ps.flatMap(p => p.cohorts)).size;

export function statsOf(list) {
  const s = {tested: list.length, pos: 0, neg: 0, null: 0, mixed: 0, papers: new Set(), cohorts: new Set()};
  list.forEach(f => { s[f.dir]++; s.papers.add(f.paper_id); f.paper.cohorts.forEach(c => s.cohorts.add(c)); });
  return s;
}
// One vote per paper (or per cohort): a paper that ran many tests on the same region, cell or measure counts once.
// Its vote is "no association" if none of its tests was significant, higher / lower if all its significant tests agree, otherwise mixed.
// Stops one paper with dozens of rows from looking like many independent results.
export function voteStats(list, by = "paper") {
  const groups = new Map();
  list.forEach(f => { const k = by === "cohort" ? f.paper.cohort : f.paper_id; if (!groups.has(k)) groups.set(k, []); groups.get(k).push(f); });
  const s = {tested: groups.size, pos: 0, neg: 0, null: 0, mixed: 0, papers: new Set(), cohorts: new Set(), unit: by, tests: list.length};
  list.forEach(f => { s.papers.add(f.paper_id); f.paper.cohorts.forEach(c => s.cohorts.add(c)); });
  for (const fs of groups.values()) {
    const d = new Set(fs.map(f => f.dir).filter(x => x !== "null"));
    s[!d.size ? "null" : d.size === 1 && d.has("pos") ? "pos" : d.size === 1 && d.has("neg") ? "neg" : "mixed"]++;
  }
  return s;
}
// "3 papers" / "5 tests" for a stats object
export const unitText = (s, n = s.tested) => `${n} ${s.unit || "test"}${n === 1 ? "" : "s"}`;
export function tone(s) {
  if (!s.tested) return {cls: "none", op: 1};
  const sig = s.pos + s.neg + s.mixed;
  if (!sig) return {cls: "null", op: .6};
  return {cls: s.pos > s.neg + s.mixed ? "pos" : s.neg > s.pos + s.mixed ? "neg" : "mixed", op: .35 + .65 * sig / s.tested};
}
export function stackHTML(s, max) {
  const w = max ? 100 * s.tested / max : 0, pc = v => s.tested ? 100 * v / s.tested : 0;
  return `<span class="sbr-stackwrap"><span class="sbr-stack" style="width:${w}%"><i class="pos" style="width:${pc(s.pos)}%"></i><i class="neg" style="width:${pc(s.neg)}%"></i><i class="mixed" style="width:${pc(s.mixed || 0)}%"></i><i class="null" style="width:${pc(s.null)}%"></i></span></span>`;
}

export function findingLabel(f) {
  const during = f.context === "task" && f.analysis_level !== "Activation" && f.task_domain ? ` · during ${f.task_domain}` : "";
  switch (f.analysis_level) {
    case "Activation": return `${regionName(f.regionKey || f.region)} · ${f.task_domain || "task"}`;
    case "Between-network": return `${f.network_a} ↔ ${f.network_b}${during}`;
    case "Within-network": return `Within ${f.network_a}${during}`;
    case "Seed-based": return `${seedName(f.seed)} → ${regionName(normRegion(f.target)) || f.target}${during}`;
    case "Graph metrics": return `${f.region ? regionName(f.regionKey || f.region) : f.network_a ? f.network_a + " network" : "Whole brain"} · ${f.metric}${during}`;
    default: return (f.metric || f.analysis_level) + during;
  }
}
const ARROW = {pos: "↑ higher", neg: "↓ lower", mixed: "significant, direction not reported", null: "n.s."};
// The brain side of a finding sentence ("activation in amygdala", "connectivity default mode ↔ visual")
export function measureText(f) {
  const r = f.regionKey || normRegion(f.region) || f.region, during = f.context === "task" && f.task_domain ? ` during ${f.task_domain}` : "";
  switch (f.analysis_level) {
    case "Activation": return `activation in ${r}${f.hemisphere ? ` (${f.hemisphere})` : ""}${f.task_domain ? ` · ${f.task_domain}` : ""}`;
    case "Between-network": return `connectivity ${f.network_a} ↔ ${f.network_b}${during}`;
    case "Within-network": return `connectivity within ${f.network_a}${during}`;
    case "Seed-based": return `connectivity ${seedName(f.seed)} → ${regionName(normRegion(f.target)) || f.target}${during}`;
    default: return (f.metric ? f.metric.charAt(0).toLowerCase() + f.metric.slice(1) : f.analysis_level) + (f.region ? ` (${r})` : "") + during;
  }
}
// Exposure side, always framed as "more" (exposure_label); falls back to the paper's construct
export const exposureText = f => f.exposure_label || (f.paper ? `More ${String(f.paper.exposure_construct || "use").toLowerCase()}` : "More use");
export function sentence(f) {
  const verb = {pos: "higher", neg: "lower", mixed: "different (direction not reported)", null: "no significant difference in"}[f.dir];
  if (f.association_type === "Moderation")
    return `Moderation: link between <b>${esc(exposureText(f))}</b> and ${esc((f.moderated_outcome || "the outcome").toLowerCase())} is ${{pos: "more positive", neg: "more negative", mixed: "different", null: "not different"}[f.dir]} with higher ${esc(measureText(f))}`;
  return `<b>${esc(exposureText(f))}</b> → ${esc(verb)} ${esc(measureText(f))}`;
}
// Effect: r when it could be derived, otherwise the paper's own statistic, otherwise nothing
const effectText = f => !isNaN(f.effect_r) ? fmtR(f.effect_r) : (f.effect_reported || "").split(/[,;(]/)[0].trim();
export const pill = f => `<span class="sbr-pill ${f.dir}" title="${esc(f.effect_reported || "")}">${ARROW[f.dir]}</span>${effectText(f) ? ` <span class="sbr-eff">${esc(effectText(f))}</span>` : ""}`;
const CARD_LEGEND = `<div class="sbr-cardlegend">Read as <b>more exposure → brain</b>. <span class="sbr-pill pos">↑ higher</span> <span class="sbr-pill neg">↓ lower</span>
  <span class="sbr-pill mixed">direction not reported</span> <span class="sbr-pill null">n.s.</span> · <b>r</b> = effect size; grey = source in the paper</div>`;

export function findingCards(title, sub, list, unit, {compact = false} = {}) {
  if (!list.length) return el(`<div class="sbr-empty">No findings match the current filters here.</div>`);
  const s = statsOf(list);
  const byPaper = new Map();
  list.forEach(f => { if (!byPaper.has(f.paper_id)) byPaper.set(f.paper_id, []); byPaper.get(f.paper_id).push(f); });
  const cards = [...byPaper.values()].map(fs => {
    const p = fs[0].paper;
    return `<div class="sbr-fcard"><div class="sbr-fhead"><b>${esc(p.authors)} (${p.year})</b>${p.preprint ? '<span class="sbr-tag pre">Preprint</span>' : ""}${accessTag(p)}<span class="sbr-muted">N = ${fmtN(p.n)} · ${esc(p.cohort)} · ${ageText(p)}</span></div>
      <div class="sbr-muted sbr-small">${esc(p.title)}</div>
      <ul>${fs.map(f => `<li>${sentence(f)} &nbsp;${pill(f)}${f.exposure_variable ? `<div class="sbr-muted sbr-small">${esc(f.exposure_variable)}${f.task_contrast ? " · " + esc(f.task_contrast) : ""}${String(f.corrected).toLowerCase() === "true" ? "" : " · <i>uncorrected</i>"}</div>` : ""}<span class="sbr-src">${esc(f.source_location)}</span></li>`).join("")}</ul></div>`;
  }).join("");
  if (compact) return el(`<div class="sbr-compact">${cards}</div>`);
  return el(`<div><div class="sbr-detail-head"><span class="sbr-label">Selected</span><h3>${esc(title)}</h3>
    <p class="sbr-muted sbr-small">${sub ? esc(sub) + " · " : ""}${s.tested} test${s.tested === 1 ? "" : "s"} from ${s.papers.size} paper${s.papers.size === 1 ? "" : "s"} (${s.cohorts.size} independent cohort${s.cohorts.size === 1 ? "" : "s"}) · ${s.pos} higher, ${s.neg} lower${s.mixed ? `, ${s.mixed} direction not reported` : ""}, ${s.null} no association</p>${CARD_LEGEND}</div>${cards}</div>`);
}

// ---------- Clickable bar lists ("What has been studied") ----------
// entries: [{key, label, papers, children?}]; an entry with children is a group row that expands on click.
// Returns an element whose .value is {dim, key} of the clicked bar.
export function clickBars(groups, unit) {
  const root = el(`<div class="sbr-pairs"></div>`);
  root.value = null;
  for (const g of groups) {
    const all = g.dims.flatMap(d => d.entries.flatMap(e => [e, ...(e.children || [])]));
    const max = Math.max(1, ...all.map(e => count(e.papers, unit)));
    const row = (d, e, cls = "") => {
      const v = count(e.papers, unit);
      return `<button class="sbr-bar-row ${cls}" data-dim="${esc(d.title)}" data-key="${esc(e.key)}" ${v ? "" : "disabled"} ${e.children ? 'aria-expanded="false"' : ""}>
        <span class="sbr-bar-label" title="${esc(e.label)}">${e.children ? '<span class="sbr-caret">▸</span>' : ""}${esc(e.label)}</span>
        <span class="sbr-bar-track"><span class="sbr-bar-fill" style="width:${100 * v / max}%"></span></span><span class="sbr-bar-val">${fmtN(v)}</span></button>`;
    };
    const col = d => `<div class="sbr-bars"><h4>${esc(d.title)}</h4>${d.entries.length ? d.entries.map(e => e.children
      ? `<div class="sbr-bar-group">${row(d, e, "grp")}<div class="sbr-bar-kids" hidden>${e.children.map(c => row(d, c, "kid")).join("")}</div></div>`
      : row(d, e)).join("") : '<p class="sbr-muted sbr-small">No studies yet.</p>'}${d.note ? `<p class="sbr-muted sbr-small sbr-tight">${esc(d.note)}</p>` : ""}</div>`;
    root.append(el(`<div class="sbr-pair">${g.dims.map(col).join("")}</div>`));
  }
  root.addEventListener("click", e => {
    const b = e.target.closest("button.sbr-bar-row");
    if (!b) return;
    if (b.classList.contains("grp")) {
      const kids = b.nextElementSibling, open = kids.hidden;
      kids.hidden = !open;
      b.setAttribute("aria-expanded", open);
    }
    root.querySelectorAll(".sbr-bar-row.sel").forEach(x => x.classList.remove("sel"));
    b.classList.add("sel");
    root.value = {dim: b.dataset.dim, key: b.dataset.key};
    root.dispatchEvent(new Event("input", {bubbles: true}));
  });
  return root;
}

// ---------- Filters (Explore sidebar and resource pages share one design) ----------
// A filter is a collapsible pill ("Task paradigm · All ▾") that opens into All / None buttons and checkboxes.
// groups: [{name, items}] (db.trees); a group with a single item of the same name is a plain checkbox, others open into their items.
// .value = ticked items.
export const flatTree = options => options.map(o => ({name: o, items: [o]}));
export function groupTree(groups, {label, value = [], counts = {}, note = "", open = false, cls = ""} = {}) {
  const sel = new Set(value), order = groups.flatMap(g => g.items);
  const single = g => g.items.length === 1 && g.items[0] === g.name;
  const root = el(`<div class="sbr-tree"><details class="sbr-fsec"${open ? " open" : ""}><summary><span class="k">${esc(label)}</span><span class="v"></span><span class="c">▾</span></summary>
    <div class="sbr-fsec-body"><div class="sbr-drop-btns"><button type="button" data-all="1">All</button><button type="button" data-all="0">None</button></div>
    ${note ? `<div class="sbr-tree-note">${esc(note)}</div>` : ""}
    ${groups.map((g, gi) => `<div class="sbr-tree-group"><div class="sbr-tree-grow">
      <label><input type="checkbox" data-group="${gi}"${single(g) ? ` data-value="${esc(g.items[0])}"` : ""}><span>${esc(g.name)}</span></label>
      ${single(g) ? `<span class="sbr-tree-n">${counts[g.items[0]] ?? ""}</span>` : `<button type="button" class="sbr-tree-caret" aria-expanded="false" title="Show the ${g.items.length} options">${g.items.length}<span>▸</span></button>`}</div>
      ${single(g) ? "" : `<div class="sbr-tree-items" hidden>${g.items.map(v => `<label><input type="checkbox" data-value="${esc(v)}"><span>${esc(v)}</span><span class="sbr-tree-n">${counts[v] ?? ""}</span></label>`).join("")}</div>`}
    </div>`).join("")}</div></details></div>`);
  if (cls) root.classList.add("sbr-" + cls);
  const summary = root.querySelector("summary");
  const sync = () => {
    root.querySelectorAll("input[data-value]:not([data-group])").forEach(i => { i.checked = sel.has(i.dataset.value); });
    groups.forEach((g, gi) => {
      const box = root.querySelector(`input[data-group="${gi}"]`), k = g.items.filter(v => sel.has(v)).length;
      box.checked = k === g.items.length; box.indeterminate = k > 0 && k < g.items.length;
    });
    root.value = order.filter(v => sel.has(v));
    const n = root.value.length;
    summary.querySelector(".v").textContent = n === order.length ? "All" : n === 0 ? "None" : n === 1 ? root.value[0] : `${n} of ${order.length}`;
    root.classList.toggle("on", n !== order.length);
  };
  // The checkbox's own input event bubbles on to the viewof after this handler has updated .value
  root.addEventListener("input", e => {
    const t = e.target;
    if (t === root) return;
    if (t.dataset.group != null) groups[+t.dataset.group].items.forEach(v => t.checked ? sel.add(v) : sel.delete(v));
    else if (t.dataset.value != null) t.checked ? sel.add(t.dataset.value) : sel.delete(t.dataset.value);
    sync();
  });
  root.addEventListener("click", e => {
    const c = e.target.closest(".sbr-tree-caret");
    if (c) { const items = c.closest(".sbr-tree-group").querySelector(".sbr-tree-items"); items.hidden = !items.hidden; c.setAttribute("aria-expanded", !items.hidden); return; }
    const b = e.target.closest("button[data-all]");
    if (!b) return;
    sel.clear(); if (b.dataset.all === "1") order.forEach(v => sel.add(v));
    sync();
    root.dispatchEvent(new Event("input", {bubbles: true}));
  });
  // Set the ticked items from code (e.g. when another filter changes); silent = don't notify
  root.setValue = (values, {silent = false} = {}) => { sel.clear(); values.forEach(v => sel.add(v)); sync(); if (!silent) root.dispatchEvent(new Event("input", {bubbles: true})); };
  root.allValues = order;
  root.reset = opts => root.setValue(order, opts);
  sync();
  return root;
}

// Three-level filter pill: nodes = [{name, items: [leaf | {name, items: [leaf]}]}]; a node with one leaf is a plain checkbox.
// Used for fMRI type › Task › task paradigm groups › paradigms (Sofia 2026-12-25). .value = ticked leaves.
export function nestedTree(nodes, {label, counts = {}, note = "", names = {}, cls = ""} = {}) {
  const leavesOf = n => typeof n === "string" ? [n] : n.items.flatMap(leavesOf);
  const order = nodes.flatMap(leavesOf), sel = new Set(order);
  let gid = 0; const groups = [];
  const lab = v => esc(names[v] || v);
  const caret = n => `<button type="button" class="sbr-tree-caret" aria-expanded="false" title="Show the ${n} options">${n}<span>▸</span></button>`;
  const render = (n, depth) => {
    if (typeof n === "string") return `<label><input type="checkbox" data-value="${esc(n)}"><span>${lab(n)}</span><span class="sbr-tree-n">${counts[n] ?? ""}</span></label>`;
    const id = gid++; groups[id] = leavesOf(n);
    if (n.items.length === 1 && typeof n.items[0] === "string")
      return `<div class="sbr-tree-group"><div class="sbr-tree-grow"><label><input type="checkbox" data-group="${id}"><span>${esc(n.name)}</span></label><span class="sbr-tree-n">${counts[n.items[0]] ?? ""}</span></div></div>`;
    return `<div class="sbr-tree-group"><div class="sbr-tree-grow"><label><input type="checkbox" data-group="${id}"><span>${esc(n.name)}</span></label>${caret(n.items.length)}</div>
      <div class="sbr-tree-items" hidden>${n.items.map(c => render(c, depth + 1)).join("")}</div></div>`;
  };
  const root = el(`<div class="sbr-tree"><details class="sbr-fsec"><summary><span class="k">${esc(label)}</span><span class="v"></span><span class="c">▾</span></summary>
    <div class="sbr-fsec-body"><div class="sbr-drop-btns"><button type="button" data-all="1">All</button><button type="button" data-all="0">None</button></div>
    ${note ? `<div class="sbr-tree-note">${esc(note)}</div>` : ""}${nodes.map(n => render(n, 0)).join("")}</div></details></div>`);
  if (cls) root.classList.add("sbr-" + cls);
  const summary = root.querySelector("summary");
  const sync = () => {
    root.querySelectorAll("input[data-value]").forEach(i => { i.checked = sel.has(i.dataset.value); });
    root.querySelectorAll("input[data-group]").forEach(b => { const g = groups[+b.dataset.group], k = g.filter(v => sel.has(v)).length; b.checked = k === g.length; b.indeterminate = k > 0 && k < g.length; });
    root.value = order.filter(v => sel.has(v));
    const n = root.value.length, top = nodes.filter(x => leavesOf(x).every(v => sel.has(v))).map(x => x.name);
    summary.querySelector(".v").textContent = n === order.length ? "All" : n === 0 ? "None" : top.length && top.length === nodes.filter(x => leavesOf(x).some(v => sel.has(v))).length ? top.join(" + ") : `${n} of ${order.length}`;
    root.classList.toggle("on", n !== order.length);
  };
  root.addEventListener("input", e => {
    const t = e.target; if (t === root) return;
    if (t.dataset.group != null) groups[+t.dataset.group].forEach(v => t.checked ? sel.add(v) : sel.delete(v));
    else if (t.dataset.value != null) t.checked ? sel.add(t.dataset.value) : sel.delete(t.dataset.value);
    sync();
  });
  root.addEventListener("click", e => {
    const c = e.target.closest(".sbr-tree-caret");
    if (c) { const items = c.closest(".sbr-tree-group").querySelector(":scope > .sbr-tree-items"); items.hidden = !items.hidden; c.setAttribute("aria-expanded", !items.hidden); return; }
    const b = e.target.closest("button[data-all]"); if (!b) return;
    sel.clear(); if (b.dataset.all === "1") order.forEach(v => sel.add(v)); sync(); root.dispatchEvent(new Event("input", {bubbles: true}));
  });
  root.setValue = (values, {silent = false} = {}) => { sel.clear(); values.forEach(v => sel.add(v)); sync(); if (!silent) root.dispatchEvent(new Event("input", {bubbles: true})); };
  root.reset = opts => root.setValue(order, opts);
  root.allValues = order;
  sync();
  return root;
}

// A numeric range as a pill ("Age · All ▾") that opens into From / To fields, plus an optional checkbox (extra).
// .value = {from, to, extra}
export function rangeFilter(label, {min, max, step = 1, unit = "", extra = null, note = "", cls = ""} = {}) {
  const root = el(`<div class="sbr-tree sbr-range"><details class="sbr-fsec"><summary><span class="k">${esc(label)}</span><span class="v"></span><span class="c">▾</span></summary>
    <div class="sbr-fsec-body"><div class="sbr-drop-btns"><button type="button" data-all="1">All</button></div>
    ${note ? `<div class="sbr-tree-note">${esc(note)}</div>` : ""}
    <div class="sbr-range-row"><label>From <input type="number" data-k="from" min="${min}" max="${max}" step="${step}" value="${min}"></label>
      <span class="sbr-range-dash">–</span><label>To <input type="number" data-k="to" min="${min}" max="${max}" step="${step}" value="${max}"></label>${unit ? `<span class="sbr-range-unit">${esc(unit)}</span>` : ""}</div>
    ${extra ? `<label class="sbr-range-extra"><input type="checkbox" data-k="extra"><span>${esc(extra)}</span></label>` : ""}</div></details></div>`);
  if (cls) root.classList.add("sbr-" + cls);
  const [a, b] = ["from", "to"].map(k => root.querySelector(`input[data-k="${k}"]`)), x = root.querySelector('input[data-k="extra"]');
  const clamp = v => Math.min(max, Math.max(min, isFinite(+v) && v !== "" ? +v : min));
  const sync = () => {
    let lo = clamp(a.value), hi = a.value === "" ? max : clamp(b.value);
    if (lo > hi) [lo, hi] = [hi, lo];
    root.value = {from: lo, to: hi, extra: !!(x && x.checked)};
    const all = lo === min && hi === max;
    root.querySelector("summary .v").textContent = (all ? "All" : `${lo}–${hi}${unit ? " " + unit : ""}`) + (root.value.extra ? " · under-18s" : "");
    root.classList.toggle("on", !all || root.value.extra);
  };
  root.addEventListener("input", e => { if (e.target !== root) sync(); });
  root.addEventListener("change", e => { if (e.target.type === "number") { const v = root.value; a.value = v.from; b.value = v.to; } });
  root.querySelector("button[data-all]").addEventListener("click", () => root.setValue({from: min, to: max, extra: false}));
  root.setValue = ({from = min, to = max, extra = false} = {}, {silent = false} = {}) => {
    a.value = from; b.value = to; if (x) x.checked = extra; sync(); if (!silent) root.dispatchEvent(new Event("input", {bubbles: true}));
  };
  root.reset = opts => root.setValue({}, opts);
  sync();
  return root;
}

// Several filters under one pill ("Mental health" → Diagnoses, Symptoms). parts: {key: groupTree}; .value = {key: ticked items}
export function filterSection(label, parts) {
  const trees = Object.values(parts);
  const root = el(`<div class="sbr-tree sbr-tree-sec"><details class="sbr-fsec"><summary><span class="k">${esc(label)}</span><span class="v"></span><span class="c">▾</span></summary>
    <div class="sbr-fsec-body"><div class="sbr-drop-btns"><button type="button" data-all="1">All</button><button type="button" data-all="0">None</button></div></div></details></div>`);
  const body = root.querySelector(".sbr-fsec-body");
  trees.forEach(t => body.append(t));
  const sync = () => {
    root.value = Object.fromEntries(Object.entries(parts).map(([k, t]) => [k, t.value]));
    const changed = trees.filter(t => t.value.length !== t.allValues.length).length;
    root.querySelector("summary .v").textContent = !changed ? "All" : `${changed} of ${trees.length} narrowed`;
    root.classList.toggle("on", changed > 0);
  };
  root.addEventListener("input", e => { if (e.target === root) return; e.stopPropagation(); sync(); root.dispatchEvent(new Event("input", {bubbles: true})); });
  body.querySelector(".sbr-drop-btns").addEventListener("click", e => {
    const b = e.target.closest("button[data-all]");
    if (!b) return;
    e.stopPropagation();
    trees.forEach(t => t.setValue(b.dataset.all === "1" ? t.allValues : [], {silent: true}));
    sync(); root.dispatchEvent(new Event("input", {bubbles: true}));
  });
  root.reset = ({silent = false} = {}) => { trees.forEach(t => t.setValue(t.allValues, {silent: true})); sync(); if (!silent) root.dispatchEvent(new Event("input", {bubbles: true})); };
  sync();
  return root;
}

// Filter panel for resource pages: search field plus one filter per def ({key, label, options} or {key, label, groups}).
// .value = {key: ticked options, ..., q: search text}; everything starts ticked.
export function filterPanel(defs, {placeholder = "Search"} = {}) {
  let q = "";
  const root = el(`<div class="sbr-fpanel"><input type="search" class="sbr-search" placeholder="${esc(placeholder)}" aria-label="${esc(placeholder)}"></div>`);
  const trees = defs.map(d => { const g = d.groups || flatTree(d.options); return groupTree(g, {label: d.label, value: g.flatMap(x => x.items)}); });
  trees.forEach(t => root.append(t));
  const reset = el(`<button type="button" class="sbr-reset" hidden>Reset filters</button>`);
  root.append(reset);
  const set = () => {
    root.value = {...Object.fromEntries(defs.map((d, i) => [d.key, trees[i].value])), q};
    reset.hidden = !q && trees.every(t => t.value.length === t.allValues.length);
  };
  root.addEventListener("input", e => {
    if (e.target === root) return;
    e.stopPropagation();
    if (e.target.type === "search") q = e.target.value;
    set(); root.dispatchEvent(new Event("input", {bubbles: true}));
  });
  reset.addEventListener("click", () => {
    trees.forEach(t => t.setValue(t.allValues, {silent: true})); q = ""; root.querySelector(".sbr-search").value = "";
    set(); root.dispatchEvent(new Event("input", {bubbles: true}));
  });
  set();
  return root;
}

// Single choice with grouped options (<optgroup>); .value = chosen option
export function groupSelect(groups, {label, value, first = []} = {}) {
  const opt = v => `<option value="${esc(v)}">${esc(v)}</option>`;
  const root = el(`<label class="sbr-gselect"><span>${esc(label)}</span><select>${first.map(opt).join("")}
    ${groups.map(g => `<optgroup label="${esc(g.name)}">${g.items.map(opt).join("")}</optgroup>`).join("")}</select></label>`);
  const s = root.querySelector("select");
  s.value = value ?? first[0] ?? groups[0]?.items[0];
  root.value = s.value;
  s.addEventListener("input", () => { root.value = s.value; });
  return root;
}

// ---------- Graph metrics: scope and type ----------
export const graphScope = f => f.region || /^nodal/i.test(f.metric || "") ? "Regional (single nodes)" : f.network_a ? "Within one network" : "Whole brain";
export function graphFamily(f) {
  const m = (f.metric || "").toLowerCase();
  if (/dynamic|temporal variab|states/.test(m)) return "Dynamics (change over time)";
  if (/small-world|sigma|gamma|lambda/.test(m)) return "Small-worldness";
  if (/degree|betweenness|centrality/.test(m)) return "Centrality (hubs)";
  if (/local efficiency|clustering/.test(m)) return "Segregation (local clustering)";
  if (/efficiency|path length/.test(m)) return "Integration (efficiency, path length)";
  return "Other network measures";
}
export const GRAPH_FAMILY_HELP = {
  "Integration (efficiency, path length)": "how easily information travels across the network",
  "Segregation (local clustering)": "how tightly neighbouring regions form local clusters",
  "Centrality (hubs)": "how central a region is (many or bridging connections)",
  "Small-worldness": "balance of local clustering and short global paths",
  "Dynamics (change over time)": "how connectivity patterns change during the scan",
  "Other network measures": "composite or study-specific network measures"
};

// Collapsible groups of ranked rows; .value = key of the clicked row
export function groupedRank(groups, {open = false, help = {}, noun = "measure", limit = Infinity, more = "groups", fmt = null} = {}) {
  const show = x => fmt ? fmt(x) : esc(x);
  const root = el(`<div class="sbr-seeds">${groups.length ? "" : '<div class="sbr-empty">Nothing under these filters.</div>'}</div>`);
  const max = Math.max(1, ...groups.flatMap(g => g.rows.map(r => r.stats.tested)));
  for (const g of groups) {
    const n = g.rows.reduce((a, r) => a + r.stats.tested, 0), sig = g.rows.reduce((a, r) => a + r.stats.pos + r.stats.neg + (r.stats.mixed || 0), 0);
    const d = el(`<details class="sbr-gr" ${open ? "open" : ""}><summary><span class="sbr-seed-name">${show(g.name)}</span>
      <span class="sbr-muted sbr-small">${help[g.name] ? esc(help[g.name]) + " · " : ""}${g.rows.length} ${noun}${g.rows.length === 1 ? "" : "s"}, ${sig}/${n} significant</span></summary></details>`);
    for (const r of g.rows)
      d.append(el(`<button class="sbr-rank-row sbr-seed-row" data-key="${esc(r.key)}"><span class="sbr-rank-label" title="${esc(r.label)}">${show(r.label)}</span>${stackHTML(r.stats, max)}<span class="sbr-bar-val">${r.stats.pos + r.stats.neg + (r.stats.mixed || 0)}/${r.stats.tested}</span></button>`));
    if (root.children.length >= limit) d.hidden = true;
    root.append(d);
  }
  if (groups.length > limit) {
    const b = el(`<button type="button" class="sbr-more">Show all ${groups.length} ${more}</button>`);
    b.addEventListener("click", () => { root.querySelectorAll("details[hidden]").forEach(d => { d.hidden = false; }); b.remove(); });
    root.append(b);
  }
  root.value = null;
  root.addEventListener("click", e => {
    const b = e.target.closest("button.sbr-seed-row");
    if (!b) return;
    root.querySelectorAll(".sel").forEach(x => x.classList.remove("sel")); b.classList.add("sel");
    root.value = b.dataset.key;
    root.dispatchEvent(new Event("input", {bubbles: true}));
  });
  return root;
}

// findings (optional): all coded findings; each paper then gets an "All findings" toggle that lists every finding of that paper
export function paperList(ps, heading, {findings = null} = {}) {
  if (!ps.length) return el(`<div class="sbr-empty">No papers.</div>`);
  const byPaper = findings ? d3group(findings.filter(f => !f.is_summary), f => f.paper_id) : null;
  const cohorts = new Set(ps.flatMap(p => p.cohorts)).size;
  const root = el(`<div class="sbr-plist"><h4>${esc(heading)} · ${ps.length} paper${ps.length === 1 ? "" : "s"} from ${cohorts} independent cohort${cohorts === 1 ? "" : "s"}</h4>
    <div class="sbr-tagkey">Tags: <span class="sbr-tag t-cohort">Cohort · wave</span><span class="sbr-tag t-design">Design</span><span class="sbr-tag t-fmri">fMRI type</span><span class="sbr-tag t-meas">Exposure assessment</span><span class="sbr-tag t-clin">Clinical group</span><span class="sbr-tag pre">Preprint</span><span class="sbr-tag t-access">⚠ Not extracted from the full article</span></div>
    ${ps.map(p => `<div class="sbr-prow"><div><div><b>${esc(p.authors)} (${p.year})</b></div><div class="sbr-muted sbr-small">${esc(p.title)}</div>
      <div class="sbr-tags"><span class="sbr-tag t-cohort">${esc(p.cohort)}${p.wave ? " · " + esc(p.wave) : ""}</span><span class="sbr-tag t-design">${esc(p.design)}</span>
      <span class="sbr-tag t-fmri">${p.fmri_types.map(esc).join(" + ")} fMRI</span><span class="sbr-tag t-meas">${esc(p.exposure_measure_type)} › ${esc(p.exposure_measure)}</span>
      ${p.conditions.map(c => `<span class="sbr-tag t-clin">${esc(c)}</span>`).join("")}${p.preprint ? '<span class="sbr-tag pre">Preprint</span>' : ""}${accessTag(p)}${p.doi ? `<a class="sbr-tag t-doi" href="https://doi.org/${esc(p.doi)}" target="_blank" rel="noopener">DOI ↗</a>` : ""}</div>
      ${p.access_note && p.fulltext_access !== "Full text" ? `<div class="sbr-access-note">${esc(p.access_note)}</div>` : ""}
      <div class="sbr-muted sbr-small">Adjusted for: ${p.covariates.map(esc).join(", ") || "none"} · Moderators: ${p.moderators.map(esc).join(", ") || "none"}</div>
      ${byPaper && byPaper.get(p.paper_id) ? `<details class="sbr-pfind" data-paper="${esc(p.paper_id)}"><summary>All ${byPaper.get(p.paper_id).length} findings of this paper</summary></details>` : ""}</div>
      <div class="sbr-r">N = ${fmtN(p.n)}<br>${ageText(p)}<br>${esc(p.country)}</div></div>`).join("")}</div>`);
  // findings are rendered when a paper is opened, so long lists stay light
  if (byPaper) root.querySelectorAll("details.sbr-pfind").forEach(d => d.addEventListener("toggle", () => {
    if (d.open && !d.dataset.done) { d.append(findingCards("", "", byPaper.get(d.dataset.paper), "Papers", {compact: true})); d.dataset.done = "1"; }
    // in the scrolling side panels the list can open below the visible part: bring it into view
    if (d.open) requestAnimationFrame(() => d.scrollIntoView({block: "nearest", behavior: "smooth"}));
  }));
  return root;
}
const d3group = (list, key) => { const m = new Map(); list.forEach(x => { const k = key(x); if (!m.has(k)) m.set(k, []); m.get(k).push(x); }); return m; };

// ---------- Region names ----------
const ALIASES = {
  "nucleus accumbens": "accumbens", "ventral striatum": "accumbens", "nacc": "accumbens", "vta": "ventral tegmental area",
  "dlpfc": "rostral middle frontal", "vmpfc": "medial orbitofrontal", "ofc": "lateral orbitofrontal", "acc": "caudal anterior cingulate",
  "pcc": "posterior cingulate", "ifg": "pars opercularis", "anterior insula": "insula", "tpj": "supramarginal", "sts": "bankssts",
  "ventral diencephalon": "ventral tegmental area", "brain-stem": "brainstem", "brain stem": "brainstem", "mcc": "posterior cingulate"
};
export function normRegion(r) {
  if (!r) return "";
  let k = r.toLowerCase().replace(/^(left|right|bilateral|lh|rh)[ _-]+/, "").replace(/^ctx-[lr]h-/, "").trim();
  return ALIASES[k] || k;
}
// Region names lead with the lobe or structure, so neighbouring regions sit together in A-Z lists:
// "Parietal (inferior)", "Parietal (superior)" instead of "Inferior parietal" ... "Superior parietal" (Sofia 2026-12-25)
const PRETTY = {
  "superior frontal": "Frontal (superior)", "rostral middle frontal": "Frontal (rostral middle)", "caudal middle frontal": "Frontal (caudal middle)",
  "pars opercularis": "Frontal, inferior (pars opercularis)", "pars triangularis": "Frontal, inferior (pars triangularis)", "pars orbitalis": "Frontal, inferior (pars orbitalis)",
  "frontal pole": "Frontal (pole)", "medial frontal": "Frontal (medial)", "precentral": "Frontal (precentral, motor)", "paracentral": "Frontal (paracentral)",
  "medial orbitofrontal": "Orbitofrontal (medial)", "lateral orbitofrontal": "Orbitofrontal (lateral)",
  "rostral anterior cingulate": "Cingulate (rostral anterior)", "caudal anterior cingulate": "Cingulate (caudal anterior)", "posterior cingulate": "Cingulate (posterior)",
  "isthmus cingulate": "Cingulate (isthmus)", "cingulate": "Cingulate (unspecified)",
  "superior parietal": "Parietal (superior)", "inferior parietal": "Parietal (inferior)", "supramarginal": "Parietal (supramarginal)", "precuneus": "Parietal (precuneus)",
  "postcentral": "Parietal (postcentral, somatosensory)",
  "superior temporal": "Temporal (superior)", "middle temporal": "Temporal (middle)", "inferior temporal": "Temporal (inferior)", "bankssts": "Temporal (banks of the superior temporal sulcus)",
  "transverse temporal": "Temporal (transverse, auditory)", "temporal pole": "Temporal (pole)", "fusiform": "Temporal (fusiform)", "parahippocampal": "Temporal (parahippocampal)", "entorhinal": "Temporal (entorhinal)",
  "lateral occipital": "Occipital (lateral)", "lingual": "Occipital (lingual)", "cuneus": "Occipital (cuneus)", "pericalcarine": "Occipital (pericalcarine, primary visual)",
  "accumbens": "Striatum (nucleus accumbens)", "caudate": "Striatum (caudate)", "putamen": "Striatum (putamen)", "pallidum": "Pallidum",
  "ventral tegmental area": "Midbrain (ventral tegmental area)", "brainstem": "Brainstem", "ventral diencephalon": "Ventral diencephalon"};
export const regionName = k => !k ? "" : PRETTY[k] || k.charAt(0).toUpperCase() + k.slice(1);
// Seeds that are whole networks rather than regions get a plain-words label
const SEED_LABEL = {"Salience network (ICA component)": "Salience network (whole network as seed, from ICA)"};
// Region label as HTML: lobe / structure in bold, the specific part in italic ("<b>Temporal</b> <i>superior</i>")
export function regionHTML(label) {
  const m = String(label).match(/^([^(,]+?)(?:, ([^(]+?))? \(([^)]+)\)(.*)$/);
  if (!m) return `<b>${esc(label)}</b>`;
  const [, main, qual, part, rest] = m;
  return `<b>${esc(main)}</b> <i>${qual ? esc(qual) + " · " : ""}${esc(part)}</i>${rest ? `<span class="sbr-muted">${esc(rest)}</span>` : ""}`;
}
export const seedName = s => SEED_LABEL[s] || regionName(normRegion(s)) || s;
// Summary rows ("whole-brain (no clusters)", "other ... clusters") are findings but not regions
export const isRegion = k => !!k && !/^(whole|other|summary)/i.test(k);

// ---------- Network matrix (diagonal = within-network) ----------
export function netMatrix(nets, cellStats, selected) {
  const cs = 30, L = 156, T = 6, n = nets.length;
  let s = "";
  nets.forEach((a, i) => {
    s += `<text x="${L - 8}" y="${T + i * cs + cs / 2 + 4}" text-anchor="end" class="sbr-mlab">${esc(a)}</text>`;
    s += `<text transform="translate(${L + i * cs + cs / 2 - 4},${T + n * cs + 6}) rotate(45)" class="sbr-mlab">${esc(a)}</text>`;
    nets.forEach((b, j) => {
      if (j > i) return;
      const k = [a, b].sort().join("|"), st = cellStats.get(k) || {tested: 0, pos: 0, neg: 0, null: 0}, t = tone(st);
      const x = L + j * cs, y = T + i * cs;
      s += `<g ${st.tested ? `data-cell="${esc(k)}" role="button" tabindex="0"` : ""}><rect x="${x + 1}" y="${y + 1}" width="${cs - 2}" height="${cs - 2}" rx="5"
        class="sbr-cell ${t.cls === "none" ? "none" : "f-" + t.cls} ${i === j ? "diag" : ""} ${selected === k ? "sel" : ""}" ${st.tested ? `fill-opacity="${t.op.toFixed(2)}"` : ""}>
        <title>${i === j ? "Within " + esc(a) : esc(a) + " ↔ " + esc(b)}: ${unitText(st)} · ${st.pos} higher, ${st.neg} lower${st.mixed ? `, ${st.mixed} mixed` : ""}, ${st.null} no association${st.unit ? ` (${st.tests} tests in all)` : ""}</title></rect>
        ${st.tested ? `<text x="${x + cs / 2}" y="${y + cs / 2 + 3.5}" text-anchor="middle" class="sbr-ctext">${st.tested}</text>` : ""}</g>`;
    });
  });
  const root = el(`<div class="sbr-matrixwrap"><svg viewBox="0 0 ${L + n * cs + 30} ${T + n * cs + 96}" role="img" aria-label="Network connectivity matrix">${s}</svg></div>`);
  root.value = selected || null;
  const pick = g => { root.value = g.dataset.cell; root.dispatchEvent(new Event("input", {bubbles: true})); };
  root.querySelectorAll("g[role=button]").forEach(g => {
    g.addEventListener("click", () => pick(g));
    g.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(g); } });
  });
  return root;
}

// ---------- Ranked list (regions / seeds / metrics) ----------
export function rankList(rows, selected, {fmt = null} = {}) {
  const show = x => fmt ? fmt(x) : esc(x);
  // rows: [{key, label, stats}]
  const root = el(`<div class="sbr-rank">${rows.length ? "" : '<div class="sbr-empty">Nothing tested yet under these filters.</div>'}</div>`);
  const max = Math.max(1, ...rows.map(r => r.stats.tested));
  rows.forEach(r => {
    const b = el(`<button class="sbr-rank-row ${selected === r.key ? "sel" : ""}" data-key="${esc(r.key)}"><span class="sbr-rank-label" title="${esc(r.label)}">${show(r.label)}</span>
      ${stackHTML(r.stats, max)}<span class="sbr-bar-val">${r.stats.pos + r.stats.neg + (r.stats.mixed || 0)}/${r.stats.tested}</span></button>`);
    root.append(b);
  });
  root.value = selected || null;
  root.addEventListener("click", e => {
    const b = e.target.closest("button.sbr-rank-row");
    if (!b) return;
    root.value = b.dataset.key;
    root.dispatchEvent(new Event("input", {bubbles: true}));
  });
  return root;
}

// ---------- Seed list: one block per seed, targets underneath ----------
export function seedList(groups) {
  const root = el(`<div class="sbr-seeds">${groups.length ? "" : '<div class="sbr-empty">No seed-based findings under these filters.</div>'}</div>`);
  const max = Math.max(1, ...groups.flatMap(g => g.items.map(i => i.stats.tested)));
  for (const g of groups) {
    const n = g.items.reduce((a, i) => a + i.stats.tested, 0);
    const block = el(`<div class="sbr-seed"><div class="sbr-seed-head"><span class="sbr-seed-name">${esc(g.seed)}</span><span class="sbr-muted sbr-small">seed · ${g.items.length} target${g.items.length === 1 ? "" : "s"}, ${n} test${n === 1 ? "" : "s"}</span></div></div>`);
    for (const i of g.items)
      block.append(el(`<button class="sbr-rank-row sbr-seed-row" data-key="${esc(i.key)}"><span class="sbr-rank-label">→ ${esc(i.label)}</span>${stackHTML(i.stats, max)}<span class="sbr-bar-val">${i.stats.pos + i.stats.neg + (i.stats.mixed || 0)}/${i.stats.tested}</span></button>`));
    root.append(block);
  }
  root.value = null;
  root.addEventListener("click", e => {
    const b = e.target.closest("button.sbr-seed-row");
    if (!b) return;
    root.querySelectorAll(".sel").forEach(x => x.classList.remove("sel")); b.classList.add("sel");
    root.value = b.dataset.key;
    root.dispatchEvent(new Event("input", {bubbles: true}));
  });
  return root;
}

export const legend = (lead = "More use =") => el(`<div class="sbr-legend"><span class="lead">${lead}</span>
  <span><span class="sw pos"></span>higher</span><span><span class="sw neg"></span>lower</span>
  <span><span class="sw mixed"></span>mixed</span><span><span class="sw null"></span>no association</span></div>`);

export function toCSV(rows) {
  if (!rows.length) return "";
  const cols = Object.keys(rows[0]);
  const q = v => /[",\n]/.test(String(v ?? "")) ? `"${String(v).replace(/"/g, '""')}"` : String(v ?? "");
  return [cols.join(","), ...rows.map(r => cols.map(c => q(r[c])).join(","))].join("\n");
}
