"""Probe a poker session video and extract frames for reading cards/stacks.

Usage:
    python3 -m poker.video_frames VIDEO [--out poker/video_frames] [--interval 2]
                                        [--scene 0.25] [--width 1280]

Outputs:
    <out>/meta.json      probe info + frame list with timestamps
    <out>/frames/*.png   frames at a fixed interval
    <out>/scenes/*.png   frames on scene cuts (action changes)
    <out>/sheet.png      contact sheet of the evenly-spaced frames

The frames are meant to be read as still images: intervals short enough that
each hand shows its board and stack numbers at least once.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

_FFMPEG_CACHE: list[str] = []


def ffmpeg_exe() -> str:
    """Resolve ffmpeg: PATH first, then the static build in the local venv."""
    if _FFMPEG_CACHE:
        return _FFMPEG_CACHE[0]
    exe = shutil.which("ffmpeg")
    if exe is None:
        try:
            import imageio_ffmpeg  # type: ignore

            exe = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:  # pragma: no cover - depends on host
            raise SystemExit(
                "ffmpeg not found. Install it or run with .venv/bin/python "
                "after `pip install imageio-ffmpeg`."
            )
    _FFMPEG_CACHE.append(exe)
    return exe


def probe(path: Path) -> dict:
    """Parse duration/resolution/fps out of `ffmpeg -i` (ffprobe is not bundled)."""
    proc = subprocess.run(
        [ffmpeg_exe(), "-hide_banner", "-i", str(path)],
        capture_output=True,
        text=True,
    )
    text = proc.stderr or ""
    info: dict = {"path": str(path)}
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", text)
    if m:
        h, mi, s = int(m.group(1)), int(m.group(2)), float(m.group(3))
        info["duration"] = round(h * 3600 + mi * 60 + s, 3)
    m = re.search(r"Video:\s*([\w-]+).*?(\d{2,5})x(\d{2,5})", text)
    if m:
        info["codec"] = m.group(1)
        info["width"] = int(m.group(2))
        info["height"] = int(m.group(3))
    m = re.search(r"(\d+(?:\.\d+)?)\s*fps", text)
    if m:
        info["fps"] = float(m.group(1))
    m = re.search(r"Audio:\s*([\w-]+)", text)
    info["audio"] = bool(m)
    return info


def _run(args: list[str]) -> None:
    proc = subprocess.run([ffmpeg_exe(), "-hide_banner", "-loglevel", "error", *args])
    if proc.returncode != 0:
        raise SystemExit(f"ffmpeg failed ({proc.returncode}): {' '.join(args)}")


def extract(
    path: Path,
    outdir: Path,
    *,
    interval: float = 2.0,
    scene: float = 0.0,
    width: int = 1280,
    max_frames: int = 4000,
) -> dict:
    frames_dir = outdir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    scale = f"scale={width}:-2" if width else "null"

    _run(
        [
            "-y",
            "-i",
            str(path),
            "-vf",
            f"fps=1/{interval},{scale}",
            "-frames:v",
            str(max_frames),
            str(frames_dir / "f%05d.png"),
        ]
    )

    scenes: list[str] = []
    if scene > 0:
        scene_dir = outdir / "scenes"
        scene_dir.mkdir(parents=True, exist_ok=True)
        _run(
            [
                "-y",
                "-i",
                str(path),
                "-vf",
                f"select='gt(scene,{scene})',{scale}",
                "-fps_mode",
                "vfr",
                "-frames:v",
                str(max_frames),
                str(scene_dir / "s%05d.png"),
            ]
        )
        scenes = sorted(p.name for p in scene_dir.glob("s*.png"))

    frames = sorted(p.name for p in frames_dir.glob("f*.png"))
    sheet = outdir / "sheet.png"
    if frames:
        cols, rows = 6, 5  # 30 thumbnails per sheet
        _run(
            [
                "-y",
                "-i",
                str(path),
                "-vf",
                f"fps=1/{max(interval, 0.1)},scale=320:-2,tile={cols}x{rows}",
                "-frames:v",
                "1",
                str(sheet),
            ]
        )

    return {
        "interval_s": interval,
        "frame_count": len(frames),
        "timestamps_s": [round(i * interval, 2) for i in range(len(frames))],
        "scene_threshold": scene,
        "scene_count": len(scenes),
        "sheet": str(sheet) if sheet.exists() else None,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", type=Path)
    ap.add_argument("--out", type=Path, default=Path("poker/video_frames"))
    ap.add_argument("--interval", type=float, default=2.0)
    ap.add_argument("--scene", type=float, default=0.25, help="0 disables scene cuts")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--max-frames", type=int, default=4000)
    args = ap.parse_args(argv)

    if not args.video.is_file():
        raise SystemExit(f"video not found: {args.video}")

    args.out.mkdir(parents=True, exist_ok=True)
    meta = probe(args.video)
    meta.update(
        extract(
            args.video,
            args.out,
            interval=args.interval,
            scene=args.scene,
            width=args.width,
            max_frames=args.max_frames,
        )
    )
    (args.out / "meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in meta.items() if k != "timestamps_s"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
