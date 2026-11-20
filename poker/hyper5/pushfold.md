# Push/fold audit — Daily Hyper $3 — 2026/11/13

186 มือ · L4–L40 · ผล 114.2 bb · $3 NLHE

ตรวจทุก spot preflop ที่ hero ตัดสินใจด้วย stack ≤15bb หรือ all-in เทียบกับ Nash push/fold chart (ante 12% ของ BB, chip EV) แล้วประเมิน spot ที่ชาร์ตไม่ครอบคลุมด้วย chip-EV model

## สรุป

- all-in ทั้งหมด **15** มือ: open-shove 8 (อยู่นอกชาร์ต 0), call vs jam 4 (ถูก 3)
- open-shove ที่ **กว้างเกินชาร์ต**: ไม่มี
- fold ที่ชาร์ตบอกว่า shove ได้ (stack ≤15bb): 5 มือ — #116 7h Ad 11.3bb BTN (ชาร์ต 42%), #130 5h Td 7.3bb SB (ชาร์ต 78%), #145 Ts Qs 12.7bb HJ (ชาร์ต 25%), #157 4h 4c 8.5bb HJ (ชาร์ต 32%), #161 Qh Tc 8.6bb CO (ชาร์ต 35%)
- call vs jam ที่เสีย EV เกิน 0.5bb: 1 มือ — #65 8c Ah -1.9bb
- fold vs jam ที่ควร call (≤20bb, +0.5bb ขึ้นไป, heads-up): 5 มือ — #159 5s Ah 7.2bb +1.5bb, #80 Kd Qh 16.2bb +1.1bb, #156 6h Kc 8.6bb +0.9bb, #158 Tc 5c 8.4bb +0.8bb, #181 7d Qs 9.7bb +0.5bb

- spot ที่มีคน call all-in ไปก่อนแล้ว (multiway) ไม่ถูกนับในข้อบนเพราะ แบบจำลองประเมิน equity แบบ heads-up; ดู `poker/hyper5/icm.md`

## 1) มือ all-in ทั้งหมด

| # | Lvl | stack | ตำแหน่ง | มือ | spot | อ้างอิงชาร์ต | equity | EV | คำตัดสิน |
|---|---|---|---|---|---|---|---|---|---|
| #57 | L17 | 23.0bb | SB | 3s Ah | over-limp | ไม่ใช่ spot ชาร์ต | 35% | +2.03bb | ✅ +EV |
| #65 | L20 | 17.1bb | BB | 8c Ah | vs-shove | jam 31.0bb BTN | 40% (ต้อง 45%) | -1.89bb | ⚠️ ควร fold |
| #86 | L23 | 10.1bb | UTG | Kh Qh | open | 10bb LJ = 23.7% (อยู่) | 40% | +0.65bb | ✅ ในชาร์ต |
| #100 | L26 | 13.7bb | CO | Kh Qd | over-limp | ไม่ใช่ spot ชาร์ต | 40% | +1.52bb | ✅ +EV |
| #110 | L28 | 16.8bb | BB | 5s 5c | vs-raise | ไม่ใช่ spot ชาร์ต | 38% | +2.92bb | ✅ +EV |
| #118 | L30 | 8.8bb | UTG | Ad Kc | open | 9bb HJ = 31.5% (อยู่) | 59% | +2.40bb | ✅ ในชาร์ต |
| #132 | L32 | 5.5bb | CO | Qd Qs | vs-shove | jam 11.3bb HJ = 39% | 73% (ต้อง 41%) | +4.12bb | ✅ call ถูก |
| #152 | L36 | 8.6bb | UTG | Ac Kd | open | 9bb HJ = 31.5% (อยู่) | 58% | +2.35bb | ✅ ในชาร์ต |
| #154 | L36 | 9.5bb | SB | Ah Qs | vs-shove | jam 14.3bb HJ = 32% | 61% (ต้อง 43%) | +3.53bb | ✅ call ถูก |
| #160 | L37 | 6.6bb | BTN | Ac 9h | open | 7bb BTN = 49.6% (อยู่) | 39% | +1.36bb | ✅ ในชาร์ต |
| #166 | L38 | 5.6bb | CO | Ac 8d | open | 6bb CO = 41.5% (อยู่) | 37% | +1.05bb | ✅ ในชาร์ต |
| #169 | L38 | 6.3bb | SB | Th Td | vs-shove | jam 5.7bb BTN = 52% | 68% (ต้อง 39%) | +3.65bb | ✅ call ถูก |
| #176 | L39 | 9.1bb | BTN/SB | Ad 2h | open | 9bb SB = 73.5% (อยู่) | 35% | +1.26bb | ✅ ในชาร์ต |
| #182 | L39 | 8.6bb | BTN/SB | Ac 5c | open | 9bb SB = 73.5% (อยู่) | 38% | +1.37bb | ✅ ในชาร์ต |
| #186 | L40 | 8.2bb | BTN/SB | 8c Ac | open | 8bb SB = 75.6% (อยู่) | 39% | +1.40bb | ✅ ในชาร์ต |

## 2) fold ที่ชาร์ตบอกว่า shove ได้ (stack ≤15bb)

| # | Lvl | stack | ตำแหน่ง | มือ | ชาร์ต |
|---|---|---|---|---|---|
| #116 | L29 | 11.3bb | BTN | 7h Ad | 11bb BTN = 41.8% |
| #130 | L31 | 7.3bb | SB | 5h Td | 7bb SB = 78.3% |
| #145 | L35 | 12.7bb | HJ | Ts Qs | 13bb HJ = 24.9% |
| #157 | L37 | 8.5bb | UTG | 4h 4c | 8bb HJ = 32.1% |
| #161 | L37 | 8.6bb | CO | Qh Tc | 9bb CO = 35.4% |

## 3) call vs jam (ทุก spot ที่มีแบบจำลอง)

| # | Lvl | stack | ตำแหน่ง | มือ | jam จาก | ต้อง call | equity | EV | คำตัดสิน |
|---|---|---|---|---|---|---|---|---|---|
| #3 | L5 | 29.1bb | SB | 8c 9s | 14.9bb HJ | 45% | 35% | -3.10bb | ✅ fold ถูก |
| #4 | L5 | 28.5bb | BTN | 8s Ts | 35.4bb CO | 37% | 34% | -2.26bb | ✅ fold ถูก |
| #7 | L6 | 74.7bb | BB | Kd 8c | 11.9bb SB | 39% | 30% | -2.55bb | ✅ fold ถูก |
| #12 | L7 | 58.4bb | BB | 3h 2d | 18.3bb BTN | 42% | 26% | -6.48bb | ✅ fold ถูก |
| #14 | L8 | 47.2bb | BTN | 5s 9d | 32.0bb HJ | 39% | 28% | -9.36bb | ✅ fold ถูก |
| #30 | L12 | 23.0bb | BTN | Ad 4c | 9.9bb LJ | 31% | 35% | +0.97bb | ❌ fold ผิด (ควร call) |
| #31 | L12 | 19.9bb | CO | Kd Kh | 11.0bb SB | 37% | 74% | +8.57bb | ✅ call ถูก |
| #33 | L12 | 32.3bb | BB | Kh 9d | 8.6bb SB | 42% | 56% | +2.44bb | ❌ fold ผิด (ควร call) |
| #34 | L12 | 31.2bb | SB | 4d 4c | 10.2bb BTN | 39% | 41% | +0.44bb | ❌ fold ผิด (ควร call) |
| #39 | L14 | 22.5bb | BB | Ts 4c | 9.2bb HJ | 41% | 33% | -1.67bb | ✅ fold ถูก |
| #40 | L14 | 21.3bb | SB | Tc Kd | 11.4bb LJ | 44% | 42% | -0.51bb | ✅ fold ถูก |
| #44 | L15 | 18.1bb | BB | 2s 9d | 19.2bb SB | 39% | 26% | -5.77bb | ✅ fold ถูก |
| #46 | L15 | 20.6bb | BTN | 7s 5d | 12.0bb CO | 42% | 30% | -3.36bb | ✅ fold ถูก |
| #50 | L16 | 34.6bb | BB | 4h 2d | 22.2bb CO | 46% | 27% | -8.85bb | ✅ fold ถูก |
| #52 | L17 | 24.6bb | BTN | 2h 6h | 11.0bb LJ | 35% | 31% | -1.36bb | ✅ fold ถูก |
| #63 | L19 | 21.3bb | SB | Ad 2h | 6.8bb BTN | 35% | 36% | +0.01bb | ❌ fold ผิด (ควร call) |
| #65 | L20 | 17.1bb | BB | 8c Ah | 31.0bb BTN | 45% | 40% | -1.89bb | ⚠️ ควร fold |
| #67 | L20 | 36.6bb | BTN | Ts 9d | 11.3bb CO | 45% | 39% | -1.45bb | ✅ fold ถูก |
| #71 | L21 | 30.9bb | BB | 7s 8c | 17.4bb BTN | 45% | 33% | -4.49bb | ✅ fold ถูก |
| #72 | L21 | 29.8bb | SB | Jd 3s | 9.5bb BTN | 43% | 34% | -1.86bb | ✅ fold ถูก |
| #76 | L22 | 18.2bb | BB | 6c Qd | 8.8bb SB | 38% | 29% | -1.74bb | ✅ fold ถูก |
| #77 | L22 | 17.1bb | SB | 6c Qc | 12.4bb BTN | 45% | 41% | -0.92bb | ✅ fold ถูก |
| #80 | L22 | 16.2bb | HJ | Kd Qh | 11.9bb CO | 38% | 42% | +1.10bb | ❌ fold ผิด (ควร call) |
| #84 | L23 | 10.4bb | CO | 9d 5h | 10.1bb HJ | 45% | 32% | -2.89bb | ✅ fold ถูก |
| #94 | L25 | 20.4bb | CO | Kc 8c | 4.7bb LJ | 40% | 44% | +0.54bb | ❌ fold ผิด (ควร call) |
| #102 | L27 | 22.5bb | BB | 2s Jc | 10.9bb CO | 43% | 33% | -2.23bb | ✅ fold ถูก |
| #121 | L30 | 11.2bb | BTN | 8c Kd | 4.5bb HJ | 40% | 41% | +0.20bb | ❌ fold ผิด (ควร call) |
| #131 | L31 | 6.7bb | BTN | 2c Kh | 7.0bb HJ | 42% | 36% | -0.96bb | ✅ fold ถูก |
| #132 | L32 | 5.5bb | CO | Qd Qs | 11.3bb HJ | 41% | 73% | +4.12bb | ✅ call ถูก |
| #133 | L32 | 13.0bb | HJ | Qc 6c | 5.8bb LJ | 41% | 40% | -0.25bb | ✅ fold ถูก |
| #136 | L32 | 13.7bb | SB | Qd 2h | 10.5bb CO | 44% | 32% | -2.57bb | ✅ fold ถูก |
| #139 | L33 | 15.2bb | UTG | 9s 9h | 5.3bb CO | 24% | 50% | +3.17bb | ✅ call ถูก |
| #141 | L33 | 21.2bb | SB | Kd 2d | 10.6bb HJ | 44% | 39% | -1.14bb | ✅ fold ถูก |
| #149 | L35 | 11.2bb | SB | 9c Ah | 16.3bb BTN | 41% | 39% | -0.54bb | ✅ fold ถูก |
| #153 | L36 | 10.6bb | BB | Qc 8h | 12.9bb HJ | 33% | 37% | +0.86bb | ❌ fold ผิด (ควร call) |
| #154 | L36 | 9.5bb | SB | Ah Qs | 14.3bb HJ | 43% | 61% | +3.53bb | ✅ call ถูก |
| #155 | L36 | 10.2bb | BTN | Jh 3h | 7.4bb CO | 43% | 37% | -1.01bb | ✅ fold ถูก |
| #156 | L37 | 8.6bb | CO | 6h Kc | 1.6bb HJ | 27% | 45% | +0.89bb | ❌ fold ผิด (ควร call) |
| #158 | L37 | 8.4bb | BB | Tc 5c | 5.0bb SB | 37% | 44% | +0.78bb | ❌ fold ผิด (ควร call) |
| #159 | L37 | 7.2bb | SB | 5s Ah | 6.5bb BTN | 40% | 51% | +1.52bb | ❌ fold ผิด (ควร call) |
| #163 | L37 | 8.4bb | BB | Th Jc | 30.1bb BTN | 41% | 44% | +0.47bb | ❌ fold ผิด (ควร call) |
| #164 | L38 | 6.3bb | SB | 6s 8d | 28.1bb CO | 40% | 35% | -0.71bb | ✅ fold ถูก |
| #168 | L38 | 7.5bb | BB | 2c 3c | 4.2bb SB | 34% | 35% | +0.08bb | ❌ fold ผิด (ควร call) |
| #169 | L38 | 6.3bb | SB | Th Td | 5.7bb BTN | 39% | 68% | +3.65bb | ✅ call ถูก |
| #172 | L39 | 12.1bb | BB | Ad 8h | 15.9bb SB | 40% | 37% | -0.68bb | ✅ fold ถูก |
| #175 | L39 | 10.2bb | BB | 2s Qc | 35.4bb SB | 44% | 42% | -0.55bb | ✅ fold ถูก |
| #179 | L39 | 9.7bb | BB | 6h 9c | 35.9bb SB | 44% | 38% | -1.09bb | ✅ fold ถูก |
| #181 | L39 | 9.7bb | BB | 7d Qs | 35.9bb SB | 44% | 47% | +0.52bb | ❌ fold ผิด (ควร call) |

## ข้อจำกัด

- chart = chip EV ล้วน ไม่มี ICM → ช่วงใกล้เงินควรแคบกว่าที่ชาร์ตบอก
- spot re-shove / 4-bet / iso ใช้สมมติฐาน calling range + fold equity ที่ตั้งไว้ใน `poker/pushfold.py` ไม่ใช่ solver
- equity เป็น Monte-Carlo (±~1%)
