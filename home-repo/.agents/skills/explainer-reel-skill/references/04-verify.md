# 04 — ตรวจงานเรนเดอร์ (verify)

> **สถานะ:** คำสั่งด้านล่างใช้กับ **สูตร B (WhatIfReel)** ซึ่งเป็นเทมเพลตที่ติดตั้งจริง
> เช็กลิสต์ของสูตร A ย้ายไปอยู่ท้ายไฟล์ในฐานะข้อมูลอ้างอิงดีไซน์ (ไม่มีคอมโพให้เรนเดอร์แล้ว)

## ลำดับที่ใช้จริง — สูตร B
```bash
# 1) typecheck ก่อนเรนเดอร์ทุกครั้ง
npx tsc --noEmit

# 2) เรนเดอร์
npx remotion render WhatIfReel out/whatif.mp4 --log=error

# 3) สเปกไฟล์ที่ได้
ffprobe -v error -show_entries format=duration,size \
        -show_entries stream=codec_name,width,height,codec_type \
        -of default=noprint_wrappers=1 out/whatif.mp4

# 4) มีเสียงจริงไหม (ถ้าพากย์แล้ว — สูตร B ใช้ whatif-voice.json)
ffmpeg -v error -i out/whatif.mp4 -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
#    เงียบสนิทจะได้ mean_volume ≈ -91 dB → แปลว่าเสียงไม่เข้า (ดู references/08-voice.md)
ffprobe -v error -select_streams a -show_entries stream=codec_name,channels,sample_rate \
        -of default=noprint_wrappers=1 out/whatif.mp4

# 5) เฟรมนิ่ง 3–4 จุด (ต้น/กลาง/ท้าย) + contact sheet
ffmpeg -v error -y -ss 2  -i out/whatif.mp4 -frames:v 1 -vf scale=480:-1 out/f-a.png
ffmpeg -v error -y -ss 32 -i out/whatif.mp4 -frames:v 1 -vf scale=480:-1 out/f-b.png
ffmpeg -v error -y -ss 64 -i out/whatif.mp4 -frames:v 1 -vf scale=480:-1 out/f-c.png
ffmpeg -v error -y -i out/f-a.png -i out/f-b.png -i out/f-c.png \
  -filter_complex "hstack=inputs=3,scale=1450:-1" out/contact.jpg
```

## สิ่งที่ต้องเห็นในเฟรม — สูตร B
- [ ] พื้น navy เต็มเฟรม ไม่มีขอบขาว/แถบแปลก
- [ ] พาดหัวไทยอ่านออก ไม่ล้นขอบ และไม่ทับกริด/เกจ
- [ ] ซับอังกฤษอยู่ใต้พาดหัว ไม่ทับ UI ล่าง
- [ ] ตัดแข็งทุกบีต ไม่มี fade (ดู contact sheet: ทุกบีตเปลี่ยนชัด)
- [ ] ปุ่ม/การ์ด CTA จบก่อน y 1450 (ไม่มีอะไรไปอยู่ใต้แถบไลก์/คอมเมนต์)
- [ ] แถบล่าง ~390px ว่าง
- [ ] ตัวเลขบนกริด/เกจ ตรงกับคำที่พากย์ในบีตนั้น

## กับดักที่เคยเจอ
| อาการ | สาเหตุ | แก้ |
|---|---|---|
| ฟอนต์ไม่เปลี่ยนตามที่ตั้ง | ประกาศ family ไม่ตรงกับที่ `fonts.ts` โหลด | ใช้ `FONTS.thai` ค่าเดียวกันทั้งสองที่ |
| ตัวหนาไม่ขึ้นกับ variable font | ไม่ได้ประกาศ `weight: "100 900"` ตอน `new FontFace` | ใส่ช่วง weight ให้ครบ |
| ข้อความกระพริบ/หายตอนเรนเดอร์ | ฟอนต์โหลดไม่ทัน | `delayRender` + `continueRender` (มีอยู่ในเทมเพลต) |
| บีตสั้นกว่าคำพากย์ | ไม่ได้อ่าน `whatif-voice.json` | ใช้ `resolveBeats()` ที่ยืดบีตตาม `dur` |
| `Fontconfig error: Cannot load default config file` | ffmpeg บน Windows ไม่มี config | **ไม่เป็นไร** เป็น warning ของ drawtext ไม่กระทบผล |

## ข้อจำกัดที่ต้องรายงานผู้ใช้
- การตรวจด้วยเฟรมนิ่งไม่เท่ากับการดูเล่นทั้งเรื่อง — จังหวะ/การอ่านซับ/เสียง ต้องมีคนดู
- ถ้าใช้ ASR ไทย ข้อความอาจเพี้ยน → ต้องเทียบกับข้อความบนจอ

---

## สูตร A (อ้างอิงดีไซน์ — ไม่มีคอมโพในแพ็ค)

ถ้าสร้าง `ExplainerReel` เองตาม `02`/`03`/`05` ให้ตรวจแบบนี้:

```bash
npx remotion render ExplainerReel out/explainer.mp4 \
  --props='{"storySlug":"example-6beats","steps":["จุดตั้งต้น","ตัวเลขสำคัญ","ข้อสรุป"]}' --log=error
ffprobe -v error -show_entries format=duration,size \
        -show_entries stream=codec_name,width,height,codec_type \
        -of default=noprint_wrappers=1 out/explainer.mp4
ffmpeg -v error -y -ss 2  -i out/explainer.mp4 -frames:v 1 -vf scale=480:-1 out/f-a.png
ffmpeg -v error -y -ss 20 -i out/explainer.mp4 -frames:v 1 -vf scale=480:-1 out/f-b.png
ffmpeg -v error -y -ss 34 -i out/explainer.mp4 -frames:v 1 -vf scale=480:-1 out/f-c.png
```

- [ ] พาดหัว navy ขึ้นบรรทัดพอดี ไม่ล้นขอบ 940px
- [ ] ขีดคาด 460px อยู่ใต้พาดหัว ชิดกลาง
- [ ] พาดหัวรองแดงไม่ทับเวที (stage เริ่มที่ y 452)
- [ ] tracker: ช่องที่ผ่านแล้วมี **ภาพย่อ + ถูกเขียว**, ช่องปัจจุบันเส้นประแดง, ช่องที่เหลือเส้นประเทา
- [ ] ไม้กั้นเปิด (เขียว เงยขึ้น) ครบตามจำนวนด่านที่ผ่าน — **ช่องที่ 3 ต้องได้เห็นก่อนคลิปจบ**
- [ ] ซับอยู่เหนือ tracker ไม่ทับ (caption top 1100, tracker 1256)
- [ ] วรรณยุกต์ไทยในซับไม่ถูกขอบดำกลืน (ถ้าดูขาด → ลด stroke 9px → 8px หรือเพิ่ม lineHeight)
- [ ] แถบล่าง 390px ว่าง (ไม่มีเนื้อหาสำคัญไปอยู่ใต้ `strip.top = 1530`)

| อาการ | สาเหตุ | แก้ |
|---|---|---|
| ช่อง tracker ช่องที่ 3 ไม่ยอมเติม | `groupEnds` ใช้ `starts + frames` ของฉากสุดท้าย = จบพร้อมคลิปพอดี | ฉากสุดท้ายใช้ `starts[index]` แทน |
| โลโก้สีขาวหายไปบนพื้นครีม | วางโลโก้ `chip: false` บนพื้นขาว/โปร่ง | ใส่พื้น `PAPER.navy` รอง |
