import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { FONTS } from "./theme";
import { WHATIF, WHATIF_M } from "./whatif-theme";

/**
 * กริดช่อง "1 ช่อง = 1 หน่วย" — หัวใจของบีตตัวเลขในคลิปต้นฉบับ
 * เติมทีละช่องตามลำดับ (ซ้าย→ขวา, บน→ล่าง) ไม่ใช่โผล่พร้อมกัน
 */
export const DotGrid: React.FC<{
  count: number;
  from?: number;
  tone?: "mint" | "red";
  /** เริ่มเติมที่เฟรมไหน (นับจากต้นบีต) */
  start?: number;
  /** ใช้เวลากี่เฟรมในการเติมจนครบ */
  fillFrames?: number;
  cols?: number;
  rows?: number;
}> = ({ count, from = 0, tone = "mint", start = 6, fillFrames = 40, cols, rows }) => {
  const frame = useCurrentFrame();
  const g = WHATIF_M.grid;
  const c = cols ?? g.cols;
  const r = rows ?? g.rows;
  const total = c * r;

  /** progress 0→1 แล้วแปลงเป็น "กี่ช่องที่ถูกเติม" */
  const p = interpolate(frame, [start, start + fillFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const lit = Math.round((count / total) * total * p);

  return (
    <div
      style={{
        position: "absolute",
        left: WHATIF_M.panel.x,
        top: WHATIF_M.panel.top,
        width: WHATIF_M.panel.width,
        height: WHATIF_M.panel.height,
        boxSizing: "border-box",
        padding: 10,
        borderRadius: WHATIF_M.panel.radius,
        backgroundColor: WHATIF.card,
        display: "grid",
        gridTemplateColumns: `repeat(${c}, 1fr)`,
        gridTemplateRows: `repeat(${r}, 1fr)`,
        gap: g.gap,
      }}
    >
      {Array.from({ length: total }).map((_, index) => (
        <div
          key={`cell-${index}`}
          style={{
            borderRadius: g.radius,
            backgroundColor:
              index < lit
                ? tone === "red"
                  ? WHATIF.red
                  : WHATIF.mint
                : WHATIF.cellEmpty,
          }}
        />
      ))}
    </div>
  );
};

/**
 * ตัวเลขนับขึ้นแบบ tabular (ไม่ขยับความกว้าง) + หน่วยท้าย
 * ใช้ easing เดียวกับต้นฉบับ: 24 เฟรม, easeOut
 */
export const CountUp: React.FC<{
  value: number;
  from?: number;
  unit?: string;
  start?: number;
  duration?: number;
  color?: string;
  size?: number;
}> = ({ value, from = 0, unit, start = 4, duration = 24, color = WHATIF.amber, size }) => {
  const frame = useCurrentFrame();
  const m = WHATIF_M.number;
  const t = interpolate(frame, [start, start + duration], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const eased = 1 - Math.pow(1 - t, 3);
  const shown = Math.round(from + (value - from) * eased);

  return (
    <div
      style={{
        position: "absolute",
        top: m.top,
        left: 0,
        width: "100%",
        textAlign: "center",
        color,
        fontFamily: FONTS.thai,
        fontSize: size ?? m.size,
        fontWeight: 800,
        fontVariantNumeric: "tabular-nums",
        letterSpacing: 0.5,
      }}
    >
      {shown.toLocaleString("en-US")}
      {unit ? (
        <span style={{ fontSize: m.unitSize, fontWeight: 700, marginLeft: 14 }}>
          {unit}
        </span>
      ) : null}
    </div>
  );
};
