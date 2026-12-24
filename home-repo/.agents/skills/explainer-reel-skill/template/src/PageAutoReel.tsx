import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  CalculateMetadataFunction,
  Easing,
  Img,
  continueRender,
  delayRender,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { FONTS } from "./theme";
import { loadThaiFonts } from "./fonts";
import {
  PA,
  PA_M,
  type PABeat,
  type PABody,
  type PAContent,
  type PAScreenBeat,
  type PAStory,
} from "./pageauto-theme";
import content from "./content/pageauto.json";

const S = PA;
const M = PA_M;
const DATA = content as PAContent;
const EDGE = S.panelEdge;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const easeOut = Easing.out(Easing.cubic);
const easeInOut = Easing.inOut(Easing.cubic);

/** เนื้อในหน้าแอป: คอลัมน์หลักเริ่มที่ x นี้ (การ์ด 970 − ขอบ 40 − เมนู 200 − ช่องไฟ 20) */
const MAIN_X = 40 + M.sidebar.width + M.sidebar.gap;
const MAIN_W = 970 - 40 - 40 - M.sidebar.width - M.sidebar.gap;
/** ความสูงของพื้นที่เนื้อในที่ใช้ได้ (1030 − แถบหัว 105 − ขอบบน/ล่าง 40) */
const MAIN_H = 845;

export const getPageAutoStory = (slug?: string): PAStory => {
  const wanted = slug ?? DATA.defaultSlug;
  const story = DATA.stories.find((item) => item.slug === wanted);

  if (!story) {
    throw new Error(`ไม่พบเรื่อง "${wanted}" ใน src/content/pageauto.json`);
  }

  return story;
};

export const pageAutoReelMetadata: CalculateMetadataFunction<{ storySlug?: string }> = ({
  props,
}) => {
  const story = getPageAutoStory(props.storySlug);

  return {
    durationInFrames: story.beats.reduce((sum, beat) => sum + beat.frames, 0),
    props: { ...props, storySlug: story.slug },
  };
};

/* ------------------------------------------------------------------ */
/* ไอคอนเส้น (วาดเอง ไม่ต้องลงไลบรารี)                                 */
/* ------------------------------------------------------------------ */

const ICONS: Record<string, React.ReactNode> = {
  grid: (
    <>
      <rect x="3" y="3" width="7" height="7" rx="1.6" />
      <rect x="14" y="3" width="7" height="7" rx="1.6" />
      <rect x="3" y="14" width="7" height="7" rx="1.6" />
      <rect x="14" y="14" width="7" height="7" rx="1.6" />
    </>
  ),
  link: (
    <>
      <path d="M9.5 14.5l5-5" />
      <path d="M11 7.5l1.2-1.2a4 4 0 016 6L17 13.5" />
      <path d="M13 16.5l-1.2 1.2a4 4 0 01-6-6L7 10.5" />
    </>
  ),
  chat: (
    <>
      <path d="M20 4.5H4v11h4.5V20l4.5-4.5H20z" />
    </>
  ),
  list: (
    <>
      <path d="M4 6h16M4 12h16M4 18h11" />
    </>
  ),
  clock: (
    <>
      <circle cx="12" cy="12" r="8.2" />
      <path d="M12 7.6v4.8l3.2 2" />
    </>
  ),
  gear: (
    <>
      <circle cx="12" cy="12" r="3.2" />
      <path d="M12 3v2.6M12 18.4V21M3 12h2.6M18.4 12H21M5.6 5.6l1.9 1.9M16.5 16.5l1.9 1.9M18.4 5.6l-1.9 1.9M7.5 16.5l-1.9 1.9" />
    </>
  ),
  bolt: (
    <>
      <path d="M13 3L6.5 13.5H11l-1 7.5 7-11H12z" />
    </>
  ),
  tag: (
    <>
      <path d="M4 5.5h7l8 8-5.5 5.5-8-8z" />
      <circle cx="8.6" cy="9.6" r="1.2" />
    </>
  ),
  video: (
    <>
      <rect x="3" y="5" width="18" height="14" rx="3.2" />
      <path d="M10 9.6l5 2.4-5 2.4z" />
    </>
  ),
  download: (
    <>
      <path d="M12 4v11" />
      <path d="M8 11.4l4 4 4-4" />
      <path d="M4.5 19.5h15" />
    </>
  ),
  note: (
    <>
      <circle cx="7" cy="17.5" r="2.6" />
      <path d="M9.6 17.5V6.2l8-1.7v10" />
      <circle cx="15" cy="14.5" r="2.6" />
    </>
  ),
  key: (
    <>
      <circle cx="8" cy="12" r="3.6" />
      <path d="M11.6 12H21" />
      <path d="M17.4 12v3.2M20 12v2.4" />
    </>
  ),
  sparkles: (
    <>
      <path d="M11 4l1.8 4.6L17.4 10l-4.6 1.8L11 16l-1.8-4.2L4.6 10l4.6-1.4z" />
      <path d="M18 15l.9 2.2 2.1.8-2.1.9-.9 2.1-.9-2.1-2.1-.9 2.1-.8z" />
    </>
  ),
  check: (
    <>
      <circle cx="12" cy="12" r="8.4" />
      <path d="M8.2 12.4l2.6 2.5 5-5.2" />
    </>
  ),
  pulse: (
    <>
      <path d="M3 13h4l2.4-6 3.4 11 2.8-7 1.6 3H21" />
    </>
  ),
  sun: (
    <>
      <circle cx="12" cy="12" r="4" />
      <path d="M12 3.2v2.4M12 18.4v2.4M3.2 12h2.4M18.4 12h2.4M5.8 5.8l1.7 1.7M16.5 16.5l1.7 1.7M18.2 5.8l-1.7 1.7M7.5 16.5l-1.7 1.7" />
    </>
  ),
};

const Icon: React.FC<{ name: keyof typeof ICONS; size?: number; color?: string }> = ({
  name,
  size = 18,
  color = "currentColor",
}) => (
  <svg
    width={size}
    height={size}
    viewBox="0 0 24 24"
    fill="none"
    stroke={color}
    strokeWidth={1.8}
    strokeLinecap="round"
    strokeLinejoin="round"
    style={{ flex: "0 0 auto", display: "block" }}
  >
    {ICONS[name]}
  </svg>
);

/* ------------------------------------------------------------------ */
/* ชิ้นส่วน UI ของแอป                                                  */
/* ------------------------------------------------------------------ */

const BrowserBar: React.FC<{ brand: string }> = ({ brand }) => (
  <div
    style={{
      position: "absolute",
      top: 0,
      left: 0,
      right: 0,
      height: M.card.barHeight,
      display: "flex",
      alignItems: "center",
      gap: 16,
      padding: "0 34px",
      boxSizing: "border-box",
      borderBottom: `1px solid ${EDGE}`,
      background: "#FFFFFF",
    }}
  >
    <div
      style={{
        width: 46,
        height: 46,
        borderRadius: 13,
        background: `linear-gradient(135deg, ${S.blue}, ${S.blue2})`,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        boxShadow: "0 8px 18px rgba(46,107,255,0.32)",
      }}
    >
      <Icon name="bolt" size={26} color="#fff" />
    </div>
    <div style={{ lineHeight: 1.2 }}>
      <div style={{ fontFamily: FONTS.thai, fontSize: 26, fontWeight: 800, color: S.navy }}>
        {brand}
      </div>
      <div style={{ fontFamily: FONTS.thai, fontSize: 19, color: S.dim }}>
        ตอบแชทเพจอัตโนมัติ
      </div>
    </div>
    <div
      style={{
        marginLeft: "auto",
        display: "flex",
        alignItems: "center",
        gap: 10,
        padding: "9px 18px",
        borderRadius: 999,
        background: S.panel,
        border: `1px solid ${EDGE}`,
        fontFamily: FONTS.mono,
        fontSize: 20,
        color: S.sub,
      }}
    >
      <div style={{ width: 10, height: 10, borderRadius: "50%", background: S.green }} />
      pageauto.app
    </div>
  </div>
);


/** เมนูซ้ายทั้งชุดมาจาก `content/pageauto.json` → `stories[].menu` */
type MenuItem = NonNullable<PAStory["menu"]>[number];

const menuIcon = (item: MenuItem): keyof typeof ICONS =>
  item.icon && item.icon in ICONS ? (item.icon as keyof typeof ICONS) : "list";

/** ดัชนีเมนูที่ไฮไลต์ตามหน้า — -1 = ไม่ไฮไลต์ (หน้าสรุปเมนู) */
const ACTIVE: Record<PABody, number> = {
  home: 0,
  pages: 1,
  rules: 12,
  live: 12,
  activity: 13,
  off: 13,
  menu: -1,
};

const Sidebar: React.FC<{ body: PABody; menu: MenuItem[] }> = ({ body, menu }) => {
  const active = ACTIVE[body];

  return (
    <div
      style={{
        width: M.sidebar.width,
        flex: "0 0 auto",
        borderRight: `1px solid ${S.panelEdge}`,
        paddingRight: M.sidebar.gap,
        boxSizing: "border-box",
      }}
    >
      <div style={{ fontFamily: FONTS.thai, fontSize: 15, color: S.dim, marginBottom: 14 }}>
        เมนู
      </div>

      {menu.map((item, index) => {
        const on = index === active;
        return (
          <div
            key={item.label}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 10,
              height: M.sidebar.itemHeight,
              padding: "0 12px",
              marginBottom: M.sidebar.itemGap,
              borderRadius: 11,
              background: on ? S.navy : "transparent",
              color: on ? "#fff" : S.sub,
              fontFamily: FONTS.thai,
              fontSize: M.sidebar.fontSize,
              fontWeight: on ? 700 : 500,
              whiteSpace: "nowrap",
            }}
          >
            <Icon name={menuIcon(item)} size={17} color={on ? "#fff" : S.dim} />
            {item.label}
            {item.external ? (
              <span style={{ marginLeft: "auto", color: on ? "rgba(255,255,255,0.7)" : S.dim }}>↗</span>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};

const Main: React.FC<{ gap?: number; top?: number; height?: number; children: React.ReactNode }> = ({
  gap = 16,
  top = 0,
  height = MAIN_H,
  children,
}) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      top,
      width: "100%",
      height,
      display: "flex",
      flexDirection: "column",
      justifyContent: "space-between",
      gap,
      fontFamily: FONTS.thai,
    }}
  >
    {children}
  </div>
);

const CardBox: React.FC<{
  children: React.ReactNode;
  style?: React.CSSProperties;
  pad?: number;
}> = ({ children, style, pad = 20 }) => (
  <div
    style={{
      background: S.card,
      border: `1px solid ${EDGE}`,
      borderRadius: 18,
      padding: pad,
      boxSizing: "border-box",
      boxShadow: "0 10px 26px rgba(23,52,110,0.06)",
      ...style,
    }}
  >
    {children}
  </div>
);

const PanelHead: React.FC<{ label: string; right?: string }> = ({ label, right }) => (
  <div style={{ display: "flex", alignItems: "center", marginBottom: 14 }}>
    <div style={{ fontSize: 22, fontWeight: 800, color: S.navy }}>{label}</div>
    {right ? (
      <div style={{ marginLeft: "auto", fontSize: 16, fontWeight: 700, color: S.blue }}>
        {right}
      </div>
    ) : null}
  </div>
);

const Avatar: React.FC<{ letter: string; from?: string; to?: string; size?: number }> = ({
  letter,
  from = S.blue,
  to = S.blue2,
  size = 44,
}) => (
  <div
    style={{
      width: size,
      height: size,
      flex: "0 0 auto",
      borderRadius: size * 0.3,
      background: `linear-gradient(135deg, ${from}, ${to})`,
      color: "#fff",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      fontSize: size * 0.44,
      fontWeight: 800,
    }}
  >
    {letter}
  </div>
);

const Pill: React.FC<{
  label: string;
  tone?: "blue" | "green" | "gray";
  size?: number;
}> = ({ label, tone = "green", size = 15 }) => {
  const map = {
    blue: { bg: "rgba(46,107,255,0.10)", fg: S.blue },
    green: { bg: S.greenSoft, fg: S.green },
    gray: { bg: S.panel, fg: S.dim },
  } as const;
  const c = map[tone];

  return (
    <div
      style={{
        padding: "6px 13px",
        borderRadius: 999,
        background: c.bg,
        color: c.fg,
        fontSize: size,
        fontWeight: 800,
        whiteSpace: "nowrap",
      }}
    >
      {label}
    </div>
  );
};

const Cursor: React.FC<{
  local: number;
  path: { at: number; x: number; y: number }[];
  pressAt?: number;
}> = ({ local, path, pressAt }) => {
  let x = path[0].x;
  let y = path[0].y;

  for (let i = 1; i < path.length; i += 1) {
    const a = path[i - 1];
    const b = path[i];

    if (local >= b.at) {
      x = b.x;
      y = b.y;
      continue;
    }

    if (local >= a.at) {
      const t = interpolate(local, [a.at, b.at], [0, 1], { easing: easeInOut, ...clamp });
      x = a.x + (b.x - a.x) * t;
      y = a.y + (b.y - a.y) * t;
    }

    break;
  }

  const press =
    pressAt === undefined
      ? 1
      : interpolate(local, [pressAt, pressAt + 2, pressAt + 6], [1, 0.8, 1], clamp);
  const appear = interpolate(local, [0, 4], [0, 1], clamp);

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: 74,
        height: 74,
        marginLeft: -37,
        marginTop: -37,
        borderRadius: "50%",
        border: "3px solid rgba(46,107,255,0.9)",
        background: "radial-gradient(circle, rgba(46,107,255,0.18) 0%, rgba(46,107,255,0.03) 70%)",
        opacity: appear,
        transform: `scale(${press})`,
      }}
    />
  );
};

/* ------------------------------------------------------------------ */
/* 6 หน้าในแอป                                                         */
/* ------------------------------------------------------------------ */

const PAGES = [
  { name: "ร้านส้มตำป้าแดง", followers: "12.8K ผู้ติดตาม", letter: "ส" },
  { name: "Khanom House", followers: "4.2K ผู้ติดตาม", letter: "K" },
  { name: "Pet Shop BKK", followers: "9.1K ผู้ติดตาม", letter: "P" },
  { name: "บ้านสวน by แนน", followers: "2.4K ผู้ติดตาม", letter: "บ" },
];

const HomePage: React.FC<{ local: number }> = ({ local }) => {
  const btn = interpolate(local, [5, 10], [0, 1], { easing: easeOut, ...clamp });

  return (
    <>
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: MAIN_W,
          height: 250,
          borderRadius: 20,
          background: `linear-gradient(115deg, ${S.blue} 0%, ${S.blue2} 100%)`,
          padding: "30px 28px",
          boxSizing: "border-box",
          boxShadow: "0 20px 40px rgba(46,107,255,0.26)",
          overflow: "hidden",
        }}
      >
        <div style={{ fontFamily: FONTS.thai, fontSize: 33, fontWeight: 800, color: "#fff" }}>
          จัดการเพจ ให้ทำงานแทนคุณ
        </div>
        <div
          style={{
            fontFamily: FONTS.thai,
            fontSize: 18,
            color: "rgba(255,255,255,0.88)",
            marginTop: 9,
          }}
        >
          ตั้งกฎตอบ แล้วปล่อยให้เพจตอบเองทุกวัน
        </div>
        <div
          style={{
            position: "absolute",
            right: 24,
            bottom: 26,
            height: 56,
            padding: "0 24px",
            borderRadius: 14,
            background: "rgba(255,255,255,0.18)",
            border: "1.5px solid rgba(255,255,255,0.62)",
            color: "#fff",
            display: "flex",
            alignItems: "center",
            gap: 9,
            fontFamily: FONTS.thai,
            fontSize: 20,
            fontWeight: 800,
            transform: `scale(${0.94 + 0.06 * btn})`,
          }}
        >
          + เชื่อมเพจใหม่
        </div>
        <div
          style={{
            position: "absolute",
            right: -50,
            top: -60,
            width: 220,
            height: 220,
            borderRadius: "50%",
            background: "rgba(255,255,255,0.10)",
          }}
        />
      </div>

      <Main gap={16} top={266} height={579}>
        <CardBox pad={22}>
          <PanelHead label="เพจที่เชื่อมไว้" right="ดูทั้งหมด" />
          {PAGES.slice(0, 2).map((page, index) => (
            <div
              key={page.name}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 16,
                paddingTop: index === 0 ? 0 : 16,
                marginTop: index === 0 ? 0 : 16,
                borderTop: index === 0 ? undefined : `1px solid ${S.panelEdge}`,
              }}
            >
              <Avatar letter={page.letter} size={56} />
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 22, fontWeight: 700, color: S.navy }}>{page.name}</div>
                <div style={{ fontSize: 16, color: S.dim, marginTop: 4 }}>{page.followers}</div>
              </div>
              <Pill label="ตอบอยู่" size={15} />
            </div>
          ))}
        </CardBox>

        <CardBox pad={22}>
          <PanelHead label="คิวถัดไป" right="ทั้งหมด" />
          {[
            { time: "14:20", text: "ถามราคา · ส้มตำป้าแดง" },
            { time: "14:21", text: "ทักทาย · Khanom House" },
            { time: "14:23", text: "ถามโปร · Pet Shop BKK" },
          ].map((row, index) => (
            <div
              key={row.time}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 14,
                paddingTop: index === 0 ? 0 : 13,
                marginTop: index === 0 ? 0 : 13,
                borderTop: index === 0 ? undefined : `1px solid ${S.panelEdge}`,
              }}
            >
              <div style={{ fontFamily: FONTS.mono, fontSize: 17, color: S.dim }}>{row.time}</div>
              <div style={{ fontSize: 18, color: S.ink, flex: 1 }}>{row.text}</div>
              <Icon name="bolt" size={19} color={S.blue} />
            </div>
          ))}
        </CardBox>

        <div style={{ fontSize: 15, color: S.dim, textAlign: "center" }}>
          ทำงานในเครื่องคุณ · ใช้ Facebook Graph API
        </div>
      </Main>

      <Cursor
        local={local}
        path={[
          { at: 4, x: 430, y: 430 },
          { at: 16, x: 546, y: 196 },
        ]}
        pressAt={18}
      />
    </>
  );
};

const PagesPage: React.FC<{ local: number }> = ({ local }) => {
  const press = interpolate(local, [12, 16], [0, 1], { easing: easeOut, ...clamp });

  return (
    <>
      <Main gap={14}>
        <div>
          <div style={{ fontSize: 31, fontWeight: 800, color: S.navy }}>
            เลือกเพจที่จะให้ตอบ
          </div>
          <div style={{ fontSize: 17, color: S.dim, marginTop: 6 }}>
            เชื่อมได้หลายเพจ แต่เปิดตอบทีละเพจ
          </div>
        </div>

        {PAGES.map((page, index) => {
          const on = index === 0;
          const pop = interpolate(local, [index * 2, index * 2 + 6], [0, 1], {
            easing: easeOut,
            ...clamp,
          });

          return (
            <div
              key={page.name}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 16,
                height: 130,
                padding: "0 20px",
                boxSizing: "border-box",
                borderRadius: 16,
                background: on ? "rgba(46,107,255,0.06)" : S.card,
                border: `2px solid ${on ? S.blue : EDGE}`,
                boxShadow: on ? "0 12px 26px rgba(46,107,255,0.16)" : "none",
                opacity: pop,
                transform: `translateY(${(1 - pop) * 14}px)`,
              }}
            >
              <Avatar letter={page.letter} size={54} />
              <div style={{ flex: 1 }}>
                <div style={{ fontSize: 22, fontWeight: 700, color: S.navy }}>{page.name}</div>
                <div style={{ fontSize: 16, color: S.dim, marginTop: 4 }}>{page.followers}</div>
              </div>
              <div
                style={{
                  width: 32,
                  height: 32,
                  borderRadius: "50%",
                  border: `2px solid ${on ? S.blue : "rgba(20,40,90,0.18)"}`,
                  background: on ? S.blue : "transparent",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                {on ? (
                  <div
                    style={{
                      width: 12,
                      height: 7,
                      borderLeft: "2.5px solid #fff",
                      borderBottom: "2.5px solid #fff",
                      transform: "rotate(-45deg) translateY(-1px)",
                    }}
                  />
                ) : null}
              </div>
            </div>
          );
        })}

        <div
          style={{
            height: 100,
            borderRadius: 16,
            background: `linear-gradient(115deg, ${S.blue}, ${S.blue2})`,
            color: "#fff",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: 24,
            fontWeight: 800,
            boxShadow: `0 16px 34px rgba(46,107,255,${0.24 + press * 0.16})`,
            transform: `scale(${1 - press * 0.015})`,
          }}
        >
          เชื่อมเพจ 1 เพจ
        </div>

        <div style={{ fontSize: 16, color: S.dim, textAlign: "center" }}>
          ใช้สิทธิ์ผู้ดูแลเพจ · ยกเลิกได้ทุกเมื่อ
        </div>
      </Main>

      <Cursor
        local={local}
        path={[
          { at: 0, x: 400, y: 500 },
          { at: 14, x: 340, y: 660 },
        ]}
        pressAt={17}
      />
    </>
  );
};

const RULES = [
  { key: "ราคา", reply: "สวัสดีค่ะ ราคาเริ่ม ฿59 ส่งฟรีเมื่อซื้อครบ ฿300" },
  { key: "ส่งไหม", reply: "มีส่งทั่วประเทศค่ะ ส่งใน 1–2 วันทำการ" },
  { key: "เปิดกี่โมง", reply: "ร้านเปิด 09:00–20:00 ทุกวันค่ะ" },
  { key: "โปร", reply: "มีโปรส่งฟรีเมื่อซื้อครบ ฿500 ถึงสิ้นเดือนค่ะ" },
];

const RulesPage: React.FC<{ local: number }> = ({ local }) => {
  const save = interpolate(local, [16, 40], [0, 100], { easing: easeInOut, ...clamp });

  return (
    <>
      <Main gap={12}>
        <div style={{ display: "flex", alignItems: "center" }}>
          <div style={{ fontSize: 31, fontWeight: 800, color: S.navy }}>กฎตอบ</div>
          <div style={{ marginLeft: "auto" }}>
            <Pill label="4 กฎ" tone="blue" size={16} />
          </div>
        </div>

        {RULES.map((rule, index) => {
          const pop = interpolate(local, [index * 4, index * 4 + 7], [0, 1], {
            easing: easeOut,
            ...clamp,
          });

          return (
            <CardBox
              key={rule.key}
              pad={22}
              style={{
                opacity: pop,
                transform: `translateY(${(1 - pop) * 12}px)`,
                border: `1.5px solid ${index === 0 ? "rgba(46,107,255,0.35)" : EDGE}`,
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: 8,
                    padding: "7px 14px",
                    borderRadius: 10,
                    background: "rgba(46,107,255,0.10)",
                    color: S.blue,
                    fontSize: 17,
                    fontWeight: 800,
                  }}
                >
                  <Icon name="tag" size={17} color={S.blue} />
                  {rule.key}
                </div>
                <div style={{ fontSize: 16, color: S.dim }}>ตอบทันที</div>
                <div
                  style={{
                    marginLeft: "auto",
                    width: 50,
                    height: 27,
                    borderRadius: 999,
                    background: S.green,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "flex-end",
                    paddingRight: 4,
                    boxSizing: "border-box",
                  }}
                >
                  <div
                    style={{ width: 19, height: 19, borderRadius: "50%", background: "#fff" }}
                  />
                </div>
              </div>
              <div style={{ fontSize: 18, color: S.ink, marginTop: 12, lineHeight: 1.5 }}>
                {rule.reply}
              </div>
            </CardBox>
          );
        })}

        <CardBox style={{ background: S.panel }} pad={20}>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              fontSize: 17,
              color: S.sub,
              fontWeight: 700,
            }}
          >
            <div
              style={{
                width: 16,
                height: 16,
                borderRadius: "50%",
                background: S.amber,
                marginRight: 10,
              }}
            />
            กำลังบันทึกกฎ…
            <div style={{ marginLeft: "auto", fontFamily: FONTS.mono, color: S.navy }}>
              {Math.round(save)}%
            </div>
          </div>
          <div
            style={{
              marginTop: 13,
              height: 12,
              borderRadius: 6,
              background: "rgba(20,40,90,0.08)",
              overflow: "hidden",
            }}
          >
            <div
              style={{
                width: `${save}%`,
                height: "100%",
                borderRadius: 6,
                background: `linear-gradient(90deg, ${S.blue}, ${S.blue2})`,
              }}
            />
          </div>
        </CardBox>
      </Main>

      <Cursor local={local} path={[{ at: 0, x: 480, y: 430 }]} />
    </>
  );
};

const LivePage: React.FC<{ local: number }> = ({ local }) => {
  const ask = interpolate(local, [0, 5], [0, 1], { easing: easeOut, ...clamp });
  const reply = interpolate(local, [7, 12], [0, 1], { easing: easeOut, ...clamp });
  const tag = interpolate(local, [13, 17], [0, 1], { easing: easeOut, ...clamp });
  const dots = Math.floor(local / 3) % 3;

  return (
    <Main gap={16}>
      <div style={{ display: "flex", alignItems: "center", gap: 15 }}>
        <Avatar letter="ส" size={60} />
        <div style={{ flex: 1 }}>
          <div style={{ fontSize: 24, fontWeight: 800, color: S.navy }}>ร้านส้มตำป้าแดง</div>
          <div style={{ fontSize: 16, color: S.dim, marginTop: 3 }}>
            Messenger · ตอบอัตโนมัติ
          </div>
        </div>
        <Pill label="เปิด" size={16} />
      </div>

      <CardBox
        pad={22}
        style={{ height: 540, display: "flex", flexDirection: "column", justifyContent: "space-between" }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "flex-start",
            opacity: ask,
            transform: `translateY(${(1 - ask) * 10}px)`,
          }}
        >
          <div
            style={{
              maxWidth: 400,
              padding: "16px 20px",
              borderRadius: "20px 20px 20px 6px",
              background: S.panel,
              border: `1px solid ${EDGE}`,
              fontSize: 21,
              color: S.ink,
              lineHeight: 1.45,
            }}
          >
            สวัสดีค่ะ ราคาเท่าไหร่ ส่งไหมคะ
          </div>
        </div>

        <div style={{ display: "flex", justifyContent: "flex-start", height: 40 }}>
          {local < 8 && local >= 4 ? (
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 6,
                padding: "0 18px",
                borderRadius: 999,
                background: S.panel,
                border: `1px solid ${EDGE}`,
              }}
            >
              {[0, 1, 2].map((i) => (
                <div
                  key={i}
                  style={{
                    width: 9,
                    height: 9,
                    borderRadius: "50%",
                    background: i === dots ? S.blue : "rgba(20,40,90,0.18)",
                  }}
                />
              ))}
            </div>
          ) : null}
        </div>

        <div
          style={{
            display: "flex",
            justifyContent: "flex-end",
            opacity: reply,
            transform: `translateY(${(1 - reply) * 10}px)`,
          }}
        >
          <div
            style={{
              maxWidth: 440,
              padding: "16px 20px",
              borderRadius: "20px 20px 6px 20px",
              background: `linear-gradient(135deg, ${S.blue}, #5B7CFF)`,
              fontSize: 21,
              color: "#fff",
              lineHeight: 1.5,
              boxShadow: "0 12px 26px rgba(46,107,255,0.24)",
            }}
          >
            สวัสดีค่ะ ราคาเริ่ม ฿59 ส่งฟรีเมื่อซื้อครบ ฿300 ค่ะ
          </div>
        </div>

        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "flex-end",
            gap: 10,
            opacity: tag,
          }}
        >
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 7,
              padding: "6px 14px",
              borderRadius: 999,
              background: S.greenSoft,
              color: S.green,
              fontSize: 16,
              fontWeight: 800,
            }}
          >
            <Icon name="bolt" size={16} color={S.green} />
            ตอบใน 0.8 วิ
          </div>
          <div style={{ fontSize: 15, color: S.dim }}>ไม่ต้องรอเจ้าของร้าน</div>
        </div>
      </CardBox>

      <CardBox style={{ background: S.panel }} pad={20}>
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 11,
            fontSize: 17,
            color: S.sub,
          }}
        >
          <Icon name="clock" size={19} color={S.green} />
          ตอบแล้ว 128 แชทวันนี้
          <div style={{ marginLeft: "auto", color: S.dim }}>00:00 – 24:00</div>
        </div>
      </CardBox>
    </Main>
  );
};

const ActivityPage: React.FC<{ local: number; ghost?: boolean }> = ({ local, ghost }) => (
  <>
    <Main gap={16}>
      <div style={{ display: "flex", alignItems: "center" }}>
        <div style={{ fontSize: 31, fontWeight: 800, color: S.navy }}>กิจกรรมล่าสุด</div>
        <div style={{ marginLeft: "auto", fontSize: 16, fontWeight: 700, color: S.blue }}>
          ทั้งหมด
        </div>
      </div>

      <div style={{ display: "flex", gap: 14 }}>
        {[
          { value: "128", label: "ตอบแล้ววันนี้" },
          { value: "2", label: "รอตอบ" },
          { value: "3", label: "เพจที่เชื่อม" },
        ].map((stat, index) => {
          const pop = interpolate(local, [index * 3, index * 3 + 7], [0, 1], {
            easing: easeOut,
            ...clamp,
          });

          return (
            <CardBox
              key={stat.label}
              pad={22}
              style={{
                flex: 1,
                opacity: pop,
                transform: `translateY(${(1 - pop) * 12}px)`,
              }}
            >
              <div style={{ fontSize: 42, fontWeight: 800, color: S.navy }}>{stat.value}</div>
              <div style={{ fontSize: 16, color: S.dim, marginTop: 4 }}>{stat.label}</div>
            </CardBox>
          );
        })}
      </div>

      <CardBox pad={22}>
        {[
          { time: "14:21", text: "ตอบอัตโนมัติ · ราคา", page: "ส้มตำป้าแดง" },
          { time: "14:20", text: "ตอบอัตโนมัติ · ส่งไหม", page: "Khanom House" },
          { time: "14:18", text: "ตอบอัตโนมัติ · เปิดกี่โมง", page: "Pet Shop BKK" },
          { time: "14:12", text: "ตอบอัตโนมัติ · โปร", page: "ส้มตำป้าแดง" },
          { time: "14:08", text: "เชื่อมเพจสำเร็จ", page: "บ้านสวน by แนน" },
        ].map((row, index) => (
          <div
            key={row.time + row.text}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 14,
              paddingTop: index === 0 ? 0 : 15,
              marginTop: index === 0 ? 0 : 15,
              borderTop: index === 0 ? undefined : `1px solid ${S.panelEdge}`,
            }}
          >
            <div
              style={{
                width: 36,
                height: 36,
                borderRadius: 11,
                background: S.greenSoft,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <Icon name="chat" size={19} color={S.green} />
            </div>
            <div style={{ flex: 1 }}>
              <div style={{ fontSize: 19, color: S.ink }}>{row.text}</div>
              <div style={{ fontSize: 15, color: S.dim, marginTop: 3 }}>{row.page}</div>
            </div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 16, color: S.dim }}>{row.time}</div>
          </div>
        ))}
      </CardBox>

      <CardBox style={{ background: S.panel }} pad={20}>
        <div style={{ display: "flex", alignItems: "center", gap: 11, fontSize: 17, color: S.sub }}>
          <Icon name="clock" size={19} color={S.blue} />
          รายงานรายวัน · ส่งเข้า LINE ทุก 09:00
        </div>
      </CardBox>
    </Main>

    {ghost ? null : <Cursor local={local} path={[{ at: 0, x: 440, y: 480 }]} />}
  </>
);

const OffPage: React.FC<{ local: number }> = ({ local }) => {
  const overlay = interpolate(local, [12, 17], [0, 1], { easing: easeOut, ...clamp });
  const pill = interpolate(local, [18, 23], [0, 1], { easing: easeOut, ...clamp });

  return (
    <>
      <ActivityPage local={0} ghost />

      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: MAIN_W,
          height: MAIN_H,
          borderRadius: 20,
          background: `rgba(246,249,255,${0.92 * overlay})`,
          opacity: overlay,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 18,
          fontFamily: FONTS.thai,
        }}
      >
        <div
          style={{
            width: 96,
            height: 96,
            borderRadius: 30,
            background: S.greenSoft,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <div
            style={{
              width: 38,
              height: 18,
              borderLeft: `5px solid ${S.green}`,
              borderBottom: `5px solid ${S.green}`,
              transform: "rotate(-45deg) translateY(-5px)",
            }}
          />
        </div>
        <div style={{ fontSize: 52, fontWeight: 800, color: S.navy }}>หยุดทำงานแล้ว</div>
        <div style={{ fontSize: 22, color: S.sub, textAlign: "center", lineHeight: 1.55 }}>
          เพจยังอยู่ครบ ไม่มีค่าใช้จ่ายค้าง
          <br />
          เปิดกลับได้ทุกเมื่อ
        </div>
        <div
          style={{
            marginTop: 16,
            height: 84,
            padding: "0 52px",
            borderRadius: 18,
            background: S.green,
            color: "#fff",
            display: "flex",
            alignItems: "center",
            fontSize: 27,
            fontWeight: 800,
            boxShadow: "0 18px 36px rgba(15,169,104,0.3)",
            opacity: pill,
            transform: `scale(${0.92 + pill * 0.08})`,
          }}
        >
          เปิดอีกครั้ง
        </div>

        <Cursor
          local={local}
          path={[
            { at: 2, x: 410, y: 260 },
            { at: 24, x: 335, y: 553 },
          ]}
          pressAt={26}
        />
      </div>
    </>
  );
};

/** หน้าสรุปเมนู — อธิบายฟังก์ชันของเมนูทั้งชุด (2 คอลัมน์) */
const MenuPage: React.FC<{ menu: MenuItem[] }> = ({ menu }) => (
  <div style={{ height: "100%", display: "flex", flexDirection: "column" }}>
    <PanelHead label="เมนูในแอป" right={`${menu.length} รายการ`} />
    <div
      style={{
        flex: 1,
        minHeight: 0,
        display: "grid",
        gridTemplateColumns: "1fr 1fr",
        gridAutoFlow: "row",
        gridAutoRows: "1fr",
        columnGap: 12,
        rowGap: 8,
      }}
    >
      {menu.map((item) => (
        <div
          key={item.label}
          style={{
            display: "flex",
            alignItems: "center",
            gap: 10,
            minWidth: 0,
            background: S.panel,
            border: `1px solid ${S.panelEdge}`,
            borderRadius: 13,
            padding: "6px 10px",
            boxSizing: "border-box",
          }}
        >
          <div
            style={{
              width: 32,
              height: 32,
              flex: "0 0 auto",
              borderRadius: 10,
              background: S.glow,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Icon name={menuIcon(item)} size={18} color={S.blue} />
          </div>
          <div style={{ minWidth: 0 }}>
            <div
              style={{
                fontSize: 18,
                fontWeight: 700,
                color: S.navy,
                lineHeight: 1.25,
                whiteSpace: "nowrap",
              }}
            >
              {item.label}
              {item.external ? <span style={{ color: S.dim, fontSize: 14 }}> ↗</span> : null}
            </div>
            <div style={{ fontSize: 14, color: S.sub, lineHeight: 1.35 }}>{item.desc}</div>
          </div>
        </div>
      ))}
    </div>
  </div>
);

const renderPage = (beat: PAScreenBeat, local: number, menu: MenuItem[]): React.ReactNode => {
  switch (beat.body) {
    case "menu":
      return <MenuPage menu={menu} />;
    case "home":
      return <HomePage local={local} />;
    case "pages":
      return <PagesPage local={local} />;
    case "rules":
      return <RulesPage local={local} />;
    case "live":
      return <LivePage local={local} />;
    case "activity":
      return <ActivityPage local={local} />;
    case "off":
      return <OffPage local={local} />;
    default:
      return null;
  }
};

/* ------------------------------------------------------------------ */
/* การ์ดหน้าแอป + การเลื่อนหน้า                                        */
/* ------------------------------------------------------------------ */

const ScreenCard: React.FC<{
  brand: string;
  menu: MenuItem[];
  beats: PABeat[];
  starts: number[];
  index: number;
  frame: number;
  durationInFrames: number;
}> = ({ brand, menu, beats, starts, index, frame, durationInFrames }) => {
  const firstScreen = beats.findIndex((beat) => beat.kind === "screen");
  const lastScreen = beats.reduce((last, beat, i) => (beat.kind === "screen" ? i : last), firstScreen);

  const idx = Math.min(Math.max(index, firstScreen), lastScreen);
  const beat = beats[idx] as PAScreenBeat;
  const local = frame - starts[idx];

  const lift = interpolate(
    frame,
    [M.motion.liftFrom, M.motion.liftFrom + M.motion.liftFrames],
    [1450, 0],
    { easing: easeOut, ...clamp },
  );

  const zoom = 1 + M.motion.zoom * (frame / Math.max(1, durationInFrames - 1));

  const entering = idx > firstScreen;
  const swipe = entering
    ? interpolate(local, [0, M.motion.swipeFrames], [0, 1], { easing: easeOut, ...clamp })
    : 1;

  const prev = idx > firstScreen ? (beats[idx - 1] as PAScreenBeat) : null;
  const showPrev = prev !== null && entering && local < M.motion.swipeFrames;

  return (
    <div
      style={{
        position: "absolute",
        left: M.card.x,
        top: M.card.y,
        width: M.card.width,
        height: M.card.height,
        borderRadius: M.card.radius,
        background: S.card,
        border: `1px solid ${EDGE}`,
        boxShadow: "0 40px 110px rgba(23,52,110,0.18), 0 8px 24px rgba(23,52,110,0.08)",
        overflow: "hidden",
        transform: `translateY(${lift}px) scale(${zoom})`,
        transformOrigin: "center center",
      }}
    >
      <BrowserBar brand={brand} />

      <div
        style={{
          position: "absolute",
          top: M.card.barHeight,
          left: 0,
          right: 0,
          bottom: 0,
          padding: M.card.inset,
          boxSizing: "border-box",
          background: S.card,
        }}
      >
        {/* เมนูซ้ายอยู่นิ่ง — เลื่อนเฉพาะคอลัมน์เนื้อในตอนเปลี่ยนหน้า */}
        <Sidebar body={beat.body} menu={menu} />

        <div
          style={{
            position: "absolute",
            left: MAIN_X,
            top: 40,
            width: MAIN_W,
            height: MAIN_H,
            overflow: "hidden",
          }}
        >
          {showPrev && prev ? (
            <div
              style={{
                position: "absolute",
                inset: 0,
                background: S.card,
                transform: `translateX(${-100 * swipe}%)`,
              }}
            >
              {renderPage(prev, frame - starts[idx - 1], menu)}
            </div>
          ) : null}

          <div
            style={{
              position: "absolute",
              inset: 0,
              background: S.card,
              transform: `translateX(${entering ? 100 * (1 - swipe) : 0}%)`,
            }}
          >
            {renderPage(beat, local, menu)}
          </div>
        </div>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* ชั้นบน: eyebrow คงที่ + พาดหัวสลับในช่อง (มาสก์ 7 เฟรม)              */
/* ------------------------------------------------------------------ */

const Chrome: React.FC<{
  story: PAStory;
  beats: PABeat[];
  starts: number[];
  index: number;
  frame: number;
  hidden: boolean;
}> = ({ story, beats, starts, index, frame, hidden }) => {
  if (hidden) {
    return null;
  }

  const beat = beats[index];
  const local = frame - starts[index];
  const headline = beat.kind === "screen" ? beat : null;
  const prevBeat =
    index > 0 && beats[index - 1].kind === "screen" ? (beats[index - 1] as PAScreenBeat) : null;

  const p = interpolate(local, [0, M.motion.headFrames], [0, 1], { easing: easeOut, ...clamp });

  const badge = headline?.step ?? 0;
  const color = headline?.tone === "ok" ? S.green : S.navy;

  return (
    <>
      <div
        style={{
          position: "absolute",
          left: M.eyebrow.x,
          top: M.eyebrow.y,
          fontFamily: FONTS.thai,
          fontSize: M.eyebrow.size,
          fontWeight: 700,
          color: S.sky,
        }}
      >
        {story.brand} · {story.eyebrow}
      </div>

      {headline ? (
        <div
          style={{
            position: "absolute",
            left: M.head.x,
            top: M.head.y,
            width: 920,
            height: M.head.height,
            overflow: "hidden",
          }}
        >
          {prevBeat && local < M.motion.headFrames ? (
            <div
              style={{
                position: "absolute",
                left: 0,
                top: 0,
                fontFamily: FONTS.thai,
                fontSize: M.head.size,
                fontWeight: 800,
                lineHeight: `${M.head.height}px`,
                color: S.navy,
                whiteSpace: "nowrap",
                transform: `translateY(${interpolate(p, [0, 1], [0, -96])}px)`,
              }}
            >
              {prevBeat.head}
            </div>
          ) : null}

          <div
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              display: "flex",
              alignItems: "center",
              gap: badge ? M.head.badge - M.head.x - 44 : 0,
              fontFamily: FONTS.thai,
              fontSize: M.head.size,
              fontWeight: 800,
              lineHeight: `${M.head.height}px`,
              color,
              whiteSpace: "nowrap",
              opacity: 0.3 + 0.7 * p,
              transform: `translateY(${28 * (1 - p)}px)`,
            }}
          >
            {badge ? (
              <div
                style={{
                  width: 44,
                  height: 44,
                  borderRadius: "50%",
                  background: S.blue,
                  color: "#fff",
                  fontSize: 26,
                  fontWeight: 800,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  lineHeight: 1,
                }}
              >
                {badge}
              </div>
            ) : null}
            <div>{headline.head}</div>
          </div>
        </div>
      ) : null}
    </>
  );
};

/* ------------------------------------------------------------------ */
/* ฉากเปิด (hero) + การ์ดปิด (ราคา)                                    */
/* ------------------------------------------------------------------ */

const Hero: React.FC<{ beat: Extract<PABeat, { kind: "hero" }> }> = ({ beat }) => (
  <div style={{ position: "absolute", inset: 0 }}>
    {beat.photo ? (
      <Img
        src={staticFile(beat.photo)}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
    ) : null}

    <AbsoluteFill
      style={{
        background:
          "linear-gradient(180deg, rgba(238,243,253,0.18) 0%, rgba(238,243,253,0.66) 44%, #EEF3FD 96%)",
      }}
    />

    <div
      style={{
        position: "absolute",
        left: 71,
        top: 606,
        fontFamily: FONTS.thai,
        fontSize: 84,
        fontWeight: 800,
        lineHeight: 1.16,
        color: S.navy,
      }}
    >
      {beat.head.map((line) => (
        <div key={line}>{line}</div>
      ))}
    </div>

    <div
      style={{
        position: "absolute",
        left: 71,
        top: 858,
        height: 112,
        padding: "0 46px",
        borderRadius: 20,
        background: `linear-gradient(115deg, ${S.blue}, ${S.blue2})`,
        boxShadow: "0 22px 50px rgba(46,107,255,0.32)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontFamily: FONTS.thai,
        fontSize: 44,
        fontWeight: 800,
        color: "#fff",
      }}
    >
      {beat.cta}
    </div>

    <div
      style={{
        position: "absolute",
        left: 71,
        top: 1000,
        fontFamily: FONTS.thai,
        fontSize: 26,
        color: S.sub,
      }}
    >
      {beat.note}
    </div>
  </div>
);

const EndCard: React.FC<{ beat: Extract<PABeat, { kind: "endcard" }>; local: number }> = ({
  beat,
  local,
}) => {
  const fade = interpolate(local, [0, 10], [0, 1], { easing: easeOut, ...clamp });
  const rise = (delay: number) =>
    interpolate(local, [delay, delay + 8], [26, 0], { easing: easeOut, ...clamp });
  const endIcons: (keyof typeof ICONS)[] = ["link", "chat", "bolt", "clock"];

  return (
    <AbsoluteFill
      style={{
        opacity: fade,
        background: `radial-gradient(100% 60% at 50% 42%, #FFFFFF 0%, ${S.bg} 74%)`,
        fontFamily: FONTS.thai,
      }}
    >
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 392,
          display: "flex",
          justifyContent: "center",
        }}
      >
        <div
          style={{
            width: 124,
            height: 124,
            borderRadius: 34,
            background: `linear-gradient(135deg, ${S.blue}, ${S.blue2})`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            boxShadow: "0 24px 60px rgba(46,107,255,0.32)",
          }}
        >
          <Icon name="bolt" size={66} color="#fff" />
        </div>
      </div>

      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 660,
          textAlign: "center",
          fontSize: 92,
          fontWeight: 800,
          lineHeight: 1.14,
          color: S.navy,
          opacity: fade,
          transform: `translateY(${rise(4)}px)`,
        }}
      >
        {beat.head.map((line) => (
          <div key={line}>{line}</div>
        ))}
      </div>

      <div
        style={{
          position: "absolute",
          left: (1080 - 480) / 2,
          top: 940,
          width: 480,
          height: 196,
          borderRadius: 30,
          background: `linear-gradient(115deg, ${S.blue}, ${S.blue2})`,
          color: "#fff",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: 72,
          fontWeight: 800,
          boxShadow: "0 30px 70px rgba(46,107,255,0.34)",
          opacity: fade,
          transform: `translateY(${rise(9)}px)`,
        }}
      >
        {beat.cta}
      </div>

      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 1190,
          textAlign: "center",
          fontSize: 31,
          color: S.sub,
          opacity: fade,
        }}
      >
        {beat.sub}
      </div>

      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 1300,
          display: "flex",
          justifyContent: "center",
          gap: 22,
          opacity: fade,
          transform: `translateY(${rise(14)}px)`,
        }}
      >
        {Array.from({ length: beat.icons }).map((_, i) => (
          <div
            key={`icon-${i}`}
            style={{
              width: 88,
              height: 88,
              borderRadius: 22,
              background: "#FFFFFF",
              border: `1px solid ${EDGE}`,
              boxShadow: "0 10px 24px rgba(23,52,110,0.08)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <Icon name={endIcons[i % endIcons.length]} size={38} color={S.blue} />
          </div>
        ))}
      </div>

      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 1450,
          textAlign: "center",
          fontFamily: FONTS.mono,
          fontSize: 30,
          color: S.sub,
          opacity: fade,
        }}
      >
        {beat.domain}
      </div>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* composition หลัก                                                     */
/* ------------------------------------------------------------------ */

/**
 * สูตร F — "สาธิตแอป 9 วิ" (ธีมสว่าง): การ์ดหน้าจอ 1 ใบนิ่งกลางจอ
 * + eyebrow คงที่ + พาดหัวสลับตามขั้นตอน + การ์ดปิดท้าย · 0 คัต
 */
export const PageAutoReel: React.FC<{ storySlug?: string }> = ({ storySlug }) => {
  const story = getPageAutoStory(storySlug);
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const [handle] = useState(() => delayRender("กำลังโหลดฟอนต์ไทย"));

  useEffect(() => {
    loadThaiFonts()
      .then(() => continueRender(handle))
      .catch((err) => {
        console.error("โหลดฟอนต์ไทยไม่สำเร็จ", err);
        continueRender(handle);
      });
  }, [handle]);

  const beats = story.beats;
  const starts: number[] = [];
  let cursor = 0;
  for (const beat of beats) {
    starts.push(cursor);
    cursor += beat.frames;
  }

  let index = 0;
  for (let i = 0; i < beats.length; i += 1) {
    if (frame >= starts[i]) {
      index = i;
    }
  }

  const lastIndex = beats.length - 1;
  const hero = beats[0];
  const end = beats[lastIndex];
  const isHero = index === 0 && hero.kind === "hero";
  const isEnd = index === lastIndex && end.kind === "endcard";

  const photoOpacity = interpolate(
    frame,
    [M.motion.liftFrom, M.motion.liftFrom + 20],
    [1, 0.4],
    clamp,
  );

  return (
    <AbsoluteFill style={{ backgroundColor: S.bg, fontFamily: FONTS.thai }}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(120% 70% at 50% 38%, #FFFFFF 0%, ${S.glow} 52%, ${S.bg} 100%)`,
        }}
      />

      {hero.kind === "hero" && hero.photo ? (
        <AbsoluteFill style={{ opacity: isEnd ? 0 : photoOpacity }}>
          <Hero beat={hero} />
        </AbsoluteFill>
      ) : null}

      <Chrome
        story={story}
        beats={beats}
        starts={starts}
        index={index}
        frame={frame}
        hidden={isHero || isEnd}
      />

      <ScreenCard
        brand={story.brand}
        menu={story.menu ?? []}
        beats={beats}
        starts={starts}
        index={index}
        frame={frame}
        durationInFrames={durationInFrames}
      />

      {isEnd && end.kind === "endcard" ? (
        <EndCard beat={end} local={frame - starts[lastIndex]} />
      ) : null}
    </AbsoluteFill>
  );
};
