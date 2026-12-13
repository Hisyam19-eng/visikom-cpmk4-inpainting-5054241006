"""Reproducible full experiment pipeline for CPMK 4 Track I (NRP 5054241006).

Satu perintah:
    python run_all.py
mereproduksi seluruh metrik kuantitatif, grafik ablation, grid kualitatif,
potongan zoom batas mask, dan kartu survei blind-test dari data/raw/.
"""

import argparse
import os
import platform
import random
import time
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd
from PIL import Image, ImageOps

from scripts.download_weights import download_lama_weights
from src.inpainting import LamaInpainter, inpaint_ns, inpaint_telea
from src.masks import generate_square_mask
from src.metrics import InpaintingEvaluator
from src.visualization import (
    make_masked_preview,
    plot_ablation_radius,
    plot_metrics_vs_mask_ratio,
    save_blind_survey_card,
    save_boundary_zoom_grid,
    save_comparison_grid,
)

SEED = 42
MASK_RATIOS = [10, 25, 40]  # D3 mod 3 = 0 -> 10%, 25%, 40%
DEFAULT_RADIUS = 5
ABLATION_RADII = [1, 3, 7, 15, 25]  # >= 4 values required
MAX_SIDE = 512  # Keeps 4:3 iPhone photos at exact 512x384 (multiple of 8)


def set_global_seed(seed: int = SEED) -> None:
    """Fix random seeds across Python and NumPy for deterministic reproduction."""
    random.seed(seed)
    np.random.seed(seed)


def verify_raw_exif(manifest: pd.DataFrame, raw_dir: Path, out_csv: Path) -> None:
    """Verify all raw images and NRP frames retain EXIF metadata and record summary."""
    rows = []
    for _, row in manifest.iterrows():
        for role, col in [("main", "main_image"), ("nrp_frame", "nrp_image")]:
            img_path = raw_dir / row[col]
            if not img_path.exists():
                raise FileNotFoundError(f"File raw tidak ditemukan: {img_path}")
            im = Image.open(img_path)
            exif = im.getexif()
            if len(exif) == 0:
                raise ValueError(f"EXIF kosong pada {img_path}")
            rows.append(
                {
                    "scene_id": row["scene_id"],
                    "role": role,
                    "filename": row[col],
                    "width": im.width,
                    "height": im.height,
                    "exif_tag_count": len(exif),
                    "camera_make": exif.get(271, ""),
                    "camera_model": exif.get(272, ""),
                    "datetime": exif.get(306, ""),
                }
            )
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out_csv, index=False)


def load_resized_rgb(path: Path, max_side: int = MAX_SIDE) -> np.ndarray:
    """Load image respecting EXIF orientation and resize proportionally to multiples of 8."""
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    w, h = im.size
    scale = max_side / max(w, h)
    new_w = max(8, int(round(w * scale / 8) * 8))
    new_h = max(8, int(round(h * scale / 8) * 8))
    im = im.resize((new_w, new_h), Image.Resampling.LANCZOS)
    return np.array(im, dtype=np.uint8)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run full Track I inpainting experiments")
    parser.add_argument("--manifest", type=Path, default=Path("data/dataset_manifest.csv"))
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--results-dir", type=Path, default=Path("results"))
    parser.add_argument("--weights", type=Path, default=Path("weights/big-lama.pt"))
    args = parser.parse_args()

    set_global_seed(SEED)
    rng = np.random.default_rng(SEED)
    survey_rng = np.random.default_rng(SEED + 100)

    tables_dir = args.results_dir / "tables"
    figures_dir = args.results_dir / "figures"
    survey_dir = args.results_dir / "survey"
    masks_dir = args.results_dir / "masks"
    for d in [tables_dir, figures_dir, survey_dir, masks_dir]:
        d.mkdir(parents=True, exist_ok=True)

    manifest = pd.read_csv(args.manifest)
    print(f"[1/6] Memverifikasi EXIF untuk {len(manifest) * 2} file di {args.raw_dir}...")
    verify_raw_exif(manifest, args.raw_dir, tables_dir / "exif_summary.csv")

    print("[2/6] Memeriksa bobot pretrained LaMa & model LPIPS...")
    weights_path = download_lama_weights(args.weights)
    lama = LamaInpainter(weights_path=weights_path)
    evaluator = InpaintingEvaluator(net="alex", device="cpu")
    device_desc = f"{platform.system()} {platform.machine()} ({os.cpu_count()} CPU cores, PyTorch={lama.device})"
    print(f"      Perangkat inferensi: {device_desc}")

    # Cache resized images & deterministic masks per scene and ratio
    scenes_cache: List[Dict] = []
    for idx, row in manifest.iterrows():
        scene_id = row["scene_id"]
        img_rgb = load_resized_rgb(args.raw_dir / row["main_image"], max_side=MAX_SIDE)
        h, w = img_rgb.shape[:2]
        scene_masks = {}
        for ratio in MASK_RATIOS:
            mask_uint8, bbox = generate_square_mask(h, w, ratio / 100.0, rng=rng)
            Image.fromarray(mask_uint8).save(masks_dir / f"{scene_id}_mask_{ratio}pct.png")
            scene_masks[ratio] = (mask_uint8, bbox)
        scenes_cache.append(
            {
                "index": idx,
                "scene_id": scene_id,
                "category": row["category"],
                "filename": row["main_image"],
                "img_rgb": img_rgb,
                "masks": scene_masks,
            }
        )

    print("[3/6] Menjalankan Telea, Navier-Stokes, dan LaMa pada mask 10%, 25%, 40%...")
    metric_rows = []
    survey_rows = []
    # Pick 6 diverse questions at 25% & 40% masks for the blind-test Google Form
    survey_targets = {
        ("01_kursi_berlubang", 25),
        ("02_lantai_vinyl", 25),
        ("03_dinding_lukisan", 40),
        ("06_gitar_akustik", 25),
        ("07_bola_keramik", 25),
        ("08_keyboard_musik", 40),
        ("09_kalender_dinding", 25),
        ("10_bangku_kayu", 40),
    }
    survey_q = 0

    for sc in scenes_cache:
        scene_id = sc["scene_id"]
        img_rgb = sc["img_rgb"]
        for ratio in MASK_RATIOS:
            mask_uint8, bbox = sc["masks"][ratio]
            masked_vis = make_masked_preview(img_rgb, mask_uint8)
            results_map: Dict[str, np.ndarray] = {}
            metrics_map: Dict[str, Dict[str, float]] = {}

            for meth in ["telea", "ns", "lama"]:
                t0 = time.perf_counter()
                if meth == "telea":
                    out_rgb = inpaint_telea(img_rgb, mask_uint8, radius=DEFAULT_RADIUS)
                elif meth == "ns":
                    out_rgb = inpaint_ns(img_rgb, mask_uint8, radius=DEFAULT_RADIUS)
                else:
                    out_rgb = lama(img_rgb, mask_uint8)
                elapsed = time.perf_counter() - t0

                scores = evaluator.evaluate(out_rgb, img_rgb, mask_uint8)
                scores["time_s"] = elapsed
                results_map[meth] = out_rgb
                metrics_map[meth] = scores

                metric_rows.append(
                    {
                        "scene_id": scene_id,
                        "category": sc["category"],
                        "filename": sc["filename"],
                        "mask_ratio_pct": ratio,
                        "actual_mask_pct": float(np.mean(mask_uint8 > 127) * 100.0),
                        "method": meth,
                        "psnr_mask": scores["psnr_mask"],
                        "ssim_mask": scores["ssim_mask"],
                        "lpips_mask": scores["lpips_mask"],
                        "psnr_full": scores["psnr_full"],
                        "ssim_full": scores["ssim_full"],
                        "lpips_full": scores["lpips_full"],
                        "time_s": elapsed,
                        "device": device_desc,
                    }
                )

            save_comparison_grid(
                scene_id=scene_id,
                ratio_pct=ratio,
                masked_rgb=masked_vis,
                results=results_map,
                gt_rgb=img_rgb,
                metrics_by_method=metrics_map,
                out_path=figures_dir / "comparisons" / f"{scene_id}_{ratio}pct.png",
            )
            save_boundary_zoom_grid(
                scene_id=scene_id,
                ratio_pct=ratio,
                bbox=bbox,
                masked_rgb=masked_vis,
                results=results_map,
                gt_rgb=img_rgb,
                out_path=figures_dir / "zooms" / f"{scene_id}_{ratio}pct_zoom.png",
            )

            if (scene_id, ratio) in survey_targets:
                survey_q += 1
                s_row = save_blind_survey_card(
                    question_num=survey_q,
                    scene_id=scene_id,
                    ratio_pct=ratio,
                    masked_rgb=masked_vis,
                    results=results_map,
                    rng=survey_rng,
                    out_path=survey_dir / f"soal_{survey_q:02d}_{scene_id}_{ratio}pct.png",
                )
                survey_rows.append(s_row)

    df_metrics = pd.DataFrame(metric_rows)
    df_metrics.to_csv(tables_dir / "per_image_metrics.csv", index=False)

    print("[4/6] Membuat ringkasan tabel metrik & waktu proses...")
    summary = (
        df_metrics.groupby(["method", "mask_ratio_pct"], as_index=False)[
            [
                "psnr_mask",
                "ssim_mask",
                "lpips_mask",
                "psnr_full",
                "ssim_full",
                "lpips_full",
                "time_s",
            ]
        ]
        .mean()
        .round(4)
    )
    summary.to_csv(tables_dir / "summary_by_method_mask.csv", index=False)

    overall = (
        df_metrics.groupby("method", as_index=False)[
            [
                "psnr_mask",
                "ssim_mask",
                "lpips_mask",
                "psnr_full",
                "ssim_full",
                "lpips_full",
                "time_s",
            ]
        ]
        .mean()
        .round(4)
    )
    overall["device"] = device_desc
    overall.to_csv(tables_dir / "summary_overall.csv", index=False)
    pd.DataFrame(survey_rows).to_csv(survey_dir / "survey_answer_key.csv", index=False)

    plot_metrics_vs_mask_ratio(df_metrics, figures_dir / "metrics_vs_mask_ratio.png")

    print("[5/6] Menjalankan Ablation Study (inpaintRadius = 1, 3, 7, 15, 25 pada mask 25%)...")
    ablation_rows = []
    for sc in scenes_cache:
        img_rgb = sc["img_rgb"]
        mask_uint8, _ = sc["masks"][25]
        for meth in ["telea", "ns"]:
            for rad in ABLATION_RADII:
                t0 = time.perf_counter()
                if meth == "telea":
                    out_rgb = inpaint_telea(img_rgb, mask_uint8, radius=rad)
                else:
                    out_rgb = inpaint_ns(img_rgb, mask_uint8, radius=rad)
                elapsed = time.perf_counter() - t0
                scores = evaluator.evaluate(out_rgb, img_rgb, mask_uint8)
                ablation_rows.append(
                    {
                        "scene_id": sc["scene_id"],
                        "method": meth,
                        "radius": rad,
                        "psnr_mask": scores["psnr_mask"],
                        "ssim_mask": scores["ssim_mask"],
                        "lpips_mask": scores["lpips_mask"],
                        "time_s": elapsed,
                    }
                )

    df_ablation = pd.DataFrame(ablation_rows)
    df_ablation.to_csv(tables_dir / "ablation_radius_per_image.csv", index=False)
    df_ablation_summary = (
        df_ablation.groupby(["method", "radius"], as_index=False)[
            ["psnr_mask", "ssim_mask", "lpips_mask", "time_s"]
        ]
        .mean()
        .round(4)
    )
    df_ablation_summary.to_csv(tables_dir / "ablation_radius_summary.csv", index=False)
    plot_ablation_radius(df_ablation, figures_dir / "ablation_radius.png")

    print("[6/6] Selesai! Ringkasan rata-rata keseluruhan:")
    print(overall.to_string(index=False))


if __name__ == "__main__":
    main()
