import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONTS } from "./theme";
import { WHATIF, WHATIF_M } from "./whatif-theme";

/**
 * แบรนด์บั๊กมุมขวาบน — อยู่ในทุกเฟรมของคลิปต้นฉบับ (ไม่หายตอนตัดฉาก)
 * ตัวหนังสือสองสี: ชื่อแบรนด์ขาว + ครึ่งหลังสีน้ำเงิน
 */
export const BrandBug: React.FC<{ name?: string; accent?: string }> = ({
  name = "DevKub",
  accent = "Kub",
}) => {
  const m = WHATIF_M.brand;
  const head = name.endsWith(accent) ? name.slice(0, -accent.length) : name;

  return (
    <div
      style={{
        position: "absolute",
        left: m.x,
        top: m.y,
        width: m.width,
        height: m.height,
        borderRadius: m.radius,
        backgroundColor: "rgba(8,14,26,0.78)",
        border: "1px solid rgba(120,160,240,0.28)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        gap: 8,
        fontFamily: FONTS.thai,
        fontSize: m.size,
        fontWeight: 700,
        letterSpacing: 0.2,
      }}
    >
      <svg width={30} height={30} viewBox="0 0 24 24" fill="none">
        <path
          d="M9 7 4.5 12 9 17M15 7l4.5 5L15 17"
          stroke={WHATIF.blue}
          strokeWidth="2.8"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
      <span style={{ color: WHATIF.white }}>{head}</span>
      <span style={{ color: WHATIF.blue }}>{accent}</span>
    </div>
  );
};

/** ป้าย mint กลางจอ = "บีตนี้พูดข้อเท็จจริง" (ตัวอักษรดำบนเขียว) */
export const SectionBadge: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const m = WHATIF_M.badge;
  const pop = spring({ frame: frame - 4, fps, config: { damping: 16, stiffness: 200 } });

  return (
    <div
      style={{
        position: "absolute",
        top: m.top,
        left: 0,
        width: "100%",
        display: "flex",
        justifyContent: "center",
        opacity: pop,
        transform: `scale(${interpolate(pop, [0, 1], [0.86, 1])})`,
      }}
    >
      <div
        style={{
          height: m.height,
          padding: `0 ${m.paddingX}px`,
          borderRadius: m.radius,
          backgroundColor: WHATIF.mint,
          color: WHATIF.inkDark,
          display: "flex",
          alignItems: "center",
          fontFamily: FONTS.thai,
          fontSize: m.size,
          fontWeight: 700,
        }}
      >
        {text}
      </div>
    </div>
  );
};

/**
 * พาดหัวภาษาไทย — วางบนแผ่นทึบเมื่อทับฉากที่มีรายละเอียด
 * `bare` = วางลอยบน navy เรียบ (ใช้ตอนเป็นคำอุทาน/ตัวเลข)
 */
export const ThaiPunch: React.FC<{
  text: string;
  color?: string;
  bare?: boolean;
  top?: number;
  size?: number;
}> = ({ text, color = WHATIF.white, bare = false, top, size }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const m = WHATIF_M.punch;
  const enter = spring({ frame: frame - 2, fps, config: { damping: 200 } });

  return (
    <div
      style={{
        position: "absolute",
        top: top ?? m.top,
        left: 0,
        width: "100%",
        display: "flex",
        justifyContent: "center",
        opacity: enter,
        transform: `translateY(${interpolate(enter, [0, 1], [28, 0])}px)`,
      }}
    >
      <div
        style={{
          maxWidth: m.maxWidth,
          padding: bare ? 0 : `${m.paddingY}px ${m.paddingX}px`,
          borderRadius: m.radius,
          backgroundColor: bare ? "transparent" : WHATIF.plate,
          color,
          fontFamily: FONTS.thai,
          fontSize: size ?? m.size,
          fontWeight: 700,
          lineHeight: 1.22,
          textAlign: "center",
        }}
      >
        {text}
      </div>
    </div>
  );
};

/** ซับอังกฤษ — กล่องทึบไม่มีขอบดำ (ต่างจากสูตรกระดาษครีม) */
export const EnCaption: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const m = WHATIF_M.caption;
  const enter = spring({ frame: frame - 3, fps, config: { damping: 200 } });

  return (
    <div
      style={{
        position: "absolute",
        top: m.top,
        left: 0,
        width: "100%",
        display: "flex",
        justifyContent: "center",
        opacity: enter,
      }}
    >
      <div
        style={{
          width: m.width,
          boxSizing: "border-box",
          padding: m.padding,
          borderRadius: m.radius,
          backgroundColor: WHATIF.caption,
          color: WHATIF.white,
          fontFamily: FONTS.thai,
          fontSize: m.size,
          fontWeight: 700,
          lineHeight: m.lineHeight,
          textAlign: "center",
        }}
      >
        {text}
      </div>
    </div>
  );
};

/** บรรทัดที่มา — สีจาง ตัวเล็ก อยู่ใต้ตัวเลข */
export const SourceLine: React.FC<{ text: string }> = ({ text }) => (
  <div
    style={{
      position: "absolute",
      top: WHATIF_M.source.top,
      left: 0,
      width: "100%",
      textAlign: "center",
      color: WHATIF.dim,
      fontFamily: FONTS.thai,
      fontSize: WHATIF_M.source.size,
      fontWeight: 400,
    }}
  >
    {text}
  </div>
);
