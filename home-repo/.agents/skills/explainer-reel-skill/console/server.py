#!/usr/bin/env python3
"""สกิลคอนโซล — หน้าเว็บในเครื่องสำหรับสั่งงานสูตร B (WhatIfReel).

ใช้แค่ standard library ของ Python ไม่ต้องติดตั้งอะไรเพิ่ม

    python3 explainer-reel-skill/console/server.py --project /path/to/remotion-project
    # เปิด http://127.0.0.1:8901

ต้องระบุ --project (หรือ env SKILL_PROJECT) ทุกครั้ง — เซิร์ฟเวอร์จะไม่เดาโปรเจกต์เอง
เพื่อไม่ให้ไปหยิบโปรเจกต์ข้างเคียงโดยไม่ตั้งใจ

Endpoints
    GET  /api/state            เอกสารสกิล + เรื่องใน src/content/whatif.json + คลิปใน out/
    GET  /api/doc?path=...     อ่านเอกสาร (เฉพาะที่อยู่ในรายการ DOCS)
    POST /api/render           {"slug","name"} → เริ่มงานเรนเดอร์
    GET  /api/job?id=...       สถานะ + log + ไฟล์ผลลัพธ์
    POST /api/still            {"slug","frame"} → เรนเดอร์ภาพนิ่ง 1 เฟรม
    GET  /media/<file>         ไฟล์ภาพ/วิดีโอใน out/ (รองรับ Range)
    GET  /fonts/<file>         ฟอนต์ Noto Sans Thai สำหรับหน้าเว็บ

ทุกอย่าง bind 127.0.0.1 เท่านั้น — หน้าเว็บนี้ไม่ได้ออกแบบให้เปิดสู่วงนอก
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

HERE = Path(__file__).resolve().parent
PACK = HERE.parent

MAX_LOG_LINES = 600
SAFE_FILE = re.compile(r"^[A-Za-z0-9._-]+$")

# เติมค่าจริงตอนเริ่มโปรแกรม (configure)
PROJECT: Path | None = None
PROJECT_SOURCE = ""
CONTENT: Path | None = None
OUT: Path | None = None

# ---------------------------------------------------------------- เอกสารสกิล

DOCS = [
    {
        "path": "SKILL.md",
        "title": "สกิลหลัก",
        "sub": "pipeline 5 ขั้น + กติกาที่เจ็บมาแล้ว",
        "tag": "SKILL",
    },
    {
        "path": "references/01-decode-reel.md",
        "title": "1 · แกะคลิปอ้างอิง",
        "sub": "yt-dlp / ffprobe / contact sheet / ASR",
        "tag": "REF",
    },
    {
        "path": "references/02-style-spec.md",
        "title": "2 · สเปกดีไซน์",
        "sub": "พาเลตต์ พิกัด tracker ไม้กั้น ซับ",
        "tag": "REF",
    },
    {
        "path": "references/03-template-map.md",
        "title": "3 · โครงเทมเพลต",
        "sub": "ไฟล์ไหนทำอะไร + props + schema",
        "tag": "REF",
    },
    {
        "path": "references/04-verify.md",
        "title": "4 · ตรวจงาน",
        "sub": "tsc / render / ffprobe / เฟรมนิ่ง",
        "tag": "REF",
    },
    {
        "path": "references/05-theme.md",
        "title": "5 · ธีม",
        "sub": "คอนทราสต์ที่วัดจริง + วิธีรีแบรนด์",
        "tag": "REF",
    },
    {
        "path": "references/06-motion.md",
        "title": "6 · ขยับรูป/ไอคอน",
        "sub": "spring / interpolate / 10 แพตเทิร์น",
        "tag": "REF",
    },
    {
        "path": "references/07-what-if-longform.md",
        "title": "7 · What-if ยาว",
        "sub": "สูตร B: navy + ซับสองภาษา + บีต 13",
        "tag": "REF",
    },
    {
        "path": "references/08-voice.md",
        "title": "8 · เสียงพากย์",
        "sub": "ElevenLabs: key, voice, manifest, ค่าใช้จ่าย",
        "tag": "REF",
    },
    {
        "path": "references/09-handdrawn-demo.md",
        "title": "9 · ดรอว์มืออธิบายแอป",
        "sub": "สูตร C: paper + ink + แถบเหลือง + บีต 16",
        "tag": "REF",
    },
    {
        "path": "assets/theme-whatif.tokens.json",
        "title": "ธีม B · tokens",
        "sub": "สี/พิกัดของสูตร what-if แบบ JSON",
        "tag": "THEME",
    },
    {
        "path": "assets/theme-whatif.css",
        "title": "ธีม B · CSS",
        "sub": "custom properties + คลาสพร้อมใช้",
        "tag": "THEME",
    },
    {
        "path": "assets/theme-handdrawn.tokens.json",
        "title": "ธีม C · tokens",
        "sub": "สี/แถบพาดหัว/เส้น/texture ของสูตรดรอว์มือ",
        "tag": "THEME",
    },
    {
        "path": "assets/theme-handdrawn.css",
        "title": "ธีม C · CSS",
        "sub": "custom properties + คลาส .hd-*",
        "tag": "THEME",
    },
    {
        "path": "assets/theme.css",
        "title": "ธีม · CSS",
        "sub": "custom properties สำหรับงาน HTML",
        "tag": "THEME",
    },
    {
        "path": "assets/theme.tokens.json",
        "title": "ธีม · tokens",
        "sub": "สี/ฟอนต์/ขนาด/พิกัด แบบ JSON",
        "tag": "THEME",
    },
]

# ---------------------------------------------------------------- สูตร/คอมโพ

# แต่ละสูตร = 1 composition + 1 ไฟล์เนื้อหา (schema ต่างกัน)
FORMULAS = [
    {
        "id": "WhatIfReel",
        "label": "สูตร B · What-if ยาว",
        "sub": "60–90 วิ · ซับสองภาษา · ตัดแข็ง",
        "content": "src/content/whatif.json",
        "unit": "บีต",
    },
]
DEFAULT_FORMULA = FORMULAS[0]["id"]
FORMULA_IDS = {item["id"] for item in FORMULAS}


# ---------------------------------------------------------------- สถานะงาน

JOBS: dict[str, dict] = {}
JOBS_LOCK = threading.Lock()


def npx_bin() -> str:
    for name in ("npx.cmd", "npx"):
        found = shutil.which(name)
        if found:
            return found
    return "npx"


def looks_like_project(path: Path) -> bool:
    """โปรเจกต์ Remotion ขั้นต่ำ = package.json + src/ และพูดถึง remotion."""
    pkg = path / "package.json"
    if not (path / "src").is_dir() or not pkg.is_file():
        return False
    try:
        text = pkg.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return "remotion" in text


def formula(composition: str | None = None) -> dict:
    """คืนสเปกของสูตร — ไม่รู้จักชื่อ = error ชัด ๆ (ไม่เดา)"""
    wanted = composition or DEFAULT_FORMULA
    for item in FORMULAS:
        if item["id"] == wanted:
            return item
    raise ValueError(f"ไม่รู้จักสูตร '{wanted}' (มี: {', '.join(sorted(FORMULA_IDS))})")


def content_path(composition: str | None = None) -> Path | None:
    if PROJECT is None:
        return None
    return PROJECT / formula(composition)["content"]


def configure(project: Path | None) -> None:
    global PROJECT, CONTENT, OUT
    PROJECT = project
    CONTENT = content_path(DEFAULT_FORMULA)
    OUT = project / "out" if project else None


def find_project(explicit: str | None) -> tuple[Path | None, str, str | None]:
    """คืน (project, แหล่งที่มา, ข้อความ error).

    ไม่เดาโปรเจกต์จากตำแหน่งของแพ็ค/cwd อีกแล้ว — ต้องระบุ --project หรือ SKILL_PROJECT
    เพื่อไม่ให้คอนโซลไปชี้โปรเจกต์อื่น (เช่น โปรเจกต์ข้างเคียง) โดยอัตโนมัติ
    """
    tried: list[Path] = []

    def pick(raw: str, source: str) -> Path | None:
        cand = Path(raw).expanduser()
        if not cand.is_absolute():
            cand = (Path.cwd() / cand).resolve()
        if cand in tried:
            return None
        tried.append(cand)
        return cand if looks_like_project(cand) else None

    if explicit:
        found = pick(explicit, "--project")
        if found:
            return found, "--project", None
        return None, "", (
            f"ไม่พบโปรเจกต์ Remotion ที่ {Path(explicit).expanduser().resolve()}\n"
            "ต้องเป็นโฟลเดอร์ที่มี package.json + src/ และใช้ remotion"
        )

    env = os.environ.get("SKILL_PROJECT")
    if env:
        found = pick(env, "SKILL_PROJECT")
        if found:
            return found, "SKILL_PROJECT", None

    return None, "", (
        "ยังไม่ได้ระบุโปรเจกต์ Remotion\n"
        "เปิดด้วย --project /path/to/remotion-project "
        "(หรือตั้ง env SKILL_PROJECT) — โฟลเดอร์นั้นต้องมี package.json + src/"
    )


def project_error() -> str:
    return (
        "ยังไม่ได้เชื่อมโปรเจกต์ Remotion — เปิดเซิร์ฟเวอร์ด้วย "
        "--project /path/to/remotion-project"
    )


def load_content(composition: str | None = None) -> dict:
    path = content_path(composition)
    if path is None or not path.is_file():
        return {"fps": 30, "stories": []}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[state] อ่าน {path} ไม่ได้: {exc}")
        return {"fps": 30, "stories": []}


def story_list(composition: str | None = None) -> list[dict]:
    """อ่านรายการเรื่องของสูตรนั้น — รองรับทั้ง schema ฉาก (A) และบีต (B)"""
    data = load_content(composition)
    fps = int(data.get("fps") or 30)
    spec = formula(composition)
    items = []
    for story in data.get("stories", []):
        scenes = story.get("scenes") or []
        beats = story.get("beats") or []
        frames = sum(
            int(scene.get("frames") or round(float(scene.get("dur") or 0) * fps))
            for scene in scenes
        ) or sum(int(beat.get("frames") or 0) for beat in beats)
        title = story.get("title") or (
            scenes[0].get("text", "").split("\n")[0] if scenes else ""
        ) or (str(beats[0].get("punch") or "") if beats else "")
        items.append(
            {
                "slug": story.get("slug"),
                "title": title,
                "count": len(scenes) or len(beats),
                "unit": spec["unit"],
                "frames": frames,
                "seconds": round(frames / fps, 1) if fps else 0,
                "verified": data.get("verified"),
            }
        )
    return items


def story_frames(slug: str, composition: str | None = None) -> int:
    for item in story_list(composition):
        if item["slug"] == slug:
            return item["frames"]
    return 0


def clip_list(limit: int = 40) -> list[dict]:
    if OUT is None or not OUT.is_dir():
        return []
    files = sorted(OUT.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)[:limit]
    return [
        {
            "name": p.name,
            "url": f"/media/{p.name}",
            "size_mb": round(p.stat().st_size / 1024 / 1024, 2),
            "built_at": time.strftime("%Y-%m-%d %H:%M", time.localtime(p.stat().st_mtime)),
        }
        for p in files
    ]


def safe_out_name(name: str, slug: str, prefix: str = "explainer") -> str:
    base = re.sub(r"[^A-Za-z0-9._-]+", "-", (name or "").strip()).strip("-.")
    if not base:
        base = f"{prefix}-{slug}-{time.strftime('%H%M%S')}"
    if not base.lower().endswith(".mp4"):
        base += ".mp4"
    return base


def _append_log(job: dict, raw: str) -> None:
    line = raw.rstrip()
    if not line:
        return
    job["log"].append(line)
    if len(job["log"]) > MAX_LOG_LINES:
        del job["log"][: len(job["log"]) - MAX_LOG_LINES]
    match = re.search(r"(\d+)\s*/\s*(\d+)", line)
    if match:
        done, total = int(match.group(1)), int(match.group(2))
        if total > 0 and done <= total:
            job["frame"] = done
            job["total"] = total


def _run_job(job: dict, cmd: list[str]) -> None:
    assert PROJECT is not None and OUT is not None
    try:
        proc = subprocess.Popen(
            cmd,
            cwd=str(PROJECT),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
    except OSError as exc:
        job["status"] = "failed"
        job["error"] = f"เรียกคำสั่งไม่ได้: {exc}"
        return

    buffer = ""
    assert proc.stdout is not None
    while True:
        chunk = proc.stdout.read(2048)
        if not chunk:
            break
        buffer += chunk
        # Remotion เขียนแถบความคืบหน้าด้วย \r จึงต้องตัดทั้ง \r และ \n
        parts = re.split(r"[\r\n]+", buffer)
        buffer = parts.pop()
        for line in parts:
            _append_log(job, line)
    if buffer.strip():
        _append_log(job, buffer)

    code = proc.wait()
    job["finished"] = time.time()
    if code == 0 and (OUT / job["file"]).is_file():
        job["status"] = "done"
        job["progress"] = 1.0
        job["frame"] = job["total"]
        job["url"] = f"/media/{job['file']}"
    else:
        job["status"] = "failed"
        tail = " | ".join(job["log"][-4:]) or "ไม่มีข้อความจาก remotion"
        job["error"] = f"remotion ออกด้วยโค้ด {code} — {tail}"


def start_render(
    composition: str,
    slug: str,
    name: str,
    frames: int = 0,
) -> dict:
    spec = formula(composition)  # ชื่อสูตรผิด = บอกก่อน ดีกว่าไปโทษว่าไม่มีโปรเจกต์
    if PROJECT is None or OUT is None:
        raise ValueError(project_error())
    path = content_path(composition)
    if path is None or not path.is_file():
        raise ValueError(f"ไม่พบเนื้อหา {path} — ใส่เรื่องลง {spec['content']} ก่อน")
    known = {item["slug"] for item in story_list(composition)}
    if slug not in known:
        raise ValueError(f"ไม่รู้จักเรื่อง '{slug}' ในสูตร {spec['label']}")
    full_frames = story_frames(slug, composition) or 1
    partial = 0 < frames < full_frames
    total = frames if partial else full_frames
    job_id = uuid.uuid4().hex[:8]
    OUT.mkdir(parents=True, exist_ok=True)
    job = {
        "id": job_id,
        "kind": "render",
        "composition": spec["id"],
        "formula": spec["label"],
        "slug": slug,
        "partial": partial,
        "file": safe_out_name(name, slug, "whatif"),
        "status": "running",
        "progress": 0.0,
        "frame": 0,
        "total": total,
        "started": time.time(),
        "log": [],
        "error": None,
        "url": None,
    }
    props = {"storySlug": slug}
    cmd = [
        npx_bin(),
        "remotion",
        "render",
        spec["id"],
        f"out/{job['file']}",
        f"--props={json.dumps(props, ensure_ascii=False)}",
        "--log=info",
        "--overwrite",
    ]
    if partial:
        cmd.append(f"--frames=0-{frames - 1}")
    job["command"] = " ".join(cmd)
    with JOBS_LOCK:
        JOBS[job_id] = job
    threading.Thread(target=_run_job, args=(job, cmd), daemon=True).start()
    return {"id": job_id, "file": job["file"], "total": total}


def make_still(composition: str, slug: str, frame: int) -> dict:
    spec = formula(composition)
    if PROJECT is None or OUT is None:
        raise ValueError(project_error())
    path = content_path(composition)
    if path is None or not path.is_file():
        raise ValueError(f"ไม่พบเนื้อหา {path} — ใส่เรื่องลง {spec['content']} ก่อน")
    known = {item["slug"] for item in story_list(composition)}
    if slug not in known:
        raise ValueError(f"ไม่รู้จักเรื่อง '{slug}' ในสูตร {spec['label']}")
    frames = story_frames(slug, composition) or 1
    frame = max(0, min(int(frame), frames - 1))
    name = f"still-{slug}-{frame}.jpg"
    OUT.mkdir(parents=True, exist_ok=True)
    cmd = [
        npx_bin(),
        "remotion",
        "still",
        spec["id"],
        f"out/{name}",
        f"--frame={frame}",
        f"--props={json.dumps({'storySlug': slug}, ensure_ascii=False)}",
        "--log=error",
        "--overwrite",
    ]
    proc = subprocess.run(
        cmd,
        cwd=str(PROJECT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=300,
    )
    if proc.returncode != 0 or not (OUT / name).is_file():
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-4:]
        raise ValueError("เรนเดอร์ภาพนิ่งไม่สำเร็จ: " + (" | ".join(tail) or f"โค้ด {proc.returncode}"))
    return {
        "name": name,
        "url": f"/media/{name}",
        "frame": frame,
        "composition": spec["id"],
        "slug": slug,
    }


def font_candidates() -> list[Path]:
    dirs = []
    if PROJECT is not None:
        dirs.append(PROJECT / "public" / "fonts")
    dirs.append(PACK / "assets" / "fonts")
    return dirs


# ---------------------------------------------------------------- HTTP


class Handler(BaseHTTPRequestHandler):
    server_version = "SkillConsole/1.1"
    protocol_version = "HTTP/1.1"

    def _send(self, status: int, body: bytes, ctype: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: dict) -> None:
        self._send(status, json.dumps(payload, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError as exc:
            raise ValueError(f"JSON ไม่ถูกต้อง: {exc}") from exc

    # ---------- ไฟล์ ----------
    def _serve_file_range(self, path: Path) -> None:
        size = path.stat().st_size
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        start, end, status = 0, size - 1, 200
        header = self.headers.get("Range") or ""
        if header.startswith("bytes="):
            first = header[6:].split(",")[0]
            a, _, b = first.partition("-")
            try:
                if a:
                    start = int(a)
                if b:
                    end = int(b)
            except ValueError:
                self._json(416, {"error": "Range ไม่ถูกต้อง"})
                return
            start = max(0, min(start, size - 1))
            end = max(start, min(end, size - 1))
            status = 206

        length = end - start + 1
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(length))
        self.send_header("Accept-Ranges", "bytes")
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        with path.open("rb") as fh:
            fh.seek(start)
            remaining = length
            while remaining > 0:
                chunk = fh.read(min(65536, remaining))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)

    def _serve_media(self, name: str) -> None:
        if not SAFE_FILE.match(name):
            self._json(400, {"error": "ชื่อไฟล์ไม่ถูกต้อง"})
            return
        if OUT is None:
            self._json(404, {"error": "ยังไม่ได้เชื่อมโปรเจกต์"})
            return
        path = (OUT / name).resolve()
        if path.parent != OUT.resolve() or not path.is_file():
            self._json(404, {"error": "ไม่พบไฟล์"})
            return
        self._serve_file_range(path)

    # ---------- routes ----------
    def do_GET(self) -> None:  # noqa: N802
        url = urlparse(self.path)
        route = url.path

        if route in ("/", "/index.html"):
            self._send(200, (HERE / "static" / "index.html").read_bytes(), "text/html; charset=utf-8")
            return
        if route in ("/style.css", "/app.js"):
            name = route.lstrip("/")
            ctype = "text/css; charset=utf-8" if name.endswith(".css") else "text/javascript; charset=utf-8"
            self._send(200, (HERE / "static" / name).read_bytes(), ctype)
            return

        if route.startswith("/fonts/"):
            name = unquote(route[len("/fonts/"):])
            if not SAFE_FILE.match(name):
                self._json(400, {"error": "ชื่อไฟล์ไม่ถูกต้อง"})
                return
            for folder in font_candidates():
                path = folder / name
                if path.is_file():
                    self._send(200, path.read_bytes(), "font/ttf")
                    return
            self._json(404, {"error": "ไม่พบฟอนต์"})
            return

        if route.startswith("/media/"):
            self._serve_media(unquote(route[len("/media/"):]))
            return

        if route == "/api/health":
            self._json(
                200,
                {
                    "ok": True,
                    "npx": shutil.which("npx.cmd") or shutil.which("npx"),
                    "project": str(PROJECT) if PROJECT else None,
                },
            )
            return

        if route == "/api/state":
            out_label = f"{PROJECT.name}/out" if PROJECT else "out/"
            compositions = [
                {**spec, "stories": story_list(spec["id"])} for spec in FORMULAS
            ]
            primary = next(
                (c["stories"] for c in compositions if c["id"] == DEFAULT_FORMULA),
                [],
            )
            self._json(
                200,
                {
                    "docs": DOCS,
                    "compositions": compositions,
                    "defaultComposition": DEFAULT_FORMULA,
                    "stories": primary,
                    "clips": clip_list(),
                    "pack": PACK.name,
                    "project": str(PROJECT) if PROJECT else None,
                    "projectSource": PROJECT_SOURCE,
                    "projectError": None if PROJECT else project_error(),
                    "content": str(content_path(DEFAULT_FORMULA) or ""),
                    "outLabel": out_label,
                    "npx": shutil.which("npx.cmd") or shutil.which("npx"),
                },
            )
            return

        if route == "/api/doc":
            wanted = (parse_qs(url.query).get("path") or [""])[0]
            if wanted not in {doc["path"] for doc in DOCS}:
                self._json(404, {"error": "ไม่พบเอกสารนี้ในรายการ"})
                return
            path = (PACK / wanted).resolve()
            if not str(path).startswith(str(PACK.resolve())) or not path.is_file():
                self._json(404, {"error": "ไม่พบไฟล์"})
                return
            meta = next(doc for doc in DOCS if doc["path"] == wanted)
            self._json(
                200,
                {
                    **meta,
                    "text": path.read_text(encoding="utf-8"),
                    "lang": "markdown" if wanted.endswith(".md") else path.suffix.lstrip("."),
                    "bytes": path.stat().st_size,
                },
            )
            return

        if route == "/api/job":
            job_id = (parse_qs(url.query).get("id") or [""])[0]
            job = JOBS.get(job_id)
            if not job:
                self._json(404, {"error": "ไม่พบงานนี้"})
                return
            payload = {k: v for k, v in job.items() if k != "log"}
            payload["log"] = job["log"][-200:]
            payload["elapsed"] = round((job.get("finished") or time.time()) - job["started"], 1)
            self._json(200, payload)
            return

        self._json(404, {"error": "ไม่พบ endpoint", "path": route})

    def do_POST(self) -> None:  # noqa: N802
        route = urlparse(self.path).path
        try:
            payload = self._read_json()
            if route == "/api/render":
                result = start_render(
                    str(payload.get("composition") or DEFAULT_FORMULA),
                    str(payload.get("slug") or ""),
                    str(payload.get("name") or ""),
                    int(payload.get("frames") or 0),
                )
                self._json(200, {"ok": True, **result})
                return
            if route == "/api/still":
                result = make_still(
                    str(payload.get("composition") or DEFAULT_FORMULA),
                    str(payload.get("slug") or ""),
                    int(payload.get("frame") or 0),
                )
                self._json(200, {"ok": True, **result})
                return
            self._json(404, {"error": "ไม่พบ endpoint", "path": route})
        except (ValueError, TypeError) as exc:
            self._json(400, {"error": str(exc)})
        except subprocess.TimeoutExpired:
            self._json(504, {"error": "เรนเดอร์ภาพนิ่งนานเกิน 5 นาที"})
        except Exception as exc:  # noqa: BLE001
            self._json(500, {"error": f"{type(exc).__name__}: {exc}"})

    def log_message(self, fmt: str, *args) -> None:
        print("[console] %s - %s" % (self.address_string(), fmt % args))


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="server.py",
        description="สกิลคอนโซล — หน้าเว็บสั่งงาน WhatIfReel (Python standard library)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "ตัวอย่าง:\n"
            "  python3 explainer-reel-skill/console/server.py --project /path/to/remotion-project\n"
            "  python3 explainer-reel-skill/console/server.py --project /path/to/remotion-project --open\n"
        ),
    )
    parser.add_argument("-p", "--project", help="โฟลเดอร์โปรเจกต์ Remotion (มี package.json + src/)")
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.environ.get("SKILL_CONSOLE_PORT", "8901")),
        help="พอร์ต (ค่าเริ่มต้น 8901 หรือ env SKILL_CONSOLE_PORT)",
    )
    parser.add_argument(
        "--host",
        default=os.environ.get("SKILL_CONSOLE_HOST", "127.0.0.1"),
        help="ที่อยู่ที่ bind (ค่าเริ่มต้น 127.0.0.1)",
    )
    parser.add_argument("--open", action="store_true", help="เปิดเบราว์เซอร์ให้อัตโนมัติ")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    global PROJECT_SOURCE
    args = parse_args(sys.argv[1:] if argv is None else argv)

    project, source, error = find_project(args.project)
    if error:
        # ไม่มีโปรเจกต์ก็ยังเปิดได้ — อ่านเอกสารได้ แต่ปุ่มเรนเดอร์ถูกปิดไว้
        print(error, file=sys.stderr)
        print("เปิดหน้าเว็บแบบอ่านเอกสารอย่างเดียว (ยังเรนเดอร์ไม่ได้)", file=sys.stderr)
    PROJECT_SOURCE = source
    configure(project)

    if OUT is not None:
        OUT.mkdir(parents=True, exist_ok=True)

    url = f"http://{args.host}:{args.port}"
    try:
        server = ThreadingHTTPServer((args.host, args.port), Handler)
    except OSError as exc:
        print(f"เปิดพอร์ต {args.port} ไม่ได้: {exc}\nลองใช้ --port อื่น", file=sys.stderr)
        return 1
    server.daemon_threads = True

    print(f"สกิลคอนโซล: {url}")
    print(f"  แพ็คสกิล: {PACK}")
    if PROJECT is None:
        print("  โปรเจกต์: — ยังไม่เชื่อม (อ่านเอกสารได้ แต่ปุ่มเรนเดอร์ปิด)")
    else:
        print(f"  โปรเจกต์: {PROJECT}  ({source})")
        for spec in FORMULAS:
            slugs = ", ".join(item["slug"] for item in story_list(spec["id"])) or "— ยังไม่มี —"
            print(f"  {spec['id']}: {slugs}")
    print(f"  npx: {npx_bin()}")
    if args.open:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nปิดเซิร์ฟเวอร์")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
