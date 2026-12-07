"""AAL atlas region features via MNI152 affine registration.

Each lesion mask's paired source scan (the TRACE reconstruction the mask
was drawn on) is affine-registered to the MNI152 2 mm template (Mattes
MI — robust across TRACE vs T1 contrast), the warp is applied to the
binary mask, and
lesion voxels are fractionated over the AAL3 atlas (167 regions, columns
``aal_<Region>`` = fraction of lesion voxels in that region).

Warped masks are cached as packed bit arrays under
``derivatives/mni_atlas/`` inside the dataset root, so re-runs — and the
CI dataset cache — skip registration entirely.
"""

from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from . import dataset

MNI_RESOLUTION = 2  # matches the AAL3 2 mm grid; ~4x cheaper than 1 mm
ATLAS_VERSION = "3v2"


def _cache_dir(root: str | Path) -> Path:
    return Path(dataset.dataset_dir(root)) / "derivatives" / "mni_atlas"


def _template(cache: Path) -> str:
    """MNI152 template as a file path (ANTsPy needs files, not nibabel imgs)."""
    import nibabel as nib
    from nilearn.datasets import load_mni152_template

    path = cache / f"mni152_{MNI_RESOLUTION}mm.nii.gz"
    if not path.exists():
        nib.save(load_mni152_template(resolution=MNI_RESOLUTION), path)
    return str(path)


def _labels(cache: Path, mni_path: str) -> None:
    """AAL label image resampled onto the template grid -> npy + lut.json."""
    import ants
    from nilearn.datasets import fetch_atlas_aal

    npy, lut_path = cache / "aal_labels.npy", cache / "aal_lut.json"
    if npy.exists() and lut_path.exists():
        return
    atlas = fetch_atlas_aal(version=ATLAS_VERSION)
    fixed = ants.image_read(mni_path)
    labels = ants.image_read(atlas["maps"])
    resampled = ants.resample_image_to_target(
        labels, fixed, interp_type="nearestNeighbor"
    )
    arr = np.rint(np.asarray(ants.to_nibabel_nifti(resampled).dataobj)).astype(
        np.int16
    )
    np.save(npy, arr)
    lut = {
        int(idx): name
        for idx, name in zip(atlas["indices"], atlas["labels"], strict=True)
        if int(idx) != 0  # 0 = Background
    }
    lut_path.write_text(json.dumps(lut))


def _warp_one(task: tuple) -> tuple[str, dict[str, float] | None]:
    """Register one mask's source to MNI, warp it, count atlas voxels.

    Runs in a worker process (``ants`` import is slow, so it stays out of
    the parent). Returns ``(subject, {aal_*: fraction})`` or ``None`` when
    the source is missing/incompatible or the warp is empty.
    """
    subject, mask_s, src_s, cache_s, mni_s = task
    import ants
    import nibabel as nib

    mask_path, src_path = Path(mask_s), Path(src_s)
    cache = Path(cache_s)
    if not src_path.exists():
        return subject, None

    mask_img, src_img = nib.load(mask_path), nib.load(src_path)
    if mask_img.shape != src_img.shape[:3] or not np.allclose(
        mask_img.affine, src_img.affine, atol=1e-6
    ):
        return subject, None

    packed = cache / f"{mask_path.name.replace('.nii.gz', '')}_mni.npz"
    lab = np.load(cache / "aal_labels.npy")
    lut = {int(k): v for k, v in json.loads((cache / "aal_lut.json").read_text()).items()}

    if packed.exists():
        warped = np.unpackbits(np.load(packed)["mask"])[: lab.size].reshape(lab.shape) > 0
    else:
        try:
            fixed = ants.image_read(mni_s)
            moving = ants.image_read(src_s)
            if moving.dimension == 4:
                moving = moving[:, :, :, 0]
            reg = ants.registration(
                fixed=fixed, moving=moving, type_of_transform="Affine"
            )
            warped_ants = ants.apply_transforms(
                fixed=fixed,
                moving=ants.image_read(mask_s),
                transformlist=reg["fwdtransforms"],
                interpolator="nearestNeighbor",
            )
        except Exception as exc:  # noqa: BLE001 — one bad scan must not kill the pool
            print(f"atlas: registration failed for {subject}: {exc}")
            return subject, None
        warped = (
            np.asarray(ants.to_nibabel_nifti(warped_ants).dataobj) > 0
        )
        np.savez_compressed(packed, mask=np.packbits(warped))

    total = int(warped.sum())
    if total == 0:
        return subject, None
    counts = np.bincount(lab[warped].ravel(), minlength=int(lab.max()) + 1)
    return subject, {
        f"aal_{name}": float(counts[i] / total) if i < len(counts) else 0.0
        for i, name in lut.items()
    }


def add_atlas_features(
    df: pd.DataFrame,
    primary: dict[str, Path],
    root: str | Path | None = None,
    workers: int | None = None,
) -> pd.DataFrame:
    """Join ``aal_*`` region-fraction columns onto the feature table.

    ``primary`` maps subject -> the lesion mask that defines its geometry
    features. Subjects whose source scan is missing get NaN atlas columns
    and are dropped downstream by ``design_matrix``.
    """
    cache = _cache_dir(root)
    cache.mkdir(parents=True, exist_ok=True)
    mni = _template(cache)
    _labels(cache, mni)

    tasks = []
    missing = 0
    for subject, mask_path in primary.items():
        if subject not in df.index:
            continue
        src = dataset.source_for_mask(mask_path, root)
        if src is None:
            missing += 1
            continue
        tasks.append((subject, str(mask_path), str(src), str(cache), mni))
    if missing:
        print(f"atlas: {missing} subjects have no source scan — skipped")

    fractions: dict[str, dict[str, float]] = {}
    if tasks:
        n_workers = workers or min(4, os.cpu_count() or 1)
        with ProcessPoolExecutor(max_workers=n_workers) as pool:
            for subject, fr in pool.map(_warp_one, tasks, chunksize=4):
                if fr is not None:
                    fractions[subject] = fr
        failed = len(tasks) - len(fractions)
        if failed:
            print(f"atlas: {failed}/{len(tasks)} registrations failed or empty")

    if not fractions:
        return df
    atlas_df = pd.DataFrame.from_dict(fractions, orient="index")
    atlas_df = atlas_df.reindex(df.index)
    return pd.concat([df, atlas_df], axis=1)
