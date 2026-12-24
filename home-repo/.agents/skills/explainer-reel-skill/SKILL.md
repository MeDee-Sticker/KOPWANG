---
name: explainer-reel-skill
description: สร้างวิดีโอแนวตั้ง 1080×1920 ด้วย Remotion จาก 5 สูตร — (1) what-if ยาว 60–90 วิ: พื้น navy, diorama, กริดนับหน่วย/เกจ/ตาราง, พาดหัวไทย + ซับอังกฤษ, ตัดแข็งทุกบีต (มีเทมเพลต WhatIfReel พร้อมรัน); (2) ดรอว์มืออธิบายแอป 40–50 วิ: ภาพวาดเส้นหมึกบนกระดาษครีม, พาดหัวเป็นแถบปากกาเน้นข้อความบนสุดแถบเดียว, เรื่องสั้น 6 ท่อนปิดด้วย CTA โหลด, ไม่มีซับและไม่มีแบรนด์บั๊ก (สเปก + ธีม ยังไม่มีคอมโพเทมเพลต); (3) ดวลเสาปีต่อปี 14–20 วิ: navy เข้ม เวทีเดียว เสา 2 ต้นโตทุกปี มีตัวละครยืนยอดเสา บับเบิ้ลคำพูด ชิป % รายปี เส้นประ "ยอดเดิม" ปิดด้วยพาดหัวสรุป + ซันเบิร์สต์, 0 คัต, 1 บีต = 1 ปี (84 เฟรม) (สเปก + ธีม); (4) AI timelapse ก่อสร้าง 27–30 วิ: ฟุตเทจ AI มุมสูงช็อตเดียว + ภาพสินค้าวางทับ + พากย์ไทย (สเปก ffmpeg/ASS); (5) สาธิตแอป 9–12 วิ: หน้าจอแอป 1 การ์ดนิ่ง + eyebrow คงที่ + พาดหัวสลับตามขั้นตอน + การ์ดราคาปิดท้าย, 0 คัต, ดนตรีล้วน 120 BPM (มีเทมเพลต 2 ธีม: AppDemoReel ธีมมืด และ PageAutoReel ธีมสว่าง พร้อมรัน). เอกสาร `references/01–06` เก็บดีไซน์สูตร A (explainer กระดาษครีม 3 ด่าน) ไว้เป็นข้อมูลอ้างอิงเท่านั้น — ไม่มีโค้ดให้รัน. ใช้เมื่อขอ "ทำคลิป what-if/ถ้าพรุ่งนี้…", "ซับสองภาษา", "คลิปดวลกันปีต่อปี/เทียบผลตอบแทน/เงิน 100,000 เท่ากัน 5 ปี", "คลิปดรอว์มือ/คลิปอธิบายแอป", "คลิป timelapse ก่อสร้าง", "คลิปสาธิตแอป/โชว์หน้าจอแอป 9 วิ", "แกะสไตล์คลิปอ้างอิงแล้วทำเทมเพลตซ้ำ". Triggers: what-if reel, long-form what-if, bilingual caption reel, hand-drawn app demo, doodle product demo, race tower reel, yearly bar race, ดวลเสา, เสาปีต่อปี, เทียบผลตอบแทนรายปี, คลิปดรอว์มือ, คลิปอธิบายแอป, AI timelapse, คลิปก่อสร้าง, app screen demo reel, UI walkthrough reel, สาธิตแอป, โชว์หน้าจอแอป, คลิปขาย SaaS, คลิปโปรโมทแอปธีมสว่าง, light theme app demo, reverse-engineer a reel style, แกะคลิป, ทำเทมเพลตจากคลิป.
---

# Explainer Reel (สาย Remotion)

แพ็คนี้รวมสูตรคลิปแนวตั้ง 1080×1920 ด้วย Remotion — สูตรที่มีเทมเพลตพร้อมรันคือ **สูตร B (WhatIfReel)**
และ **สูตร F (AppDemoReel ธีมมืด / PageAutoReel ธีมสว่าง)** ส่วนสูตร C/D/E เป็นสเปก + ธีม (ประกอบคอมโพเอง) และ `references/01–06` เก็บเป็น **ข้อมูลดีไซน์อ้างอิง**
ของสูตร A (explainer กระดาษครีม) ที่ถอดโค้ดออกจากแพ็คแล้ว

## ใช้เมื่อไหร่
- ต้องการคลิปแนวตั้งที่ "เล่าข่าว/อธิบายเรื่อง" ด้วยสูตร B/C/D/E
- ต้องการถอดสูตรจากคลิปอ้างอิง (ขั้นตอนที่ 1) แล้วเอาไปทำซ้ำกับเนื้อหาใหม่
- อยากดูหลักคิด/กับดักของสไตล์กระดาษครีม (อ่าน `references/01–06` อย่างเดียว ไม่มีไฟล์ให้รัน)

## สูตรในแพ็ค — เลือกก่อนเขียนโค้ด
> **อัปเดต:** สูตร A (ExplainerReel) ถูกถอดโค้ด/เทมเพลต/คอนโซลออกจากแพ็คแล้ว — `references/01–06`
> ยังเก็บไว้เป็นข้อมูลดีไซน์อ้างอิง แต่ไม่มีไฟล์ให้รัน; ใช้สูตร B (มีเทมเพลต) หรือสูตร C/D/E (สเปก) แทน

| | สูตร B · What-if ยาว | สูตร C · ดรอว์มืออธิบายแอป | สูตร D · ดวลเสาปีต่อปี | สูตร E · AI timelapse | สูตร F · สาธิตแอป 9 วิ |
|---|---|---|---|---|---|
| สเปก | `references/07-what-if-longform.md` | `references/09-handdrawn-demo.md` | `references/10-race-towers.md` | `references/11-ev-charging-timelapse.md` | `references/12-app-screen-demo.md` |
| ความยาว | 60–90 วิ | 40–50 วิ | 14–20 วิ | 27–30 วิ | 9–12 วิ |
| ภาษา | ไทย = พาดหัวบนเวที, อังกฤษ = ซับ | ไทยล้วน = แถบพาดหัวบนสุดแถบเดียว | ไทยล้วน = พาดหัว 2 ชั้น + บับเบิ้ลคำพูด | พากย์ไทยล้วน + ตัวอักษรอังกฤษคีย์เวิร์ด | ไทยล้วน = eyebrow คงที่ + พาดหัวสลับทีละขั้น |
| ภาพ | diorama + data-viz เต็มจอ | doodle เส้นหมึก + texture กระดาษ | เวทีเดียว: เสา 2 ต้น + ตัวละครบนยอด | ฟุตเทจ AI มุมสูงช็อตเดียว + ภาพสินค้าวางทับ | UI แอป 1 การ์ดนิ่งกลางจอ + การ์ดราคาปิดท้าย |
| การตัดต่อ | ตัดแข็ง 12 คัต | ตัดแข็ง ~16 บีตตามประโยคพากย์ | 0 คัต — 1 บีต = 1 ปี (84 เฟรม) | ตัดแข็ง 2 จุด (3 ช็อต) | 0 คัต — เปลี่ยนในที่ (สลับพาดหัว/เลื่อนเนื้อใน) |
| คอมโพ | `WhatIfReel` (มีเทมเพลต) | ยังไม่มีเทมเพลต (ประกอบตาม `09`) | `RaceReel` (สเปกใน `10`) | ยังไม่มีเทมเพลต (ffmpeg/ASS ตาม `11`) | `AppDemoReel` (ธีมมืด) / `PageAutoReel` (ธีมสว่าง) — มีเทมเพลตทั้งคู่ |
| ธีม | `assets/theme-whatif.tokens.json` | `assets/theme-handdrawn.tokens.json` | `src/race-theme.ts` (`RACE`/`RACE_M`) | ไม่มี token — ยึดเกรดสีฟุตเทจ + Anton (OFL) | `appdemo-theme.ts` (`APPDEMO` มืด) / `pageauto-theme.ts` (`PA` สว่าง) |

โจทย์เดียวกันเลือกได้อย่างเดียว: ถ้าอยากเล่า "ถ้าพรุ่งนี้…แล้วจะเกิดอะไร" ยาว ๆ ให้อารมณ์ร่วม ใช้ B;
ถ้าจะเปิดตัวฟีเจอร์/แอปด้วยเรื่อง "มันทำงานแทนเราตอนนอน" ใช้ C;
ถ้ามีอนุกรมเวลารายปี 2 ชุดที่เทียบกันได้และอยากให้คนดูลุ้นว่าใครนำ ใช้ D;
ถ้าจะขายแอป/SaaS ที่ "เห็นผลใน 3 คลิก" และอยากจบใน 9 วิให้คนดูซ้ำ ใช้ F —
ถ้าจะขายภาพอนาคตด้วยฟุตเทจ AI ช็อตเดียวยาว ๆ ใช้ E —
อย่าใส่ซับสองภาษาในสูตร C, อย่าใช้แถบปากกาเน้นข้อความของ C ใน B/D
และอย่าเอาตัวละคร/บับเบิ้ลของ D ไปใส่สูตร B/C (จังหวะ 84 เฟรม/บีตของ D ไม่มีที่ให้ของพวกนั้น)

## คอนโซล (ไม่บังคับ)
ถ้าอยากสั่งงานผ่านหน้าเว็บแทนการพิมพ์คำสั่ง — อ่าน `SKILL.md`/`references` ในหน้าเดียว,
เลือกเรื่อง, เรนเดอร์ทั้งคลิปหรือทดสอบ 90 เฟรม, ดู log สด และเล่นไฟล์ใน `out/`:
```bash
python3 explainer-reel-skill/console/server.py --project /path/to/remotion-project --open
# เปิด http://127.0.0.1:8901  (ต้องระบุ --project หรือตั้ง SKILL_PROJECT — ไม่เดาโปรเจกต์เอง)
```
ใช้ Python standard library ล้วน ไม่เพิ่ม dependency และ bind `127.0.0.1` เท่านั้น

## Pipeline 5 ขั้นตอน

1. **แกะคลิปอ้างอิง** → `references/01-decode-reel.md`
   ดาวน์โหลด (yt-dlp module), วัดสเปก (ffprobe), วัดเสียง (volumedetect), ดูว่ามีคัตไหม (scdet),
   ทำ contact sheet ทุก 1 วิ, ซูมเฟรมพาดหัว/ซับ, ถอดเสียง (ASR) เพื่อจับบีต
2. **สรุปเป็นบีต + สเปก** → `references/07-what-if-longform.md` (สูตร B),
   `references/09-handdrawn-demo.md` (สูตร C), `references/10-race-towers.md` (สูตร D)
   หรือ `references/11-ev-charging-timelapse.md` (สูตร E)
   สูตร B: 10–13 บีต = hook → ข้อเท็จจริง 1 ตัวเลข+ที่มา → คูณเป็นการคาดการณ์ → ผลกระทบ 4–6 ข้อ → คลี่คลาย → โพล → CTA
   สูตร C: 16 บีตเรื่องสั้น 6 ท่อน = hook ปริศนา → ย้อนรอยจุดที่ผู้ใช้แตะสินค้า → กลไกการทำงาน → มอนทาจข้ามคืน → ผลลัพธ์+ทางเลือก → CTA โหลด; พาดหัว ≤ 9 คำต่อแถบ
   สูตร D: N บีตข้อมูล (1 บีต = 1 ปี = 84 เฟรม) + 1 บีตปิด = (ปี+1) × 2.8 วิ; บีตปิดมีพาดหัวสรุป + ซันเบิร์สต์ + บับเบิ้ลปิด
   สูตร E: 7 บีต = hook ที่ดินว่าง → timelapse ก่อสร้าง (ช็อตเดียว 22 วิ) → ปิดด้วยภาพสินค้า + สเปก 4 บรรทัด; 8 ประโยคพากย์ ~3 วิ/ประโยค
   สูตร F: 8 บีต = hero ราคา 1.5 วิ → ขั้นตอน 3 บีต (~1 วิ/บีต) → เพย์ออฟสีเขียว 0.5 วิ → พิสูจน์ 1 วิ → ปิดการขาย 1 วิ → การ์ดราคา 1.9 วิ
   (ดีไซน์สูตร A แบบกระดาษครีมอยู่ใน `references/02-style-spec.md` — อ่านเป็นข้อมูลอ้างอิง ไม่มีโค้ดให้รัน)
3. **วางเทมเพลต** → `references/03-template-map.md`
   คัดลอก `template/src/*` (สูตร B/F) ลงโปรเจกต์ Remotion หรือรัน `install.sh` แล้วปรับให้เข้ากับธีมเดิม
   สูตร F: `AppDemoReel.tsx` + `appdemo-theme.ts` + `content/appdemo.json` + `public/appdemo/desk.jpg` (ภาพ hero ธีมมืด)
   หรือธีมสว่าง: `PageAutoReel.tsx` + `pageauto-theme.ts` + `content/pageauto.json` + `public/pageauto/desk.jpg` (ดู `12` ข้อ 8)
   `03` มีแผนที่ไฟล์สูตร B ที่ติดตั้งจริง และแผนที่เดิมของสูตร A ไว้เทียบดีไซน์
4. **เขียนเนื้อหา** — สูตร B: `src/content/whatif.json` (5–13 บีต, แต่ละบีตมี kind + punch ไทย + frames)
   สูตร C: สคริปต์พากย์ 16 ประโยค + แถบพาดหัวที่สั้นกว่าคำพูดทุกแถบ (ยังไม่มีคอมโพเทมเพลต — ประกอบ component ตาม `references/09-handdrawn-demo.md`)
   สูตร D: `src/content/race.json` (1 story = 1 เรื่อง, `years` + `tracks[].values` เป็นมูลค่าพอร์ตฐานเดียวกัน + `bubbles` รายปี + `note`/`handle`);
   หาข้อมูลปีจริงก่อน แล้วค่อยคำนวณพอร์ต — อย่าแต่งตัวเลข (สคีมาเต็มอยู่ใน `references/10-race-towers.md` §8)
   **เสียงพากย์ (ไม่บังคับ แต่แนะนำ)** → `references/08-voice.md`
   `python scripts/synth-voice.py --formula WhatIfReel --dry-run` ดูก่อน แล้วตัด `--dry-run` เพื่อพากย์จริง
   (ต้องมี `ELEVENLABS_API_KEY` + `ELEVENLABS_VOICE_ID` ใน `.env` ที่รากโปรเจกต์, โมเดล `eleven_v3` ขึ้นไป)
5. **เรนเดอร์ + ตรวจ** → `references/04-verify.md`
   `tsc --noEmit` → `remotion render` → ffprobe/volumedetect → ตรวจเฟรมนิ่ง 3–4 จุด
   สูตร B: `npx remotion render WhatIfReel out/whatif.mp4 --log=error` (ในคอนโซลเลือกสูตร B จาก dropdown แรกได้เลย)
   สูตร C: ยังไม่มีคอมโพสำเร็จ — ถ้าสร้างเองตั้งชื่อ `HanddrawnReel` แล้วตรวจเฟรมนิ่ง 6–8 จุด (hook/กลไก/ข้ามคืน/ผลลัพธ์/ทางเลือก/CTA)
   สูตร D: `npx remotion render RaceReel out/race-reel.mp4 --log=error` (หรือ `npm run render:race`) แล้วตรวจเฟรมนิ่ง 5–6 จุด (บีต 1 / ปีที่ลง / ปีกลับตัว / บีตปิด)
   สูตร F: `npx remotion render AppDemoReel out/app-demo.mp4 --log=error` (หรือ `npm run render:appdemo`) — 286 เฟรม = 9.53 วิ
   ธีมสว่าง: `npx remotion render PageAutoReel out/pageauto.mp4 --log=error` (หรือ `npm run render:pageauto`) — 375 เฟรม = 12.5 วิ
   ต้องได้ 1080×1920/30fps และ `scdet` = 0 คัต; ภาพ hero อยู่ที่ `public/appdemo/desk.jpg` / `public/pageauto/desk.jpg` (เปลี่ยนได้ตามแบรนด์)

## กติกาสำคัญ (learned the hard way)
> ข้อที่พูดถึง "ไม้กั้น/tracker/สูตร A" มาจากดีไซน์กระดาษครีมที่ถอดโค้ดแล้ว — เก็บไว้ใช้เมื่อทำสไตล์นั้นเอง

- **สูตร B: ปุ่ม/การ์ด CTA ต้องจบก่อน y 1450** — ต้นฉบับล้ำถึง 1750 แล้วถูกแถบไลก์/คอมเมนต์บัง
- **สูตร B: ตัดแข็งทุกบีต ห้ามใส่ fade** และเปลี่ยนอย่างเดียวต่อบีต (ตัวเลขวิ่ง = พาดหัวค้าง)
- **สูตร C: แถบพาดหัวต้องอยู่บนสุด (y ~296–366) ยาวไม่เกิน ~860 px** — ใต้จอถูก UI แพลตฟอร์มทับ
  และห้ามเปลี่ยนเป็นซับคำต่อคำ (เสียงพูด 16 ประโยค แต่พาดหัวสั้นกว่าเสมอ)
- **สูตร C: ใช้ธีมจาก `assets/theme-handdrawn.tokens.json` / `.css`** (`--hd-*`, คลาส `.hd-*`) อย่าฮาร์ดโค้ดสีใหม่ในคอมโพ
  (แถบพาดหัว top 296 / สูง 70 / หมุน −1.5° อยู่ใน tokens แล้ว)
- **สูตร C: ต้องมี texture กระดาษ + เส้น ink ถมสีเหลื่อม 3–5 px** ไม่งั้นกลายเป็น flat vector;
  ห้ามใช้ gradient/เงานุ่ม/ภาพถ่าย/ไอคอน 3D และใช้ฟอนต์ handwriting (Mali/Sriracha/Itim) ไม่ใช่ Noto Sans Thai
- **สูตร D: 1 บีต = 84 เฟรม (2.8 วิ) และ `durationInFrames = (years.length + 1) * beatFrames`** ผ่าน `calculateMetadata`
  — อย่าตั้ง duration ตายตัว และอย่าลืมบีตปิด 1 บีต ไม่งั้นพาดหัวสรุป/ซันเบิร์สต์แวบเดียวแล้วจบ
- **สูตร D: ค่าเสาต้อง animate พร้อมตัวเลข** (`value = prev + (cur-prev) * springProgress` แล้วค่อย `towerHeight(value)`)
  ถ้าแยก animate ความสูงกับตัวเลข ตัวเลขจะไม่ตรงกับยอดเสา — และ `towerHeight` ใช้สเกลคงที่ที่พอดีช่วง +57%
  ถ้าเรื่องใหม่แกว่งเกิน ~+70% ต้องคำนวณสเกลจาก `max(values)` ก่อน (กับดักข้อ 5 ใน `10`)
- **สูตร D: ชิป % อยู่เหนือป้ายมูลค่า และป้าย "ยอดเดิม" อยู่นอกเสาเสมอ** — วางในเสาจะทับตัวละคร/บับเบิ้ล
  (รายละเอียดพิกัด + กับดัก 11 ข้อ อยู่ใน `references/10-race-towers.md` §3/§10)
- **สูตร F: ช่องพาดหัวต้องเป็น slot `overflow: hidden` สูง 105 px** — คำเก่าเลื่อนขึ้นและถูกมาสก์ คำใหม่ขึ้นมาจากล่าง 28 px
  ใน 7 เฟรม; ถ้าไม่มีมาสก์จะเห็นสองคำซ้อนกัน (คลิปนี้ 0 คัต ทุกการเปลี่ยนเกิด *ในช่องเดิม*)
- **สูตร F: การ์ด/พาดหัว/eyebrow ห้ามขยับตำแหน่งระหว่างบีต** — เปลี่ยนแค่ข้อความในช่อง ความคืบหน้า และสีสถานะ
  (เหลือง = กำลังทำ, เขียว = เสร็จ) แล้วครอบการ์ดด้วย `scale 1 → 1.031` ตลอดคลิปเท่านั้น
- **สูตร F ธีมสว่าง: สีสถานะต้องเข้มขึ้นและมีเส้นขอบ** — เขียว `#0FA968` / เหลืองอำพัน `#F2A93B` พร้อมพื้นอ่อนของสีนั้น
  และใช้ขอบ 1 px แทนเงา (บนพื้นขาว เงา "#58E098" แบบธีมมืดจะอ่านไม่ออก)
- **สูตร F ธีมสว่าง: เมนูซ้ายนิ่ง เลื่อนเฉพาะเนื้อใน** — การ์ดมีเมนูข้าง 200 px ตลอดคลิป
  ถ้าสไลด์การ์ดทั้งใบแบบธีมมืด เมนูจะซ้อนกันตอนเปลี่ยนบีต
- **สูตร F: เมนูอยู่ใน JSON ไม่ใช่ใน TSX** — `content/pageauto.json` → `stories[].menu[]` ใช้ทั้งแถบเมนูซ้ายและหน้าสรุปเมนู
  แก้ที่เดียวเปลี่ยนทั้งสองที่; `icon` ต้องเป็นชื่อใน `ICONS` ไม่งั้นถอยไปใช้ `list`; คำอธิบายเกิน ~32 ตัวอักษรจะล้นสองบรรทัด
- **เสียงพากย์กำหนดความยาวบีต**: สูตร B ยืดบีตเป็น `max(frames, dur×fps + 6)` — อย่าตั้ง `durationInFrames` ตายตัวใน Root
- **โลโก้ที่ `chip: false` (โลโก้สีขาว เช่น SpaceX) ต้องวางบนแผ่น navy** ไม่งั้นจมพื้นสว่าง (บทเรียนจากสูตร A)
- **ซับขอบดำใช้ `-webkit-text-stroke` + `paintOrder: "stroke fill"`** ไม่ใช้ text-shadow 8 ทิศ
  และ Noto Sans Thai ต้องลดขอบเหลือ ~9px + `lineHeight` ~1.44 ไม่งั้นวรรณยุกต์ไทยดูขาด
- **ฟอนต์**: Noto Sans Thai (variable 100–900, OFL) — loopless ตัวหนา ใกล้ต้นฉบับที่สุดในบรรดา
  open source ที่ลอง (IBM Plex Sans Thai ใช้ได้แต่แคบกว่า/บางกว่า)
- **อย่าแตะ composition อื่น** (`NewsReel`, `SplitReel`) — เทมเพลตนี้เป็นไฟล์ใหม่แยก
- **API key อยู่ใน `.env` ที่รากโปรเจกต์เท่านั้น** ห้ามใส่ใน `public/`, manifest, หรือ commit — และ `--dry-run` ก่อนพากย์เรื่องใหม่ทุกครั้ง (คิดเงินตามตัวอักษร)

## โครงไฟล์
```
template/src/WhatIfReel.tsx        คอมโพสูตร B (บีต title/grid/delta/cta) — ไฟล์หลักที่ติดตั้ง
template/src/WhatIfChrome.tsx      แบรนด์บั๊ก, ป้าย mint, พาดหัวไทย, ซับอังกฤษ, บรรทัดที่มา
template/src/DotGrid.tsx           กริดนับหน่วย + ตัวเลขนับขึ้น
template/src/whatif-theme.ts       WHATIF (สี) + WHATIF_M (พิกัด) ของสูตร B
template/src/fonts.ts              โหลดฟอนต์ไทยด้วย delayRender
template/src/{brands,charts,theme}.ts   host module ขั้นต่ำ (CANVAS/FONTS/RADIUS)
template/src/AppDemoReel.tsx       คอมโพสูตร F ธีมมืด (การ์ด UI + พาดหัวสลับ + การ์ดราคา) — สาธิตแอป 9.53 วิ
template/src/appdemo-theme.ts       APPDEMO (สี) + APPDEMO_M (พิกัด/เวลา) ของสูตร F ธีมมืด
template/src/content/appdemo.json   เนื้อหาตัวอย่างสูตร F ธีมมืด (8 บีต · 286 เฟรม)
template/public/appdemo/desk.jpg    ภาพพื้นหลังบีต hero ของสูตร F ธีมมืด
template/src/PageAutoReel.tsx       คอมโพสูตร F ธีมสว่าง (เมนูซ้าย 15 รายการนิ่ง + เนื้อในเลื่อน + หน้าสรุปเมนู + การ์ดปิด) — 12.5 วิ
template/src/pageauto-theme.ts      PA (สีสว่าง) + PA_M (พิกัด/เวลา + sidebar) ของสูตร F ธีมสว่าง
template/src/content/pageauto.json  เนื้อหาตัวอย่างสูตร F ธีมสว่าง (9 บีต · 375 เฟรม · menu[] 15 รายการ)
template/public/pageauto/desk.jpg   ภาพพื้นหลังบีต hero ของสูตร F ธีมสว่าง
template/src/content/whatif.json   เนื้อหาตัวอย่างสูตร B (5 บีต)
template/src/content/whatif-voice.json  manifest ความยาวเสียงของสูตร B (สคริปต์เขียนให้)
template/src/Root.tsx              ลงทะเบียน composition WhatIfReel + AppDemoReel + PageAutoReel

assets/theme-whatif.tokens.json    ธีมสูตร B แบบ token
assets/theme-whatif.css            ธีมสูตร B แบบ CSS custom properties
assets/theme-handdrawn.tokens.json ธีมสูตร C แบบ token (สี/พิกัดแถบพาดหัว/เส้น/texture/คอนทราสต์)
assets/theme-handdrawn.css         ธีมสูตร C แบบ CSS custom properties + คลาส `.hd-*`
assets/theme.tokens.json           ดีไซน์สูตร A (อ้างอิงเท่านั้น — ไม่มีโค้ดในแพ็ค)
assets/theme.css                   ดีไซน์สูตร A แบบ CSS (อ้างอิง)

references/01-decode-reel.md       วิธีแกะคลิป (ใช้ได้ทุกสูตร)
references/02-style-spec.md        สเปกดีไซน์สูตร A (อ้างอิง ไม่มีโค้ด)
references/03-template-map.md      แผนที่ไฟล์สูตร B + สูตร F (2 ธีม) + แผนที่เดิมของสูตร A
references/04-verify.md            ตรวจงานเรนเดอร์ (คำสั่งใช้กับสูตร B)
references/05-theme.md             หลักคิดธีมกระดาษครีมสูตร A (อ้างอิง) + วิธีรีแบรนด์
references/06-motion.md            แพตเทิร์น motion (spring/interpolate/transform) ใช้ได้ทุกสูตร
references/07-what-if-longform.md  สูตร B: what-if ยาว 84 วิ (navy + diorama + ซับไทย/อังกฤษ) + บีต 13 + กับดัก
references/08-voice.md             ตั้ง key/voice, พากย์, manifest, ค่าใช้จ่าย, กับดัก
references/09-handdrawn-demo.md    สูตร C: ดรอว์มืออธิบายแอป 48 วิ (paper + ink + แถบเหลือง) + บีต 16 + วิธีวาดด้วย SVG
references/10-race-towers.md       สูตร D: ดวลเสาปีต่อปี 16.8 วิ (navy + เสา 2 ต้น + บับเบิ้ล + % รายปี) + บีต 6 + กับดัก 11 ข้อ
references/11-ev-charging-timelapse.md  สูตร E: AI timelapse ก่อสร้าง 29 วิ (ฟุตเทจ 3 ช็อต + คีย์เวิร์ดอังกฤษ + ภาพสินค้า) + บีต 7 + กับดัก 11 ข้อ
references/12-app-screen-demo.md  สูตร F: สาธิตแอป 9.5 วิ (การ์ด UI นิ่ง + พาดหัวสลับในช่อง + การ์ดราคา) + บีต 8 + พิกัด/สีที่วัดได้ + ธีมสว่าง + กับดัก 8 ข้อ

scripts/synth-voice.py             พากย์เสียงไทยด้วย ElevenLabs (stdlib) → mp3 + manifest
console/server.py                  สกิลคอนโซล: หน้าเว็บ stdlib อ่านเอกสาร/สั่งเรนเดอร์/ดู log/เล่นคลิป
console/static/                    หน้าเว็บ (HTML/CSS/JS ไม่ใช้ไลบรารีภายนอก)
console/README.md                  วิธีเปิด + ตัวเลือก + API ย่อ
```

## ข้อจำกัดที่ต้องบอกผู้ใช้เสมอ
- ตรวจด้วย **เฟรมนิ่ง** ไม่ใช่การดูเล่นทั้งเรื่อง — จังหวะ/เสียงยังต้องมีคนดูจริง
- ASR ไทย (whisper small) อ่านเพี้ยนบ่อย → ยึดข้อความบนจอเป็นหลัก
- คลิป 1080×1920 เว้นแถบล่าง 390px ให้ UI แพลตฟอร์ม (สูตร B: CTA จบก่อน y 1450; สูตร A อ้างอิงใช้ `strip.top = 1530`)
- สูตร C/D/E ไม่มีคอมโพเทมเพลตในแพ็ค — ต้องประกอบตามสเปกใน `09`/`10`/`11`
