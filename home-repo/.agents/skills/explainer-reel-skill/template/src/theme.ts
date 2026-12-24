/**
 * Design tokens ขั้นต่ำที่ WhatIfReel ต้องใช้
 * ถ้าโปรเจกต์ปลายทางมี theme.ts อยู่แล้ว ให้ merge ค่าพวกนี้เข้าไปในไฟล์เดิม
 * แทนการเขียนทับ เพื่อไม่ให้ composition อื่นพัง
 */

export const CANVAS = { width: 1080, height: 1920, fps: 30 } as const;

export const FONTS = {
  /** ต้องตรงกับ family ที่โหลดใน src/fonts.ts */
  thai: "ThaiNoto",
  mono: "ui-monospace, 'Cascadia Mono', 'Consolas', 'Segoe UI Mono', monospace",
} as const;

export const RADIUS = { card: 28, pill: 999 } as const;

