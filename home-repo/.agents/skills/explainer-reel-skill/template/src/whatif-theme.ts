/**
 * โทเคนของสูตร "What-if ยาว" — แกะจาก FB Reel 1464920881728955 (เพจ DevKub)
 * 1080×1920, 30fps, 84.40 วิ, 12 คัต
 *
 * แยกไฟล์จาก theme.ts (กระดาษครีม) โดยตั้งใจ — สองสูตรใช้สี/พิกัดคนละชุด
 * ถ้าโปรเจกต์ปลายทางมี theme.ts อยู่แล้ว ไม่ต้อง merge ไฟล์นี้เข้าไป
 */

export const WHATIF = {
  bg: "#0C1424",
  bgDeep: "#070D18",
  panel: "#1A263E",
  panelEdge: "#243253",
  red: "#E44038",
  mint: "#72CB85",
  amber: "#F0C050",
  blue: "#3E9BFF",
  card: "#FFFFFF",
  cellEmpty: "#E8E9EF",
  caption: "rgba(6,10,16,0.86)",
  plate: "rgba(8,12,20,0.82)",
  dim: "#8C97AD",
  white: "#FFFFFF",
  inkDark: "#08111E",
} as const;

/** พิกัด/ขนาดที่วัดจากเฟรมจริง (px บน 1080×1920) */
export const WHATIF_M = {
  brand: { x: 860, y: 105, width: 172, height: 60, radius: 30, size: 34 },
  badge: { top: 264, height: 70, radius: 18, size: 40, paddingX: 34 },
  panel: { x: 85, top: 390, width: 910, height: 500, radius: 22 },
  grid: { cols: 24, rows: 14, gap: 6, radius: 4 },
  number: { top: 930, size: 124, unitSize: 56 },
  source: { top: 1102, size: 28 },
  punch: { top: 1170, size: 60, radius: 18, paddingX: 28, paddingY: 12, maxWidth: 940 },
  caption: { top: 1300, width: 822, radius: 24, size: 44, lineHeight: 1.28, padding: 26 },
  /** ใต้ค่านี้คือโซน UI ของ TikTok/Facebook — ห้ามวางปุ่ม */
  strip: { top: 1450 },
} as const;

export type WhatIfBeatKind = "title" | "grid" | "delta" | "cta";

/** หนึ่งบีต = หนึ่งฉากที่ตัดแข็ง (ไม่มี transition) */
export type WhatIfBeat = {
  kind: WhatIfBeatKind;
  /** พาดหัวภาษาไทย (บนเวที) */
  punch: string;
  /** ซับภาษาอังกฤษ (กล่องล่าง) */
  caption: string;
  /** ป้าย mint กลางจอ — ใช้เฉพาะบีตที่อ้างข้อเท็จจริง */
  badge?: string;
  /** ตัวเลขอ้างอิง (ใช้กับ grid) */
  from?: number;
  value?: number;
  /** โทนสีของการ์ดกริด — เขียว = ปกติ, แดง = เกินจริง */
  tone?: "mint" | "red";
  /** หน่วยต่อท้ายตัวเลข เช่น "ครั้ง/ปี" */
  unit?: string;
  /** บรรทัดที่มา (สีจาง ใต้ตัวเลข) */
  source?: string;
  /** ตัวเลือกโพล (ใช้กับ cta) */
  options?: string[];
  /** ปุ่ม CTA (ใช้กับ cta) */
  button?: string;
  /** ค่าเทียบสองฝั่ง (ใช้กับ delta) */
  compare?: { label: string; value: number; tone: "mint" | "red" }[];
  frames: number;
};

export type WhatIfStory = {
  slug: string;
  title: string;
  beats: WhatIfBeat[];
};

export type WhatIfContent = {
  fps: number;
  defaultSlug: string;
  stories: WhatIfStory[];
};
