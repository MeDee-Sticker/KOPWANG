# Explainer Reel Skill Pack

แพ็คสูตรวิดีโอแนวตั้ง 1080×1920 **2 สูตร** ที่แกะจาก FB Reel ต้นฉบับแล้วสร้างใหม่เป็นเทมเพลต Remotion:

| สูตร | หน้าตา | ความยาว | คอมโพ |
|---|---|---|---|
| **A · กระดาษครีม** | พาดหัว 2 ชั้น, mockup, ถนน+ไม้กั้น 3 อัน, tracker 3 ช่อง, ซับขอบดำ | 18–20 วิ | `ExplainerReel` |
| **B · What-if ยาว** | navy + diorama, กริดนับหน่วย/เกจ/ตาราง, พาดหัวไทย + ซับอังกฤษ, ตัดแข็ง | 60–90 วิ | `WhatIfReel` |

ประกอบด้วย สกิล (วิธีทำ), สเปกดีไซน์, โค้ดเทมเพลต และฟอนต์ครบชุด

## ในแพ็คมีอะไร
```
SKILL.md                     สกิลหลัก: pipeline 5 ขั้น + กติกา + ข้อจำกัด
references/01-decode-reel.md วิธีแกะคลิปอ้างอิง (yt-dlp, ffprobe, contact sheet, ASR)
references/02-style-spec.md  สเปกดีไซน์ที่แกะได้ (พาเลตต์/พิกัด/tracker/ไม้กั้น/ซับ)
references/03-template-map.md โครงไฟล์ + props + schema ของ content
references/04-verify.md      ขั้นตอนตรวจงาน + กับดักที่เคยเจอ
references/05-theme.md       ธีม: หลักคิดสี/ฟอนต์, คอนทราสต์ที่วัดจริง, วิธีรีแบรนด์
references/06-motion.md      ขยับรูปภาพ/ไอคอนด้วยโค้ด: spring/interpolate, 10 แพตเทิร์น, helper พร้อมใช้
references/07-what-if-longform.md  สูตร B: สเปก/บีต 13/ฉากสำเร็จ 6 แบบ/กับดักของ what-if ยาว 84 วิ
template/                    โค้ดที่ใช้ได้จริง (src + content ตัวอย่าง + ฟอนต์)
assets/fonts/                Noto Sans Thai (variable, OFL) + ไฟล์ไลเซนส์
assets/theme.tokens.json     ธีมสูตร A แบบ token (สี/ฟอนต์/ขนาด/พิกัด) — ใช้กับเครื่องมืออื่นได้
assets/theme.css             ธีมสูตร A แบบ CSS custom properties — ใช้กับงาน HTML
assets/theme-whatif.tokens.json  ธีมสูตร B แบบ token
assets/theme-whatif.css      ธีมสูตร B แบบ CSS custom properties
install.sh                   คัดลอกลงโปรเจกต์ Remotion ปลายทาง
console/                     สกิลคอนโซล: หน้าเว็บสั่งงาน/อ่านเอกสาร/ดูคลิป (Python stdlib)
```

## เปิดคอนโซล — บรรทัดเดียว
หน้าเว็บในเครื่องสำหรับอ่านเอกสารสกิล สั่งเรนเดอร์ ดู log และเล่นคลิปที่เรนเดอร์แล้ว
ใช้แค่ Python (ไม่ต้องติดตั้งอะไรเพิ่ม):
```bash
# macOS / Linux — ชี้ไปที่โปรเจกต์ Remotion ที่ติดตั้งเทมเพลตแล้ว
python3 explainer-reel-skill/console/server.py --project /path/to/remotion-project --open

# Windows
python explainer-reel-skill\console\server.py --project reels --open
```
ไม่ใส่ `--project` ก็ได้ — เซิร์ฟเวอร์จะหาโปรเจกต์เองจากตำแหน่งของแพ็ค (โฟลเดอร์ที่มี
`package.json` + `src/` และใช้ remotion) แล้วเปิด <http://127.0.0.1:8901>
รายละเอียด/ตัวเลือกอื่น (`--port`, `SKILL_PROJECT`) อยู่ใน `console/README.md`

## ติดตั้งแบบที่ 1 — ลงในโปรเจกต์ Remotion ที่มีอยู่
```bash
# ดูว่าจะคัดลอกอะไรบ้าง (ไม่แตะไฟล์เดิม)
bash install.sh /path/to/remotion-project --dry-run

# คัดลอกจริง (ไฟล์ชื่อซ้ำจะถูกข้าม ไม่เขียนทับ)
bash install.sh /path/to/remotion-project
```
จากนั้นทำ 3 อย่างด้วยมือ:
1. เพิ่ม `<Composition id="ExplainerReel" ...>` จาก `template/src/Root.tsx` เข้า `src/index.ts` / `Root.tsx` เดิม
2. ถ้าโปรเจกต์มี `theme.ts` อยู่แล้ว → **merge** ค่าจาก `template/src/theme.ts` (อย่าเขียนทับ)
3. ตรวจว่า `tsconfig.json` เปิด `"resolveJsonModule": true` (เพราะ `story.ts` import JSON)

## ติดตั้งแบบที่ 2 — เป็นสกิลของ agent
วางโฟลเดอร์นี้ทั้งโฟลเดอร์ในที่เก็บสกิลของ agent ที่ใช้ เช่น
`~/.claude/skills/explainer-reel-skill/` (หรือ `.claude/skills/` ระดับโปรเจกต์)
แล้ว agent จะอ่าน `SKILL.md` + `references/*` เองเมื่อเจองานแนวนี้

## ติดตั้งแบบที่ 3 — พกเป็นไฟล์ zip
ใช้ `explainer-reel-skill.zip` ที่สร้างไว้ข้างโฟลเดอร์นี้ — แตกแล้วได้โครงเดิมทุกไฟล์

## ธีม
ค่าสี/ฟอนต์/พิกัดทั้งหมดอยู่ที่ `template/src/theme.ts` และมีสำเนาไว้ใช้กับงานอื่นที่
`assets/theme.tokens.json` (JSON) กับ `assets/theme.css` (CSS) — ทั้งสามที่ต้องตรงกัน
อ่านหลักคิด + ตารางคอนทราสต์ + วิธีเปลี่ยนเป็นแบรนด์อื่นได้ที่ `references/05-theme.md`

## ใช้ครั้งแรก
```bash
npx tsc --noEmit
npx remotion render ExplainerReel out/explainer.mp4 \
  --props='{"storySlug":"example-6beats"}' --log=error

# สูตร B (what-if ยาว)
npx remotion render WhatIfReel out/whatif.mp4 --log=error
```

## สูตร B ใช้เมื่อไหร่
อยากเล่า "ถ้าพรุ่งนี้…จะเกิดอะไรขึ้น" ยาว 60–90 วิ ให้คนดูอินกับสถานการณ์ แล้วปิดด้วยโพล/CTA:
บีต = hook → ข้อเท็จจริง (ตัวเลข + ที่มา) → คูณเป็นการคาดการณ์ → ผลกระทบ 4–6 ข้อ → คลี่คลาย → โพล → CTA
พาดหัวเป็นไทยบนเวที ซับเป็นอังกฤษ (คนละชั้นกัน) และตัดแข็งทุกบีต — อ่านต่อที่ `references/07-what-if-longform.md`

## สิ่งที่ต้องมีในโปรเจกต์ปลายทาง
- Remotion 4.x + React 18/19
- `public/fonts/NotoSansThai-var.ttf` (อยู่ใน `template/public/fonts/`)
- ถ้าจะใช้โหมดโลโก้: ไฟล์ภาพใน `public/brands/` + รายการใน `src/brands.ts`
- ถ้าจะใช้เสียงพากย์ ElevenLabs: `scripts/synth-voice.py` + `.env` (`ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`, `ELEVENLABS_MODEL=eleven_v3`)
  → สคริปต์เขียน `src/content/voice.json` (สูตร A) / `src/content/whatif-voice.json` (สูตร B) และ mp3 ใต้ `public/voice/<slug>/` เอง

## เสียงพากย์ (ElevenLabs)
```bash
python scripts/synth-voice.py --formula WhatIfReel --dry-run   # ดูว่าจะพากย์อะไร (ไม่คิดเงิน)
python scripts/synth-voice.py --formula WhatIfReel             # พากย์จริง
python scripts/synth-voice.py --voices                         # voice_id ที่มีในบัญชี
```
ใช้ REST API ตรง ๆ ด้วย `urllib` (stdlib) — ไม่ต้องติดตั้ง SDK; ต้องมี `ffprobe` ใน PATH เพื่อวัดความยาวเสียง
ถ้ามีเสียงแล้ว ความยาวฉาก/บีตจะยืดตามเสียงจริงอัตโนมัติ (ตั้ง `durationInFrames` ตายตัวไม่ได้)
รายละเอียด + กับดัก → `references/08-voice.md`

## ข้อจำกัด
- ตรวจด้วยเฟรมนิ่ง ไม่ได้ยืนยันจังหวะ/เสียงทั้งเรื่อง
- ตัวเลขบนกราฟต้องกรอกเองให้ตรงกับคำพากย์ (ไม่ได้อ่านจากข้อความอัตโนมัติ)
- ฟอนต์เป็น OFL 1.1 — แนบ `OFL-NotoSansThai.txt` เมื่อแจกจ่ายต่อ
