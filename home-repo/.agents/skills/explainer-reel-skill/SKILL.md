---
name: explainer-reel-skill
description: สร้างวิดีโอแนวตั้ง 1080×1920 ด้วย Remotion ได้ 2 สูตร — (1) explainer กระดาษครีม 18–20 วิ: พาดหัว 2 ชั้นมีขีดคาด, เวที mockup, ถนน+ไม้กั้น 3 อัน, tracker 3 ช่อง, ซับขอบดำไฮไลต์เหลือง; (2) what-if ยาว 60–90 วิ: พื้น navy, diorama, กริดนับหน่วย/เกจ/ตาราง, พาดหัวไทย + ซับอังกฤษ, ตัดแข็งทุกบีต. ใช้เมื่อขอ "ทำคลิป explainer", "คลิปรีลอธิบายข่าว 3 ด่าน", "คลิปยาว 84 วิ", "คลิป what-if/ถ้าพรุ่งนี้…", "ซับสองภาษา", "แกะสไตล์คลิปอ้างอิงแล้วทำเทมเพลตซ้ำ". Triggers: explainer reel, cream paper reel, 3-step tracker reel, what-if reel, long-form what-if, bilingual caption reel, reverse-engineer a reel style, แกะคลิป, ทำเทมเพลตจากคลิป.
---

# Explainer Reel (สาย Remotion)

สูตรนี้ได้มาจากการ**แกะคลิป FB Reel ต้นฉบับ** (1080×1920, 30fps, ~19 วิ, ไม่มีคัต)
แล้วสร้างใหม่เป็นเทมเพลต Remotion ที่เรนเดอร์ซ้ำได้ทุกเรื่อง

## ใช้เมื่อไหร่
- ต้องการคลิปแนวตั้งที่ "เล่าข่าว/อธิบายเรื่อง" เป็นขั้นเป็นตอน เห็นความคืบหน้า 3 ด่าน
- ต้องการสไตล์กระดาษครีม + navy + แดงอิฐ (ไม่ใช่สไตล์ dark neon ของ `NewsReel`)
- ต้องการถอดสูตรจากคลิปอ้างอิง (ขั้นตอนที่ 1) แล้วเอาไปทำซ้ำกับเนื้อหาใหม่

## สองสูตรในแพ็ค — เลือกก่อนเขียนโค้ด
| | สูตร A · กระดาษครีม | สูตร B · What-if ยาว |
|---|---|---|
| สเปก | `references/02-style-spec.md` | `references/07-what-if-longform.md` |
| ความยาว | 18–20 วิ | 60–90 วิ |
| ภาษา | ไทยล้วน (ซับขอบดำ) | ไทย = พาดหัวบนเวที, อังกฤษ = ซับ |
| ภาพ | mockup/กราฟบนกระดาษ | diorama + data-viz เต็มจอ |
| การตัดต่อ | ไม่มีคัต ใช้ state เปลี่ยน | ตัดแข็ง 12 คัต |
| คอมโพ | `ExplainerReel` | `WhatIfReel` |
| ธีม | `assets/theme.tokens.json` | `assets/theme-whatif.tokens.json` |

โจทย์เดียวกันเลือกได้อย่างเดียว: ถ้าอยากให้เห็น "ความคืบหน้า 3 ด่าน" ใช้ A; ถ้าอยากเล่า "ถ้าพรุ่งนี้…แล้วจะเกิดอะไร"
ยาว ๆ ให้อารมณ์ร่วม ใช้ B — อย่าผสม tracker/ไม้กั้นเข้ากับสูตร B และอย่าใส่ซับสองภาษาในสูตร A

## คอนโซล (ไม่บังคับ)
ถ้าอยากสั่งงานผ่านหน้าเว็บแทนการพิมพ์คำสั่ง — อ่าน `SKILL.md`/`references` ในหน้าเดียว,
เลือกเรื่อง, ตั้งป้าย 3 ด่าน, เรนเดอร์ทั้งคลิปหรือทดสอบ 90 เฟรม, ดู log สด และเล่นไฟล์ใน `out/`:
```bash
python3 explainer-reel-skill/console/server.py --project /path/to/remotion-project --open
# เปิด http://127.0.0.1:8901  (ไม่ใส่ --project = หาโปรเจกต์เอง)
```
ใช้ Python standard library ล้วน ไม่เพิ่ม dependency และ bind `127.0.0.1` เท่านั้น

## Pipeline 5 ขั้นตอน

1. **แกะคลิปอ้างอิง** → `references/01-decode-reel.md`
   ดาวน์โหลด (yt-dlp module), วัดสเปก (ffprobe), วัดเสียง (volumedetect), ดูว่ามีคัตไหม (scdet),
   ทำ contact sheet ทุก 1 วิ, ซูมเฟรมพาดหัว/ซับ/tracker, ถอดเสียง (ASR) เพื่อจับบีต
2. **สรุปเป็นบีต + สเปก** → `references/02-style-spec.md` (สูตร A) หรือ `references/07-what-if-longform.md` (สูตร B)
   สูตร A: 6 บีต = 3 ด่าน (hook → ด่าน1 → ด่าน2 → ด่าน3 → ผ่านครบ → CTA)
   สูตร B: 10–13 บีต = hook → ข้อเท็จจริง 1 ตัวเลข+ที่มา → คูณเป็นการคาดการณ์ → ผลกระทบ 4–6 ข้อ → คลี่คลาย → โพล → CTA
3. **วางเทมเพลต** → `references/03-template-map.md`
   คัดลอก `template/src/*` ลงโปรเจกต์ Remotion (หรือรัน `install.sh`) แล้วปรับให้เข้ากับธีมเดิม
4. **เขียนเนื้อหา** — สูตร A: `src/content/ai-news.json` (6 ฉาก ฉากละ ~3 วิ) + กราฟ/โลโก้ถ้าจะใช้;
   สูตร B: `src/content/whatif.json` (5–13 บีต, แต่ละบีตมี kind + punch ไทย + caption อังกฤษ + frames)
   **เสียงพากย์ (ไม่บังคับ แต่แนะนำ)** → `references/08-voice.md`
   `python scripts/synth-voice.py --formula WhatIfReel --dry-run` ดูก่อน แล้วตัด `--dry-run` เพื่อพากย์จริง
   (ต้องมี `ELEVENLABS_API_KEY` + `ELEVENLABS_VOICE_ID` ใน `.env` ที่รากโปรเจกต์, โมเดล `eleven_v3` ขึ้นไป)
5. **เรนเดอร์ + ตรวจ** → `references/04-verify.md`
   `tsc --noEmit` → `remotion render` → ffprobe/volumedetect → ตรวจเฟรมนิ่ง 3–4 จุด
   สูตร B: `npx remotion render WhatIfReel out/whatif.mp4 --log=error` (ในคอนโซลเลือกสูตร B จาก dropdown แรกได้เลย)

## กติกาสำคัญ (learned the hard way)
- **ด่านสุดท้ายนับว่าผ่านตั้งแต่ฉากสุดท้ายเริ่ม** ไม่งั้นคนดูไม่ทันเห็นช่องที่ 3 เติมครบก่อนคลิปจบ
  (`groupEnds`: ฉากสุดท้ายใช้ `starts[index]` ไม่ใช่ `starts[index] + frames`)
- **โลโก้ที่ `chip: false` (โลโก้สีขาว เช่น SpaceX) ต้องวางบนแผ่น navy** ไม่งั้นจมพื้นครีม
- **ซับขอบดำใช้ `-webkit-text-stroke` + `paintOrder: "stroke fill"`** ไม่ใช้ text-shadow 8 ทิศ
  และ Noto Sans Thai ต้องลดขอบเหลือ ~9px + `lineHeight` ~1.44 ไม่งั้นวรรณยุกต์ไทยดูขาด
- **ฟอนต์**: Noto Sans Thai (variable 100–900, OFL) — loopless ตัวหนา ใกล้ต้นฉบับที่สุดในบรรดา
  open source ที่ลอง (IBM Plex Sans Thai ใช้ได้แต่แคบกว่า/บางกว่า)
- **อย่าแตะ composition อื่น** (`NewsReel`, `SplitReel`) — เทมเพลตนี้เป็นไฟล์ใหม่แยก
- **ธีมเก็บ 3 ที่ให้ตรงกัน**: `template/src/theme.ts` (Remotion), `assets/theme.tokens.json` (อ่านด้วยเครื่อง),
  `assets/theme.css` (HTML) — หลักคิด + คอนทราสต์ที่วัดจริง + วิธีรีแบรนด์อยู่ใน `references/05-theme.md`
- ตัวเลขในกราฟต้องตรงกับคำที่พากย์/ซับในฉากนั้น (`charts.ts` คีย์ด้วย slug + ลำดับฉาก)
- **สูตร B: ปุ่ม/การ์ด CTA ต้องจบก่อน y 1450** — ต้นฉบับล้ำถึง 1750 แล้วถูกแถบไลก์/คอมเมนต์บัง
- **สูตร B: ตัดแข็งทุกบีต ห้ามใส่ fade** และเปลี่ยนอย่างเดียวต่อบีต (ตัวเลขวิ่ง = พาดหัวค้าง)
- **เสียงพากย์เป็นตัวกำหนดความยาว**: สูตร A ใช้ `dur` จาก `voice.json` แทน `frames` ใน content;
  สูตร B ยืดบีตเป็น `max(frames, dur×fps + 6)` — อย่าตั้ง `durationInFrames` ตายตัวใน Root
- **API key อยู่ใน `.env` ที่รากโปรเจกต์เท่านั้น** ห้ามใส่ใน `public/`, manifest, หรือ commit — และ `--dry-run` ก่อนพากย์เรื่องใหม่ทุกครั้ง (คิดเงินตามตัวอักษร)

## โครงไฟล์
```
template/src/ExplainerReel.tsx     คอมโพหลัก (พาดหัว, ถนน+ไม้กั้น, จัดฉาก, คำนวณด่าน)
template/src/ExplainerTracker.tsx  แถบ 3 ช่อง + ภาพย่อ + เครื่องหมายถูก
template/src/ExplainerStage.tsx    เวที mockup (chart / brand / stat)
template/src/ExplainerCaption.tsx  ซับขอบดำไฮไลต์เหลือง
template/src/fonts.ts              โหลดฟอนต์ไทยด้วย delayRender
template/src/{story,captionTokens,brands,charts,theme}.ts   host module ขั้นต่ำ

assets/theme.tokens.json           ธีมแบบ token (สี/ฟอนต์/ขนาด/พิกัด/คอนทราสต์)
assets/theme.css                   ธีมแบบ CSS custom properties (งาน HTML)
references/05-theme.md             หลักคิดของธีม + วิธีรีแบรนด์ + กับดัก
references/06-motion.md            ขยับรูป/ไอคอนด้วยโค้ด (spring/interpolate/transform + แพตเทิร์น)
references/07-what-if-longform.md สูตร B: what-if ยาว 84 วิ (navy + diorama + ซับไทย/อังกฤษ) + บีต 13 + กับดัก

WhatIfReel.tsx                     คอมโพสูตร B (บีต title/grid/delta/cta)
WhatIfChrome.tsx                   แบรนด์บั๊ก, ป้าย mint, พาดหัวไทย, ซับอังกฤษ, บรรทัดที่มา
DotGrid.tsx                        กริดนับหน่วย + ตัวเลขนับขึ้น
whatif-theme.ts                    WHATIF (สี) + WHATIF_M (พิกัด) ของสูตร B
content/whatif.json                เนื้อหาตัวอย่างสูตร B (5 บีต)
assets/theme-whatif.tokens.json    ธีมสูตร B แบบ token
assets/theme-whatif.css            ธีมสูตร B แบบ CSS custom properties

scripts/synth-voice.py             พากย์เสียงไทยด้วย ElevenLabs (stdlib) → mp3 + manifest
content/voice.json                  manifest ความยาวเสียงของสูตร A (สคริปต์เขียนให้)
content/whatif-voice.json           manifest ความยาวเสียงของสูตร B (สคริปต์เขียนให้)
references/08-voice.md             ตั้ง key/voice, พากย์, manifest, ค่าใช้จ่าย, กับดัก

console/server.py                  สกิลคอนโซล: หน้าเว็บ stdlib อ่านเอกสาร/สั่งเรนเดอร์/ดู log/เล่นคลิป
console/static/                    หน้าเว็บ (HTML/CSS/JS ไม่ใช้ไลบรารีภายนอก)
console/README.md                  วิธีเปิด + ตัวเลือก + API ย่อ
```

## ข้อจำกัดที่ต้องบอกผู้ใช้เสมอ
- ตรวจด้วย **เฟรมนิ่ง** ไม่ใช่การดูเล่นทั้งเรื่อง — จังหวะ/เสียงยังต้องมีคนดูจริง
- ASR ไทย (whisper small) อ่านเพี้ยนบ่อย → ยึดข้อความบนจอเป็นหลัก
- คลิป 1080×1920 เว้นแถบล่าง 390px (`EXPLAINER.strip.top = 1530`) ให้ UI แพลตฟอร์ม
