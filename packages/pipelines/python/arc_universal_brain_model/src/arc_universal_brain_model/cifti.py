"""Volumetric BOLD → HCP CIFTI 91k ``.dtseries.nii`` conversion.

UB's fMRI processor accepts CIFTI dtseries in fsLR space only. ARC ships
volumetric NIfTI, so this module bridges the gap with a *template-space*
projection — an explicit approximation, not subject-specific surface
reconstruction:

1. The subject's mean BOLD is affine-registered to MNI152 2 mm (ANTsPy,
   same approach as ``arc_pipeline.mni``).
2. Each of the 91,282 grayordinates has a fixed MNI-mm position: cortical
   vertices from TemplateFlow's ``tpl-fsLR_den-32k`` midthickness surfaces
   (vertex ids taken from the CIFTI template's own node axis), subcortical
   voxels from HCP's ``91282_Greyordinates`` template (2 mm MNI grid).
3. Every TR is sampled at those positions in the *native* BOLD (inverse
   transform + trilinear interpolation) — no 4-D resampling needed.
4. A ``.dtseries.nii`` is written with a ``SeriesAxis`` time axis (TR from
   the NIfTI header) and the template's ``BrainModelAxis`` cloned verbatim,
   so neuralset's ``CiftiProjector(standard_order=True)`` accepts it.

Caveats: template-space projection ignores individual cortical folding;
ARC's TR ≈ 10 s heavily undersamples the HRF; FOV may not cover all
cortical vertices (out-of-FOV nodes read 0). This is a v0 bridge —
subject-specific fsLR reconstruction (fMRIPrep/FastSurfer) remains the
scientifically stronger path.

shortcut: template-space projection ignores individual folding and the
10 s TR undersamples the HRF; upgrade to subject-specific fsLR
reconstruction if embedding quality proves insufficient.
"""

from __future__ import annotations

import hashlib
import os
import urllib.request
from pathlib import Path

import numpy as np

CIFTI_N_NODES = 91282
CORTEX_END = 59412  # rows [0, 59412) are cortex; rest subcortical

TEMPLATE_URLS = {
    "91282_Greyordinates.dscalar.nii": (
        (
            "https://raw.githubusercontent.com/Washington-University/HCPpipelines/"
            "6b33da5a22d302c8f1c236b84d3121f7844f798b/global/templates/"
            "91282_Greyordinates/91282_Greyordinates.dscalar.nii"
        ),
        "46a61fff09392e1f3216debaf6c859b4d024e3d7633be72cc9b71478e3de9552",
    ),
    "tpl-fsLR_den-32k_hemi-L_midthickness.surf.gii": (
        (
            "https://templateflow.s3.amazonaws.com/tpl-fsLR/"
            "tpl-fsLR_den-32k_hemi-L_midthickness.surf.gii"
        ),
        "036a8b6c84fa4b581b7ad7b36d99190b57ad6755c9d7ef7adc3e9ffc6448f1af",
    ),
    "tpl-fsLR_den-32k_hemi-R_midthickness.surf.gii": (
        (
            "https://templateflow.s3.amazonaws.com/tpl-fsLR/"
            "tpl-fsLR_den-32k_hemi-R_midthickness.surf.gii"
        ),
        "9d2cef05096c433b134870456abebe7ff201cdda60ce5741d7b794018eeccda7",
    ),
}

DEFAULT_CACHE = Path.home() / ".cache" / "ploras-cifti"
COORDS_NAME = "node_positions_mni_mm.npy"


def ensure_templates(cache_dir: str | Path = DEFAULT_CACHE) -> dict[str, Path]:
    """Download + SHA-256-verify the CIFTI template assets once."""
    cache = Path(cache_dir)
    cache.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, (url, sha) in TEMPLATE_URLS.items():
        path = cache / name
        if not path.exists() or _sha256(path) != sha:
            # Unique .part per process — parallel lanes share this cache and
            # must not clobber each other's in-flight downloads.
            tmp = path.with_name(f".{path.name}.{os.getpid()}.part")
            urllib.request.urlretrieve(url, tmp)
            if _sha256(tmp) != sha:
                tmp.unlink(missing_ok=True)
                raise RuntimeError(f"SHA-256 mismatch fetching {name}")
            os.replace(tmp, path)
        out[name] = path
    return out


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _node_axis(cache_dir: Path):
    import nibabel as nib

    template = nib.load(cache_dir / "91282_Greyordinates.dscalar.nii")
    return template.header.get_axis(1)  # BrainModelAxis, 21 structures


def node_positions_mni_mm(cache_dir: str | Path = DEFAULT_CACHE) -> np.ndarray:
    """``(91282, 3)`` MNI-mm position of every grayordinate (cached)."""
    cache = Path(cache_dir)
    coords_path = cache / COORDS_NAME
    if coords_path.exists():
        return np.load(coords_path)

    from nibabel.affines import apply_affine
    from nibabel.gifti import GiftiImage

    files = ensure_templates(cache)
    axis = _node_axis(cache)

    # cortical rows: vertex ids index the 32k midthickness meshes; row
    # ranges come from the axis's own structure table, not hardcoded bounds
    positions = np.zeros((CIFTI_N_NODES, 3), dtype=np.float64)
    vertex = axis.vertex
    for name, rows, _model in axis.iter_structures():
        if "CORTEX" not in name:
            continue
        hemi = "L" if name.endswith("_LEFT") else "R"
        ids = vertex[rows]
        if (ids < 0).any():
            raise RuntimeError(f"{name}: cortex rows have invalid vertex ids")
        surface = GiftiImage.from_filename(
            files[f"tpl-fsLR_den-32k_hemi-{hemi}_midthickness.surf.gii"]
        )
        verts = np.asarray(surface.agg_data("NIFTI_INTENT_POINTSET"), dtype=np.float64)
        positions[rows] = verts[ids]

    # subcortical rows: voxel i,j,k -> mm via the template's own affine
    vox = axis.voxel[CORTEX_END:]
    positions[CORTEX_END:] = apply_affine(axis.affine, vox)

    np.save(coords_path, positions)
    return positions


def bold_tr_s(path: str | Path) -> float:
    """TR in seconds: NIfTI pixdim[4], falling back to the BIDS sidecar."""
    import json

    import nibabel as nib

    path = Path(path)
    img = nib.load(path)
    tr = float(img.header.get_zooms()[3])
    if tr > 0:
        return tr
    sidecar = path.with_name(path.name.split(".nii")[0] + ".json")
    if sidecar.exists():
        return float(json.loads(sidecar.read_text())["RepetitionTime"])
    raise ValueError(f"cannot determine TR for {path}")


def _mean_bold_nifti(bold_path: str | Path, work_dir: Path) -> tuple[Path, object]:
    """Write the temporal-mean BOLD as a 3-D NIfTI for ANTs registration."""
    import nibabel as nib

    img = nib.load(bold_path)
    data = np.asarray(img.dataobj, dtype=np.float32)
    mean = data.mean(axis=-1) if data.ndim == 4 else data
    out = work_dir / f"{Path(bold_path).stem}_mean.nii.gz"
    nib.save(nib.Nifti1Image(mean, img.affine), out)
    return out, img


def register_to_mni(
    bold_path: str | Path,
    mni_path: str | Path,
    work_dir: str | Path,
) -> tuple[object, object]:
    """Affine-register mean BOLD → MNI152; returns (fwd_traj, bold_img).

    ``fwd_transforms`` map native BOLD mm → MNI mm (moving→fixed).
    """
    import ants

    work = Path(work_dir)
    work.mkdir(parents=True, exist_ok=True)
    mean_path, bold_img = _mean_bold_nifti(bold_path, work)
    fixed = ants.image_read(str(mni_path))
    moving = ants.image_read(str(mean_path))
    if moving.dimension == 4:
        moving = moving[:, :, :, 0]
    reg = ants.registration(fixed=fixed, moving=moving, type_of_transform="Affine")
    return reg["fwdtransforms"], bold_img


def _mni_mm_to_native_voxels(
    positions_mni_mm: np.ndarray,
    fwd_traj,
    bold_img,
) -> np.ndarray:
    """Grayordinate MNI-mm → native BOLD voxel indices ``(N, 3)``.

    Point transforms run opposite to image transforms in ANTs, so the
    fwd (native→MNI image) trajectory maps MNI points → native mm
    directly — no ``whichtoinvert``.
    """
    import ants
    import pandas as pd
    from nibabel import affines

    points = pd.DataFrame(
        {
            "x": positions_mni_mm[:, 0],
            "y": positions_mni_mm[:, 1],
            "z": positions_mni_mm[:, 2],
        }
    )
    native_mm = np.asarray(
        ants.apply_transforms_to_points(3, points, fwd_traj), dtype=np.float64
    )
    if native_mm.ndim == 1:
        native_mm = native_mm.reshape(-1, 3)
    elif native_mm.shape[1] != 3 and native_mm.shape[0] == 3:
        native_mm = native_mm.T
    return affines.apply_affine(
        np.linalg.inv(np.asarray(bold_img.affine, dtype=np.float64)), native_mm
    )


def sample_grayordinates(
    bold_img,
    native_vox: np.ndarray,
) -> np.ndarray:
    """Trilinear-sample every grayordinate at every TR → ``(T, 91282)``."""
    from scipy.ndimage import map_coordinates

    data = np.asarray(bold_img.dataobj, dtype=np.float32)
    if data.ndim == 3:
        data = data[..., None]
    n_tr = data.shape[-1]
    out = np.empty((n_tr, CIFTI_N_NODES), dtype=np.float32)
    coords = native_vox.T  # (3, N)
    for t in range(n_tr):
        out[t] = map_coordinates(
            data[..., t], coords, order=1, mode="constant", cval=0.0
        )
    return out


def write_dtseries(
    out_path: str | Path,
    data: np.ndarray,
    tr_s: float,
    cache_dir: str | Path = DEFAULT_CACHE,
) -> Path:
    """Write ``(T, 91282)`` float32 as a CIFTI dtseries UB can read."""
    import nibabel as nib
    from nibabel.cifti2 import Cifti2Header, Cifti2Image
    from nibabel.cifti2.cifti2_axes import SeriesAxis

    cache = Path(cache_dir)
    node_axis = _node_axis(cache)
    header = Cifti2Header.from_axes(
        [SeriesAxis(0.0, float(tr_s), data.shape[0]), node_axis]
    )
    img = Cifti2Image(np.ascontiguousarray(data, dtype=np.float32), header=header)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    nib.save(img, out)
    return out


def mni_template_path(cache_dir: str | Path) -> Path:
    """MNI152 2 mm template as a file (same as arc_pipeline.mni)."""
    from nilearn.datasets import load_mni152_template

    cache = Path(cache_dir)
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / "mni152_2mm.nii.gz"
    if not path.exists():
        nib_img = load_mni152_template(resolution=2)
        import nibabel as nib

        nib.save(nib_img, path)
    return path


def bold_to_cifti(
    bold_path: str | Path,
    out_path: str | Path,
    cache_dir: str | Path = DEFAULT_CACHE,
    mni_path: str | Path | None = None,
    work_dir: str | Path | None = None,
) -> dict:
    """Full conversion; returns metadata for the report."""
    bold_path = Path(bold_path)
    out_path = Path(out_path)
    cache = Path(cache_dir)
    ensure_templates(cache)
    positions = node_positions_mni_mm(cache)

    work = Path(work_dir) if work_dir else out_path.parent / "_work"
    fwd, bold_img = register_to_mni(
        bold_path, mni_path or mni_template_path(cache), work
    )
    native_vox = _mni_mm_to_native_voxels(positions, fwd, bold_img)
    data = sample_grayordinates(bold_img, native_vox)
    tr = bold_tr_s(bold_path)
    write_dtseries(out_path, data, tr, cache)
    return {
        "source": str(bold_path),
        "output": str(out_path),
        "tr_s": tr,
        "shape": list(data.shape),
        "n_grayordinates": CIFTI_N_NODES,
        "projection": "template-fsLR-MNI (approximation)",
    }
