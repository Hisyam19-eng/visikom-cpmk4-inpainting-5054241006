"""Quantitative metrics for Track I: PSNR, SSIM, and LPIPS (masked region & full image)."""

from typing import Dict, Optional
import numpy as np
import torch
import lpips
from skimage.metrics import peak_signal_noise_ratio, structural_similarity


class InpaintingEvaluator:
    """Computes PSNR, SSIM, and LPIPS on both the full image and the masked region."""

    def __init__(self, net: str = "alex", device: Optional[str] = None) -> None:
        if device is None:
            device = "cpu"
        self.device = torch.device(device)
        self.lpips_fn = lpips.LPIPS(net=net).to(self.device).eval()

    @torch.no_grad()
    def _compute_lpips(self, pred_rgb: np.ndarray, target_rgb: np.ndarray) -> float:
        """Compute LPIPS between two uint8 RGB images normalized to [-1, 1]."""
        p = torch.from_numpy(pred_rgb).permute(2, 0, 1).float() / 127.5 - 1.0
        t = torch.from_numpy(target_rgb).permute(2, 0, 1).float() / 127.5 - 1.0
        p = p.unsqueeze(0).to(self.device)
        t = t.unsqueeze(0).to(self.device)
        return float(self.lpips_fn(p, t).item())

    def evaluate(
        self,
        pred_rgb: np.ndarray,
        target_rgb: np.ndarray,
        mask_uint8: np.ndarray,
    ) -> Dict[str, float]:
        """Return PSNR, SSIM, and LPIPS for both the masked hole and the full image."""
        if pred_rgb.shape != target_rgb.shape:
            raise ValueError(f"Shape mismatch: {pred_rgb.shape} vs {target_rgb.shape}")

        mask_bool = mask_uint8 > 127
        if not np.any(mask_bool):
            raise ValueError("Mask tidak boleh kosong.")

        # Full-image metrics
        psnr_full = float(peak_signal_noise_ratio(target_rgb, pred_rgb, data_range=255))
        ssim_full_val, ssim_map = structural_similarity(
            target_rgb, pred_rgb, data_range=255, channel_axis=2, full=True
        )
        ssim_full = float(ssim_full_val)
        lpips_full = self._compute_lpips(pred_rgb, target_rgb)

        # Masked-region PSNR (strictly over masked pixels)
        diff = pred_rgb.astype(np.float64) - target_rgb.astype(np.float64)
        mse_mask = float(np.mean(diff[mask_bool] ** 2))
        if mse_mask == 0.0:
            psnr_mask = 100.0
        else:
            psnr_mask = float(10.0 * np.log10((255.0 ** 2) / mse_mask))

        # Masked-region SSIM (average structural similarity map inside mask)
        ssim_mask = float(np.mean(ssim_map[mask_bool]))

        # Masked-region LPIPS (bounding box of the mask; padded to >=32 px for AlexNet)
        ys, xs = np.where(mask_bool)
        y1, y2 = int(ys.min()), int(ys.max()) + 1
        x1, x2 = int(xs.min()), int(xs.max()) + 1
        h, w = target_rgb.shape[:2]
        if (y2 - y1) < 32:
            pad = (32 - (y2 - y1) + 1) // 2
            y1 = max(0, y1 - pad)
            y2 = min(h, y2 + pad)
        if (x2 - x1) < 32:
            pad = (32 - (x2 - x1) + 1) // 2
            x1 = max(0, x1 - pad)
            x2 = min(w, x2 + pad)
        lpips_mask = self._compute_lpips(
            pred_rgb[y1:y2, x1:x2], target_rgb[y1:y2, x1:x2]
        )

        return {
            "psnr_mask": psnr_mask,
            "ssim_mask": ssim_mask,
            "lpips_mask": lpips_mask,
            "psnr_full": psnr_full,
            "ssim_full": ssim_full,
            "lpips_full": lpips_full,
        }
