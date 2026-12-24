/**
 * โทเคนของคลิป "Page Auto" — ใช้สูตร F (`explainer-reel-skill/references/12-app-screen-demo.md`)
 * โครงเวลา/พิกัดเดียวกับ `appdemo-theme.ts` เป๊ะ ต่างแค่ชุดสี (ธีมสว่างตามหน้าจอจริงของแอป)
 */

export const PA = {
  bg: "#EEF3FD",
  glow: "#DCE8FF",
  card: "#FFFFFF",
  panel: "#F6F9FF",
  panelEdge: "#E6ECF7",
  navy: "#0E1A33",
  ink: "#22304D",
  dim: "#7C8AA5",
  sub: "#5A6A87",
  blue: "#2E6BFF",
  blue2: "#7B5CFF",
  sky: "#3F7BF6",
  green: "#0FA968",
  greenSoft: "#E4F7EE",
  amber: "#F2A93B",
  white: "#FFFFFF",
  edge: "rgba(20,40,90,0.10)",
} as const;

export const PA_M = {
  /** การ์ดหน้าจอแอป — 970×1030 ที่ x 55 · y 495 */
  card: { x: 55, y: 495, width: 970, height: 1030, radius: 26, inset: 40, barHeight: 105 },
  /** eyebrow คงที่ทุกบีต */
  eyebrow: { x: 71, y: 228, size: 30 },
  /** ช่องพาดหัว: สูง 110 · ตัวอักษร 90 · มาสก์ที่ขอบบน */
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
  /** แถบเมนูซ้ายในหน้าจอแอป — 15 รายการพอดีพื้นที่ 845 px */
  sidebar: { width: 200, gap: 20, itemHeight: 44, itemGap: 3, fontSize: 16.5 },
} as const;

/** แถบเมนูซ้าย: label + คำอธิบายสั้น ๆ ที่ใช้ในหน้าสรุปเมนู (`body: "menu"`) */
export type PAMenuItem = {
  label: string;
  desc: string;
  /** ชื่อไอคอนใน `ICONS` ของ `PageAutoReel.tsx` (ไม่ใส่ = ใช้ list) */
  icon?: string;
  /** true = ลิงก์ออกนอกแอป (เติม ↗ ท้ายชื่อ) */
  external?: boolean;
};

export type PABody = "home" | "pages" | "rules" | "live" | "activity" | "off" | "menu";

export type PAHeroBeat = {
  kind: "hero";
  frames: number;
  head: string[];
  cta: string;
  note: string;
  photo?: string;
};

export type PAScreenBeat = {
  kind: "screen";
  frames: number;
  head: string;
  body: PABody;
  /** ป้ายเลขขั้น — มีแค่บีต 2–4 */
  step?: number;
  /** "ok" = พาดหัวสีเขียว (เพย์ออฟ) */
  tone?: "ok";
};

export type PAEndCardBeat = {
  kind: "endcard";
  frames: number;
  head: string[];
  cta: string;
  sub: string;
  icons: number;
  domain: string;
};

export type PABeat = PAHeroBeat | PAScreenBeat | PAEndCardBeat;

export type PAStory = {
  slug: string;
  brand: string;
  eyebrow: string;
  /** เมนูซ้ายทั้งชุด (15 รายการได้) — ใช้ทั้งแถบเมนูและหน้าสรุปเมนู */
  menu?: PAMenuItem[];
  beats: PABeat[];
};

export type PAContent = {
  defaultSlug: string;
  stories: PAStory[];
};
