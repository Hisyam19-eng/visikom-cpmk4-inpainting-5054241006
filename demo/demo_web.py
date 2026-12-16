"""Web UI lokal ringan untuk Live Demo Inpainting (upload foto & mask baru).

Jalankan:
    python demo/demo_web.py
Lalu buka http://127.0.0.1:7860 di browser.
"""

import argparse
import base64
import io
import json
import sys
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional

import numpy as np
from PIL import Image, ImageOps

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.inpainting import LamaInpainter, inpaint_ns, inpaint_telea
from src.masks import generate_square_mask
from src.metrics import InpaintingEvaluator
from src.visualization import make_masked_preview

HTML_PAGE = """<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Live Demo Inpainting — NRP 5054241006</title>
  <style>
    * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
    body { margin: 0; background: #f6f8fb; color: #1f2937; padding: 24px; }
    .container { max-width: 1180px; margin: 0 auto; }
    h1 { margin: 0 0 4px; font-size: 22px; color: #0f172a; }
    .sub { color: #475569; margin: 0 0 18px; font-size: 14px; }
    .card { background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 18px; margin-bottom: 18px; box-shadow: 0 1px 3px rgba(0,0,0,0.04); }
    .controls { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; align-items: end; }
    label { display: block; font-size: 13px; font-weight: 600; margin-bottom: 6px; color: #334155; }
    input[type="file"], select, input[type="number"] { width: 100%; padding: 8px 10px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 13px; background: #fff; }
    .btn { background: #2563eb; color: #fff; border: none; padding: 10px 18px; border-radius: 8px; font-weight: 600; font-size: 14px; cursor: pointer; width: 100%; }
    .btn:hover { background: #1d4ed8; }
    .btn:disabled { background: #94a3b8; cursor: wait; }
    .status { font-size: 13px; color: #475569; margin-top: 10px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; }
    .img-box { border: 1px solid #e2e8f0; border-radius: 10px; padding: 10px; background: #fafafa; text-align: center; }
    .img-box h3 { margin: 0 0 8px; font-size: 14px; color: #0f172a; }
    .img-box img { width: 100%; border-radius: 6px; display: block; }
    .badge { display: inline-block; margin-top: 6px; font-size: 12px; color: #475569; }
    table { width: 100%; border-collapse: collapse; margin-top: 8px; font-size: 13px; }
    th, td { padding: 9px 12px; border-bottom: 1px solid #e2e8f0; text-align: left; }
    th { background: #f8fafc; font-weight: 600; color: #334155; }
    tr.best td { background: #f0fdf4; font-weight: 600; }
  </style>
</head>
<body>
  <div class="container">
    <h1>Demo Interaktif Image Inpainting — NRP 5054241006</h1>
    <p class="sub">Track I: Telea (klasik) vs. Navier–Stokes (klasik) vs. LaMa (deep learning · 50.98M parameter)</p>

    <div class="card">
      <div class="controls">
        <div>
          <label for="imageFile">1. Upload Foto Input (.jpg / .png)</label>
          <input id="imageFile" type="file" accept="image/*" />
        </div>
        <div>
          <label for="maskMode">2. Pilihan Mask Area Hilang</label>
          <select id="maskMode" onchange="toggleMaskUpload()">
            <option value="auto_25" selected>Mask Kotak Otomatis 25%</option>
            <option value="auto_10">Mask Kotak Otomatis 10%</option>
            <option value="auto_40">Mask Kotak Otomatis 40%</option>
            <option value="upload">Upload File Mask Sendiri</option>
          </select>
        </div>
        <div id="maskUploadWrap" style="display:none;">
          <label for="maskFile">Upload File Mask (Putih = Hilang)</label>
          <input id="maskFile" type="file" accept="image/*" />
        </div>
        <div>
          <label for="radius">3. inpaintRadius (Telea &amp; NS): <span id="radVal">5</span> px</label>
          <input id="radius" type="range" min="1" max="25" value="5" oninput="document.getElementById('radVal').textContent=this.value" style="width:100%;" />
        </div>
        <div>
          <button id="runBtn" class="btn" onclick="runDemo()">Jalankan Inpainting</button>
        </div>
      </div>
      <div id="status" class="status">Pilih foto baru (atau langsung klik Jalankan untuk mencoba foto sampel <code>IMG_0590.JPG</code>).</div>
    </div>

    <div id="resultCard" class="card" style="display:none;">
      <h2 style="margin:0 0 12px; font-size:17px;">Hasil Perbandingan Visual</h2>
      <div id="imageGrid" class="grid"></div>
      <h2 style="margin:18px 0 8px; font-size:17px;">Ringkasan Metrik (Area Mask)</h2>
      <div id="metricsTable"></div>
    </div>
  </div>

  <script>
    function toggleMaskUpload() {
      const mode = document.getElementById('maskMode').value;
      document.getElementById('maskUploadWrap').style.display = mode === 'upload' ? 'block' : 'none';
    }
    function readAsDataURL(file) {
      return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result);
        reader.onerror = reject;
        reader.readAsDataURL(file);
      });
    }
    async function runDemo() {
      const btn = document.getElementById('runBtn');
      const status = document.getElementById('status');
      const imgFile = document.getElementById('imageFile').files[0];
      const maskMode = document.getElementById('maskMode').value;
      const maskFile = document.getElementById('maskFile').files[0];
      const radius = parseInt(document.getElementById('radius').value, 10);

      if (maskMode === 'upload' && !maskFile) {
        alert('Pilih file mask terlebih dahulu atau ganti mode ke Mask Kotak Otomatis.');
        return;
      }

      btn.disabled = true;
      status.textContent = 'Memproses Telea, Navier-Stokes, dan LaMa... (sekitar 1-2 detik)';
      try {
        const payload = {
          mask_mode: maskMode,
          radius: radius,
          image_b64: imgFile ? await readAsDataURL(imgFile) : null,
          mask_b64: (maskMode === 'upload' && maskFile) ? await readAsDataURL(maskFile) : null
        };
        const resp = await fetch('/api/inpaint', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        });
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.error || 'Terjadi kesalahan');

        const grid = document.getElementById('imageGrid');
        grid.innerHTML = '';
        for (const item of data.panels) {
          const div = document.createElement('div');
          div.className = 'img-box';
          div.innerHTML = `<h3>${item.title}</h3><img src="${item.src}" /><span class="badge">${item.note}</span>`;
          grid.appendChild(div);
        }

        let html = '<table><thead><tr><th>Metode</th><th>Parameter</th><th>Waktu</th><th>PSNR ↑</th><th>SSIM ↑</th><th>LPIPS ↓</th></tr></thead><tbody>';
        for (const row of data.metrics) {
          html += `<tr class="${row.method === 'LaMa' ? 'best' : ''}">
            <td>${row.method}</td><td>${row.param}</td><td>${row.time_ms} ms</td>
            <td>${row.psnr_mask} dB</td><td>${row.ssim_mask}</td><td>${row.lpips_mask}</td>
          </tr>`;
        }
        html += '</tbody></table>';
        document.getElementById('metricsTable').innerHTML = html;
        document.getElementById('resultCard').style.display = 'block';
        status.textContent = `Selesai (${data.info})`;
      } catch (err) {
        status.textContent = 'Error: ' + err.message;
      } finally {
        btn.disabled = false;
      }
    }
  </script>
</body>
</html>
"""


def _decode_b64_image(data_url: str, mode: str) -> Image.Image:
    _, encoded = data_url.split(",", 1)
    raw = base64.b64decode(encoded)
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw)))
    return im.convert(mode)


def _encode_png_b64(arr: np.ndarray) -> str:
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


class DemoServerState:
    def __init__(self, weights_path: Path) -> None:
        self.lama = LamaInpainter(weights_path)
        self.lama_params_m = sum(p.numel() for p in self.lama.model.parameters()) / 1e6
        self.evaluator = InpaintingEvaluator(net="alex", device="cpu")
        self.default_image = ROOT_DIR / "data/raw/IMG_0590.JPG"


def make_handler(state: DemoServerState):
    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, obj: dict) -> None:
            body = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path not in ("/", "/index.html"):
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            body = HTML_PAGE.encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self) -> None:
            if self.path != "/api/inpaint":
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            try:
                length = int(self.headers.get("Content-Length", 0))
                payload = json.loads(self.rfile.read(length).decode("utf-8"))

                if payload.get("image_b64"):
                    pil_img = _decode_b64_image(payload["image_b64"], "RGB")
                else:
                    pil_img = ImageOps.exif_transpose(Image.open(state.default_image)).convert("RGB")

                w, h = pil_img.size
                max_side = 512
                if max(w, h) > max_side:
                    scale = max_side / max(w, h)
                    w = max(8, int(round(w * scale / 8) * 8))
                    h = max(8, int(round(h * scale / 8) * 8))
                    pil_img = pil_img.resize((w, h), Image.Resampling.LANCZOS)
                img_rgb = np.array(pil_img, dtype=np.uint8)

                mask_mode = payload.get("mask_mode", "auto_25")
                if mask_mode == "upload" and payload.get("mask_b64"):
                    pil_m = _decode_b64_image(payload["mask_b64"], "L")
                    if pil_m.size != (w, h):
                        pil_m = pil_m.resize((w, h), Image.Resampling.NEAREST)
                    mask_uint8 = np.where(np.array(pil_m) > 127, 255, 0).astype(np.uint8)
                else:
                    ratio_pct = int(mask_mode.split("_")[1]) if "_" in mask_mode else 25
                    mask_uint8, _ = generate_square_mask(
                        h, w, ratio_pct / 100.0, rng=np.random.default_rng(42)
                    )

                radius = max(1, min(50, int(payload.get("radius", 5))))
                masked_vis = make_masked_preview(img_rgb, mask_uint8)

                results = []
                metrics_rows = []
                for label, key, param_txt in [
                    ("Telea", "telea", f"radius={radius} px"),
                    ("Navier-Stokes", "ns", f"radius={radius} px"),
                    ("LaMa", "lama", f"{state.lama_params_m:.2f}M param"),
                ]:
                    t0 = time.perf_counter()
                    if key == "telea":
                        out = inpaint_telea(img_rgb, mask_uint8, radius=radius)
                    elif key == "ns":
                        out = inpaint_ns(img_rgb, mask_uint8, radius=radius)
                    else:
                        out = state.lama(img_rgb, mask_uint8)
                    ms = (time.perf_counter() - t0) * 1000.0
                    sc = state.evaluator.evaluate(out, img_rgb, mask_uint8)
                    results.append((label, out, ms, sc))
                    metrics_rows.append({
                        "method": label,
                        "param": param_txt,
                        "time_ms": f"{ms:.1f}",
                        "psnr_mask": f"{sc['psnr_mask']:.2f}",
                        "ssim_mask": f"{sc['ssim_mask']:.3f}",
                        "lpips_mask": f"{sc['lpips_mask']:.3f}",
                    })

                mask_pct = float(np.mean(mask_uint8 > 127) * 100.0)
                panels = [{"title": "Input (Mask)", "src": _encode_png_b64(masked_vis), "note": f"Area hilang {mask_pct:.1f}%"}]
                for label, out, ms, sc in results:
                    panels.append({
                        "title": label,
                        "src": _encode_png_b64(out),
                        "note": f"LPIPS {sc['lpips_mask']:.3f} · {ms:.0f} ms",
                    })
                panels.append({"title": "Asli (Acuan)", "src": _encode_png_b64(img_rgb), "note": f"{w}×{h} px"})

                self._send_json(HTTPStatus.OK, {
                    "panels": panels,
                    "metrics": metrics_rows,
                    "info": f"Ukuran {w}×{h} px, mask {mask_pct:.1f}%, radius={radius} px",
                })
            except Exception as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

        def log_message(self, format: str, *args) -> None:
            return

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description="Web UI Live Demo Inpainting")
    parser.add_argument("--port", type=int, default=7860)
    parser.add_argument("--weights", type=Path, default=ROOT_DIR / "weights/big-lama.pt")
    args = parser.parse_args()

    print("Memuat model LaMa & LPIPS...")
    state = DemoServerState(args.weights)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(state))
    print(f"[SIAP] Buka http://127.0.0.1:{args.port} di browser Anda (Ctrl+C untuk berhenti).")
    server.serve_forever()


if __name__ == "__main__":
    main()
