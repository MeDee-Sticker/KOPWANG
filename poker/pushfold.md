# Push/fold audit — 14 มือ all-in (Daily Turbo 5 · 205 hands)

ตรวจทุก spot preflop ที่ hero all-in (14 มือ) และทุก spot ที่ hero fold ตอน stack ≤ 15bb เทียบกับ **Nash push/fold chart 12.5% ante** (9-handed, chip EV) — ante ของทัวร์นาเมนต์นี้คือ 50/400 = 12.5% ของ BB พอดี

## สรุปคำตอบ

- **ไม่มี shove ไหนกว้างเกินชาร์ต** ใน 14 มือ: 5 มือที่เป็น open-shove อยู่ ในชาร์ตทั้งหมด (ส่วนใหญ่เป็น threshold hand ของ range ไม่ใช่ premium) ส่วนอีก 9 มือไม่ใช่ spot open-shove (re-shove / call vs jam / 4-bet shove) แต่ก็ไม่มีมือไหนด้อยกว่ามาตรฐาน

- **ไม่มี shove ไหนแคบเกิน** — ทุกมือที่ jam ควร jam จริง

- จุดที่คลาดมาตรฐานคือ 3 มือ deep stack ที่ไม่ใช่ push/fold: **#29** (4-bet shove JJ 35bb), **#26** (over-limp shove KTs 17bb) และ **#30** (iso-shove AQo 66bb) — ทั้งสาม chip-EV บวก แต่เป็น line ที่ variance สูง/ไม่ใช่ทรงมาตรฐาน

- **leak อยู่ฝั่ง fold ไม่ใช่ฝั่ง shove**: มี 2 open-fold ที่ชาร์ตบอกให้ shove และ มี missed call vs jam ที่ชัดเจนที่สุดคือ **#144 88 (14.6bb) เจอ jam 10bb** (ต้องการ 36%, มี 58% = ทิ้งไป ~5.0bb)


## วิธีตรวจ

- ชาร์ต: PokerCoaching push/fold charts — 12.5% ante (Nash, 9-handed, chip EV). ใช้แท็บ 12.5% ante เพราะ ante ที่โต๊ะนี้คือ 12.5% ของ BB

- ชาร์ตเป็น 9-handed แต่โต๊ะเรา 6–8 handed → จับคู่ *ตำแหน่งตามจำนวนคนที่ยัง act อยู่ข้างหลัง* ไม่ใช่ชื่อตำแหน่ง:


| คนที่ act หลัง hero | 8-max ของเรา | ที่ใช้ในชาร์ต |
|---|---|---|
| 7 | UTG | UTG+1 |
| 6 | UTG+1 | UTG+2 |
| 5 | LJ / UTG(6-max) | LJ |
| 4 | HJ | HJ |
| 3 | CO | CO |
| 2 | BTN | BTN |
| 1 | SB | SB |

- equity คำนวณด้วย Monte-Carlo 5,000 ครั้ง/spot จาก `poker/equity.py`

- spot ที่ชาร์ตไม่ครอบคลุม (re-shove, call vs jam, 4-bet shove) ประเมินด้วย chip-EV model: pot จริง + สมมติฐาน calling range ของคู่ต่อสู้ และ fold equity (ดูข้อจำกัดท้ายไฟล์)


## 1) 14 มือ all-in

| # | Lvl | stack | ตำแหน่ง | มือ | spot | อ้างอิงชาร์ต | equity | EV | คำตัดสิน |
|---|---|---|---|---|---|---|---|---|---|
| #18 | L8 | 8.9bb | BB | Qd Ac | vs-3bet | — (BB ไม่มี open-shove ในชาร์ต) | 38% | +2.99bb | ✅ +EV |
| #26 | L9 | 17.1bb | BB | Ts Ks | over-limp | — (BB ไม่มี open-shove ในชาร์ต) | 36% | +2.87bb | ✅ +EV |
| #29 | L9 | 38.1bb | UTG | Jh Jc | 4bet | ไม่ใช่ spot ชาร์ต | 43% | +4.19bb | ✅ +EV |
| #30 | L10 | 66.6bb | BB | Qs Ac | iso | ไม่ใช่ spot ชาร์ต | 40% | +18.54bb | ✅ chip-EV บวก (variance สูง) |
| #84 | L19 | 19.2bb | BB | Ah Qs | iso | ไม่ใช่ spot ชาร์ต | 41% | +3.70bb | ✅ chip-EV บวก (variance สูง) |
| #113 | L24 | 5.5bb | UTG | 4d 4c | open | 5bb LJ = 33.0% (อยู่) | 41% | +1.00bb | ✅ มาตรฐาน |
| #120 | L24 | 5.3bb | UTG+1 | Ts Th | vs-raise | ref 5bb UTG+2 = 30.6% | 53% | +2.09bb | ✅ +EV |
| #126 | L25 | 9.0bb | HJ | 9d 9h | vs-shove | jam 8.2bb LJ = 27.3% | 60% (ต้อง 43%) | +3.13bb | ✅ call ถูก |
| #130 | L26 | 15.3bb | BTN | Kh As | vs-raise | ref 15bb BTN = 36.7% | 53% | +3.07bb | ✅ +EV |
| #140 | L27 | 12.9bb | BTN | 4d 4c | open | 13bb BTN = 38.5% (อยู่) | 38% | +1.19bb | ✅ มาตรฐาน |
| #152 | L28 | 9.3bb | SB | 2c Kc | open | 9bb SB = 73.5% (อยู่) | 32% | +1.64bb | ✅ มาตรฐาน |
| #177 | L26 | 11.6bb | BB | Kc Ks | vs-3bet | — (BB ไม่มี open-shove ในชาร์ต) | 71% | +8.26bb | ✅ +EV |
| #199 | L29 | 7.2bb | BTN | Ad 7c | open | 7bb BTN = 49.6% (อยู่) | 35% | +1.37bb | ✅ มาตรฐาน |
| #205 | L29 | 3.4bb | BTN | 9h Kh | open | 3bb BTN = 60.5% (อยู่) | 36% | +1.59bb | ✅ มาตรฐาน |

### อ่านทีละมือ

- **#18 Qd Ac** — BB 8.9bb — เจอ open 2bb + 3-bet 5.9bb. AQo 4-bet shove ที่เหลือ 6bb คือ all-in ปกติ (ไม่มีทาง fold, การ call ก็ commit อยู่แล้ว). ✅
- **#26 Ts Ks** — BB 17bb — 3 limpers แล้ว over-limp shove KTs. 17bb เกินชาร์ต (ชาร์ตสุดที่ 15bb) แต่ chip-EV +2.9bb เพราะ dead money 4.4bb และ limpers fold ~73%. line มาตรฐานคือ check ดู flop — shove นี้คือการรับ variance แลก +2.9bb. ⚠️(เชิงทรง)
- **#29 Jh Jc** — UTG 38bb — open 2bb, เจอ 3-bet 5.25bb, แล้ว 4-bet shove 35bb ด้วย JJ. มืออยู่ใน range 4-bet-shove แต่ **ขนาดลึกเกิน**: มาตรฐานคือ 4-bet to ~10–11bb. shove 38bb ทำให้ถูก call เฉพาะ QQ+/AK (JJ 43%) — chip-EV ยังบวกเพราะมี fold equity แต่แพ้ทางเลือกที่ดีกว่า ⚠️(ขนาด)
- **#30 Qs Ac** — BB 66bb — iso-shove AQo 59bb effective over jam 13bb + caller 59bb. ไม่ใช่ spot ชาร์ต; chip-EV บวกเพราะ pot 28.5bb และ caller fold ~65% แต่เป็น line ที่ variance สูงมาก (ถ้าโดน call คือ coin-flip 59bb) ✅/⚠️
- **#84 Ah Qs** — BB 19bb — iso-shove AQo over jam 2bb + caller 20bb. เหมือน #30 แต่เสี่ยงน้อยกว่า มาก (19bb). มาตรฐานคือ call หรือ shove — shove กัน caller ด้วย AQo ถือว่าใช้ได้ ✅
- **#113 4d 4c** — UTG 6-max (ชาร์ตเรียก LJ) 5.5bb — 44 open shove อยู่ในชาร์ต 33% ✅
- **#120 Ts Th** — UTG+1 5.4bb — เจอ min-raise แล้ว re-shove TT. TT อยู่ในชาร์ต open-shove ของ ตำแหน่งนี้อยู่แล้ว (30.6%) การเจอ raise ยิ่งทำให้ shove ง่ายขึ้น ✅
- **#126 9d 9h** — HJ 9bb — over-shove (call) 99 vs jam 8.2bb. ต้องการ 43% ตาม pot จริง แต่ 99 มี 60% → call ถูก; 99 vs ชาร์ต jam 8bb ของ LJ (27.3%) คือ call มาตรฐาน ✅
- **#130 Kh As** — BTN 15.3bb — re-shove AKo over open 2bb. AK อยู่ในชาร์ต 15bb BTN (36.7%) อยู่แล้ว ✅
- **#140 4d 4c** — BTN 12.9bb — 44 open shove อยู่ในชาร์ต 38.5% ✅ (beFE 51%: ถ้าโต๊ะ fold น้อยกว่า ครึ่งจะเริ่มขาดทุน — แต่ 44 ที่เหลือ 13bb ไม่มีทางเลือกอื่นดีกว่า)
- **#152 2c Kc** — SB 9.3bb — K2s open shove อยู่ในชาร์ต 73.5% ✅ (SB ได้ pot odds จาก dead money)
- **#177 Kc Ks** — BB 11.6bb — open 2bb + 3-bet 6.5bb แล้ว 4-bet shove KK. ไม่ต้องคิด ✅
- **#199 Ad 7c** — BTN 7.2bb — A7o open shove อยู่ในชาร์ต 49.6% ✅
- **#205 9h Kh** — BTN 3.4bb — K9s open shove อยู่ในชาร์ต 60.5% ✅ (เหลือ 3.4bb ไม่มีอะไรต้องเก็บ)

## 2) สรุปฝั่ง shove

ทั้ง 14 มือ jam ถูกในเชิง «มือ» — สิ่งที่ต่างจากมาตรฐานมีแค่:

1. **#29 JJ 38bb 4-bet shove** — ขนาดลึกเกิน (ควร 4-bet เล็ก)
2. **#26 KTs 17bb over-limp shove** — ไม่ใช่ line มาตรฐาน (ควร check) แต่ +EV จาก dead money
3. **#30 AQo 59bb iso-shove** — รับ variance 59bb เพื่อ pot 28bb

และ **ไม่มีมือไหนที่ควร fold หรือควรเล่นแคบกว่า** — เช่น 44 ที่ BTN 12.9bb / K9s ที่ BTN 3.4bb คือ shove ตามชาร์ตตรง ๆ


## 3) ควร shove แต่ fold (unopened, ≤15bb)

| # | stack | ตำแหน่ง | มือ | ชาร์ต | equity | EV(shove) | หมายเหตุ |
|---|---|---|---|---|---|---|---|
| #153 | 10.9bb | BTN | 86s | 11bb = 41.8% | 32% | +1.10bb | พลาดชัด |
| #194 | 11.9bb | CO | 87s | 12bb = 32.7% | 33% | +0.54bb | พลาดเล็กน้อย |
| #106 | 8.9bb | UTG+1 | KJo | 9bb = 19.2% | 35% | -0.15bb | ขอบ ๆ (EV ~0) |
| #121 | 11.1bb | UTG+1 | JTs | 11bb = 16.6% | 36% | -0.16bb | ขอบ ๆ (EV ~0) |

spot unopened ≤15bb ที่ชาร์ตบอกให้ shove แต่ hero fold: **4 มือ** (#153 86s ที่ BTN 10.9bb, #194 87s ที่ CO 11.9bb คือสองตัวที่ EV บวกจริง; KJo 8.9bb กับ JTs 11.1bb อยู่ในชาร์ตแต่ EV ≈ 0 เพราะตำแหน่งต้นทาง fold equity ต่ำ)


### 3.2 ควร shove แต่ min-raise แทน (≤15bb)

| # | stack | ตำแหน่ง | มือ | ชาร์ต | raise ไป | ผลของมือ |
|---|---|---|---|---|---|---|
| #144 | 14.6bb | UTG+2 | 88 | 15bb = 15.1% | 2bb | -2.1bb |

มีมือเดียวที่ min-raise จริงๆ ที่ stack ขนาดนี้: **#144 88 (14.6bb UTG+2)** — 88 อยู่ในชาร์ต open-shove 15.1% ของ UTG+2 แต่ hero เลือก raise 2bb แล้วเจอ jam 10bb จนต้อง fold ทิ้ง +5.0bb. ถ้า open-shove ตั้งแต่แรกจะไม่มีจุดที่ ต้องตัดสินใจผิด (อีก 3 ครั้งที่ดูเหมือน min-raise — #139 KQs, #155 QJs, #204 QTs — จริง ๆ แล้ว `to` เท่ากับ stack ทั้งก้อน คือ shove เต็มจำนวนอยู่แล้ว ไม่ใช่ deviation)


## 4) ควร shove/call แต่ fold (เจอ raise หรือเจอ jam)

### 4.1 เจอ all-in jam — call หรือ fold

| # | stack | ตำแหน่ง | มือ | jam | ต้องได้ | มีจริง | EV(call) | หมายเหตุ |
|---|---|---|---|---|---|---|---|---|
| #114 | 7.6bb | BB | K8o | 13.5bb SB | 27% | 50% | +5.41bb | มีคนยัง live (caller/raiser เดิม) → equity จริงต่ำกว่าที่คำนวณ |
| #144 | 14.6bb | UTG+2 | 88 | 10.3bb HJ | 36% | 58% | +4.99bb | heads-up |
| #157 | 8.6bb | SB | 73s | 28.3bb CO | 21% | 31% | +3.68bb | มีคนยัง live (caller/raiser เดิม) → equity จริงต่ำกว่าที่คำนวณ |
| #108 | 7.7bb | SB | T4s | 15.7bb BTN | 28% | 39% | +2.61bb | มีคนยัง live (caller/raiser เดิม) → equity จริงต่ำกว่าที่คำนวณ |
| #203 | 8.9bb | BB | K8o | 7.5bb SB | 41% | 53% | +1.93bb | heads-up |
| #109 | 7.0bb | BTN | A7o | 4.2bb UTG+1 | 38% | 46% | +0.91bb | มีคนยัง live (caller/raiser เดิม) → equity จริงต่ำกว่าที่คำนวณ |
| #198 | 7.8bb | SB | J2s | 11.5bb BTN | 35% | 38% | +0.67bb | มีคนยัง live (caller/raiser เดิม) → equity จริงต่ำกว่าที่คำนวณ |
| #103 | 11.5bb | HJ | T8o | 2.7bb UTG+2 | 33% | 39% | +0.49bb | มีคนยัง live (caller/raiser เดิม) → equity จริงต่ำกว่าที่คำนวณ |

**#144 88 (14.6bb) เจอ jam 10.2bb คือ fold ที่แย่ที่สุดของเซสชันนี้** — ต้องการแค่ 36% แต่ 88 มี 58% (≈ +5.0bb) และถ้า hero call ก็ยังเหลือ stack ~4bb ซึ่งยังเล่นต่อได้ (ไม่ใช่การตกรอบ)

หมายเหตุ: #114/#203/#108/#198 อยู่ในกลุ่ม call vs jam ที่ ICM จะกัดหนัก (เป็นการเอาชีวิตรอดทั้งก้อน) — ถ้าเป็นช่วง bubble/ใกล้เงิน การ fold อาจไม่ผิด แต่ใน chip EV ล้วนคือ call

### 4.2 เจอ raise เดียว (2–3.5bb) — re-shove

| # | stack | ตำแหน่ง | มือ | open ที่เจอ | อยู่ในชาร์ต | equity | EV(shove) | FE ที่ต้องได้ |
|---|---|---|---|---|---|---|---|---|
| #107 | 8.8bb | BB | T2o | 2bb จาก HJ | – | 25% | +2.78bb | 42% |
| #151 | 10.4bb | BB | 97s | 2bb จาก CO | – | 33% | +2.77bb | 37% |
| #13 | 11.5bb | SB | 97s | 4bb จาก UTG+1 | ใช่ | 31% | +2.69bb | 15% |
| #115 | 6.5bb | SB | Q6o | 2bb จาก LJ | ใช่ | 27% | +1.95bb | 31% |
| #192 | 12.7bb | SB | KJs | 2bb จาก CO | ใช่ | 37% | +1.64bb | 36% |
| #116 | 5.8bb | BTN | T4s | 2bb จาก UTG+1 | ไม่ | 30% | +1.32bb | 26% |

ตัวที่ควรจำ (อยู่ในชาร์ต open-shove ของตำแหน่งนั้นอยู่แล้ว): **#13 97s (SB 11.5bb) +2.7bb**, **#115 Q6o (SB 6.5bb) +2.0bb**, **#192 KJs (SB 12.7bb) +1.6bb** — การเจอ open 2bb ทำให้ shove ยิ่งถูก (dead money เพิ่ม + fold equity ~50–78%)

**#151 97s (BB 10.4bb) +2.8bb** เป็น BB re-steal — ไม่มีในชาร์ต (BB ไม่มี open-shove) แต่ pot odds + fold equity ทำให้เป็น shove ที่ดี

ส่วน **#107 T2o (+2.8bb)** และ **#116 T4s (+1.3bb)** เป็นผลจากสมมติฐาน fold equity สูง (opener fold 78%) — ถ้าโต๊ะนี้ call มากกว่าสมมติ ตัวเลขจะหายไป; อย่าจำเป็นกฎ ให้จำแค่ว่า «ไพ่ weak + fold equity สูง = shove ได้»

ส่วน **#201 QJs (HJ 9.2bb)** กับ **#102 J8s (CO 11.7bb)** อยู่ในชาร์ตแต่ EV ≈ 0 → เป็น borderline ไม่ใช่ leak


## 5) ข้อจำกัด

- ชาร์ตอ้างอิงเป็น **chip EV ล้วน ไม่มี ICM** — ช่วงใกล้เงิน/โต๊ะสุดท้ายควรแคบกว่าที่ชาร์ตบอก (โดยเฉพาะ call vs jam ด้วยมือกลาง ๆ อย่าง K8o/T8o)

- ชาร์ตเป็น 9-handed และคิด ante 12.5% จากทุกคน; โต๊ะจริง 6–8 handed (ante น้อยกว่าเล็กน้อย ~0.1–0.25bb) → ผลต่างน้อยมาก

- spot ที่ไม่ใช่ open-shove ใช้ model ที่ผมตั้งสมมติฐาน calling range/fold equity เอง: open jam → caller ~11.5–15% ของมือ; re-shove → opener call top 10%, fold 78%/คน; 4-bet shove → call top 3.5%, fold 55%

- equity เป็น Monte-Carlo 5,000 ครั้ง (±~1%) และ range ของคู่ต่อสู้เป็น heuristic ไม่ใช่ solver

- ตัวเลข EV ของ re-shove ไวต่อสมมติฐาน fold equity มาก — ถ้าโต๊ะนี้ fold น้อยกว่า สมมติ (limp/call เยอะ) ตัวเลขจะลดลง 0.5–1.5bb

- ตารางต้นฉบับมี 2 แถวที่พิมพ์ตกกลุ่มมือ: BTN 6bb/7bb ไม่มี `Ax+` และ SB 9–11bb ไม่มี `Kx+` (เปอร์เซ็นต์ที่ประกาศไว้เป็นไปไม่ได้ถ้าไม่มีกลุ่มนั้น) → ผมเติมกลับ ให้ตรงกับแถวข้างเคียง; มีผลกับ #199 A7o ที่ BTN 7.2bb (ถ้าใช้ตารางดิบจะดูเหมือน shove ผิด แต่จริง ๆ อยู่ใน range)

