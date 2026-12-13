"""Visualization helpers: comparison grids, boundary zooms, blind survey cards, and plots."""

from pathlib import Path
from typing import Dict, List, Tuple
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image, ImageDraw, ImageFont


def make_masked_preview(image_rgb: np.ndarray, mask_uint8: np.ndarray) -> np.ndarray:
    """Overlay white fill on masked pixels for clean visual display."""
    out = image_rgb.copy()
    out[mask_uint8 > 127] = 255
    return out


def save_comparison_grid(
    scene_id: str,
    ratio_pct: int,
    masked_rgb: np.ndarray,
    results: Dict[str, np.ndarray],
    gt_rgb: np.ndarray,
    metrics_by_method: Dict[str, Dict[str, float]],
    out_path: Path,
) -> None:
    """Save 5-panel horizontal comparison: Input | Telea | Navier-Stokes | LaMa | Ground Truth."""
    panels = [
        ("Input (Mask)", masked_rgb, None),
        ("Telea", results["telea"], metrics_by_method["telea"]),
        ("Navier-Stokes", results["ns"], metrics_by_method["ns"]),
        ("LaMa", results["lama"], metrics_by_method["lama"]),
        ("Ground Truth", gt_rgb, None),
    ]
    fig, axes = plt.subplots(1, 5, figsize=(20, 4.6))
    for ax, (title, img, m) in zip(axes, panels):
        ax.imshow(img)
        ax.axis("off")
        if m is not None:
            subtitle = (
                f"{title}\n"
                f"PSNR(M): {m['psnr_mask']:.2f} | SSIM(M): {m['ssim_mask']:.3f}\n"
                f"LPIPS(M): {m['lpips_mask']:.3f} | {m['time_s']*1000:.0f} ms"
            )
            ax.set_title(subtitle, fontsize=10, pad=6)
        else:
            ax.set_title(title, fontsize=11, fontweight="bold", pad=6)

    fig.suptitle(f"{scene_id} — Mask Persegi {ratio_pct}%", fontsize=13, fontweight="bold")
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_boundary_zoom_grid(
    scene_id: str,
    ratio_pct: int,
    bbox: Tuple[int, int, int, int],
    masked_rgb: np.ndarray,
    results: Dict[str, np.ndarray],
    gt_rgb: np.ndarray,
    out_path: Path,
) -> None:
    """Save zoomed crop focused on the top-left boundary of the mask (seam inspection)."""
    y1, x1, y2, x2 = bbox
    h, w = gt_rgb.shape[:2]
    crop_half = max(48, min(90, (y2 - y1) // 2 + 24))
    cy, cx = y1, min(w - 1, (x1 + x2) // 2)
    zy1 = max(0, cy - crop_half)
    zy2 = min(h, cy + crop_half)
    zx1 = max(0, cx - crop_half)
    zx2 = min(w, cx + crop_half)

    panels = [
        ("Input (Zoom Batas)", masked_rgb[zy1:zy2, zx1:zx2]),
        ("Telea", results["telea"][zy1:zy2, zx1:zx2]),
        ("Navier-Stokes", results["ns"][zy1:zy2, zx1:zx2]),
        ("LaMa", results["lama"][zy1:zy2, zx1:zx2]),
        ("Ground Truth", gt_rgb[zy1:zy2, zx1:zx2]),
    ]
    fig, axes = plt.subplots(1, 5, figsize=(18, 4.0))
    for ax, (title, crop) in zip(axes, panels):
        ax.imshow(crop)
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.axis("off")

    fig.suptitle(
        f"Zoom Batas Mask — {scene_id} ({ratio_pct}%)", fontsize=12, fontweight="bold"
    )
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_blind_survey_card(
    question_num: int,
    scene_id: str,
    ratio_pct: int,
    masked_rgb: np.ndarray,
    results: Dict[str, np.ndarray],
    rng: np.random.Generator,
    out_path: Path,
) -> Dict[str, str]:
    """Generate a randomized blind-test image card (Input | Option A | B | C) for Google Form."""
    methods = ["telea", "ns", "lama"]
    perm = list(rng.permutation(methods))
    option_labels = ["Option A", "Option B", "Option C"]
    mapping = {opt: meth for opt, meth in zip(option_labels, perm)}

    panels = [("Input\n(Area Hilang / Mask)", masked_rgb)]
    for opt, meth in zip(option_labels, perm):
        panels.append((f"{opt}\n(Hasil Metode)", results[meth]))

    fig, axes = plt.subplots(1, 4, figsize=(16, 4.6))
    for ax, (title, img) in zip(axes, panels):
        ax.imshow(img)
        ax.set_title(title, fontsize=11, fontweight="bold", pad=8)
        ax.axis("off")

    fig.suptitle(
        f"Soal {question_num} ({scene_id}, Mask {ratio_pct}%) — Pilih hasil paling realistis (Option A / B / C)",
        fontsize=12,
        fontweight="bold",
    )
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    return {
        "question": f"Soal {question_num}",
        "scene_id": scene_id,
        "mask_ratio_pct": str(ratio_pct),
        "Option A": mapping["Option A"],
        "Option B": mapping["Option B"],
        "Option C": mapping["Option C"],
        "image_file": out_path.name,
    }


def plot_metrics_vs_mask_ratio(df: pd.DataFrame, out_path: Path) -> None:
    """Plot mean PSNR(mask), SSIM(mask), and LPIPS(mask) across 10%, 25%, 40% masks."""
    agg = df.groupby(["method", "mask_ratio_pct"], as_index=False)[
        ["psnr_mask", "ssim_mask", "lpips_mask"]
    ].mean()

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    metrics = [
        ("psnr_mask", "PSNR Wilayah Mask (dB) ↑", "PSNR (dB)"),
        ("ssim_mask", "SSIM Wilayah Mask ↑", "SSIM"),
        ("lpips_mask", "LPIPS Wilayah Mask ↓", "LPIPS"),
    ]
    label_map = {"telea": "Telea", "ns": "Navier-Stokes", "lama": "LaMa"}
    markers = {"telea": "o", "ns": "s", "lama": "^"}

    for ax, (col, title, ylabel) in zip(axes, metrics):
        for meth in ["telea", "ns", "lama"]:
            sub = agg[agg["method"] == meth].sort_values("mask_ratio_pct")
            ax.plot(
                sub["mask_ratio_pct"],
                sub[col],
                marker=markers[meth],
                linewidth=2,
                label=label_map[meth],
            )
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("Rasio Luas Mask (%)")
        ax.set_ylabel(ylabel)
        ax.set_xticks([10, 25, 40])
        ax.grid(True, linestyle="--", alpha=0.4)
        ax.legend()

    fig.suptitle("Performa Kuantitatif vs. Ukuran Mask Persegi (Rata-rata 10 Foto)", fontsize=13, fontweight="bold")
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def plot_ablation_radius(df_ablation: pd.DataFrame, out_path: Path) -> None:
    """Plot ablation of inpaintRadius (5 values) on Telea and Navier-Stokes."""
    agg = df_ablation.groupby(["method", "radius"], as_index=False)[
        ["psnr_mask", "ssim_mask", "lpips_mask", "time_s"]
    ].mean()

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    metrics = [
        ("psnr_mask", "PSNR Wilayah Mask (dB) ↑", "PSNR (dB)"),
        ("ssim_mask", "SSIM Wilayah Mask ↑", "SSIM"),
        ("lpips_mask", "LPIPS Wilayah Mask ↓", "LPIPS"),
    ]
    label_map = {"telea": "Telea", "ns": "Navier-Stokes"}
    radii = sorted(agg["radius"].unique())

    for ax, (col, title, ylabel) in zip(axes, metrics):
        for meth in ["telea", "ns"]:
            sub = agg[agg["method"] == meth].sort_values("radius")
            ax.plot(sub["radius"], sub[col], marker="o", linewidth=2, label=label_map[meth])
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("inpaintRadius (piksel)")
        ax.set_ylabel(ylabel)
        ax.set_xticks(radii)
        ax.grid(True, linestyle="--", alpha=0.4)
        ax.legend()

    fig.suptitle(
        "Ablation Study: Pengaruh inpaintRadius pada Metode Klasik (Mask 25%, Rata-rata 10 Foto)",
        fontsize=13,
        fontweight="bold",
    )
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
