"""Render 4 retina 3:4 cover PNGs, 3 desktop demo PNGs, and 1 MP4 showcase video."""

from __future__ import annotations

import functools
import http.server
from pathlib import Path
import shutil
import subprocess
import threading


ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "trial_run_24h" / "assets"
CHROMIUM = (
    shutil.which("chromium")
    or shutil.which("google-chrome")
    or "/opt/homebrew/bin/chromium"
)
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return


def _capture_png(url: str, out_png: Path, width: int, height: int, scale: int) -> None:
    cmd = [
        CHROMIUM,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--virtual-time-budget=2500",
        f"--window-size={width},{height}",
        f"--force-device-scale-factor={scale}",
        f"--screenshot={out_png}",
        url,
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    size = out_png.stat().st_size
    if size <= 10_000:
        raise RuntimeError(f"Screenshot {out_png} too small ({size} bytes)")


def _build_mp4(demo_pngs: list[Path], out_mp4: Path) -> None:
    tmp_dir = ASSETS_DIR / "_mp4_tmp"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    for idx, src in enumerate(demo_pngs, 1):
        shutil.copy2(src, tmp_dir / f"frame_{idx:02d}.png")

    cmd = [
        FFMPEG,
        "-y",
        "-framerate",
        "0.25",  # 4 seconds per screenshot -> 12 seconds total
        "-i",
        str(tmp_dir / "frame_%02d.png"),
        "-vf",
        "fps=30,scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=#0b1020",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.rmtree(tmp_dir, ignore_errors=True)
    size = out_mp4.stat().st_size
    if size <= 40_000:
        raise RuntimeError(f"Video {out_mp4} too small ({size} bytes)")


def main() -> int:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    handler = functools.partial(_QuietHandler, directory=str(ROOT))
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    try:
        base = f"http://127.0.0.1:{port}"
        covers = [
            (f"{base}/owner/promo-cards.html?card=1", ASSETS_DIR / "cover_01_xhs_alerts.png"),
            (f"{base}/owner/promo-cards.html?card=2", ASSETS_DIR / "cover_02_xhs_calculator.png"),
            (f"{base}/owner/promo-cards.html?card=3", ASSETS_DIR / "cover_03_xianyu_19_9.png"),
            (f"{base}/owner/promo-cards.html?card=4", ASSETS_DIR / "cover_04_xianyu_299_custom.png"),
        ]
        for url, out_path in covers:
            _capture_png(url, out_path, width=360, height=480, scale=2)
            print(f"✅ Cover PNG: {out_path.name} ({out_path.stat().st_size} B)")

        demos = [
            (f"{base}/dist/index.html", ASSETS_DIR / "demo_01_ruleradar_portal.png"),
            (f"{base}/dist/calculator.html", ASSETS_DIR / "demo_02_margin_calculator.png"),
            (f"{base}/dist/portfolio.html", ASSETS_DIR / "demo_03_portfolio_storefront.png"),
        ]
        demo_paths: list[Path] = []
        for url, out_path in demos:
            _capture_png(url, out_path, width=1440, height=1100, scale=1)
            print(f"✅ Demo PNG : {out_path.name} ({out_path.stat().st_size} B)")
            demo_paths.append(out_path)

        mp4_path = ASSETS_DIR / "ruleradar_demo_showcase.mp4"
        _build_mp4(demo_paths, mp4_path)
        print(f"✅ Demo MP4 : {mp4_path.name} ({mp4_path.stat().st_size} B)")
    finally:
        httpd.shutdown()
        httpd.server_close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
