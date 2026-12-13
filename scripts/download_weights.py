"""Download pretrained LaMa TorchScript weights without committing them to Git."""

import argparse
from pathlib import Path
import requests
from tqdm import tqdm

LAMA_URLS = [
    "https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt",
    "https://huggingface.co/fashn-ai/LaMa/resolve/main/big-lama.pt",
]
DEFAULT_DEST = Path("weights/big-lama.pt")


def download_lama_weights(dest: Path = DEFAULT_DEST, force: bool = False) -> Path:
    """Download big-lama.pt to `dest` if missing or when `force=True`."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 100_000_000 and not force:
        print(f"[OK] Bobot LaMa sudah ada: {dest} ({dest.stat().st_size / 1e6:.1f} MB)")
        return dest

    last_err = None
    for url in LAMA_URLS:
        try:
            print(f"[DOWNLOAD] Mengunduh bobot LaMa dari:\n  {url}")
            resp = requests.get(url, stream=True, timeout=60)
            resp.raise_for_status()
            total = int(resp.headers.get("content-length", 0))
            tmp_path = dest.with_suffix(".pt.part")

            with open(tmp_path, "wb") as f, tqdm(
                total=total, unit="B", unit_scale=True, desc="big-lama.pt"
            ) as pbar:
                for chunk in resp.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        f.write(chunk)
                        pbar.update(len(chunk))

            tmp_path.replace(dest)
            print(f"[OK] Tersimpan di {dest} ({dest.stat().st_size / 1e6:.1f} MB)")
            return dest
        except Exception as exc:
            last_err = exc
            print(f"[WARN] Gagal dari {url}: {exc}")

    raise RuntimeError(f"Semua mirror gagal mengunduh bobot LaMa: {last_err}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Unduh bobot pretrained LaMa & cache LPIPS")
    parser.add_argument("--dest", type=Path, default=DEFAULT_DEST)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    download_lama_weights(dest=args.dest, force=args.force)
    # Pre-cache AlexNet LPIPS backbone ke cache lokal PyTorch (~/.cache/torch)
    import lpips
    lpips.LPIPS(net="alex")
    print("[OK] Bobot LPIPS AlexNet siap di cache PyTorch.")
