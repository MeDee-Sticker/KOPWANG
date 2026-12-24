#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""พากย์เสียงไทยด้วย ElevenLabs แล้วเขียน manifest ให้เทมเพลตทั้ง 2 สูตรใช้

ใช้ REST API ตรง ๆ ด้วย urllib — ไม่ต้องติดตั้ง SDK หรือแพ็กเกจเพิ่ม

    python scripts/synth-voice.py
    python scripts/synth-voice.py --only ant-ipo-reels --fresh
    python scripts/synth-voice.py --all

    # สูตร B (WhatIfReel): src/content/whatif.json → whatif-voice.json
    python scripts/synth-voice.py --formula WhatIfReel

    # ดูว่าจะทำอะไร ไม่เรียก API
    python scripts/synth-voice.py --formula WhatIfReel --dry-run

    # ดู voice_id ที่มีในบัญชี
    python scripts/synth-voice.py --voices

เตรียมครั้งเดียว
    1) ใส่ค่าลง .env ที่รากโปรเจกต์ (ห้าม commit)
           ELEVENLABS_API_KEY=...
           ELEVENLABS_VOICE_ID=...          # จาก `--voices` หรือหน้าเว็บ ElevenLabs
           ELEVENLABS_MODEL=eleven_v3       # ไม่ใส่ = eleven_v3 (ไทยต้องใช้ v3 ขึ้นไป)
    2) ตรวจว่ามี ffprobe ใน PATH (มากับ ffmpeg / Remotion ก็ใช้ได้)

ไฟล์เสียง: public/voice/<slug>/01.mp3, 02.mp3, ... (แคช: มีแล้วข้าม เว้นแต่ --fresh)
ค่าใช้จ่าย: คิดตามจำนวนตัวอักษรที่ส่งไปพากย์ — ใช้ --dry-run ก่อนทุกครั้งกับเรื่องใหม่
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.elevenlabs.io/v1"
DEFAULT_MODEL = "eleven_v3"  # eleven_multilingual_v2 ไม่รองรับไทย — ต้อง v3 ขึ้นไป
DEFAULT_SETTINGS = {"stability": 0.45, "similarity_boost": 0.8, "style": 0.15, "use_speaker_boost": True}
LANGUAGE = "th"
# เผื่อที่ท้ายคลิปแต่ละช่วง (เฟรม) เพื่อไม่ให้ตัดเสียงหายใจ/คำสุดท้าย
TAIL_FRAMES = 6

FORMULAS = {
    "WhatIfReel": {
        "label": "สูตร B · What-if ยาว",
        "content": "src/content/whatif.json",
        "manifest": "src/content/whatif-voice.json",
        "items": "beats",
    },
}

HERE = Path(__file__).resolve().parent
DEFAULT_PROJECT = HERE.parent  # ติดตั้งที่ <project>/scripts/synth-voice.py


# ---------------------------------------------------------------- env / config


def load_env(project: Path) -> None:
    """อ่าน .env แบบง่าย (ไม่พึ่ง python-dotenv) — ไม่ทับ env ที่มีอยู่แล้ว"""
    env_file = project / ".env"
    if not env_file.is_file():
        return
    try:
        lines = env_file.read_text(encoding="utf-8").splitlines()
    except OSError:
        return
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def api_key(project: Path) -> str:
    load_env(project)
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "ไม่พบ ELEVENLABS_API_KEY — ใส่ใน .env ที่รากโปรเจกต์ "
            "(ELEVENLABS_API_KEY=...) แล้วรันใหม่"
        )
    return key


def read_config(project: Path) -> dict:
    load_env(project)
    voice_id = os.environ.get("ELEVENLABS_VOICE_ID", "").strip()
    model = os.environ.get("ELEVENLABS_MODEL", "").strip() or DEFAULT_MODEL
    if not voice_id:
        raise RuntimeError(
            "ไม่พบ ELEVENLABS_VOICE_ID — ดูรายการด้วย `--voices` แล้วใส่ voice_id ใน .env"
        )
    return {"voice_id": voice_id, "model": model, "settings": dict(DEFAULT_SETTINGS)}


def normalize_settings(model_id: str, settings: dict) -> dict:
    """eleven_v3 รับ stability แค่ 0.0/0.5/1.0 และไม่ใช้ style/speaker boost (ส่งไปโดน 422)"""
    st = dict(settings)
    if model_id.startswith("eleven_v3"):
        try:
            want = float(st.get("stability", 0.5))
        except (TypeError, ValueError):
            want = 0.5
        st["stability"] = min((0.0, 0.5, 1.0), key=lambda v: abs(v - want))
        st.pop("style", None)
        st.pop("use_speaker_boost", None)
    return st


# ---------------------------------------------------------------- HTTP


def _request(project: Path, path: str, *, method: str = "GET", data: bytes | None = None,
             timeout: int = 180) -> bytes:
    req = urllib.request.Request(f"{API}{path}", data=data, method=method)
    req.add_header("xi-api-key", api_key(project))
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        if exc.code == 401:
            raise RuntimeError("API key ไม่ถูกต้อง/หมดอายุ (401)") from exc
        if exc.code == 422:
            raise RuntimeError(f"ข้อมูลไม่ผ่านเงื่อนไข (422): {detail}") from exc
        if exc.code == 429:
            raise RuntimeError("เรียกถี่เกินโควตา (429) — รอแล้วลองใหม่") from exc
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"เชื่อมต่อ ElevenLabs ไม่ได้: {exc.reason}") from exc


def synthesize(project: Path, text: str, out: Path, cfg: dict) -> Path:
    payload = {
        "text": text,
        "model_id": cfg["model"],
        "voice_settings": normalize_settings(cfg["model"], cfg["settings"]),
    }
    # multilingual_v2 ไม่รับ language_code — โมเดลใหม่ใช้เพื่อบังคับอ่านไทย
    if cfg["model"] != "eleven_multilingual_v2":
        payload["language_code"] = LANGUAGE
    audio = _request(
        project,
        f"/text-to-speech/{cfg['voice_id']}?output_format=mp3_44100_128",
        method="POST",
        data=json.dumps(payload).encode(),
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(audio)
    return out


def list_voices(project: Path) -> list[dict]:
    payload = json.loads(_request(project, "/voices", timeout=60))
    return [
        {
            "voice_id": v.get("voice_id", ""),
            "name": v.get("name", ""),
            "category": v.get("category", ""),
        }
        for v in payload.get("voices", [])
    ]


# ---------------------------------------------------------------- เนื้อหา / เสียง


def probe_duration(path: Path) -> float:
    if not path.exists():
        return 0.0
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            capture_output=True, text=True, check=False,
        )
    except FileNotFoundError as exc:
        raise RuntimeError(
            "ไม่พบ ffprobe ใน PATH — ติดตั้ง ffmpeg หรือใช้ ffprobe ที่มากับ Remotion"
        ) from exc
    if result.returncode != 0:
        raise RuntimeError(f"ffprobe อ่าน {path.name} ไม่ได้: {result.stderr.strip()[:200]}")
    return float(result.stdout.strip() or 0.0)


def spoken_text(text: str) -> str:
    """ตัดขึ้นบรรทัดใหม่ให้เป็นประโยคเดียว (เสียงอ่านต่อเนื่อง ไม่หยุดกลางประโยค)"""
    return " ".join(line.strip() for line in (text or "").splitlines() if line.strip())


def scene_text(item: dict, formula: str) -> str:
    if formula == "WhatIfReel":
        # whatif.json ใช้ punch (ไทย) เป็นข้อความพากย์ — spoken ไว้ override ได้
        return spoken_text(item.get("spoken") or item.get("punch") or "")
    return spoken_text(item.get("text") or "")


def load_manifest(path: Path) -> dict:
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data.get("stories"), dict):
                return data
        except json.JSONDecodeError:
            pass
    return {"fps": 30, "stories": {}}


def pick_stories(stories: list[dict], content: dict, args) -> list[dict]:
    if args.all:
        return stories
    if args.only:
        wanted = set(args.only)
        picked = [s for s in stories if s.get("slug") in wanted]
        missing = wanted - {s.get("slug") for s in picked}
        if missing:
            raise RuntimeError(
                f"ไม่พบเรื่อง: {', '.join(sorted(missing))} — มี: "
                + ", ".join(s.get("slug", "?") for s in stories)
            )
        return picked
    default_slug = content.get("defaultSlug") or stories[0].get("slug")
    return [s for s in stories if s.get("slug") == default_slug]


# ---------------------------------------------------------------- main


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="พากย์เสียงไทยด้วย ElevenLabs สำหรับเทมเพลต explainer-reel-skill",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "ตัวอย่าง:\n"
            "  python scripts/synth-voice.py --dry-run\n"
            "  python scripts/synth-voice.py --only my-slug\n"
            "  python scripts/synth-voice.py --formula WhatIfReel --fresh\n"
        ),
    )
    ap.add_argument("-p", "--project", default=str(DEFAULT_PROJECT),
                    help="โฟลเดอร์โปรเจกต์ Remotion (ค่าเริ่มต้น = โฟลเดอร์แม่ของ scripts/)")
    ap.add_argument("--formula", default="WhatIfReel", choices=sorted(FORMULAS),
                    help="สูตรที่ต้องการพากย์ (มีสูตรเดียว: WhatIfReel)")
    ap.add_argument("--only", nargs="+", default=[], help="slug ที่ต้องการ")
    ap.add_argument("--all", action="store_true", help="ทำทุกเรื่องในไฟล์ content")
    ap.add_argument("--fresh", action="store_true", help="พากย์ใหม่ทับแคช")
    ap.add_argument("--dry-run", action="store_true", help="ไม่เรียก API และไม่เขียน manifest")
    ap.add_argument("--voices", action="store_true", help="ดู voice_id ในบัญชีแล้วจบ")
    ap.add_argument("--model", help=f"โมเดล TTS (ค่าเริ่มต้น {DEFAULT_MODEL} จาก env)")
    ap.add_argument("--voice", help="voice_id (ค่าเริ่มต้นจาก ELEVENLABS_VOICE_ID)")
    args = ap.parse_args(argv)

    project = Path(args.project).expanduser().resolve()
    spec = FORMULAS[args.formula]
    content_path = project / spec["content"]
    manifest_path = project / spec["manifest"]
    voice_root = project / "public" / "voice"

    try:
        if args.voices:
            for v in list_voices(project):
                print(f"  {v['voice_id']}  {v['name']}  ({v['category']})")
            return 0

        if not content_path.is_file():
            print(f"ไม่พบ {content_path} — ต้องมีโปรเจกต์ที่มีเทมเพลตติดตั้งแล้ว", file=sys.stderr)
            return 2

        content = json.loads(content_path.read_text(encoding="utf-8"))
        stories = content.get("stories") or []
        if not stories:
            print(f"ไม่มี stories ใน {content_path}", file=sys.stderr)
            return 2
        fps = int(content.get("fps") or 30)
        picked = pick_stories(stories, content, args)

        cfg = None
        if not args.dry_run:
            api_key(project)  # เช็ก key ก่อน เพื่อให้ error ชี้จุดที่ขาดจริง
            cfg = read_config(project)
            if args.voice:
                cfg["voice_id"] = args.voice
            if args.model:
                cfg["model"] = args.model
            print(f"สูตร: {spec['label']} · เสียง: {cfg['voice_id']} · โมเดล: {cfg['model']}")
    except RuntimeError as exc:
        print(f"ผิดพลาด: {exc}", file=sys.stderr)
        return 3

    manifest = load_manifest(manifest_path)
    manifest["fps"] = fps
    counts = {"tts": 0, "cache": 0, "planned": 0, "total": 0}
    chars = 0

    for story in picked:
        slug = story.get("slug") or "?"
        items = story.get(spec["items"]) or []
        entries = []

        for index, item in enumerate(items, start=1):
            text = scene_text(item, args.formula)
            mp3 = voice_root / slug / f"{index:02d}.mp3"
            status = "cache"

            if not text:
                print(f"  ! {slug} ช่วง {index}: ไม่มีข้อความ ข้าม")
                entries.append({"audio": f"voice/{slug}/{index:02d}.mp3", "dur": 0.0})
                continue

            if args.dry_run:
                status = "cache" if mp3.exists() else "planned"
            elif args.fresh or not mp3.exists():
                try:
                    assert cfg is not None
                    synthesize(project, text, mp3, cfg)
                except RuntimeError as exc:
                    print(f"  ! {slug} ช่วง {index}: {exc}", file=sys.stderr)
                    if mp3.exists():
                        mp3.unlink()
                    return 4
                status = "tts"
                chars += len(text)

            duration = probe_duration(mp3) if mp3.exists() else 0.0
            entries.append({"audio": f"voice/{slug}/{index:02d}.mp3", "dur": round(duration, 3)})

            counts["total"] += 1
            counts[status] += 1
            flag = {"tts": "ใหม่", "cache": "แคช", "planned": "จะทำ"}[status]
            note = f"{duration:5.2f}s"
            if duration:
                need = round(duration * fps) + TAIL_FRAMES
                note += f" → {need} เฟรม"
            print(f"  {slug} ช่วง {index:02d}  {flag:6s} {note:18s} {text[:44]}")

        manifest["stories"][slug] = entries

    if args.dry_run:
        print(f"\ndry-run: {counts['planned']} ต้องพากย์ใหม่ · {counts['cache']} มีแคชแล้ว "
              f"(ไม่เรียก API, ไม่เขียน {manifest_path.name})")
        return 0

    manifest["generated"] = dt.datetime.now().isoformat(timespec="seconds")
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nok {counts['total']} ช่วง ({counts['tts']} ใหม่ · {counts['cache']} แคช) → {manifest_path}")
    if chars:
        print(f"   ใช้ข้อความ {chars} ตัวอักษรจากโควตา ElevenLabs")
    if args.formula == "WhatIfReel":
        print("   ความยาวบีตจะยืดตามเสียงจริงอัตโนมัติ (WhatIfReel อ่าน whatif-voice.json)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
