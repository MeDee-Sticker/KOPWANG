<!--
เทมเพลต AGENTS.md สำหรับ repo ลูก — ก๊อปไปวางที่ root ของ repo นั้น:
  cp ~/work/templates/repo-AGENTS.md <repo>/AGENTS.md
แล้วลบ comment นี้ + แทนทุก <...> ด้วยของจริง
กติกากลางที่ใช้ร่วมทุก repo ไม่ต้องเขียนซ้ำ — อยู่ใน ~/work/AGENTS.md แล้ว
-->

# AGENTS.md — <ชื่อ repo>

<repo นี้ทำอะไร 1–2 บรรทัด> — stack: <Next.js / Python / …> — path ใน home repo: `~/work/<path>`

อยู่ทีมเดียวกับ repo อื่นใน `~/work` — กติกากลาง (ห้าม commit/push เอง, อ่าน AGENTS.md ของ repo ก่อนแก้, pull + clean ก่อนงานข้าม repo) อยู่ใน `~/work/AGENTS.md` ไม่ต้องเขียนซ้ำที่นี่

## คำสั่งที่ใช้บ่อย

รันให้ผ่านก่อนบอกว่างานเสร็จ — ถ้าคำสั่งไหนรันไม่ได้ ให้บอกว่า "ไม่ได้รัน" อย่าเดาว่าผ่าน

| งาน | คำสั่ง |
| --- | --- |
| ติดตั้ง dependencies | `<npm ci>` |
| dev server | `<npm run dev>` (port `<3000>`) |
| build | `<npm run build>` |
| test | `<npm test>` |
| test เฉพาะไฟล์ | `<npm test -- path/to/file>` |
| lint / typecheck | `<npm run lint && npx tsc --noEmit>` |
| format | `<npx prettier --write .>` |

## สิ่งที่ห้ามแตะ

- `<migrations/>` — schema เปลี่ยนผ่าน PR แยกเท่านั้น
- `<.env*>` — ห้ามอ่าน/แก้/commit ใช้ `.env.example` เป็นรายการ key
- `<ไฟล์ที่ generate>` — แก้ที่ source แล้ว generate ใหม่ ห้ามแก้มือ
- `<dependency version>` — อย่า upgrade เองนอกจากเป็นงานนั้นโดยตรง และอย่าแตะ lockfile โดยไม่จำเป็น
- `<config production>` — ต้องให้เจ้าของ repo อนุมัติก่อน
- `<vendor/ , dist/ , build/>` — output ที่ generate ขึ้นมา

## โครงสร้างโปรเจกต์

```
<repo>/
├── src/          # โค้ดหลัก — <อธิบาย>
│   ├── app/      # <…>
│   └── lib/      # <…>
├── tests/        # <unit / integration>
├── scripts/      # <deploy / migrate / seed>
└── docs/         # <…>
```

- จุดเริ่มอ่าน: `<src/index.ts>`
- โค้ดใหม่วางที่ `<src/features/<name>/>` ตาม pattern เดิม — อย่าตั้งโฟลเดอร์ใหม่เองถ้าไม่จำเป็น

## สภาพแวดล้อม / บริการที่ต้องรัน

- env: ก๊อป `.env.example` → `.env` แล้วเติม `<KEY_A>`, `<KEY_B>` (ค่าจริงขอจาก `<คน>`)
- ต้องมี `<postgres / redis>` ก่อน: `<docker compose up -d db>`
- gotcha: `<เช่น test ต้องใช้ DB จริง / build ต้องมี env / ต้องรันบน Node <version>>`

## ใครดูแล

- owner: `<ชื่อ> (<@handle>)` — ถามก่อนตัดสินใจเรื่อง `<สถาปัตยกรรม / ค่าใช้จ่าย / การเปลี่ยน API>`
