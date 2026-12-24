/**
 * โทเคนของสูตร F — "สาธิตแอป 9 วิ" (`explainer-reel-skill/references/12-app-screen-demo.md`)
 *
 * ทุกตัวเลขพิกัด/สี/เวลา วัดจากคลิปต้นฉบับ 1080×1920 · 30 fps · 9.52 วิ
 * อย่าแก้ค่าพวกนี้ตามใจ — คลิปนี้ทั้งคลิปคือ "ช่องนิ่ง" ถ้าขยับพิกัดจะดูเหมือนภาพสั่น
 */

export const APPDEMO = {
  bg: "#070B1A",
  glow: "#0C1839",
  card: "#0E121F",
  inset: "#060A17",
  blue: "#2060E8",
  green: "#58E098",
  amber: "#F8C810",
  sky: "#70A8F8",
  white: "#FFFFFF",
  dim: "#9AA3B2",
  edge: "rgba(255,255,255,0.06)",
} as const;

export const APPDEMO_M = {
  /** การ์ดหน้าจอแอป — 970×1030 ที่ x 55 · y 495 */
  card: { x: 55, y: 495, width: 970, height: 1030, radius: 24, inset: 40, barHeight: 105 },
  /** eyebrow คงที่ทุกบีต — คำเดิมตลอดคลิป */
  eyebrow: { x: 71, y: 228, size: 30 },
  /** ช่องพาดหัว: สูง 105 · ตัวอักษร ~90 · มาสก์ที่ขอบบน */
  head: { x: 70, badge: 132, y: 292, height: 110, size: 90 },
  motion: {
    /** พาดหัวสลับในช่อง: 7 เฟรม */
    headFrames: 7,
    /** เนื้อในเลื่อนซ้าย: 8 เฟรม */
    swipeFrames: 8,
    /** การ์ดไต่ขึ้นจากขอบล่าง: เริ่มเฟรม 30 ยาว 13 เฟรม */
    liftFrom: 30,
    liftFrames: 13,
    /** ซูมนิ่งทั้งคลิป 1.000 → 1.031 */
    zoom: 0.031,
  },
} as const;

export type AppDemoBody = "plans" | "os" | "creating" | "ready" | "terminal" | "destroy";

export type HeroBeat = {
  kind: "hero";
  frames: number;
  head: string[];
  cta: string;
  photo?: string;
};

export type ScreenBeat = {
  kind: "screen";
  frames: number;
  head: string;
  body: AppDemoBody;
  /** ป้ายเลขขั้น — มีแค่บีต 2–4 (พอถึงเพย์ออฟต้องไม่มีเลข) */
  step?: number;
  /** "ok" = พาดหัวสีเขียว (เพย์ออฟ) */
  tone?: "ok";
};

export type EndCardBeat = {
  kind: "endcard";
  frames: number;
  head: string[];
  cta: string;
  sub: string;
  icons: number;
  domain: string;
};

export type AppDemoBeat = HeroBeat | ScreenBeat | EndCardBeat;

export type AppDemoStory = {
  slug: string;
  brand: string;
  eyebrow: string;
  beats: AppDemoBeat[];
};

export type AppDemoContent = {
  defaultSlug: string;
  stories: AppDemoStory[];
};
