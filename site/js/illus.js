// Small flat illustrations in the style of Sofia's slides (2026-12-25): soft blue fills, a darker blue outline,
// node-and-link networks with blue nodes and thin grey links. Colours come from the theme tokens, so dark mode works.

const STRONG = "var(--sbr-node-strong)", NODE = "var(--sbr-node)", SOFT = "var(--sbr-node-soft)", LINK = "var(--sbr-link)", INK = "var(--sbr-accent)", PALE = "var(--sbr-sage)";

// Three clusters joined by a few long links, like the title slide of the FC-movie talk
function network() {
  const clusters = [
    {fill: NODE, pts: [[38, 74], [70, 66], [92, 92], [62, 112], [30, 106], [52, 90]]},
    {fill: PALE, stroke: SOFT, pts: [[160, 36], [192, 28], [218, 46], [206, 76], [170, 82], [150, 60]]},
    {fill: STRONG, pts: [[282, 88], [316, 78], [338, 104], [322, 134], [288, 130], [300, 106]]}
  ];
  let s = "";
  // links inside each cluster (every node to its two neighbours and the centre)
  clusters.forEach(c => c.pts.forEach((p, i) => {
    const q = c.pts[(i + 1) % c.pts.length], m = c.pts[c.pts.length - 1];
    s += `<line x1="${p[0]}" y1="${p[1]}" x2="${q[0]}" y2="${q[1]}" stroke="${c.fill === PALE ? SOFT : c.fill}" stroke-width="2"/>`;
    if (i % 2 === 0 && p !== m) s += `<line x1="${p[0]}" y1="${p[1]}" x2="${m[0]}" y2="${m[1]}" stroke="${c.fill === PALE ? SOFT : c.fill}" stroke-width="2"/>`;
  }));
  // a few links between clusters
  [[0, 2, 1, 5], [0, 1, 1, 4], [1, 2, 2, 0], [1, 3, 2, 4], [0, 3, 2, 4]].forEach(([a, i, b, j]) => {
    const p = clusters[a].pts[i], q = clusters[b].pts[j];
    s += `<line x1="${p[0]}" y1="${p[1]}" x2="${q[0]}" y2="${q[1]}" stroke="${LINK}" stroke-width="1.6"/>`;
  });
  clusters.forEach(c => c.pts.forEach(p => { s += `<circle cx="${p[0]}" cy="${p[1]}" r="9.5" fill="${c.fill}" ${c.stroke ? `stroke="${c.stroke}" stroke-width="2"` : ""}/>`; }));
  return `<svg class="sbr-illus-net" viewBox="0 0 370 160" role="img" aria-label="Network illustration">${s}</svg>`;
}

const icon = (body, label) => `<svg class="sbr-illus-icon" viewBox="0 0 120 100" role="img" aria-label="${label}">${body}</svg>`;

// Brain (side view) with a BOLD timecourse inside, a smartphone beside it (Sofia 2026-12-25)
function brainPhone() {
  // simple brain seen from above (two hemispheres), a BOLD-like time course across it, a smartphone beside it (Sofia 2026-12-25)
  const xs = [42, 54, 66, 78, 90, 102, 114, 126, 138, 150, 160], ys = [80, 70, 84, 66, 80, 62, 84, 66, 80, 64, 76];
  let d = `M${xs[0]},${ys[0]}`;
  for (let i = 1; i < xs.length; i++) { const mx = (xs[i - 1] + xs[i]) / 2; d += ` C${mx},${ys[i - 1]} ${mx},${ys[i]} ${xs[i]},${ys[i]}`; }
  const hemi = h => `<path d="${h}" fill="${PALE}" stroke="${INK}" stroke-width="2.6" stroke-linejoin="round"/>`;
  return `<svg class="sbr-illus-net" viewBox="0 0 290 160" role="img" aria-label="Illustration: a brain with a signal time course and a smartphone">
    ${hemi("M97 20 C70 12 42 24 34 52 C25 74 28 104 44 122 C58 138 82 144 97 136 C93 100 93 58 97 20 Z")}${hemi("M 103 20 C 130 12 158 24 166 52 C 175 74 172 104 156 122 C 142 138 118 144 103 136 C 107 100 107 58 103 20 Z")}
    <g fill="none" stroke="${SOFT}" stroke-width="2.4" stroke-linecap="round"><path d="M52 42 C64 38 74 46 72 58"/><path d="M38 78 C52 74 62 84 58 96"/><path d="M58 120 C68 112 80 114 84 126"/><path d="M80 28 C88 38 84 50 90 60"/><path d="M74 74 C82 82 80 92 88 98"/><path d="M 148 42 C 136 38 126 46 128 58"/><path d="M 162 78 C 148 74 138 84 142 96"/><path d="M 142 120 C 132 112 120 114 116 126"/><path d="M 120 28 C 112 38 116 50 110 60"/><path d="M 126 74 C 118 82 120 92 112 98"/></g>
    <path d="${d}" fill="none" stroke="${STRONG}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>
    <rect x="216" y="28" width="54" height="104" rx="11" fill="${SOFT}" stroke="${INK}" stroke-width="2.6"/>
    <rect x="222" y="40" width="42" height="78" rx="4" fill="${PALE}"/>
    <rect x="235" y="33" width="16" height="3" rx="1.5" fill="${INK}"/>
    <rect x="226" y="46" width="34" height="16" rx="4" fill="#fff" stroke="${NODE}" stroke-width="1.5"/><circle cx="233" cy="54" r="3.5" fill="${NODE}"/><line x1="240" y1="52" x2="255" y2="52" stroke="${SOFT}" stroke-width="2.5" stroke-linecap="round"/><line x1="240" y1="57" x2="250" y2="57" stroke="${SOFT}" stroke-width="2.5" stroke-linecap="round"/>
    <rect x="226" y="68" width="34" height="16" rx="4" fill="#fff" stroke="${NODE}" stroke-width="1.5"/><path d="M233 79 l-3.4-3.4 a2.2 2.2 0 0 1 3.4-2.8 a2.2 2.2 0 0 1 3.4 2.8 z" fill="${STRONG}"/><line x1="240" y1="74" x2="255" y2="74" stroke="${SOFT}" stroke-width="2.5" stroke-linecap="round"/><line x1="240" y1="79" x2="248" y2="79" stroke="${SOFT}" stroke-width="2.5" stroke-linecap="round"/>
    <rect x="226" y="90" width="15" height="15" rx="3" fill="${NODE}"/><rect x="245" y="90" width="15" height="15" rx="3" fill="${SOFT}" stroke="${NODE}" stroke-width="1.2"/>
    <rect x="234" y="123" width="18" height="3" rx="1.5" fill="${INK}"/>
  </svg>`;
}

export const ILLUS = {
  network: network(),
  brainPhone: brainPhone(),
  // stacked cohorts / data sets
  datasets: icon(`
    <ellipse cx="60" cy="24" rx="34" ry="11" fill="${SOFT}" stroke="${INK}" stroke-width="2.5"/>
    <path d="M26 24v20c0 6 15 11 34 11s34-5 34-11V24" fill="${SOFT}" stroke="${INK}" stroke-width="2.5"/>
    <path d="M26 44v20c0 6 15 11 34 11s34-5 34-11V44" fill="${PALE}" stroke="${INK}" stroke-width="2.5"/>
    <path d="M26 64v14c0 6 15 11 34 11s34-5 34-11V64" fill="${SOFT}" stroke="${INK}" stroke-width="2.5"/>
    <ellipse cx="60" cy="24" rx="34" ry="11" fill="${SOFT}" stroke="${INK}" stroke-width="2.5"/>`, "Datasets"),
  // clipboard with ticked items (questionnaires and other measures)
  measures: icon(`
    <rect x="28" y="12" width="64" height="82" rx="8" fill="${PALE}" stroke="${INK}" stroke-width="2.5"/>
    <rect x="46" y="6" width="28" height="12" rx="5" fill="${SOFT}" stroke="${INK}" stroke-width="2.5"/>
    ${[34, 54, 74].map((y, i) => `<rect x="38" y="${y - 7}" width="13" height="13" rx="3" fill="#fff" stroke="${INK}" stroke-width="2"/>
      ${i !== 1 ? `<path d="M40.5 ${y} l3.5 3.5 l6 -7" fill="none" stroke="${INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>` : ""}
      <line x1="58" y1="${y - 2}" x2="82" y2="${y - 2}" stroke="${NODE}" stroke-width="3" stroke-linecap="round"/>
      <line x1="58" y1="${y + 4}" x2="74" y2="${y + 4}" stroke="${SOFT}" stroke-width="3" stroke-linecap="round"/>`).join("")}`, "Measures"),
  // document with a small chart (data and methods)
  methods: icon(`
    <path d="M30 8h44l18 18v66a4 4 0 0 1-4 4H30a4 4 0 0 1-4-4V12a4 4 0 0 1 4-4z" fill="${PALE}" stroke="${INK}" stroke-width="2.5"/>
    <path d="M74 8v18h18" fill="${SOFT}" stroke="${INK}" stroke-width="2.5" stroke-linejoin="round"/>
    <path d="M36 74 C46 50, 56 46, 64 58 S78 70, 84 44" fill="none" stroke="${NODE}" stroke-width="3.2" stroke-linecap="round"/>
    <line x1="36" y1="84" x2="84" y2="84" stroke="${LINK}" stroke-width="2"/><line x1="36" y1="40" x2="36" y2="84" stroke="${LINK}" stroke-width="2"/>`, "Data and methods"),
  // magnifier over a list of papers (search and screening)
  search: icon(`
    <rect x="20" y="14" width="56" height="72" rx="6" fill="${PALE}" stroke="${INK}" stroke-width="2.5"/>
    ${[30, 44, 58, 72].map(y => `<line x1="30" y1="${y}" x2="${y === 58 ? 52 : 66}" y2="${y}" stroke="${SOFT}" stroke-width="3.2" stroke-linecap="round"/>`).join("")}
    <circle cx="74" cy="56" r="18" fill="rgba(255,255,255,.55)" stroke="${INK}" stroke-width="3"/>
    <circle cx="74" cy="56" r="10" fill="none" stroke="${NODE}" stroke-width="2.2"/>
    <line x1="87" y1="69" x2="102" y2="84" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`, "Search and screening")
};

// Page header illustration: placed inside the page's title block, on the right of the title
export function pageIllus(key) {
  const host = document.querySelector("#title-block-header");
  if (host && !host.querySelector(".sbr-illus-page")) host.insertAdjacentHTML("beforeend", `<div class="sbr-illus-page" aria-hidden="true">${ILLUS[key]}</div>`);
  return "";
}
