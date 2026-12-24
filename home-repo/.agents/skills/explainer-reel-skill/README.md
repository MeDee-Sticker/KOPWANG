# Explainer Reel Skill Pack

แพ็คสูตรวิดีโอแนวตั้ง 1080×1920 ที่แกะจาก FB Reel ต้นฉบับแล้วสร้างใหม่เป็นเทมเพลต Remotion
— ตอนนี้เหลือ **สูตร B (โค้ดพร้อมใช้)** กับ **สูตร C/D/E (สเปก)** ส่วนสูตร A ถูกถอดโค้ด/คอนโซลออกแล้ว
(เอกสารดีไซน์ของ A ยังอยู่ใน `references/` ไว้เป็นข้อมูลอ้างอิง ไม่มีอะไรเรียกใช้):

| สูตร | หน้าตา | ความยาว | คอมโพ |
|---|---|---|---|
| **B · What-if ยาว** | navy + diorama, กริดนับหน่วย/เกจ/ตาราง, พาดหัวไทย + ซับอังกฤษ, ตัดแข็ง | 60–90 วิ | `WhatIfReel` |
| **C · ดรอว์มืออธิบายแอป** | ภาพวาดเส้นหมึกบนกระดาษ, แถบพาดหัวเหลืองบนสุด, เรื่องสั้น 6 ท่อน → CTA โหลด | 40–50 วิ | ยังไม่มีเทมเพลต (`references/09`) |
| **F · สาธิตแอป 9 วิ** | UI แอป 1 การ์ดนิ่ง + eyebrow คงที่ + พาดหัวสลับตามขั้นตอน + การ์ดราคาปิดท้าย, 0 คัต | 9–12 วิ | `AppDemoReel` (ธีมมืด) / `PageAutoReel` (ธีมสว่าง) |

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
references/09-handdrawn-demo.md  สูตร C: สเปก/บีต 16/ระบบพาดหัว/วิธีวาดด้วย SVG + texture/กับดัก
references/12-app-screen-demo.md  สูตร F: สาธิตแอป 9.5 วิ/บีต 8/พิกัด+สีที่วัดได้/โมชัน 4 แพตเทิร์น/กับดัก
template/src/AppDemoReel.tsx     คอมโพสูตร F ธีมมืด (การ์ด UI + slot พาดหัว + การ์ดราคา) — เรนเดอร์ได้ทันที
template/src/appdemo-theme.ts    APPDEMO (สี) + APPDEMO_M (พิกัด/เวลา) ของสูตร F ธีมมืด
template/src/content/appdemo.json  เนื้อหาสูตร F ธีมมืด (8 บีต = 286 เฟรม = 9.53 วิ)
template/public/appdemo/desk.jpg ภาพ hero ของสูตร F ธีมมืด
template/src/PageAutoReel.tsx    คอมโพสูตร F ธีมสว่าง (เมนูซ้าย 15 รายการนิ่ง + เนื้อในเลื่อน + หน้าสรุปเมนู + การ์ดราคา)
template/src/pageauto-theme.ts   PA (สีสว่าง) + PA_M (พิกัด/เวลา + sidebar) ของสูตร F ธีมสว่าง
template/src/content/pageauto.json  เนื้อหาสูตร F ธีมสว่าง (9 บีต = 375 เฟรม = 12.5 วิ · menu[] 15 รายการ)
template/public/pageauto/desk.jpg ภาพ hero ของสูตร F ธีมสว่าง
template/                    โค้ดที่ใช้ได้จริง (src + content ตัวอย่าง + ฟอนต์)
assets/fonts/                Noto Sans Thai (variable, OFL) + ไฟล์ไลเซนส์
assets/theme.tokens.json     ธีมสูตร A แบบ token — เก็บไว้อ้างอิงดีไซน์ (ไม่มีโค้ดเรียกใช้)
assets/theme.css             ธีมสูตร A แบบ CSS custom properties — เก็บไว้อ้างอิง
assets/theme-whatif.tokens.json  ธีมสูตร B แบบ token
assets/theme-whatif.css      ธีมสูตร B แบบ CSS custom properties
assets/theme-handdrawn.tokens.json  ธีมสูตร C แบบ token (สี/พิกัดแถบพาดหัว/เส้น/texture)
assets/theme-handdrawn.css   ธีมสูตร C แบบ CSS custom properties (.hd-*)
install.sh                   คัดลอกลงโปรเจกต์ Remotion ปลายทาง
console/                     สกิลคอนโซล: หน้าเว็บสั่งงาน/อ่านเอกสาร/ดูคลิป (Python stdlib)
```

## เปิดคอนโซล — บรรทัดเดียว
หน้าเว็บในเครื่องสำหรับอ่านเอกสารสกิล สั่งเรนเดอร์ ดู log และเล่นคลิปที่เรนเดอร์แล้ว
ใช้แค่ Python (ไม่ต้องติดตั้งอะไรเพิ่ม):
```bash
# macOS / Linux — ต้องระบุโปรเจกต์ปลายทางเองทุกครั้ง
python3 explainer-reel-skill/console/server.py --project /path/to/remotion-project --open

# Windows
python explainer-reel-skill\console\server.py --project C:\path\to\remotion-project --open
```
คอนโซลจะไม่เดาโปรเจกต์จากตำแหน่งของแพ็คอีกแล้ว (กันการไปชี้โปรเจกต์ข้างเคียงโดยไม่ตั้งใจ)
ถ้าไม่ใส่ `--project` ต้องตั้ง env `SKILL_PROJECT` ไม่งั้นปุ่มเรนเดอร์จะถูกปิด
แล้วเปิด <http://127.0.0.1:8901> — รายละเอียด/ตัวเลือกอื่น (`--port`, `SKILL_PROJECT`) อยู่ใน `console/README.md`

## ติดตั้งแบบที่ 1 — ลงในโปรเจกต์ Remotion ที่มีอยู่
```bash
# ดูว่าจะคัดลอกอะไรบ้าง (ไม่แตะไฟล์เดิม)
bash install.sh /path/to/remotion-project --dry-run

# คัดลอกจริง (ไฟล์ชื่อซ้ำจะถูกข้าม ไม่เขียนทับ)
bash install.sh /path/to/remotion-project
```
จากนั้นทำ 3 อย่างด้วยมือ:
1. เพิ่ม `<Composition id="WhatIfReel" ...>` จาก `template/src/Root.tsx` เข้า `src/index.ts` / `Root.tsx` เดิม
2. ถ้าโปรเจกต์มี `theme.ts` อยู่แล้ว → **merge** ค่าจาก `template/src/theme.ts` (อย่าเขียนทับ)
3. ตรวจว่า `tsconfig.json` เปิด `"resolveJsonModule": true` (เพราะ `WhatIfReel.tsx` import JSON)

## ติดตั้งแบบที่ 2 — เป็นสกิลของ agent
วางโฟลเดอร์นี้ทั้งโฟลเดอร์ในที่เก็บสกิลของ agent ที่ใช้ เช่น
`~/.claude/skills/explainer-reel-skill/` (หรือ `.claude/skills/` ระดับโปรเจกต์)
แล้ว agent จะอ่าน `SKILL.md` + `references/*` เองเมื่อเจองานแนวนี้

## ติดตั้งแบบที่ 3 — พกเป็นไฟล์ zip
ใช้ `explainer-reel-skill.zip` ที่สร้างไว้ข้างโฟลเดอร์นี้ — แตกแล้วได้โครงเดิมทุกไฟล์

## ธีม
`template/src/theme.ts` เหลือเฉพาะค่ากลาง (`CANVAS`/`FONTS`/`RADIUS`) — สี/พิกัดของสูตร B อยู่ที่
`template/src/whatif-theme.ts` + `assets/theme-whatif.tokens.json` (JSON) + `assets/theme-whatif.css` (CSS)
อ่านหลักคิด + ตารางคอนทราสต์ + วิธีเปลี่ยนเป็นแบรนด์อื่นได้ที่ `references/05-theme.md`

สูตร F มี 2 ธีมในไฟล์เดียว: ธีมมืด (`appdemo-theme.ts`, `APPDEMO`) และธีมสว่าง (`pageauto-theme.ts`, `PA`)
— โครงเวลา/พิกัดเดียวกัน ต่างแค่ชุดสีและหน้าจอในการ์ด (เทียบตารางได้ที่ `references/12-app-screen-demo.md` ข้อ 8)

สูตร B มี `assets/theme-whatif.tokens.json` + `assets/theme-whatif.css` (`--wi-*`) และ
สูตร C มี `assets/theme-handdrawn.tokens.json` + `assets/theme-handdrawn.css` (`--hd-*`, คลาส `.hd-stage`/`.hd-headline-band`/`.hd-ink`)
— สูตร C ใช้ฟอนต์ handwriting (Mali/Sriracha/Itim, OFL) ไม่ได้รวมไฟล์ฟอนต์มาในแพ็ค

## ใช้ครั้งแรก
```bash
npx tsc --noEmit
npx remotion render WhatIfReel out/whatif.mp4 --log=error
npx remotion render AppDemoReel out/app-demo.mp4 --log=error   # สูตร F ธีมมืด
npx remotion render PageAutoReel out/pageauto.mp4 --log=error # สูตร F ธีมสว่าง
```

## สูตร B ใช้เมื่อไหร่
อยากเล่า "ถ้าพรุ่งนี้…จะเกิดอะไรขึ้น" ยาว 60–90 วิ ให้คนดูอินกับสถานการณ์ แล้วปิดด้วยโพล/CTA:
บีต = hook → ข้อเท็จจริง (ตัวเลข + ที่มา) → คูณเป็นการคาดการณ์ → ผลกระทบ 4–6 ข้อ → คลี่คลาย → โพล → CTA
พาดหัวเป็นไทยบนเวที ซับเป็นอังกฤษ (คนละชั้นกัน) และตัดแข็งทุกบีต — อ่านต่อที่ `references/07-what-if-longform.md`

## สูตร C ใช้เมื่อไหร่
อยากเปิดตัวแอป/ฟีเจอร์ด้วยเรื่องสั้น ๆ 40–50 วิ: hook ที่เห็นผลลัพธ์ก่อน → ย้อนรอยจุดที่ผู้ใช้แตะสินค้า
→ อธิบายกลไก → มอนทาจข้ามคืน → ผลลัพธ์ตอนเช้า + ทางเลือก → CTA ดาวน์โหลด
ภาพเป็น doodle เส้นหมึกบนกระดาษครีม พาดหัวเป็นแถบปากกาเน้นข้อความบนสุดแถบเดียว (ไม่มีซับคำต่อคำ)
และไม่มีแบรนด์บั๊กในเฟรม — อ่านสเปกเต็มที่ `references/09-handdrawn-demo.md`

## สิ่งที่ต้องมีในโปรเจกต์ปลายทาง
- Remotion 4.x + React 18/19
- `public/fonts/NotoSansThai-var.ttf` (อยู่ใน `template/public/fonts/`)
- ถ้าจะใช้โหมดโลโก้: ไฟล์ภาพใน `public/brands/` + รายการใน `src/brands.ts`
- ถ้าจะใช้เสียงพากย์ ElevenLabs: `scripts/synth-voice.py` + `.env` (`ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`, `ELEVENLABS_MODEL=eleven_v3`)
  → สคริปต์เขียน `src/content/whatif-voice.json` (สูตร B) และ mp3 ใต้ `public/voice/<slug>/` เอง

## เสียงพากย์ (ElevenLabs)
```bash
python scripts/synth-voice.py --dry-run   # ดูว่าจะพากย์อะไร (ไม่คิดเงิน; ค่าเริ่มต้น = WhatIfReel)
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
