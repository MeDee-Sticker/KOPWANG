# 06 — ขยับรูปภาพ/ไอคอนด้วยโค้ด (motion)

> **สถานะ:** แพตเทิร์นในไฟล์นี้ใช้ได้ทุกสูตร (B/C/D/E) — ตัวอย่างโค้ดบางส่วนมาจากสูตร A ที่ถอดออกแล้ว
> (`ExplainerReel`, `ExplainerTracker`, `ExplainerStage`) ใช้เป็นแพตเทิร์นเท่านั้น ไม่มีไฟล์ให้ import
> ของที่รันได้ในแพ็ค: `WhatIfReel.tsx`, `DotGrid.tsx`, `WhatIfChrome.tsx`

ทุกค่าที่อยู่ในไฟล์นี้ **คัดมาจากคอมโพเนนต์ที่เรนเดอร์จริง** ไม่ใช่ตัวอย่างสมมติ
(`ExplainerReel`, `ExplainerTracker`, `ExplainerStage` — สูตร A ที่ถอดแล้ว; `SplitCard`, `SplitReel`, `ChartOverlay` — โปรเจกต์ต้นทาง)

---

## 0. สามอย่างที่ต้องเข้าใจก่อน

```tsx
const frame = useCurrentFrame();        // เฟรมปัจจุบัน (เริ่ม 0 ทุกครั้งที่ Sequence เริ่ม)
const { fps } = useVideoConfig();       // 30 ในโปรเจกต์นี้
```

| เครื่องมือ | ให้อะไร | ใช้เมื่อ |
|---|---|---|
| `spring({ frame, fps, config })` | ตัวเลข 0 → 1 แบบมีแรงเฉื่อย (overshoot ได้) | ของ "โผล่เข้า" / มีชีวิต |
| `interpolate(frame, [a,b], [from,to], { extrapolateLeft/Right: "clamp" })` | แปลงเฟรมเป็นค่าอะไรก็ได้แบบเส้นตรง | ค่อย ๆ ไล่ตลอดฉาก, เข้า-ออก, หมุน |
| `style={{ transform, opacity }}` | สิ่งที่วาดบนจอ | **ทุกอย่าง** — ไม่แตะ `left/top/width` |

**สูตรเดียวที่ใช้ทั้งโปรเจกต์:** `progress (0→1)` → `transform` + `opacity`

```tsx
const p = spring({ frame: frame - delay, fps, config: { damping: 18, stiffness: 130 } });
style={{ opacity: p, transform: `translateY(${interpolate(p, [0,1], [40,0])}px) scale(${interpolate(p,[0,1],[0.94,1])})` }}
```

`frame - delay` ติดลบ → spring คืน 0 (ของยังไม่โผล่) = **หน่วงเวลาโดยไม่ต้องใช้ setTimeout**
หน่วยเวลา: **30 เฟรม = 1 วิ** → delay 5 เฟรม = 0.17 วิ, stagger 5 เฟรม = ของเข้าห่างกันทีละ 0.17 วิ

---

## 1. ตาราง spring ที่ใช้จริง (คัดลอกค่าไปใช้ได้เลย)

| งาน | config | หน้าตา |
|---|---|---|
| พาดหัว / ซับ / โลโก้ (นุ่ม ไม่เด้ง) | `damping: 200` | ไถลเข้าช้า หยุดเนียน |
| ป๊อปของชิ้นเล็ก (ซับ, ป้าย) | `damping: 16, stiffness: 200` | เด้งนิด ๆ เร็ว |
| การ์ด tracker | `damping: 20, stiffness: 140` | เด้งพอเห็น |
| เวที mockup | `damping: 18, stiffness: 130` | ยกขึ้นช้า ๆ |
| แท่งกราฟ | `damping: 18, stiffness: 120` | โตขึ้นแล้วหยุด |
| ไม้กั้นหมุน | `damping: 15, stiffness: 80` | แกว่งช้าเหมือนของหนัก |

กฎง่าย ๆ: **`damping` สูง = ไม่เด้ง** (200 = วิกฤต/นิ่งสุด), **`stiffness` สูง = เร็วขึ้น**

---

## 2. แพตเทิร์นที่ใช้บ่อย (โค้ดพร้อมใช้)

### P1 — ของโผล่ขึ้น (rise-in)
ใช้กับพาดหัว (`ExplainerReel` — ตัวอย่างแพตเทิร์น) / โลโก้ (`BrandLogo`)

```tsx
const p = spring({ frame: frame - 2, fps, config: { damping: 200 } });
<div style={{ opacity: p, transform: `translateY(${interpolate(p, [0,1], [44, 0])}px)` }} />
```

### P2 — ป๊อป + เข้าเป็นชุด (stagger)
ใช้กับของเข้าเป็นชุด เช่น ช่องกริดใน `DotGrid` (ตัวอย่างเดิม: `ExplainerTracker`)

```tsx
{steps.map((label, i) => {
  const pop = spring({ frame: frame - 8 - i * 5, fps, config: { damping: 20, stiffness: 140 } });
  return <div style={{
    opacity: pop,
    transform: `translateY(${interpolate(pop, [0,1], [26, 0])}px)`,
  }} />;
})}
```

**กุญแจ:** `i * 5` คือการเหลื่อม — ถ้าเอาออก ทุกช่องจะโผล่พร้อมกันและดูแข็ง

### P3 — ของลอย/หายใจ (idle motion)
ทำให้ภาพนิ่ง "มีชีวิต" โดยไม่ต้องมี keyframe

```tsx
const float = Math.sin(frame / 9) * 4;                       // ±4px ช้า ๆ
style={{ transform: `translateY(${float}px)` }}

const breathe = 1 + Math.sin(frame / 14) * 0.012;            // ±1.2% scale
style={{ transform: `scale(${breathe})` }}
```
> ใช้ `frame / n` กับ sin — ยิ่ง `n` ใหญ่ ยิ่งช้า และ**วนไม่รู้จบ** ไม่ต้อง clamp

### P4 — Ken Burns (ซูม/แพนรูปช้า ๆ ทั้งฉาก)
ใช้กับการ์ด (`SplitCard`) และภาพคนพูด (`SplitReel`)

```tsx
// ซูมเข้า 3% ตลอดความยาวฉาก
const pan = interpolate(frame, [0, Math.max(1, scene.frames)], [1, 1.03], {
  extrapolateRight: "clamp",
});
<div style={{ overflow: "hidden" }}>
  <Img src={staticFile(src)} style={{ transform: `scale(${pan})`, transformOrigin: "50% 40%" }} />
</div>
```
- แพนแนวนอน: เพิ่ม `translateX(${interpolate(frame,[0,scene.frames],[0,-18])}px)`
- **ต้องมี `overflow: "hidden"` ที่กรอบ** ไม่งั้นภาพซูมล้นออกนอกการ์ด
- อย่าใช้ค่าเกิน ~1.08 กับภาพความละเอียดต่ำ ไม่งั้นแตก

### P5 — หมุน / แกว่ง (rotate + transformOrigin)
ไม้กั้นเปิด (`RoadGates`) — หัวใจคือ `transformOrigin`

```tsx
const swing = spring({ frame: frame - openAt, fps, config: { damping: 15, stiffness: 80 } });
<div style={{
  transformOrigin: "0% 50%",                                  // หมุนรอบปลายด้านซ้าย
  transform: `rotate(${interpolate(swing, [0,1], [-4, -62])}deg)`,
  backgroundColor: frame >= openAt ? PAPER.green : PAPER.red,
}} />
```
- `0% 50%` = หมุนรอบขอบซ้ายกลาง (เหมือนบานพับ), `50% 100%` = หมุนรอบขอบล่างกลาง (เหมือนการ์ดเอียง)
- เปลี่ยนสีพร้อมการหมุนได้เลยด้วย ternary บน `frame` — ไม่ต้องมี state

### P6 — วาดเส้น SVG ทีละนิด (line draw)
ใช้กับกราฟเส้น (`ChartOverlay`, `MiniChart`)

```tsx
const draw = interpolate(frame, [8, 44], [0, 1], {
  extrapolateLeft: "clamp",
  extrapolateRight: "clamp",
});
// polyLength = ผลรวมความยาวทุก segment (คำนวณด้วย Math.hypot)
<path
  d={linePath}
  fill="none"
  stroke={COLORS.accent}
  strokeWidth={7}
  strokeDasharray={polyLength}
  strokeDashoffset={polyLength * (1 - draw)}   // 1 → เห็นเต็มเส้น, 0 → ซ่อน
/>
```
จุดบนเส้นให้โผล่ตามลำดับเดียวกับเส้น:

```tsx
const appear = interpolate(draw, [i / (n - 1) - 0.02, i / (n - 1) + 0.1], [0, 1], {
  extrapolateLeft: "clamp", extrapolateRight: "clamp",
});
<g opacity={appear}>…</g>
```

### P7 — แท่งกราฟโตขึ้นทีละแท่ง
`ChartBars` ใน `ExplainerStage` (ตัวอย่างแพตเทิร์นของสูตร A)

```tsx
const grow = spring({ frame: frame - 6 - index * 5, fps, config: { damping: 18, stiffness: 120 } });
<div style={{
  height: Math.max(10, (value / max) * 170) * grow,   // คูณ progress เข้ากับความสูง
  backgroundColor: index === points.length - 1 ? PAPER.red : PAPER.slot,
}} />
```
แท่งกราฟเป็นข้อยกเว้นที่ **animate `height` ได้** (ใน Remotion ไม่มี layout thrash แบบเบราว์เซอร์จริง)
แต่ถ้าเป็นรูป/ไอคอน ให้ใช้ `scaleY()` + `transformOrigin: "50% 100%"` แทนเพื่อความคม

### P8 — ตัดฉากแบบกระตุกซูม (hard cut zoom)
`PersonLayer` ใน `SplitReel` — ทุกฉากเริ่มด้วยการซูมกระชากเล็ก ๆ ให้รู้ว่าตัดแล้ว

```tsx
const cut = spring({ frame: frame - 1, fps, config: { damping: 200 } });
const zoom = interpolate(cut, [0, 1], [focus ? 1.07 : 1.02, focus ? 1.03 : 1]);
const drift = interpolate(frame, [0, 240], [0, focus ? -8 : 4], { extrapolateRight: "clamp" });
<Img style={{ transform: `scale(${zoom}) translateY(${drift}px)`, transformOrigin: "50% 100%" }} />
```

### P9 — จุดสถานะกะพริบ (pulse)
ป้าย "AI NEWS" — ไม่ใช้ spring เพราะเป็นการวนซ้ำ

```tsx
const pulse = interpolate(frame % 40, [0, 20, 40], [1, 0.2, 1]);  // 40 เฟรม = 1.33 วิ
<span style={{ opacity: pulse }} />
```
`frame % 40` = วงจรซ้ำ — ใช้กับจุดที่ต้องกะพริบตลอด (recording dot, live badge)

### P10 — เข้าแล้วออกในฉากเดียว
`ExplainerStage` (ตัวอย่างแพตเทิร์น) — ของต้องหายก่อนฉากจบ ไม่งั้นตัดแข็ง

```tsx
const enter = spring({ frame: frame - 2, fps, config: { damping: 18, stiffness: 130 } });
const exit = interpolate(frame, [scene.frames - 9, scene.frames], [1, 0], {
  extrapolateLeft: "clamp", extrapolateRight: "clamp",
});
style={{ opacity: Math.min(enter, exit), transform: `translateY(${interpolate(enter,[0,1],[54,0])}px)` }}
```
**`Math.min(enter, exit)`** คือสูตรสำเร็จ: เข้าเร็ว ออกช้า พร้อมกันในค่าเดียว

---

## 3. ไอคอน: วาดด้วย SVG ไม่ใช่ PNG

ใน `ExplainerTracker` (ตัวอย่างแพตเทิร์น) ไอคอนทั้งหมดเป็น inline SVG (ภาพ/ไมค์/นาฬิกา) — เพราะ:

```tsx
const ImageIcon = ({ color, size = 34 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none"
       stroke={color} strokeWidth="2.1" strokeLinecap="round" strokeLinejoin="round">
    <rect x="3" y="4.5" width="18" height="15" rx="3" />
    <circle cx="8.6" cy="9.8" r="1.5" />
    <path d="M4.5 17.4l5.2-4.8 3.6 3.2 3-2.4 3.2 3" />
  </svg>
);
```

| ข้อดี | ผลกับงานขยับ |
|---|---|
| `stroke={color}` | เปลี่ยนสีตามสถานะ (grey → แดง → navy) ด้วย prop เดียว |
| `viewBox 24` | ขยายเท่าไรก็คม — 34px ใน tracker, 62px ตอนเป็นพระเอก |
| แยกชิ้นได้ | วาดทีละส่วนด้วย `strokeDasharray` (ดู P6) เช่นให้เข็มไมค์ค่อย ๆ ขึ้น |
| เบา | ไม่ต้องโหลด PNG หลายขนาด ไม่ต้อง `delayRender` รอภาพ |

**ไอคอนหมุน/เด้งแบบไม่ง้อ CSS animation:**

```tsx
const wob = Math.sin(frame / 6) * 6;                      // ±6deg
<svg style={{ transform: `rotate(${wob}deg)`, transformOrigin: "50% 50%" }} />
```

**ไอคอนที่ต้อง "ตอก" ตอนเปลี่ยนสถานะ** (เช่นเครื่องหมายถูกเด้งมาตอนช่องผ่าน):

```tsx
const stamp = spring({ frame: frame - at, fps, config: { damping: 12, stiffness: 220 } });
<div style={{ transform: `scale(${interpolate(stamp, [0, 1], [0.4, 1])})`, opacity: stamp }} />
```

---

## 4. รูปภาพ (Img) — กฎที่พลาดบ่อย

```tsx
import { Img, staticFile } from "remotion";
<Img src={staticFile("brands/claude.png")} style={{ width: 330, objectFit: "contain" }} />
```

1. **ใช้ `Img` ของ Remotion ไม่ใช่ `<img>`** — มันสั่ง `delayRender` ให้เอง รอภาพโหลดครบก่อนเรนเดอร์ (ถ้าใช้ `<img>` ภาพอาจหายในเฟรมแรก ๆ)
2. **`staticFile()` เท่านั้น** — path ตรงกับ `public/` และ Remotion จะ resolve ให้ถูกตอนเรนเดอร์
3. **`objectFit: "contain"`** สำหรับโลโก้ (ห้ามยืด), `"cover"` สำหรับภาพถ่ายที่ต้องเต็มกรอบ
4. **ภาพขยับต้องอยู่ในกรอบ `overflow: "hidden"`** ไม่งั้นตอนซูมจะทะลุการ์ด
5. ภาพพื้นหลังโปร่งใส: ใส่ `filter: drop-shadow(...)` ไม่ใช่ `boxShadow` (boxShadow จะเป็นสี่เหลี่ยม)
6. โลโก้สีขาวบนพื้นสว่าง → ต้องมีแผ่นรอง (`chip: false` → แผ่น navy) ก่อน แล้วค่อยขยับแผ่นนั้นทั้งแผ่น

---

## 5. กับดักที่เจอมาแล้ว

| อาการ | สาเหตุ | แก้ |
|---|---|---|
| ค่าทะลุเกิน 1 แล้วค้าง | `interpolate` ไม่ใส่ clamp | ใส่ `extrapolateLeft/Right: "clamp"` ทุกครั้ง |
| ของโผล่ตั้งแต่เฟรมแรกทั้งที่ยังไม่ถึงเวลา | ใช้ `interpolate` กับ `frame - delay` | ใช้ `spring` (frame ติดลบ = 0) หรือ clamp ขั้นบันได |
| หมุนแล้ววงสวิงผิดที่ | ไม่ได้ตั้ง `transformOrigin` | ตั้งตามบานพับ: `0% 50%` / `50% 100%` |
| ภาพซูมแล้วล้นกรอบ | กรอบไม่มี `overflow: hidden` | เพิ่มที่ parent |
| กราฟเส้นวาดไม่ขึ้น | `strokeDasharray` เป็น 0 หรือ path ยาว 0 | คำนวณ `polyLength` จาก `Math.hypot` จริง |
| SVG gradient ไม่แสดง | `id` มีช่องว่าง/อักษรไทย | ใช้ `id` เป็น ascii ล้วน (`split-fill-<slug>-<index>`) |
| วิดีโอกระตุกทุกฉาก | ไม่ได้ส่ง `trimBefore` | `trimBefore={startFrame}` ให้เล่นต่อเนื่อง |
| ตัวอักษร/ภาพกระพริบ 1 เฟรมแรก | ฟอนต์/ภาพยังไม่โหลด | `delayRender` + `continueRender` |

---

## 6. เทมเพลต helper (คัดลอกไปวางในโปรเจกต์ได้)

```tsx
import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

/** ของโผล่ขึ้น + จางเข้า — ใช้แทนทุกกรณี "ให้มันโผล่ดี ๆ" */
export const Pop: React.FC<{
  delay?: number; rise?: number; from?: number; damping?: number; children: React.ReactNode;
}> = ({ delay = 0, rise = 30, from = 0.94, damping = 18, children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: frame - delay, fps, config: { damping, stiffness: 150 } });
  return (
    <div style={{
      opacity: p,
      transform: `translateY(${interpolate(p, [0, 1], [rise, 0])}px) scale(${interpolate(p, [0, 1], [from, 1])})`,
    }}>{children}</div>
  );
};

/** ลอยขึ้นลงช้า ๆ ตลอดเวลา — ทำให้ภาพนิ่งดูมีชีวิต */
export const Float: React.FC<{ amp?: number; speed?: number; children: React.ReactNode }> = ({
  amp = 4, speed = 9, children,
}) => {
  const frame = useCurrentFrame();
  return <div style={{ transform: `translateY(${Math.sin(frame / speed) * amp}px)` }}>{children}</div>;
};

/** ซูม/แพนรูปช้า ๆ ตลอดฉาก (ต้องมี overflow hidden ที่กรอบ) */
export const KenBurns: React.FC<{
  frames: number; zoomTo?: number; panX?: number; origin?: string; children: React.ReactNode;
}> = ({ frames, zoomTo = 1.03, panX = 0, origin = "50% 40%", children }) => {
  const frame = useCurrentFrame();
  const z = interpolate(frame, [0, Math.max(1, frames)], [1, zoomTo], { extrapolateRight: "clamp" });
  const x = interpolate(frame, [0, Math.max(1, frames)], [0, panX], { extrapolateRight: "clamp" });
  return (
    <div style={{ overflow: "hidden", width: "100%", height: "100%" }}>
      <div style={{ width: "100%", height: "100%", transform: `scale(${z}) translateX(${x}px)`, transformOrigin: origin }}>
        {children}
      </div>
    </div>
  );
};

/** เข้าเร็ว–ออกช้าในฉากเดียว (คืนค่า opacity ที่ใช้ได้เลย) */
export const useSceneFade = (sceneFrames: number, enterDelay = 2, exitLen = 9) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame: frame - enterDelay, fps, config: { damping: 18, stiffness: 130 } });
  const exit = interpolate(frame, [sceneFrames - exitLen, sceneFrames], [1, 0], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
  });
  return Math.min(enter, exit);
};
```

---

## 7. เช็กลิสต์ก่อนเรนเดอร์งานที่ขยับภาพ

- [ ] ทุก `interpolate` มี `clamp` (ยกเว้นที่ตั้งใจให้วน/ทะลุ)
- [ ] สิ่งที่ขยับอยู่ในกรอบ `overflow: hidden`
- [ ] ภาพใช้ `Img` + `staticFile`, ฟอนต์มี `delayRender`
- [ ] ดูเฟรมที่ 0, กลางฉาก, เฟรมสุดท้ายของฉาก (ของต้องไม่ค้างกลางทาง)
- [ ] ถ้าเป็นลูป (pulse/float) ดูว่าจังหวะไม่ชนกับคัตของฉาก
- [ ] `transformOrigin` ถูกสำหรับการหมุน/ย่อ
