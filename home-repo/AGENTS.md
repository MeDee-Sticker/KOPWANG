# Home Repo — `~/work`

โฟลเดอร์นี้คือ **Home Repo** ของทีม: index ของทุก repo + skills และมาตรฐานที่ใช้ร่วมกัน
เริ่ม session ที่นี่ หรือเปิดใน repo ลูกก็ได้ เพราะ index อยู่ใน parent folder

## วิธีใช้

- path ทุกอันอ้างอิงจาก `~/work` — repo ลูกอยู่ใต้โฟลเดอร์นี้ เว้นแต่บรรทัดนั้นระบุ path อื่น
- ชื่อในเครื่องหมายคำพูด ("หลัก", "AI content") คือชื่อเล่นที่ทีมใช้ — พูดถึงชื่อนี้ให้หมายถึง repo นั้น
- repo ที่ยังไม่มี remote เขียนว่า `clone จาก (ยังไม่ระบุ)` — `clone-repos.sh --init` จะสร้างโฟลเดอร์ + `git init` ให้
- ถ้ามีโฟลเดอร์ต้นทางในเครื่อง (ไม่ใช่ remote) ให้เก็บเป็น annotation `— local \`<path>\`` ต่อท้าย ไม่ต้องใส่ใน `clone จาก` — script จะได้ไม่พยายาม clone จาก path ที่เครื่องอื่นไม่มี
- เติม remote กลับเข้า index: `bash sync-remotes.sh` อ่าน `git remote get-url origin` ของทุก repo ใต้ `~/work` แล้วเขียนทับ `(ยังไม่ระบุ)` ให้เอง (มี `--dry-run` / `--check` / `--check --strict` = gate ว่าโฟลเดอร์ repo ครบทุกตัว)
- repo ที่โค้ดอยู่บน branch อื่น (ไม่ใช้ default): เติม `— branch \`ชื่อ\`` ต่อท้าย `clone จาก` แล้ว `clone-repos.sh` จะสั่ง `git clone --branch <ชื่อ>` ให้เอง — `AutoPage` ใช้ท่าเรื่องนี้เพราะ `main` ว่าง (โค้ดอยู่บน `freebuff/5c8bff…`)
- ตั้งเครื่องใหม่: `bash clone-repos.sh --init` (ไม่ใส่ `--init` = clone เฉพาะที่มี remote) ตามด้วย `bash setup.sh`
- ถ้า agent ไม่เห็น index ตอนเปิดใน repo ลูก ให้สั่ง `Read ../AGENTS.md`

## กติกากลาง (ใช้ทุก repo)

1. **ห้าม commit หรือ push เอง** — เตรียมการเปลี่ยนแปลงให้เสร็จแล้วถามก่อนทุกครั้ง
2. **งานที่แตะมากกว่า 1 repo** — ตรวจ `git status` ให้ clean และ `git pull` ล่าสุดก่อนเริ่ม รายงานถ้ามีอะไรค้าง
3. **ก่อนแก้ repo ไหน อ่าน `AGENTS.md` ของ repo นั้นก่อน** — กติกาเฉพาะ repo (build/test command, สิ่งที่ห้ามแตะ) อยู่ที่นั่น
4. **เลือกจุดเริ่ม session** — งานใน repo เดียว: เปิดใน repo นั้น / งานข้าม repo หรือวางแผนภาพรวม: เปิดที่ `~/work`
5. **จบงานทุกครั้ง รัน `bash clean-check.sh` ใน repo ที่เพิ่งแก้ แล้วสรุปไฟล์ค้างให้เห็น** — script รายงานอย่างเดียว ไม่ลบอะไร (Claude Code มี Stop hook เรียกให้เอง แต่ Freebuff/Codex ไม่มี จึงต้องทำตามกติกานี้เอง)

## Repos

เพิ่ม repo ใหม่: เพิ่มบรรทัด `- <path> — "<ชื่อเล่น>" — คำอธิบาย — clone จาก <remote>` (path นับจาก `~/work`) แล้ว `clone-repos.sh` จะเก็บให้เอง ไม่ต้องแก้ script — ถ้าโค้ดอยู่บน branch อื่น เติม `— branch \`<ชื่อ>\`` ต่อท้าย remote ด้วย

### KOPWANG — content automation (path: `AutoPage`)
- `AutoPage` — "หลัก" — repo หลักของโปรเจกต์ KOPWANG — clone จาก `https://github.com/MeDee-Sticker/KOPWANG.git` — branch `freebuff/5c8bff7178dc2e3fbd3f443b` — อ่าน `AGENTS.md` ของมันก่อนแก้
- `AutoPage/LiveTiktok-shopee` — "AI content" — คอนเทนต์ TikTok/Shopee — clone จาก (ยังไม่ระบุ) — local `D:\Live Tiktok, Shopee`
- `AutoPage/Short Video` — "Short Video" — สายงานวิดีโอสั้น — clone จาก (ยังไม่ระบุ)

### Auto Video
- `AutoPage/ai-content-studio` — "AI Studio" — สร้างวิดีโอ — clone จาก (ยังไม่ระบุ) — local `F:\Page Auto\video\page-review\out`

### Poker
- `Poker` — "Poker" — PokerAnalysis วิเคราะห์การเล่น — clone จาก (ยังไม่ระบุ)
- `Poker/monitor` — "มอนิเตอร์" — ระบบมอนิเตอร์เกม/โต๊ะ — clone จาก (ยังไม่ระบุ)

### Research — FreeBuff.ResurchGithub
- `Research/auto-trading` — "Auto Trading" — ระบบเทรดอัตโนมัติจาก GitHub — clone จาก `https://github.com/MeDee-Sticker/trending-content-pipeline`
- `Research/clone-chatgpt` — "Clone ChatGPT" — โคลน UI/ระบบแชท — clone จาก (ยังไม่ระบุ)
- `Research/monthly-schedule` — "จัดตาราง" — จัดตารางรายเดือน — clone จาก (ยังไม่ระบุ)
- `Research/content-20` — "20 คอนเทนท์" — ทำคอนเทนต์ชุด 20 ชิ้น — clone จาก (ยังไม่ระบุ)
- `Research/ai-content-search` — "ค้นคอนเทนท์" — ระบบค้นหาคอนเทนท์ AI — clone จาก `https://github.com/MeDee-Sticker/FreeBuffResurchGithub`

### Skill — สคริปต์/skill ที่ทีมติดตั้ง
- `Skill/platform-scripts` — "สคริปต์ทุกแพลตฟอร์ม" — สคริปต์ใช้ได้ทุกแพลตฟอร์ม — clone จาก (ยังไม่ระบุ)
- `Skill/rea` — "REA" — reverse-engineer-anything — clone จาก (ยังไม่ระบุ)
- `Skill/clip-engine` — "clip engine" — ติดตั้ง/ปรับ skill clip engine — clone จาก (ยังไม่ระบุ)
- `Skill/face-link` — "เรียนรู้จากลิงก์" — เรียนรู้และทำตามลิงก์ Facebook — clone จาก (ยังไม่ระบุ)

### Job
- `Job/ตรวจ` — "งานประจำ" — งาน routine ของทีม — clone จาก (ยังไม่ระบุ)

### Prompt-Tiktok
- `PromptTiktok/clip-basic` — "Clip แบบเดิม" — เทมเพลต prompt สายคลิปแบบเดิม — clone จาก (ยังไม่ระบุ)
- `PromptTiktok/prompt-consistency` — "ความสม่ำเสมอ prompt" — ความสม่ำเสมอการเขียน prompt — clone จาก (ยังไม่ระบุ)
- `PromptTiktok/ai-agent-guide` — "คู่มือ AI Agent" — คู่มือการทำงานของ AI Agent — clone จาก (ยังไม่ระบุ)

### คลิป
- `Clip/voiceover-subthai` — "พากย์+ซับไทย" — ใส่เสียงพากย์พร้อมซับไทย — clone จาก (ยังไม่ระบุ)

### Live Tiktok / Shopee
- `Live/n8n-auto-video` — "N8N Auto Video" — ระบบ auto video ด้วย n8n — clone จาก (ยังไม่ระบุ)
- `Live/google-page` — "หน้า Google" — เปิดหน้านิเวน Google — clone จาก (ยังไม่ระบุ)

### Auto FB Page
- `FBAuto/clip-series` — "คลิปชุด" — คลิป (ชื่อในแชท: คลิปวีรหวัสล็อค) — clone จาก (ยังไม่ระบุ)
- `FBAuto/auto-post` — "Auto Post" — Auto Post System — clone จาก (ยังไม่ระบุ)

### Content Serch
- `ContentSearch/prompt-100` — "100 Prompt" — ชุด 100 prompt — clone จาก (ยังไม่ระบุ)
- `ContentSearch/generate-cut` — "สร้าง+ตัด" — ระบบสร้างพร้อมตัดต่อ — clone จาก (ยังไม่ระบุ)
- `ContentSearch/affi-shopee` — "Affi Shopee" — ระบบ affiliate Shopee — clone จาก (ยังไม่ระบุ)
- `ContentSearch/prompt-599-fb` — "599 Prompt FB" — ชุด 599 prompt สำหรับ FB — clone จาก (ยังไม่ระบุ)

### prePack
- `PrePack/web-app` — "Web App PrePack" — แพ็กเว็บแอป — clone จาก `https://github.com/MeDee-Sticker/PrePack`

## Shared material

- `.agents/skills/` — skills ที่ทุก repo ใช้ (1 โฟลเดอร์ = 1 skill ที่มี `SKILL.md`) เพิ่มที่นี่ ไม่ใช่ใน repo ลูก
- `.agents/skills/explainer-reel-skill/` — "Explainer Reel" — สูตรวิดีโอแนวตั้ง 1080×1920 ด้วย Remotion 2 สูตร (`ExplainerReel` กระดาษครีม 18–20 วิ / `WhatIfReel` what-if 60–90 วิ) — มีแล้ว: `SKILL.md`, `README.md`, `install.sh`, ฟอนต์กับไลเซนส์ (`template/public/fonts/` และ `assets/fonts/`: `NotoSansThai-var.ttf`, `OFL-NotoSansThai.txt`) — **ยังขาด** `references/` (01–08), `template/src/` (โค้ด + `content/`), `assets/` (theme), `scripts/` (`synth-voice.py`), `console/` — ใช้จริงไม่ได้จนกว่าจะครบ (รอไฟล์จากเจ้าของแพ็ค)
- `templates/` — เทมเพลต AGENTS.md ของ repo ลูก (`repo-AGENTS.md`): ก๊อปไปวางที่ root ของ repo นั้นแล้วเติม <...>
- `wiki/` — มาตรฐานโค้ด, glossary, decision record
- `wiki/installing-skills.md` — วิธีติดตั้ง skill ให้ใช้ได้ทุก repo (symlink ไป `~/.claude/skills` + `~/.agents/skills`)
- `remote-checklist.md` — คำสั่ง `git remote add origin` ทีละ repo สำหรับตัวที่ยังไม่มี remote
