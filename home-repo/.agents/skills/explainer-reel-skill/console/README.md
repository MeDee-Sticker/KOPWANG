# สกิลคอนโซล (ในแพ็ค explainer-reel-skill)

หน้าเว็บในเครื่องสำหรับ **อ่านเอกสารสกิล → สั่งเรนเดอร์สูตร B (`WhatIfReel`) → ดู log/ความคืบหน้า → เล่น/ดาวน์โหลดคลิป**
ใช้แค่ Python standard library (ไม่ต้อง `pip install`) และไม่ต้องต่ออินเทอร์เน็ต
สูตร A (ExplainerReel) ถูกถอดออกจากคอนโซลและเทมเพลตแล้ว — เหลือเอกสารดีไซน์ไว้ใน `references/`

## เปิดใช้บรรทัดเดียว

```bash
# macOS / Linux
python3 explainer-reel-skill/console/server.py --project /path/to/remotion-project --open
```

```bat
:: Windows
python explainer-reel-skill\console\server.py --project C:\path\to\remotion-project --open
```

แล้วเปิด <http://127.0.0.1:8901> (ถ้าใส่ `--open` เบราว์เซอร์จะเปิดให้เอง)

**ต้องระบุโปรเจกต์เองทุกครั้ง** ด้วย `--project /path/to/remotion-project` หรือ env `SKILL_PROJECT`
เซิร์ฟเวอร์จะไม่เดินหาโปรเจกต์จากตำแหน่งของแพ็ค/cwd ให้อีกแล้ว เพื่อไม่ให้ไปเรนเดอร์ในโปรเจกต์
อื่นโดยไม่ตั้งใจ — ถ้าไม่ระบุ หน้าเว็บจะอ่านเอกสารได้ แต่ปุ่มเรนเดอร์จะถูกปิด

## ตัวเลือก

| ธง | ความหมาย |
| --- | --- |
| `-p`, `--project` | โฟลเดอร์โปรเจกต์ Remotion ปลายทาง |
| `--port` | พอร์ต (ค่าเริ่มต้น 8901, หรือ env `SKILL_CONSOLE_PORT`) |
| `--host` | ที่อยู่ที่ bind (ค่าเริ่มต้น `127.0.0.1` — อย่าเปิดสู่วงนอก) |
| `--open` | เปิดเบราว์เซอร์ให้อัตโนมัติ |

## ทำอะไรได้

- **สั่งงาน** — สูตรเดียวที่ใช้ได้คือ `WhatIfReel` (สูตร B) → เลือกเรื่องจาก `src/content/whatif.json`

  แล้วตั้งชื่อไฟล์, เรนเดอร์ทั้งคลิป หรือติ๊ก "ทดสอบเร็ว" (90 เฟรมแรก), ดู log Remotion สด ๆ, ดูเฟรมนิ่ง
- **เอกสาร** — อ่าน `SKILL.md`, `references/01–09`, `assets/theme*.css`, `assets/theme*.tokens.json`
- **คลังคลิป** — ไฟล์ `.mp4` ใน `out/` ของโปรเจกต์ เล่นในหน้าเว็บและดาวน์โหลดได้

## สิ่งที่เครื่องปลายทางต้องมี

- Python 3.10+ (ไม่ต้องติดตั้งแพ็กเกจเพิ่ม)
- โปรเจกต์ Remotion ที่ติดตั้งเทมเพลตแล้ว (`bash install.sh /path/to/project`) + `node_modules`
- `npx` ใน PATH (ใช้ `npx remotion ...`)

ถ้ายังไม่เชื่อมโปรเจกต์หรือยังไม่มีเนื้อหา หน้าเว็บจะขึ้นคำเตือนและปิดปุ่มเรนเดอร์ไว้
(อ่านเอกสารได้ปกติ)

## API ย่อ

```
GET  /api/state          เอกสาร + compositions (แต่ละสูตรพร้อมเรื่อง) + คลิป + ข้อมูลโปรเจกต์
GET  /api/doc?path=...   อ่านเอกสารในรายการ DOCS
POST /api/render         {"composition":"WhatIfReel","slug","name","frames":90|0}
GET  /api/job?id=...     สถานะ + log + url ของผลลัพธ์
POST /api/still          {"composition":"…","slug","frame"} → jpg
GET  /media/<file>       ไฟล์ใน out/ (รองรับ Range)
GET  /fonts/<file>       Noto Sans Thai (จากโปรเจกต์ หรือ assets/fonts ของแพ็ค)
```

`composition` ไม่ใส่ = `WhatIfReel` — ถ้าส่งชื่อสูตรอื่น API ตอบ 400 พร้อมรายชื่อที่ใช้ได้

งานเรนเดอร์เก็บใน memory — รีสตาร์ทเซิร์ฟเวอร์แล้วประวัติงานหาย แต่ไฟล์ใน `out/` ยังอยู่
