# 08 — เสียงพากย์ด้วย ElevenLabs

เสียงพากย์เป็น **ขั้นเสริม** ไม่ใส่ก็เรนเดอร์ได้ แต่ถ้าจะให้คลิปมีคนเล่า ต้องทำ 3 อย่าง:
ได้ key → พากย์เป็นไฟล์ mp3 → เขียน manifest ที่เทมเพลตอ่าน

## 1) เตรียม key + voice
สมัคร [elevenlabs.io](https://elevenlabs.io) → สร้าง API key แล้วใส่ `.env` ที่ **รากโปรเจกต์ Remotion**
(ไม่ใช่ในแพ็คสกิล) — ห้าม commit ไฟล์นี้ ใส่ใน `.gitignore`

```dotenv
ELEVENLABS_API_KEY=...
ELEVENLABS_VOICE_ID=...
ELEVENLABS_MODEL=eleven_v3
```

ดู `voice_id` ที่บัญชีมีอยู่:
```bash
python scripts/synth-voice.py --voices
```

| ตัวแปร | จำเป็น | หมายเหตุ |
|---|---|---|
| `ELEVENLABS_API_KEY` | ✅ | ส่งเป็น header `xi-api-key` |
| `ELEVENLABS_VOICE_ID` | ✅ | ใช้เสียงคนไหน (ของบัญชีตัวเอง/ไลบรารี) |
| `ELEVENLABS_MODEL` | — | ค่าเริ่มต้น `eleven_v3` |

**โมเดล**: ไทยไม่อยู่ในชุดภาษาของ `eleven_multilingual_v2` → ต้อง `eleven_v3` ขึ้นไป
สคริปต์ใส่ `language_code: "th"` ให้ (ยกเว้น multilingual_v2) และปรับ `voice_settings`
ให้เข้ากับ v3 (stability รับแค่ 0.0/0.5/1.0, ไม่ส่ง style/speaker_boost — ส่งไปจะโดน 422)

## 2) พากย์
```bash
# ดูก่อนว่าจะพากย์ช่วงไหน (ไม่เรียก API, ไม่เขียน manifest)
python scripts/synth-voice.py --formula WhatIfReel --dry-run

# พากย์จริง (เฉพาะเรื่องเริ่มต้น)
python scripts/synth-voice.py                      # ค่าเริ่มต้น = WhatIfReel (สูตร B)
python scripts/synth-voice.py --formula WhatIfReel # สูตร B

# เลือกเรื่อง / ทำทั้งหมด / พากย์ใหม่ทับแคช
python scripts/synth-voice.py --only my-slug other-slug
python scripts/synth-voice.py --all
python scripts/synth-voice.py --formula WhatIfReel --fresh
```

สคริปต์เก็บไฟล์ที่ `public/voice/<slug>/01.mp3, 02.mp3, …` และ **แคชไว้** — มีไฟล์แล้วข้าม
เว้นแต่สั่ง `--fresh` (ประหยัดโควตาเมื่อแก้แค่ฉากเดียว: ลบเฉพาะไฟล์ของฉากนั้นแล้วรันใหม่)

ข้อความที่ส่งไปพากย์:
- สูตร B → `beats[].punch` (ไทย) เว้นแต่ใส่ `beats[].spoken` เพื่อกำหนดถ้อยคำเอง

## 3) manifest ที่เทมเพลตอ่าน
| สูตร | ไฟล์ | รูปแบบ |
|---|---|---|
| B `WhatIfReel` | `src/content/whatif-voice.json` | `{ "fps": 30, "stories": { "<slug>": [{ "audio": "voice/<slug>/01.mp3", "dur": 5.92 }] } }` |

- **สูตร B**: `WhatIfReel.resolveBeats()` ใช้ `max(beat.frames, dur×fps + 6)` — บีตยืดตามเสียง ไม่ตัดคำท้าย
- สูตร A ไม่มีในแพ็คแล้ว — รูปแบบ `voice.json` เดิมดูได้ใน `references/02-style-spec.md`/`03-template-map.md` (อ้างอิง)
- ไม่มี entry ของ slug ไหน = เรื่องนั้นใช้ความยาวจาก content ตามเดิม

## ค่าใช้จ่ายและความปลอดภัย
- ElevenLabs คิดตาม **จำนวนตัวอักษร** ที่ส่งไปพากย์ → `--dry-run` ก่อนทุกครั้งกับเรื่องใหม่
- อย่าใส่ key ลงไฟล์ใน `public/` หรือ manifest — `.env` ที่รากโปรเจกต์เท่านั้น
- โคลนเสียงคนอื่นต้องมีสิทธิ์ในเสียงนั้น (ข้อกำหนดของ ElevenLabs) — ใช้เสียงตัวเอง/ไลบรารีที่ได้รับอนุญาต
- ไฟล์ mp3 อยู่ใต้ `public/` → ติดไปกับ build ด้วย ถ้าไม่อยากแจก ให้ลบ `public/voice/` ก่อนแพ็ก

## ตรวจว่าเสียงเข้าจริง
```bash
ffmpeg -v error -i out/whatif.mp4 -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
# ต้องเห็น mean_volume ประมาณ -20 dB ไม่ใช่ -91 dB (เงียบสนิท)
```
ฟังจริงอย่างน้อย 1 คลิป — ตรวจการออกเสียงคำอังกฤษปนไทย ชื่อแบรนด์ และวรรคตอน

## กับดักที่เจอ
| อาการ | สาเหตุ | แก้ |
|---|---|---|
| `401` | key ผิด/หมดอายุ หรือ `.env` อยู่ผิดที่ | วาง `.env` ที่รากโปรเจกต์ (ที่เดียวกับ `package.json`) |
| `422` ตอนใช้ `eleven_multilingual_v2` | โมเดลไม่รองรับไทย/ส่ง `language_code` ไม่ได้ | เปลี่ยนเป็น `eleven_v3` (สคริปต์จัดการให้แล้ว) |
| `422` เรื่อง `stability` | v3 รับเฉพาะ 0.0/0.5/1.0 | สคริปต์ปัดให้ค่าที่ใกล้ที่สุดแล้ว — อย่าตั้ง 0.45 เองใน v3 |
| เสียงจบแล้วภาพตัดทันที | ไม่มีที่ว่างท้ายบีต | `TAIL_FRAMES` ใน `WhatIfReel.tsx` (ค่าเริ่มต้น 6 เฟรม = 0.2 วิ) |
| คลิปยาวขึ้นหลังจากพากย์ | ความยาวมาจากเสียงจริง ไม่ใช่ `frames` ใน content | ตั้งใจให้เป็นแบบนั้น — ตรวจ `setupDuration` ใน Remotion Studio |
| `ไม่พบ ffprobe` | ไม่มี ffmpeg ใน PATH | ติดตั้ง ffmpeg หรือใช้ `npx remotion ffprobe` |
