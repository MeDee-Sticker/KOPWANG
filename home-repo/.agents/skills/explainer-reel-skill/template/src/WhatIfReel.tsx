import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  Audio,
  CalculateMetadataFunction,
  Sequence,
  continueRender,
  delayRender,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { CountUp, DotGrid } from "./DotGrid";
import { BrandBug, EnCaption, SectionBadge, SourceLine, ThaiPunch } from "./WhatIfChrome";
import { loadThaiFonts } from "./fonts";
import { CANVAS, FONTS } from "./theme";
import {
  WHATIF,
  WHATIF_M,
  type WhatIfBeat,
  type WhatIfContent,
  type WhatIfStory,
} from "./whatif-theme";
import content from "./content/whatif.json";
import whatifVoice from "./content/whatif-voice.json";

const DATA = content as WhatIfContent;

type VoiceEntry = { audio: string; dur: number };
const VOICE = whatifVoice as { fps?: number; stories?: Record<string, VoiceEntry[]> };
/** เผื่อที่ท้ายบีตหลังเสียงจบ (เฟรม) — กันคำสุดท้ายถูกตัดและให้คนดูหายใจตาม */
const TAIL_FRAMES = 6;

/**
 * บีตพร้อมเสียงพากย์: ถ้า `scripts/synth-voice.py --formula WhatIfReel` เขียน
 * `whatif-voice.json` ไว้ บีตนั้นจะยาวอย่างน้อยเท่าเสียงจริง + TAIL_FRAMES
 * ถ้าไม่มีไฟล์เสียง ใช้ `frames` จาก content ตามเดิม
 */
export const resolveBeats = (story: WhatIfStory): (WhatIfBeat & { audio?: string })[] => {
  const fps = VOICE.fps ?? 30;
  const entries = VOICE.stories?.[story.slug] ?? [];

  return story.beats.map((beat, index) => {
    const entry = entries[index];
    const speech = entry?.dur ? Math.round(entry.dur * fps) + TAIL_FRAMES : 0;

    return {
      ...beat,
      frames: Math.max(beat.frames, speech),
      audio: speech ? entry?.audio : undefined,
    };
  });
};

export const getWhatIfStory = (slug?: string): WhatIfStory => {
  const wanted = slug ?? DATA.defaultSlug;
  const story = DATA.stories.find((item) => item.slug === wanted);

  if (!story) {
    throw new Error(`ไม่พบเรื่อง "${wanted}" ใน src/content/whatif.json`);
  }

  return story;
};

/** ความยาวคลิป = ผลรวมบีต (บีตที่มีเสียงพากย์จะยืดตามความยาวเสียงจริง) */
export const whatIfReelMetadata: CalculateMetadataFunction<{
  storySlug?: string;
}> = ({ props }) => {
  const story = getWhatIfStory(props.storySlug);
  const durationInFrames = resolveBeats(story).reduce((sum, beat) => sum + beat.frames, 0);

  return { durationInFrames, props: { ...props, storySlug: story.slug } };
};

/** พื้น navy + vignette — ห้ามใช้สีเรียบ (จะแบนทันที) */
const NavyBackground: React.FC = () => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(120% 80% at 50% 38%, ${WHATIF.panel} 0%, ${WHATIF.bg} 58%, ${WHATIF.bgDeep} 100%)`,
    }}
  />
);

/** เทียบสองตัวเลขด้วยการ์ดคู่ — ใช้แทนกราฟเมื่อมีแค่ "ก่อน/หลัง" */
const CompareCards: React.FC<{
  items: NonNullable<WhatIfBeat["compare"]>;
}> = ({ items }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const width = 400;
  const gap = 40;
  const totalWidth = items.length * width + (items.length - 1) * gap;

  return (
    <div
      style={{
        position: "absolute",
        top: 560,
        left: (CANVAS.width - totalWidth) / 2,
        display: "flex",
        gap,
      }}
    >
      {items.map((item, index) => {
        const pop = spring({
          frame: frame - 4 - index * 6,
          fps,
          config: { damping: 16, stiffness: 200 },
        });

        return (
          <div
            key={`compare-${item.label}`}
            style={{
              width,
              padding: "34px 24px",
              borderRadius: WHATIF_M.panel.radius,
              backgroundColor: WHATIF.panel,
              border: `2px solid ${item.tone === "red" ? WHATIF.red : WHATIF.mint}`,
              textAlign: "center",
              opacity: pop,
              transform: `translateY(${interpolate(pop, [0, 1], [36, 0])}px)`,
            }}
          >
            <div
              style={{
                fontFamily: FONTS.thai,
                fontSize: 76,
                fontWeight: 800,
                color: item.tone === "red" ? WHATIF.red : WHATIF.mint,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              {item.value.toLocaleString("en-US")}
            </div>
            <div
              style={{
                marginTop: 12,
                fontFamily: FONTS.thai,
                fontSize: 34,
                color: WHATIF.dim,
              }}
            >
              {item.label}
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** การ์ดโพล + ปุ่ม CTA — ต้องจบเหนือ y 1450 ไม่งั้นถูก UI แพลตฟอร์มบัง */
const PollCard: React.FC<{ options: string[]; button?: string }> = ({
  options,
  button,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <>
      <div
        style={{
          position: "absolute",
          top: 820,
          left: 0,
          width: "100%",
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: 22,
          padding: "0 120px",
          boxSizing: "border-box",
        }}
      >
        {options.map((option, index) => {
          const pop = spring({
            frame: frame - 6 - index * 4,
            fps,
            config: { damping: 16, stiffness: 200 },
          });

          return (
            <div
              key={`opt-${option}`}
              style={{
                width: 380,
                height: 92,
                borderRadius: 46,
                backgroundColor: WHATIF.panel,
                border: `2px solid ${WHATIF.panelEdge}`,
                color: WHATIF.white,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontFamily: FONTS.thai,
                fontSize: 40,
                fontWeight: 700,
                opacity: pop,
                transform: `scale(${interpolate(pop, [0, 1], [0.86, 1])})`,
              }}
            >
              {option}
            </div>
          );
        })}
      </div>

      {button ? (
        <div
          style={{
            position: "absolute",
            top: 1060,
            left: 0,
            width: "100%",
            display: "flex",
            justifyContent: "center",
          }}
        >
          <div
            style={{
              padding: "16px 46px",
              borderRadius: 999,
              backgroundColor: WHATIF.amber,
              color: WHATIF.inkDark,
              fontFamily: FONTS.thai,
              fontSize: 42,
              fontWeight: 800,
            }}
          >
            {button}
          </div>
        </div>
      ) : null}
    </>
  );
};

const BeatBody: React.FC<{ beat: WhatIfBeat }> = ({ beat }) => (
  <>
    {beat.badge ? <SectionBadge text={beat.badge} /> : null}

    {beat.kind === "title" ? (
      <ThaiPunch text={beat.punch} bare top={620} size={84} />
    ) : null}

    {beat.kind === "grid" ? (
      <>
        <DotGrid
          count={Math.max(1, Math.round(beat.value ?? 1))}
          from={beat.from}
          tone={beat.tone === "red" ? "red" : "mint"}
          fillFrames={Math.min(60, beat.frames - 30)}
        />
        <CountUp
          value={beat.value ?? 0}
          from={beat.from ?? 0}
          unit={beat.unit}
        />
        {beat.source ? <SourceLine text={beat.source} /> : null}
        <ThaiPunch text={beat.punch} />
      </>
    ) : null}

    {beat.kind === "delta" && beat.compare ? (
      <>
        <CompareCards items={beat.compare} />
        <ThaiPunch text={beat.punch} />
      </>
    ) : null}

    {beat.kind === "cta" ? (
      <>
        <ThaiPunch text={beat.punch} bare top={620} size={72} />
        <PollCard options={beat.options ?? []} button={beat.button} />
      </>
    ) : null}

    <EnCaption text={beat.caption} />
  </>
);

/**
 * สูตร "What-if ยาว": หลายบีตตัดแข็งต่อกันบน navy
 * แบรนด์บั๊กอยู่ทุกเฟรม · พาดหัวไทยบนเวที · ซับอังกฤษเป็นกล่องล่าง
 */
export const WhatIfReel: React.FC<{ storySlug?: string }> = ({ storySlug }) => {
  const story = getWhatIfStory(storySlug);
  const [handle] = useState(() => delayRender("กำลังโหลดฟอนต์ไทย"));

  useEffect(() => {
    loadThaiFonts()
      .then(() => continueRender(handle))
      .catch((err) => {
        console.error("โหลดฟอนต์ไทยไม่สำเร็จ", err);
        continueRender(handle);
      });
  }, [handle]);

  const beats = resolveBeats(story);

  let cursor = 0;
  const starts = beats.map((beat) => {
    const from = cursor;
    cursor += beat.frames;
    return from;
  });

  return (
    <AbsoluteFill style={{ backgroundColor: WHATIF.bg, fontFamily: FONTS.thai }}>
      <NavyBackground />
      <BrandBug />

      {beats.map((beat, index) => (
        <Sequence
          key={`whatif-${story.slug}-${index}`}
          from={starts[index]}
          durationInFrames={beat.frames}
          name={`บีต ${index + 1}`}
        >
          {beat.audio ? <Audio src={staticFile(beat.audio)} /> : null}

          <BeatBody beat={beat} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
