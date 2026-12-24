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
  APPDEMO,
  APPDEMO_M,
  type AppDemoBeat,
  type AppDemoContent,
  type AppDemoStory,
  type ScreenBeat,
} from "./appdemo-theme";
import content from "./content/appdemo.json";

const S = APPDEMO;
const M = APPDEMO_M;
const DATA = content as AppDemoContent;
const EDGE = "rgba(255,255,255,0.06)";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const easeOut = Easing.out(Easing.cubic);
const easeInOut = Easing.inOut(Easing.cubic);

export const getAppDemoStory = (slug?: string): AppDemoStory => {
  const wanted = slug ?? DATA.defaultSlug;
  const story = DATA.stories.find((item) => item.slug === wanted);

  if (!story) {
    throw new Error(`ไม่พบเรื่อง "${wanted}" ใน src/content/appdemo.json`);
  }

  return story;
};

/** ความยาวคลิป = ผลรวมบีต (ค่าเริ่มต้น 286 เฟรม = 9.53 วิ) */
export const appDemoReelMetadata: CalculateMetadataFunction<{
  storySlug?: string;
}> = ({ props }) => {
  const story = getAppDemoStory(props.storySlug);

  return {
    durationInFrames: story.beats.reduce((sum, beat) => sum + beat.frames, 0),
    props: { ...props, storySlug: story.slug },
  };
};

/* ------------------------------------------------------------------ */
/* ชิ้นส่วน UI ของ "แอป" — วาดด้วย CSS ล้วน ไม่ต้อง screen recording  */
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
      padding: "0 40px",
      boxSizing: "border-box",
      borderBottom: `1px solid ${EDGE}`,
    }}
  >
    <div
      style={{
        width: 46,
        height: 46,
        borderRadius: 13,
        background: S.blue,
        color: "#fff",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontFamily: FONTS.thai,
        fontSize: 28,
        fontWeight: 800,
      }}
    >
      x
    </div>
    <div style={{ lineHeight: 1.15 }}>
      <div style={{ fontFamily: FONTS.thai, fontSize: 26, fontWeight: 700, color: S.white }}>
        {brand.split(" ")[0]}
      </div>
      <div style={{ fontFamily: FONTS.thai, fontSize: 20, color: S.dim }}>
        Compute / Cloud Server
      </div>
    </div>
    <div style={{ marginLeft: "auto", fontFamily: FONTS.mono, fontSize: 22, color: S.dim }}>
      my.xver.cloud
    </div>
  </div>
);

/** หน้าของแอป — พื้นทึบเต็มพื้นที่เนื้อใน เพื่อให้การเลื่อนซ้ายกลบหน้าเก่าได้ */
const Page: React.FC<{ tx: number; children: React.ReactNode }> = ({ tx, children }) => (
  <div
    style={{
      position: "absolute",
      top: M.card.barHeight,
      left: 0,
      width: M.card.width,
      bottom: 0,
      padding: M.card.inset,
      boxSizing: "border-box",
      background: S.card,
      transform: `translateX(${tx}px)`,
    }}
  >
    {children}
  </div>
);

const Check: React.FC<{ size?: number; color?: string }> = ({ size = 22, color = "#fff" }) => (
  <div
    style={{
      width: size,
      height: size * 0.55,
      borderLeft: `4px solid ${color}`,
      borderBottom: `4px solid ${color}`,
      transform: "rotate(-45deg) translateY(-4px)",
    }}
  />
);

const PrimaryButton: React.FC<{
  label: string;
  tone?: "blue" | "green";
  spinner?: boolean;
  local?: number;
}> = ({ label, tone = "blue", spinner, local = 0 }) => (
  <div
    style={{
      position: "absolute",
      left: 40,
      top: 620,
      width: 890,
      height: 92,
      borderRadius: 16,
      background: tone === "green" ? S.green : S.blue,
      color: tone === "green" ? "#06120C" : "#fff",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      gap: 18,
      fontFamily: FONTS.thai,
      fontSize: 32,
      fontWeight: 800,
    }}
  >
    {spinner ? (
      <div
        style={{
          width: 28,
          height: 28,
          borderRadius: "50%",
          border: "4px solid rgba(255,255,255,0.35)",
          borderTopColor: "#fff",
          transform: `rotate(${local * 40}deg)`,
        }}
      />
    ) : null}
    {label}
  </div>
);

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
      : interpolate(local, [pressAt, pressAt + 2, pressAt + 6], [1, 0.78, 1], clamp);
  const appear = interpolate(local, [0, 4], [0, 1], clamp);

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: 76,
        height: 76,
        marginLeft: -38,
        marginTop: -38,
        borderRadius: "50%",
        border: "3px solid rgba(255,255,255,0.92)",
        background: "radial-gradient(circle, rgba(255,255,255,0.22) 0%, rgba(255,255,255,0.04) 70%)",
        opacity: appear,
        transform: `scale(${press})`,
      }}
    />
  );
};

/* ------------------------------------------------------------------ */
/* 6 หน้าในแอป                                                         */
/* ------------------------------------------------------------------ */

const PLANS = [
  { name: "Starter", spec: "1 vCPU · 2 GB RAM", price: "฿0.15" },
  { name: "Basic", spec: "2 vCPU · 4 GB RAM", price: "฿0.25" },
  { name: "Pro", spec: "4 vCPU · 8 GB RAM", price: "฿0.60" },
];

const OSES = ["Ubuntu 24.04", "Debian 12", "CentOS Stream 9", "Fedora 41", "Arch Linux"];

const PlansPage: React.FC<{ local: number }> = ({ local }) => (
  <>
    {PLANS.map((plan, index) => {
      const active = index === 1;
      const pop = interpolate(local, [index * 2, index * 2 + 6], [0, 1], {
        easing: easeOut,
        ...clamp,
      });

      return (
        <div
          key={plan.name}
          style={{
            position: "absolute",
            left: 40,
            top: 40 + index * 170,
            width: 890,
            height: 150,
            borderRadius: 16,
            background: S.inset,
            border: `2px solid ${active ? S.blue : EDGE}`,
            boxShadow: active ? `0 0 32px rgba(32,96,232,0.35)` : undefined,
            display: "flex",
            alignItems: "center",
            padding: "0 30px",
            boxSizing: "border-box",
            opacity: pop,
            transform: `translateY(${(1 - pop) * 18}px)`,
          }}
        >
          <div style={{ flex: 1, fontFamily: FONTS.thai }}>
            <div style={{ fontSize: 34, fontWeight: 800, color: S.white }}>{plan.name}</div>
            <div style={{ fontSize: 24, color: S.dim, marginTop: 8 }}>{plan.spec}</div>
          </div>
          <div style={{ fontFamily: FONTS.thai, textAlign: "right", marginRight: 24 }}>
            <span style={{ fontSize: 34, fontWeight: 800, color: S.white }}>{plan.price}</span>
            <span style={{ fontSize: 20, color: S.dim }}>/ชม.</span>
          </div>
          <div
            style={{
              width: 44,
              height: 44,
              borderRadius: "50%",
              border: `2px solid ${active ? S.blue : "rgba(255,255,255,0.18)"}`,
              background: active ? S.blue : "transparent",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            {active ? <Check size={20} /> : null}
          </div>
        </div>
      );
    })}

    <PrimaryButton label="สร้างเซิร์ฟเวอร์ 0.25฿/ชม." local={local} />
    <div
      style={{
        position: "absolute",
        left: 40,
        top: 748,
        width: 890,
        display: "flex",
        gap: 14,
        fontFamily: FONTS.thai,
        fontSize: 24,
      }}
    >
      {["Singapore", "Bangkok", "Frankfurt"].map((zone) => (
        <div
          key={zone}
          style={{
            padding: "12px 22px",
            borderRadius: 999,
            background: "rgba(255,255,255,0.05)",
            border: `1px solid ${EDGE}`,
            color: S.dim,
          }}
        >
          {zone}
        </div>
      ))}
      <div style={{ marginLeft: "auto", color: S.dim }}>เปลี่ยนแพลนได้ทุกเมื่อ</div>
    </div>
    <Cursor
      local={local}
      path={[
        { at: 4, x: 730, y: 300 },
        { at: 20, x: 470, y: 666 },
      ]}
      pressAt={22}
    />
  </>
);

const OsPage: React.FC<{ local: number }> = ({ local }) => (
  <>
    {OSES.map((os, index) => {
      const active = index === 0;
      const pop = interpolate(local, [index * 1.5, index * 1.5 + 5], [0, 1], {
        easing: easeOut,
        ...clamp,
      });

      return (
        <div
          key={os}
          style={{
            position: "absolute",
            left: 40,
            top: 40 + index * 106,
            width: 890,
            height: 92,
            borderRadius: 16,
            background: S.inset,
            border: `2px solid ${active ? S.blue : EDGE}`,
            display: "flex",
            alignItems: "center",
            gap: 22,
            padding: "0 26px",
            boxSizing: "border-box",
            opacity: pop,
          }}
        >
          <div
            style={{
              width: 52,
              height: 52,
              borderRadius: 14,
              background: active ? "rgba(32,96,232,0.22)" : "rgba(255,255,255,0.05)",
              color: active ? S.sky : S.dim,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontFamily: FONTS.thai,
              fontSize: 24,
              fontWeight: 800,
            }}
          >
            {os.slice(0, 1)}
          </div>
          <div style={{ flex: 1, fontFamily: FONTS.thai, fontSize: 30, color: S.white }}>{os}</div>
          <div
            style={{
              width: 38,
              height: 38,
              borderRadius: "50%",
              border: `3px solid ${active ? S.blue : "rgba(255,255,255,0.18)"}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            {active ? (
              <div style={{ width: 18, height: 18, borderRadius: "50%", background: S.blue }} />
            ) : null}
          </div>
        </div>
      );
    })}

    <PrimaryButton label="กำลังสร้าง…" spinner local={local} />
    <div
      style={{
        position: "absolute",
        left: 40,
        top: 748,
        width: 890,
        fontFamily: FONTS.thai,
        fontSize: 24,
        color: S.dim,
        textAlign: "center",
      }}
    >
      ติดตั้ง OS และ Docker ให้พร้อมใช้ใน 30 วินาที
    </div>
    <Cursor local={local} path={[{ at: 0, x: 470, y: 666 }]} />
  </>
);

const ROWS = [
  ["OS", "Ubuntu 24.04"],
  ["vCPU", "2"],
  ["RAM", "4 GB"],
  ["Disk", "40 GB"],
  ["Region", "Singapore"],
  ["IP", "203.0.113.24"],
  ["ราคา", "฿0.25/ชม."],
];

const StatusPanel: React.FC<{
  tone: "amber" | "green";
  progress: number;
  status: string;
  dim?: number;
}> = ({ tone, progress, status, dim = 1 }) => {
  const color = tone === "green" ? S.green : S.amber;

  return (
    <div
      style={{
        position: "absolute",
        left: 40,
        top: 40,
        width: 890,
        height: 760,
        borderRadius: 16,
        background: S.inset,
        border: `1px solid ${EDGE}`,
        padding: 32,
        boxSizing: "border-box",
        opacity: dim,
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
        <div style={{ fontFamily: FONTS.mono, fontSize: 30, color: S.white }}>project-01</div>
        <div
          style={{
            marginLeft: "auto",
            padding: "8px 20px",
            borderRadius: 999,
            background: color,
            color: tone === "green" ? "#06120C" : "#1A1400",
            fontFamily: FONTS.thai,
            fontSize: 22,
            fontWeight: 800,
          }}
        >
          {status}
        </div>
      </div>

      <div
        style={{
          marginTop: 26,
          height: 14,
          borderRadius: 7,
          background: "rgba(255,255,255,0.08)",
          overflow: "hidden",
        }}
      >
        <div
          style={{
            width: `${progress}%`,
            height: "100%",
            background: color,
            borderRadius: 7,
            boxShadow: `0 0 20px ${tone === "green" ? "rgba(88,224,152,0.6)" : "rgba(248,200,16,0.55)"}`,
          }}
        />
      </div>

      <div style={{ marginTop: 26 }}>
        {ROWS.map(([key, value]) => (
          <div
            key={key}
            style={{
              display: "flex",
              alignItems: "center",
              padding: "19px 0",
              borderTop: `1px solid ${EDGE}`,
              fontFamily: FONTS.thai,
              fontSize: 25,
            }}
          >
            <div style={{ width: 150, color: S.dim }}>{key}</div>
            <div style={{ color: S.white, fontFamily: key === "IP" ? FONTS.mono : FONTS.thai }}>
              {value}
            </div>
            <div
              style={{
                marginLeft: "auto",
                width: 12,
                height: 12,
                borderRadius: "50%",
                background: tone === "green" ? S.green : S.amber,
              }}
            />
          </div>
        ))}
      </div>
    </div>
  );
};

const CreatingPage: React.FC<{ local: number }> = ({ local }) => {
  const progress = interpolate(local, [0, 45], [15, 55], clamp);

  return (
    <>
      <StatusPanel tone="amber" progress={progress} status="กำลังสร้างเซิร์ฟเวอร์" />
      <Cursor local={local} path={[{ at: 0, x: 760, y: 620 }]} />
    </>
  );
};

const ReadyPage: React.FC<{ local: number }> = ({ local }) => {
  const progress = interpolate(local, [0, 10], [55, 100], { easing: easeOut, ...clamp });

  return <StatusPanel tone="green" progress={progress} status="กำลังทำงาน" />;
};

const TerminalPage: React.FC<{ local: number }> = ({ local }) => {
  const cmd = "$ python3 app.py";
  const typed = Math.round(interpolate(local, [3, 17], [0, cmd.length], clamp));
  const showOut = local >= 19;
  const caret = Math.floor(local / 6) % 2 === 0;

  return (
    <div
      style={{
        position: "absolute",
        left: 40,
        top: 40,
        width: 890,
        height: 760,
        borderRadius: 16,
        background: "#04060E",
        border: `1px solid ${EDGE}`,
        padding: 30,
        boxSizing: "border-box",
        fontFamily: FONTS.mono,
        fontSize: 28,
        lineHeight: 1.6,
      }}
    >
      <div style={{ display: "flex", gap: 10, marginBottom: 26 }}>
        {["#FF5F57", "#FEBC2E", "#28C840"].map((dot) => (
          <div key={dot} style={{ width: 16, height: 16, borderRadius: "50%", background: dot }} />
        ))}
        <div style={{ marginLeft: 12, fontSize: 22, color: S.dim }}>bash — project-01</div>
      </div>

      <div style={{ color: S.white }}>
        {cmd.slice(0, typed)}
        {typed < cmd.length && caret ? (
          <span style={{ background: S.white, color: S.white }}> </span>
        ) : null}
      </div>

      {showOut ? (
        <div style={{ marginTop: 18, color: S.green, opacity: interpolate(local, [19, 23], [0, 1], clamp) }}>
          Running on http://203.0.113.24:8000
        </div>
      ) : null}

      {showOut ? (
        <div
          style={{
            marginTop: 10,
            color: S.dim,
            fontSize: 24,
            opacity: interpolate(local, [22, 26], [0, 1], clamp),
          }}
        >
          press CTRL+C to quit
        </div>
      ) : null}

      <div
        style={{
          position: "absolute",
          left: 30,
          bottom: 30,
          display: "flex",
          gap: 12,
          fontSize: 22,
          color: S.dim,
          opacity: interpolate(local, [24, 29], [0, 1], clamp),
        }}
      >
        <span style={{ color: S.sky }}>203.0.113.24</span>
        <span>·</span>
        <span>uptime 00:00:12</span>
        <span>·</span>
        <span>฿0.25/ชม.</span>
      </div>
    </div>
  );
};

const DestroyPage: React.FC<{ local: number }> = ({ local }) => {
  const overlay = interpolate(local, [12, 17], [0, 1], { easing: easeOut, ...clamp });
  const pill = interpolate(local, [18, 23], [0, 1], { easing: easeOut, ...clamp });

  return (
    <>
      <StatusPanel tone="green" progress={100} status="กำลังทำงาน" dim={0.28 - overlay * 0.1} />

      <div
        style={{
          position: "absolute",
          left: 40,
          top: 40,
          width: 890,
          height: 760,
          borderRadius: 16,
          background: `rgba(6,10,23,${0.9 * overlay})`,
          border: `1px solid ${EDGE}`,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          gap: 20,
          opacity: overlay,
        }}
      >
        <div style={{ fontFamily: FONTS.thai, fontSize: 46, fontWeight: 800, color: S.white }}>
          ทำลายเซิร์ฟเวอร์แล้ว
        </div>
        <div style={{ fontFamily: FONTS.thai, fontSize: 28, color: S.dim }}>
          ไม่มีค่าใช้จ่ายค้าง — คิดเงินถึงวินาทีที่ปิด
        </div>
        <div
          style={{
            marginTop: 14,
            width: 380,
            height: 88,
            borderRadius: 16,
            background: S.green,
            color: "#06120C",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontFamily: FONTS.thai,
            fontSize: 34,
            fontWeight: 800,
            opacity: pill,
            transform: `scale(${0.92 + pill * 0.08})`,
          }}
        >
          หยุดคิดเงิน
        </div>
      </div>

      <Cursor
        local={local}
        path={[
          { at: 0, x: 560, y: 300 },
          { at: 24, x: 485, y: 476 },
        ]}
        pressAt={26}
      />
    </>
  );
};

const renderPage = (beat: ScreenBeat, local: number): React.ReactNode => {
  switch (beat.body) {
    case "plans":
      return <PlansPage local={local} />;
    case "os":
      return <OsPage local={local} />;
    case "creating":
      return <CreatingPage local={local} />;
    case "ready":
      return <ReadyPage local={local} />;
    case "terminal":
      return <TerminalPage local={local} />;
    case "destroy":
      return <DestroyPage local={local} />;
    default:
      return null;
  }
};

/* ------------------------------------------------------------------ */
/* การ์ดหน้าแอป + การเลื่อนหน้า                                        */
/* ------------------------------------------------------------------ */

const ScreenCard: React.FC<{
  brand: string;
  beats: AppDemoBeat[];
  starts: number[];
  index: number;
  frame: number;
  durationInFrames: number;
}> = ({ brand, beats, starts, index, frame, durationInFrames }) => {
  const firstScreen = beats.findIndex((beat) => beat.kind === "screen");
  const lastScreen = beats.reduce((last, beat, i) => (beat.kind === "screen" ? i : last), firstScreen);

  const idx = Math.min(Math.max(index, firstScreen), lastScreen);
  const beat = beats[idx] as ScreenBeat;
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

  const prev = idx > firstScreen ? (beats[idx - 1] as ScreenBeat) : null;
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
        boxShadow: "0 40px 120px rgba(0,0,0,0.6)",
        overflow: "hidden",
        transform: `translateY(${lift}px) scale(${zoom})`,
        transformOrigin: "center center",
      }}
    >
      <BrowserBar brand={brand} />

      {showPrev ? (
        <Page tx={-M.card.width * swipe}>{renderPage(prev, frame - starts[idx - 1])}</Page>
      ) : null}

      <Page tx={entering ? M.card.width * (1 - swipe) : 0}>{renderPage(beat, local)}</Page>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* ชั้นบน: eyebrow คงที่ + พาดหัวสลับในช่อง (มาสก์ 7 เฟรม)              */
/* ------------------------------------------------------------------ */

const Chrome: React.FC<{
  story: AppDemoStory;
  beats: AppDemoBeat[];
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
    index > 0 && beats[index - 1].kind === "screen" ? (beats[index - 1] as ScreenBeat) : null;

  const p = interpolate(local, [0, M.motion.headFrames], [0, 1], {
    easing: easeOut,
    ...clamp,
  });

  const badge = headline?.step ?? 0;
  const headX = badge ? M.head.badge : M.head.x;
  const color = headline?.tone === "ok" ? S.green : S.white;

  return (
    <>
      <div
        style={{
          position: "absolute",
          left: M.eyebrow.x,
          top: M.eyebrow.y,
          fontFamily: FONTS.thai,
          fontSize: M.eyebrow.size,
          fontWeight: 600,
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
                color: S.white,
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
            <div style={{ position: "relative", left: badge ? 0 : 0 }}>{headline.head}</div>
          </div>
        </div>
      ) : null}

      {/* กันไม่ให้พาดหัวล้นขวาเกิน x 990 (สเปกข้อ 6) */}
      <div
        style={{ position: "absolute", left: headX + 900, top: 0, width: 10, height: 1, opacity: 0 }}
      />
    </>
  );
};

/* ------------------------------------------------------------------ */
/* ฉากเปิด (hero) + การ์ดปิด (ราคา)                                    */
/* ------------------------------------------------------------------ */

const Hero: React.FC<{ beat: Extract<AppDemoBeat, { kind: "hero" }> }> = ({ beat }) => (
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
          "linear-gradient(180deg, rgba(7,11,26,0.2) 0%, rgba(7,11,26,0.62) 55%, #070B1A 100%)",
      }}
    />

    <div
      style={{
        position: "absolute",
        left: 71,
        top: 618,
        fontFamily: FONTS.thai,
        fontSize: 84,
        fontWeight: 800,
        lineHeight: 1.16,
        color: S.white,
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
        width: 430,
        height: 112,
        borderRadius: 20,
        background: S.blue,
        boxShadow: "0 20px 60px rgba(32,96,232,0.45)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        fontFamily: FONTS.thai,
        fontSize: 46,
        fontWeight: 800,
        color: "#fff",
      }}
    >
      {beat.cta}
    </div>

    <div
      style={{
        position: "absolute",
        left: 530,
        top: 858,
        height: 112,
        display: "flex",
        alignItems: "center",
        fontFamily: FONTS.thai,
        fontSize: 26,
        color: S.dim,
      }}
    >
      ฿0.25/ชม. · จ่ายตามจริง
    </div>
  </div>
);

const EndCard: React.FC<{ beat: Extract<AppDemoBeat, { kind: "endcard" }>; local: number }> = ({
  beat,
  local,
}) => {
  const fade = interpolate(local, [0, 10], [0, 1], { easing: easeOut, ...clamp });
  const rise = (delay: number) =>
    interpolate(local, [delay, delay + 8], [26, 0], { easing: easeOut, ...clamp });

  return (
    <AbsoluteFill
      style={{
        opacity: fade,
        background: `radial-gradient(100% 60% at 50% 44%, ${S.glow} 0%, ${S.bg} 72%)`,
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
            width: 120,
            height: 120,
            borderRadius: 32,
            background: S.blue,
            color: "#fff",
            fontSize: 64,
            fontWeight: 800,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            boxShadow: "0 0 60px rgba(32,96,232,0.5)",
          }}
        >
          x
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
          color: S.white,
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
          left: (1080 - 460) / 2,
          top: 940,
          width: 460,
          height: 200,
          borderRadius: 28,
          background: S.blue,
          color: "#fff",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: 76,
          fontWeight: 800,
          boxShadow: "0 0 60px rgba(32,96,232,0.55)",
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
          fontSize: 32,
          color: S.dim,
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
              borderRadius: 20,
              background: "rgba(255,255,255,0.05)",
              border: `1px solid ${EDGE}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: 26,
              fontWeight: 700,
              color: S.dim,
            }}
          >
            {OSES[i]?.slice(0, 1) ?? "OS"}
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
          color: S.dim,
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
 * สูตร F — "สาธิตแอป 9 วิ": การ์ดหน้าจอ 1 ใบนิ่งกลางจอ + eyebrow คงที่
 * + พาดหัวสลับตามขั้นตอน + การ์ดราคาปิดท้าย · 0 คัต · ดนตรีล้วน (ใส่ทีหลัง)
 */
export const AppDemoReel: React.FC<{ storySlug?: string }> = ({ storySlug }) => {
  const story = getAppDemoStory(storySlug);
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

  /** ภาพ hero หรี่ลงเมื่อการ์ดไต่ขึ้นมา */
  const photoOpacity = interpolate(
    frame,
    [M.motion.liftFrom, M.motion.liftFrom + 20],
    [1, 0.35],
    clamp,
  );

  return (
    <AbsoluteFill style={{ backgroundColor: S.bg, fontFamily: FONTS.thai }}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(120% 70% at 50% 40%, ${S.glow} 0%, ${S.bg} 68%)`,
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
