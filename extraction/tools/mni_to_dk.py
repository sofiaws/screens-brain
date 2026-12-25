"""Map peak coordinates to Desikan-Killiany (cortex) / aseg (subcortex) labels.

Uses FreeSurfer's fsaverage aparc+aseg volume (downloaded with MNE into extraction/tools/atlas/).
MNI152 coordinates are converted to MNI305 (fsaverage space) with FreeSurfer's linear transform;
Talairach coordinates are first converted to MNI152 with Lancaster et al. (2007) icbm2tal inverse.
If a peak falls in white matter or outside the brain, the nearest grey-matter label within 6 mm is
returned with its distance, so the coder can see when a label is approximate.

    python3 extraction/tools/mni_to_dk.py 10 12 -8 [--tal]
    from mni_to_dk import label; label(10, 12, -8) -> ('accumbens', 'R', 0.0)
"""
import pathlib, sys
import numpy as np
import nibabel as nib

ATLAS = pathlib.Path(__file__).parent / "atlas" / "fsaverage" / "mri" / "aparc+aseg.mgz"

# FreeSurfer wiki, CoordinateSystems: MNI152 -> MNI305
M152_305 = np.array([[1.0022, 0.0071, -0.0177, 0.0528],
                     [-0.0146, 0.9990, 0.0044, -1.5519],
                     [0.0129, 0.0036, 0.9922, -1.2506],
                     [0, 0, 0, 1]])
# Lancaster 2007 icbm_spm2tal; its inverse maps Talairach -> MNI152 (SPM)
ICBM_SPM2TAL = np.array([[0.9254, 0.0024, -0.0118, -1.0207],
                         [-0.0048, 0.9316, -0.0871, -1.7667],
                         [0.0152, 0.0883, 0.8924, 4.0926],
                         [0, 0, 0, 1]])

DK = {"bankssts": "bankssts", "caudalanteriorcingulate": "caudal anterior cingulate", "caudalmiddlefrontal": "caudal middle frontal",
      "cuneus": "cuneus", "entorhinal": "entorhinal", "fusiform": "fusiform", "inferiorparietal": "inferior parietal",
      "inferiortemporal": "inferior temporal", "isthmuscingulate": "isthmus cingulate", "lateraloccipital": "lateral occipital",
      "lateralorbitofrontal": "lateral orbitofrontal", "lingual": "lingual", "medialorbitofrontal": "medial orbitofrontal",
      "middletemporal": "middle temporal", "parahippocampal": "parahippocampal", "paracentral": "paracentral",
      "parsopercularis": "pars opercularis", "parsorbitalis": "pars orbitalis", "parstriangularis": "pars triangularis",
      "pericalcarine": "pericalcarine", "postcentral": "postcentral", "posteriorcingulate": "posterior cingulate",
      "precentral": "precentral", "precuneus": "precuneus", "rostralanteriorcingulate": "rostral anterior cingulate",
      "rostralmiddlefrontal": "rostral middle frontal", "superiorfrontal": "superior frontal", "superiorparietal": "superior parietal",
      "superiortemporal": "superior temporal", "supramarginal": "supramarginal", "frontalpole": "frontal pole",
      "temporalpole": "temporal pole", "transversetemporal": "transverse temporal", "insula": "insula"}
ASEG = {"Thalamus": "thalamus", "Thalamus-Proper": "thalamus", "Caudate": "caudate", "Putamen": "putamen", "Pallidum": "pallidum",
        "Hippocampus": "hippocampus", "Amygdala": "amygdala", "Accumbens-area": "accumbens", "VentralDC": "ventral diencephalon",
        "Cerebellum-Cortex": "cerebellum"}
NON_GM = {0, 2, 41, 4, 5, 14, 15, 24, 43, 44, 72, 77, 85, 251, 252, 253, 254, 255, 7, 46, 30, 62, 31, 63, 1000, 2000}  # WM, ventricles, CSF, cerebellar WM, vessel, choroid plexus, ctx-?h-unknown

_img = _data = _inv = _lut = None


def _load():
    global _img, _data, _inv, _lut
    if _img is None:
        import mne
        _img = nib.load(str(ATLAS)); _data = np.asarray(_img.dataobj).astype(int); _inv = np.linalg.inv(_img.affine)
        lut, _ = mne.read_freesurfer_lut()
        _lut = {v: k for k, v in lut.items()}


def _name(code):
    raw = _lut.get(code, str(code))
    if raw.startswith("ctx-"):
        hemi, region = raw.split("-")[1], raw.split("-", 2)[2]
        return DK.get(region, region), "L" if hemi == "lh" else "R"
    if raw.startswith(("Left-", "Right-")):
        side, region = raw.split("-", 1)
        return ASEG.get(region, region.lower()), side[0]
    return raw, ""


def label(x, y, z, tal=False, radius=6):
    _load()
    v = np.array([x, y, z, 1.0])
    if tal:
        v = np.linalg.inv(ICBM_SPM2TAL) @ v
    v305 = M152_305 @ v
    ijk = np.rint(_inv @ v305)[:3].astype(int)
    code = _data[tuple(ijk)] if all(0 <= c < s for c, s in zip(ijk, _data.shape)) else 0
    if code not in NON_GM:
        return (*_name(code), 0.0)
    # nearest grey-matter voxel within radius (voxels are 1 mm)
    r = radius
    sl = tuple(slice(max(c - r, 0), c + r + 1) for c in ijk)
    block = _data[sl]
    idx = np.argwhere(~np.isin(block, list(NON_GM)))
    if not len(idx):
        return ("no grey matter within %d mm" % radius, "", None)
    offs = idx + np.array([s.start for s in sl]) - ijk
    d = np.sqrt((offs ** 2).sum(1)); k = d.argmin()
    if d[k] > radius:
        return ("no grey matter within %d mm" % radius, "", None)
    return (*_name(block[tuple(idx[k])]), round(float(d[k]), 1))


if __name__ == "__main__":
    a = [float(v) for v in sys.argv[1:4]]
    print(label(*a, tal="--tal" in sys.argv))
