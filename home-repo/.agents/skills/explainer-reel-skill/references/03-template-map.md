# 03 — แผนที่เทมเพลต (template map)

> **สถานะ:** เทมเพลตที่ติดตั้งจริงคือ **สูตร B (WhatIfReel)** และ **สูตร F (AppDemoReel ธีมมืด + PageAutoReel ธีมสว่าง)** — ไฟล์อยู่ใน `template/src/`
> ตาราง `ExplainerReel*` ด้านล่างเป็นแผนที่เดิมของ **สูตร A** ที่ถอดออกแล้ว เก็บไว้เทียบดีไซน์ ไม่มีไฟล์ในแพ็ค

## ไฟล์สูตร A (ถอดออกแล้ว — แผนที่เดิมเพื่ออ้างอิงดีไซน์)
| ไฟล์ | หน้าที่ | export |
|---|---|---|
| `ExplainerReel.tsx` | คอมโพหลัก: พื้นกระดาษ, พาดหัว, ถนน+ไม้กั้น, จัดฉาก, คำนวณด่าน + ภาพย่อ, ลงทะเบียน audio | `ExplainerReel`, `ExplainerReelProps`, `explainerReelMetadata` |
| `ExplainerTracker.tsx` | แถบ 3 ช่อง + ไอคอน SVG + ภาพย่อ + ถูกเขียว | `ExplainerTracker`, `StepThumb` |
| `ExplainerStage.tsx` | เวที mockup 3 โหมด + กราฟแท่ง | `ExplainerStage` |
| `ExplainerCaption.tsx` | ซับขอบดำ + ไฮไลต์เหลือง | `ExplainerCaption` |
| `fonts.ts` | โหลดฟอนต์ไทย (`FontFace` + `delayRender`) | `loadThaiFonts` |
| `theme.ts` | `CANVAS`, `FONTS`, `PAPER`, `EXPLAINER`, `RADIUS` | — |
| `story.ts` | อ่าน `content/ai-news.json` + `voice.json` | `Story`, `Scene`, `ResolvedScene`, `getStory`, `resolveScenes` |
| `captionTokens.ts` | ตัดคำไฮไลต์ | `Token`, `splitTokens` |
| `brands.ts` | ทะเบียนโลโก้ | `Brand`, `BRANDS`, `findBrand` |
| `charts.ts` | ทะเบียนกราฟรายฉาก | `ChartPoint`, `ChartSpec`, `CHARTS`, `getChart` |
| `Root.tsx` | ตัวอย่างการลงทะเบียน composition (ปัจจุบันมีแต่สูตร B) | `RemotionRoot` |

### ไฟล์ของสูตร B (what-if ยาว) — ไฟล์ที่ติดตั้งจริง
| ไฟล์ | หน้าที่ | export |
|---|---|---|
| `WhatIfReel.tsx` | คอมโพหลัก: พื้น navy, แบรนด์บั๊ก, 4 ชนิดบีต (title/grid/delta/cta) | `WhatIfReel`, `whatIfReelMetadata`, `getWhatIfStory` |
| `WhatIfChrome.tsx` | แบรนด์บั๊ก, ป้าย mint, พาดหัวไทย, ซับอังกฤษ, บรรทัดที่มา | `BrandBug`, `SectionBadge`, `ThaiPunch`, `EnCaption`, `SourceLine` |
| `DotGrid.tsx` | กริดนับหน่วย (เติมทีละช่อง) + ตัวเลขนับขึ้น | `DotGrid`, `CountUp` |
| `whatif-theme.ts` | `WHATIF` (สี), `WHATIF_M` (พิกัด), type ของบีต | `WhatIfBeat`, `WhatIfStory`, `WhatIfContent` |
| `content/whatif.json` | เนื้อหาตัวอย่าง 5 บีต | — |
| `content/whatif-voice.json` | manifest เสียงพากย์ของสูตร B (สคริปต์เขียนให้) | — |

### ไฟล์ของสูตร F (สาธิตแอป 9 วิ) — 2 ธีม ใช้โครงเวลาเดียวกัน
| ไฟล์ | หน้าที่ | export |
|---|---|---|
| `AppDemoReel.tsx` | คอมโพสูตร F **ธีมมืด** (XVer): การ์ด UI 970×1030, slot พาดหัว, แถบสถานะ, การ์ดราคา | `AppDemoReel`, `appDemoReelMetadata`, `getAppDemoStory` |
| `appdemo-theme.ts` | `APPDEMO` (สีมืด) + `APPDEMO_M` (พิกัด/เวลา) + type บีต | `APPDEMO`, `APPDEMO_M`, `AppDemoBeat`, `AppDemoStory` |
| `PageAutoReel.tsx` | คอมโพสูตร F **ธีมสว่าง**: เมนูซ้าย 15 รายการนิ่ง + เลื่อนเฉพาะเนื้อใน, 6 หน้าแอป + หน้าสรุปเมนู | `PageAutoReel`, `pageAutoReelMetadata`, `getPageAutoStory` |
| `pageauto-theme.ts` | `PA` (สีสว่าง) + `PA_M` (พิกัด/เวลา + `sidebar`) + type บีต | `PA`, `PA_M`, `PABeat`, `PAStory` |
| `content/appdemo.json` | เนื้อหาตัวอย่างธีมมืด — 8 บีต 286 เฟรม = 9.53 วิ | — |
| `content/pageauto.json` | เนื้อหาตัวอย่างธีมสว่าง — 9 บีต 375 เฟรม = 12.5 วิ (มี `menu[]` 15 รายการ) | — |
| `public/appdemo/desk.jpg` | ภาพ hero ธีมมืด (แล็ปท็อปกลางคืน) | — |
| `public/pageauto/desk.jpg` | ภาพ hero ธีมสว่าง (โต๊ะทำงานสว่าง) | — |

ทั้งสองธีมใช้ `theme.ts` (`CANVAS`/`FONTS`/`RADIUS`) และ `fonts.ts` (`loadThaiFonts`) ร่วมกัน
→ ลงทะเบียนใน `template/src/Root.tsx` แล้ว (duration 286 / 375 ตามลำดับ)
รัน: `npx remotion render PageAutoReel out/pageauto.mp4 --log=error` (ธีมสว่าง)

### เสียงพากย์ (ทั้ง 2 สูตร)
| ไฟล์ | หน้าที่ |
|---|---|
| `scripts/synth-voice.py` | พากย์ด้วย ElevenLabs (stdlib) → mp3 ใน `public/voice/<slug>/` + เขียน manifest |
| `content/whatif-voice.json` | สูตร B อ่านใน `WhatIfReel.tsx` → `resolveBeats()` ยืดบีตตามเสียง |

> `content/voice.json` (manifest ของสูตร A) ไม่มีในแพ็คแล้ว — ใช้เฉพาะเมื่อทำสไตล์กระดาษครีมเองตาม `02`/`05`

รายละเอียด env var, ค่าใช้จ่าย, กับดัก → `08-voice.md`
`resolveBeats()` export มาจาก `WhatIfReel.tsx` ด้วย — ใช้คำนวณจำนวนเฟรมก่อนเรนเดอร์ได้

## Props (สูตร A — อ้างอิง ไม่มีในแพ็ค)
```ts
type ExplainerReelProps = {
  storySlug: string;   // slug ใน content/ai-news.json
  steps?: string[];    // ป้าย 3 ด่าน (default: จุดตั้งต้น / ตัวเลขสำคัญ / ข้อสรุป)
};
```
ความยาวคลิปคำนวณเองจาก `resolveScenes()` ผ่าน `calculateMetadata` — ไม่ต้องตั้ง `durationInFrames` ให้ตรง

## ที่ต้องมีจริงสำหรับสูตร B และ F
`WhatIfReel.tsx` import `CANVAS` จาก `./theme`, ฟอนต์จาก `./fonts`, และอ่าน `content/whatif.json`
+ `content/whatif-voice.json` ผ่าน `getWhatIfStory()` — คัดลอก `template/src/*` ทั้งชุดแล้วเสียบ `Root.tsx` พอ

`AppDemoReel.tsx` / `PageAutoReel.tsx` ใช้ของกลางชุดเดียวกัน (`./theme`, `./fonts`) และอ่าน `content/appdemo.json` / `content/pageauto.json`
ผ่าน `getAppDemoStory()` / `getPageAutoStory()`; ภาพ hero อ่านด้วย `staticFile(beat.photo)` → ต้องมี
`public/appdemo/desk.jpg` และ `public/pageauto/desk.jpg` (path ใน JSON อ้างจาก `public/` ตรง ๆ)

## สัญญาของ host module (สูตร A — อ้างอิง)
เทมเพลตนี้ตั้งใจให้ import จากไฟล์กลางอยู่แล้ว แค่ต้องมีของพวกนี้:
- `getStory(slug?) → Story` และ `resolveScenes(story) → ResolvedScene[]` (`frames`, `audio?` ต่อฉาก)
- `splitTokens(text) → { text: string; hot: boolean }[]`
- `findBrand(text) → Brand | undefined`, `getChart(slug, index) → ChartSpec | undefined`
- `theme.ts` ที่มี `CANVAS`, `FONTS`, `PAPER`, `EXPLAINER`, `RADIUS`

> ความต่างจากโปรเจกต์ต้นทาง: ต้นทาง import `getStory/resolveScenes` จาก `./NewsReel` และ `splitTokens`
> จาก `./SplitCaption` — แพ็คนี้แยกเป็น `./story` และ `./captionTokens` เพื่อไม่ต้องลากทั้ง `NewsReel`
> ถ้าติดตั้งลงโปรเจกต์ที่มี `NewsReel.tsx` อยู่แล้ว สลับ import 2 บรรทัดกลับได้เลย (ผลเหมือนกัน)

## Schema ของ content (สูตร A — อ้างอิง)
```jsonc
{
  "fps": 30,
  "defaultSlug": "example-6beats",
  "stories": [
    {
      "slug": "example-6beats",
      "title": "พาดหัวชั้นบน (คงที่ทั้งคลิป)",
      "scenes": [
        { "text": "บรรทัดแรก = ซับ\nบรรทัดที่เหลือ = พาดหัวรองสีแดง", "dur": 3, "frames": 90 }
      ]
    }
  ]
}
```
- **จำนวนฉากควรหาร 3 ลงตัว** (6 หรือ 9) เพื่อให้ด่านเท่ากัน
- `frames` ถูก override ด้วยความยาวเสียงจริงถ้ามี entry ใน `voice.json` (`{ audio: "voice/<slug>/01.mp3", dur: 5.92 }`)
- ข้อความควรมี "\n" 1 ตัว: ซับ / พาดหัวรอง

## อยากได้ภาพย่อใน tracker ที่สวย (สูตร A — อ้างอิง)
- ใส่โลโก้ใน `brands.ts` + ไฟล์ใน `public/brands/`
- ใส่กราฟใน `charts.ts` คีย์ด้วย `[slug][sceneIndex]`
- ถ้าไม่มีทั้งคู่ จะใช้ **คำไฮไลต์ตัวแรก** ของด่านนั้นเป็นภาพย่อ (เช่น "111.50")

## เปลี่ยนจำนวนด่าน (สูตร A — อ้างอิง)
`STEP_COUNT = 3` ที่หัว `ExplainerReel.tsx` — ถ้าเปลี่ยนเป็น 4 ต้องแก้:
`xs = [258, 540, 822]` ใน `RoadGates` (ตำแหน่งเสา), ความกว้างช่องใน `EXPLAINER.tracker`, ไอคอนใน `StepIcon`
(แนะนำ: คงไว้ 3 ด่าน เพราะสูตรต้นฉบับคือ 3)
