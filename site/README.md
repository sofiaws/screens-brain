# Site

Quarto website with Observable JS. Pages read the CSV tables copied into `site/data/` by `scripts/prepare_data.py` (runs automatically before every render).

```bash
# Released data (../data/)
quarto preview site
# Synthetic test data (site/dev-data/), with a warning banner on every page
quarto preview site --profile dev
```

Quarto 1.9 ships with RStudio: `/Applications/RStudio.app/Contents/Resources/app/quarto/bin/quarto`.

| File | What it is |
|---|---|
| `index.qmd` | Explore dashboard: global filter rail + At a glance / Activation / Connectivity / All findings |
| `datasets.qmd`, `measures.qmd` | Resources |
| `methods.qmd`, `search.qmd` | This review (downloads, scope, codebook, changelog, search strings, PRISMA counts) |
| `js/atlas.js` | Data prep, filters, counting rules, clickable views (bars, network matrix, ranked and seed lists, finding cards) |
| `js/brain3d.js` | 3D atlas brain (fsaverage, Desikan-Killiany + subcortex) |
| `theme.scss`, `theme-dark.scss`, `styles.css` | Colours and type from the prototype; light and dark |
| `scripts/make_dev_fixture.py` | Regenerates the synthetic test data |

Notes for editing `index.qmd` (Quarto 1.9 dashboard quirks):
- Put each hidden declaration (`//| output: false`) in its own cell, and don't start one with `x = ({...})`; use `x = { return {...}; }`.
- Inside a card, a cell should produce one output; helper declarations live in hidden cells in the sidebar section.

The Activation view is a 3D brain (`js/brain3d.js`, three.js from jsdelivr) drawn from `assets/brain.json`: FreeSurfer fsaverage5 pial/inflated cortex labelled with Desikan-Killiany regions plus aseg subcortical meshes. Rebuild it with `python3 site/scripts/build_brain_mesh.py` (needs the fsaverage download in `extraction/tools/atlas/`, nibabel, mne, scikit-image).

Previews: add `--no-watch-inputs` (the file watcher can get into a reload loop because the pre-render step rewrites `data/`):

```bash
quarto preview site --profile drafts --no-watch-inputs
```

Open items: Excel download, hosting.

## Publishing (Posit Connect Cloud)

The public site is the drafts build (draft data with a warning banner), at
https://01a177ff-108e-7036-25fc-926482f80788.share.connect.posit.cloud/
(the connect.posit.cloud/sofiascatolin/content/... address Quarto prints is the management page and needs sign-in)

To update it, from this folder:

```bash
QUARTO_PROFILE=drafts quarto publish posit-connect-cloud --no-prompt
```

The target is stored in `_publish.yml`, so every update goes to the same address. (Quarto Pub no longer accepts new sign-ups.)
