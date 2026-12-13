"""Inpainting methods for Track I (NRP 5054241006): Telea, Navier-Stokes, and LaMa."""

from pathlib import Path
from typing import Optional
import cv2
import numpy as np
import torch
import torch.nn.functional as F


def inpaint_telea(image_rgb: np.ndarray, mask_uint8: np.ndarray, radius: int = 5) -> np.ndarray:
    """Classical baseline: Fast Marching Method (Telea, 2004) via OpenCV."""
    bgr = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
    out_bgr = cv2.inpaint(bgr, mask_uint8, inpaintRadius=float(radius), flags=cv2.INPAINT_TELEA)
    return cv2.cvtColor(out_bgr, cv2.COLOR_BGR2RGB)


def inpaint_ns(image_rgb: np.ndarray, mask_uint8: np.ndarray, radius: int = 5) -> np.ndarray:
    """Mandatory comparison (D2 mod 3 = 0): Navier-Stokes PDE inpainting via OpenCV."""
    bgr = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)
    out_bgr = cv2.inpaint(bgr, mask_uint8, inpaintRadius=float(radius), flags=cv2.INPAINT_NS)
    return cv2.cvtColor(out_bgr, cv2.COLOR_BGR2RGB)


def _pad_to_modulo(tensor: torch.Tensor, modulo: int = 8) -> torch.Tensor:
    """Pad 4D tensor (B, C, H, W) on bottom/right so H and W are divisible by modulo."""
    _, _, h, w = tensor.shape
    pad_h = (modulo - h % modulo) % modulo
    pad_w = (modulo - w % modulo) % modulo
    if pad_h == 0 and pad_w == 0:
        return tensor
    return F.pad(tensor, (0, pad_w, 0, pad_h), mode="reflect")


class LamaInpainter:
    """Pretrained LaMa (Large Mask Inpainting) TorchScript wrapper."""

    def __init__(
        self,
        weights_path: Path = Path("weights/big-lama.pt"),
        device: Optional[str] = None,
    ) -> None:
        weights_path = Path(weights_path)
        if not weights_path.exists():
            raise FileNotFoundError(
                f"Bobot LaMa tidak ditemukan di {weights_path}. "
                "Jalankan `python scripts/download_weights.py` terlebih dahulu."
            )
        if device is None:
            # Default ke CPU di macOS karena torch.fft pada FFC LaMa belum stabil di MPS
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self.device = torch.device(device)
        self.model = torch.jit.load(str(weights_path), map_location=self.device)
        self.model.eval()

    @torch.no_grad()
    def __call__(self, image_rgb: np.ndarray, mask_uint8: np.ndarray) -> np.ndarray:
        """Run LaMa inference on uint8 RGB image and uint8 binary mask (255=missing)."""
        h, w = image_rgb.shape[:2]

        img_t = torch.from_numpy(image_rgb).permute(2, 0, 1).float().unsqueeze(0) / 255.0
        mask_bin = (mask_uint8 > 127).astype(np.float32)
        mask_t = torch.from_numpy(mask_bin).unsqueeze(0).unsqueeze(0)

        img_pad = _pad_to_modulo(img_t, 8).to(self.device)
        mask_pad = _pad_to_modulo(mask_t, 8).to(self.device)

        out_t = self.model(img_pad, mask_pad)
        # Some TorchScript exports return [0, 255] while others return [0, 1]; handle safely
        out_cropped = out_t[0, :, :h, :w].detach().cpu().numpy().transpose(1, 2, 0)
        if out_cropped.max() <= 1.5:
            out_cropped = out_cropped * 255.0
        out_uint8 = np.clip(out_cropped, 0, 255).astype(np.uint8)

        # Preserve unmasked ground-truth pixels outside the mask
        mask_3c = mask_bin[..., None]
        composited = (
            out_uint8.astype(np.float32) * mask_3c
            + image_rgb.astype(np.float32) * (1.0 - mask_3c)
        )
        return np.clip(composited, 0, 255).astype(np.uint8)
