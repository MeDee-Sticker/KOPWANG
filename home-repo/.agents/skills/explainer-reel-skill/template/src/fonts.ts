import { staticFile } from "remotion";
import { FONTS } from "./theme";

type FaceSpec = { file: string; weight: string };

/**
 * ฟอนต์ไทยที่ฝังมากับโปรเจกต์ (public/fonts) — โหลดครั้งเดียวต่อ isolate
 *
 * ใช้ Noto Sans Thai (variable wght 100–900) เป็นฟอนต์หลักแบบ loopless
 * ชื่อ family ประกาศที่ theme.ts (FONTS) จุดเดียว
 */
const FACES: FaceSpec[] = [
  { file: "fonts/NotoSansThai-var.ttf", weight: "100 900" },
];

let fontPromise: Promise<void> | null = null;

export const loadThaiFonts = (): Promise<void> => {
  if (fontPromise) {
    return fontPromise;
  }

  fontPromise = (async () => {
    const faces = FACES.map(
      ({ file, weight }) =>
        new FontFace(FONTS.thai, `url(${staticFile(file)})`, { weight }),
    );

    const loaded = await Promise.all(faces.map((face) => face.load()));
    loaded.forEach((face) => document.fonts.add(face));
    await document.fonts.ready;
  })();

  return fontPromise;
};
