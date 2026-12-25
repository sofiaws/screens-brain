"""Build the 3D brain used on the Activation page (site/assets/brain.json).

Cortex: FreeSurfer fsaverage pial and inflated surfaces, downsampled to the fsaverage5 icosahedron
(first 10,242 vertices per hemisphere), each vertex labelled with its Desikan-Killiany (aparc) region.
Subcortex: marching-cubes meshes of aseg structures from fsaverage aparc+aseg.

Needs the fsaverage download in extraction/tools/atlas/ (MNE), nibabel, mne and scikit-image.
Usage: python3 site/scripts/build_brain_mesh.py
"""
import base64, json, pathlib
import numpy as np
import nibabel as nib
from mne.surface import _get_ico_surface
from skimage.measure import marching_cubes

ROOT = pathlib.Path(__file__).resolve().parents[2]
FS = ROOT / "extraction" / "tools" / "atlas" / "fsaverage"
OUT = ROOT / "site" / "assets" / "brain.json"
N5 = 10242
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
ASEG = {"accumbens": (26, 58), "caudate": (11, 50), "putamen": (12, 51), "pallidum": (13, 52), "thalamus": (10, 49),
        "amygdala": (18, 54), "hippocampus": (17, 53), "ventral tegmental area": (28, 60), "cerebellum": (8, 47)}
BRAINSTEM = 16

b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()


def main():
    tris = _get_ico_surface(5)["tris"].astype(np.uint16)
    names = sorted(set(DK.values()))
    out = {"regions": names, "faces": b64(tris), "nfaces": int(len(tris)), "hemis": {}, "deep": []}
    for h in ("lh", "rh"):
        pial, _ = nib.freesurfer.read_geometry(str(FS / "surf" / f"{h}.pial"))
        infl, _ = nib.freesurfer.read_geometry(str(FS / "surf" / f"{h}.inflated"))
        lab, _, annot_names = nib.freesurfer.read_annot(str(FS / "label" / f"{h}.aparc.annot"))
        annot_names = [n.decode() for n in annot_names]
        code = np.full(N5, 255, np.uint8)  # 255 = medial wall / unknown
        for v in range(N5):
            if lab[v] >= 0 and annot_names[lab[v]] in DK:
                code[v] = names.index(DK[annot_names[lab[v]]])
        shift = -38 if h == "lh" else 38  # pull inflated hemispheres apart
        infl = infl[:N5].copy(); infl[:, 0] += shift
        out["hemis"][h] = {"pial": b64(np.round(pial[:N5] * 10).astype(np.int16)),
                           "inflated": b64(np.round(infl * 10).astype(np.int16)), "labels": b64(code)}
    vol = nib.load(str(FS / "mri" / "aparc+aseg.mgz"))
    data = np.asarray(vol.dataobj).astype(int)
    aff = vol.affine
    structs = [(n, h, c) for n, (l, r) in ASEG.items() for h, c in (("lh", l), ("rh", r))] + [("brainstem", "", BRAINSTEM)]
    for name, h, c in structs:
        mask = (data == c).astype(np.float32)
        if mask.sum() < 20:
            continue
        step = 3 if name in ("cerebellum", "brainstem") else 2
        verts, faces, _, _ = marching_cubes(mask, 0.5, step_size=step)
        with np.errstate(all="ignore"):  # spurious BLAS warnings on macOS Accelerate
            ras = verts.astype(np.float64) @ aff[:3, :3].T + aff[:3, 3]
        out["deep"].append({"region": name, "hemi": h, "verts": b64(np.round(ras * 10).astype(np.int16)),
                            "faces": b64(faces.astype(np.uint16)), "nverts": int(len(ras)), "nfaces": int(len(faces))})
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out))
    print(f"{OUT} ({OUT.stat().st_size // 1024} KB): {len(names)} cortical regions, {len(out['deep'])} deep structures")


if __name__ == "__main__":
    main()
