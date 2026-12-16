"""Live-demo CLI for unseen image + mask input (Slide 19 assessment).

Contoh pemakaian:
    python demo/demo.py --image path/citra.jpg --mask path/mask.png --method all --radius 5
"""

import argparse
import sys
import time
from pathlib import Path
from typing import Dict
import cv2
import numpy as np
from PIL import Image, ImageOps
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.inpainting import LamaInpainter, inpaint_ns, inpaint_telea
from src.metrics import InpaintingEvaluator
from src.visualization import make_masked_preview


def load_rgb_and_mask(
    image_path: Path, mask_path: Path, max_side: int = 512
) -> tuple[np.ndarray, np.ndarray]:
    """Load RGB image (EXIF-oriented) and binary mask, resizing proportionally if max_side > 0."""
    pil_img = ImageOps.exif_transpose(Image.open(image_path)).convert("RGB")
    pil_mask = Image.open(mask_path).convert("L")

    if pil_mask.size != pil_img.size:
        pil_mask = pil_mask.resize(pil_img.size, Image.Resampling.NEAREST)

    if max_side > 0 and max(pil_img.size) > max_side:
        w, h = pil_img.size
        scale = max_side / max(w, h)
        new_w = max(8, int(round(w * scale / 8) * 8))
        new_h = max(8, int(round(h * scale / 8) * 8))
        pil_img = pil_img.resize((new_w, new_h), Image.Resampling.LANCZOS)
        pil_mask = pil_mask.resize((new_w, new_h), Image.Resampling.NEAREST)

    img_rgb = np.array(pil_img, dtype=np.uint8)
    mask_bin = np.where(np.array(pil_mask) > 127, 255, 0).astype(np.uint8)
    return img_rgb, mask_bin


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Live Demo Inpainting (NRP 5054241006: Telea, Navier-Stokes, LaMa)"
    )
    parser.add_argument("--image", type=Path, required=True, help="Path ke citra input")
    parser.add_argument("--mask", type=Path, required=True, help="Path ke mask (putih=area hilang)")
    parser.add_argument(
        "--method",
        choices=["all", "telea", "ns", "lama"],
        default="all",
        help="Metode yang dijalankan",
    )
    parser.add_argument(
        "--radius",
        type=int,
        default=5,
        help="Parameter inpaintRadius untuk Telea dan Navier-Stokes (default: 5)",
    )
    parser.add_argument(
        "--max-side",
        type=int,
        default=512,
        help="Resize sisi terpanjang ke nilai ini (0 = ukuran asli)",
    )
    parser.add_argument(
        "--weights",
        type=Path,
        default=ROOT_DIR / "weights/big-lama.pt",
        help="Path bobot TorchScript LaMa",
    )
    parser.add_argument(
        "--eval-gt",
        action="store_true",
        help="Hitung PSNR/SSIM/LPIPS terhadap citra input (jika citra input masih utuh)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT_DIR / "results/live_demo",
        help="Folder output hasil live demo",
    )
    args = parser.parse_args()

    img_rgb, mask_uint8 = load_rgb_and_mask(args.image, args.mask, max_side=args.max_side)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    masked_vis = make_masked_preview(img_rgb, mask_uint8)
    Image.fromarray(masked_vis).save(args.output_dir / "input_masked.png")

    methods_to_run = ["telea", "ns", "lama"] if args.method == "all" else [args.method]
    outputs: Dict[str, np.ndarray] = {}
    timings: Dict[str, float] = {}

    lama = LamaInpainter(args.weights) if "lama" in methods_to_run else None
    evaluator = InpaintingEvaluator() if args.eval_gt else None

    for m in methods_to_run:
        t0 = time.perf_counter()
        if m == "telea":
            out = inpaint_telea(img_rgb, mask_uint8, radius=args.radius)
        elif m == "ns":
            out = inpaint_ns(img_rgb, mask_uint8, radius=args.radius)
        else:
            out = lama(img_rgb, mask_uint8)
        dt = time.perf_counter() - t0
        outputs[m] = out
        timings[m] = dt
        Image.fromarray(out).save(args.output_dir / f"output_{m}.png")

        msg = f"[{m.upper():5s}] waktu = {dt*1000:.1f} ms"
        if evaluator is not None:
            sc = evaluator.evaluate(out, img_rgb, mask_uint8)
            msg += (
                f" | PSNR(mask)={sc['psnr_mask']:.2f} dB"
                f" | SSIM(mask)={sc['ssim_mask']:.4f}"
                f" | LPIPS(mask)={sc['lpips_mask']:.4f}"
            )
        print(msg)

    # Save visual grid
    cols = 1 + len(outputs)
    fig, axes = plt.subplots(1, cols, figsize=(4.5 * cols, 4.5))
    if cols == 1:
        axes = [axes]
    axes[0].imshow(masked_vis)
    axes[0].set_title("Input (Masked)")
    axes[0].axis("off")

    for ax, (m, out) in zip(axes[1:], outputs.items()):
        ax.imshow(out)
        extra = f" (r={args.radius})" if m in ("telea", "ns") else ""
        ax.set_title(f"{m.upper()}{extra}\n{timings[m]*1000:.0f} ms")
        ax.axis("off")

    fig.tight_layout()
    grid_path = args.output_dir / "comparison_grid.png"
    fig.savefig(grid_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] Hasil disimpan di {args.output_dir}/ (grid: {grid_path})")


if __name__ == "__main__":
    main()
