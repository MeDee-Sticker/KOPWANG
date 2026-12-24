# 01 — แกะคลิปอ้างอิง (decode the reel)

เป้าหมาย: ได้ **ตัวเลขจริง** ก่อนเขียนโค้ด — สเปกเฟรม, fps, ความยาว, จำนวนคัต, บีต/จังหวะ, พาเลตต์,
ตำแหน่งพาดหัว/ซับ/tracker และข้อความที่พูด (ไว้ทำซับ)

## 1. ดาวน์โหลด
```bash
# ถ้า yt-dlp ไม่มีใน PATH แต่มีเป็นโมดูลของ python
python -m yt_dlp -f "bv*+ba/b" -o "tmp-reel/%(id)s.%(ext)s" "<URL ของรีล>"
```
> ไฟล์ FB/Meta ได้มาบ่อยเป็น AV1 + HE-AAC ก็ปกติ — ffmpeg ถอดได้ทั้งหมด

## 2. วัดสเปก
```bash
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration \
        -show_entries format=duration,size -of default=noprint_wrappers=1 "<file>.mp4"
```
บันทึก: กี่×กี่, fps, ความยาวรวม, มี audio กี่แชนแนล

## 3. วัดเสียง
```bash
ffmpeg -v error -i "<file>.mp4" -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
# หาช่วงเงียบ (ดูว่ามี beat ที่ "ตัดเสียง" จริงไหม)
ffmpeg -v error -i "<file>.mp4" -af silencedetect=noise=-35dB:d=0.4 -f null - 2>&1 | tail -20
```
ค่าที่ได้จากรีลต้นฉบับ: mean −17.4 dB, peak −0.9 dB (เสียงดังแน่น ไม่มีช่วงเงียบ)

## 4. หาคัต
```bash
ffmpeg -v error -i "<file>.mp4" -vf "scdet=threshold=8,showinfo" -f null - 2>&1 | grep -c "lavfi.scd"
```
ต้นฉบับที่แกะ: **ไม่มีคัตเลย** = คลิปเดียวจบ อาศัยการเปลี่ยน state บนจอ (tracker/ไม้กั้น/พาดหัว) แทนการตัดต่อ
→ เทมเพลตจึงใช้ `Sequence` ต่อฉากแบบไม่มี transition

## 5. Contact sheet ทุก 1 วิ
```bash
ffmpeg -v error -y -i "<file>.mp4" -vf "fps=1,scale=270:-1,tile=8x3:padding=6:color=white" sheet.jpg
```
อ่านซ้าย→ขวา บน→ล่าง ได้แผนที่เวลา: บีตไหนเริ่มกี่วิ, tracker เติมช่องไหนตอนไหน, พาดหัวเปลี่ยนคำตรงไหน
(ของจริงใช้ 2 แผ่น: 0–11 วิ และ 11–19 วิ เพื่อให้เห็นรายละเอียด)

## 6. ซูมเฟรมสำคัญ
```bash
ffmpeg -v error -y -ss 2.0 -i "<file>.mp4" -frames:v 1 still-hook.png
ffmpeg -v error -y -i still-hook.png -vf "crop=1080:330:0:130" head.png     # พาดหัว
ffmpeg -v error -y -i still-hook.png -vf "crop=1080:300:0:1040" cap.png     # ซับ
ffmpeg -v error -y -i still-hook.png -vf "crop=1080:260:0:1240" trk.png     # tracker
```
จด: ขนาดตัวอักษร (วัดจากความสูงตัวอักษร ÷ 0.7), ตำแหน่ง x/y, ความหนาขอบซับ, สี

## 7. พาเลตต์
เลือกสีจากพิกเซลจริงของ still (ตาเปล่าหรือ eyedropper) — ของจริงได้:
`#F2F0E4` พื้นกระดาษ · `#1E2840` navy · `#D85038` แดงอิฐ · `#30A888` เขียวมิ้นต์ · `#FFD54A` เหลืองไฮไลต์

## 8. ถอดเสียง (ASR) — ระวัง
```bash
# faster-whisper / whisper: โมเดล small พอสำหรับจับ "บีต" ไม่พอสำหรับคำต่อคำ
python asr.py "<file>.mp4" small > asr.json
```
ASR ไทยอ่านเพี้ยนบ่อย (ตัวอย่างจริง: "สาธิต" → "สาริต") → **ยึดข้อความบนหน้าจอเป็นหลัก**
ใช้ ASR แค่ยืนยันจำนวนบีตและลำดับเนื้อหา

## 9. สรุปเป็นตารางบีต
| บีต | เวลา | สิ่งที่เปลี่ยนบนจอ | ข้อความ |
|---|---|---|---|
| hook | 0–2 | พาดหัวโผล่ + ขีดคาดวิ่ง | … |
| ด่าน 1 | 2–6 | tracker ช่อง 1 เติม + ไม้กั้น 1 เปิด | … |
| … | | | |

ตารางนี้คือ input ของสเปก — `references/07-what-if-longform.md` (สูตร B), `references/09-handdrawn-demo.md` (สูตร C),
`references/10-race-towers.md` (สูตร D) — และของ `content/whatif.json` (สูตร B)
(`references/02-style-spec.md` เป็นสเปกดีไซน์สูตร A แบบอ้างอิง ไม่มีโค้ดให้รัน)
