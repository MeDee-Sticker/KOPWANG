import React from "react";
import { Composition } from "remotion";
import { WhatIfReel, whatIfReelMetadata } from "./WhatIfReel";
import { AppDemoReel, appDemoReelMetadata } from "./AppDemoReel";
import { PageAutoReel, pageAutoReelMetadata } from "./PageAutoReel";
import { CANVAS } from "./theme";

/**
 * ลงทะเบียน composition — ถ้าโปรเจกต์ปลายทางมี Root.tsx อยู่แล้ว
 * ให้เพิ่ม <Composition ...> ของสูตรที่ใช้เข้าไปใน fragment เดิม
 * ไม่ต้องแทนที่ทั้งไฟล์
 */
export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="WhatIfReel"
      component={WhatIfReel}
      fps={CANVAS.fps}
      width={CANVAS.width}
      height={CANVAS.height}
      durationInFrames={636}
      defaultProps={{ storySlug: "whatif-demo" }}
      calculateMetadata={whatIfReelMetadata}
    />
    {/* สูตร F ธีมมืด — 8 บีต 286 เฟรม = 9.53 วิ */}
    <Composition
      id="AppDemoReel"
      component={AppDemoReel}
      fps={CANVAS.fps}
      width={CANVAS.width}
      height={CANVAS.height}
      durationInFrames={286}
      defaultProps={{ storySlug: "xver-demo" }}
      calculateMetadata={appDemoReelMetadata}
    />
    {/* สูตร F ธีมสว่าง — 9 บีต 375 เฟรม = 12.5 วิ */}
    <Composition
      id="PageAutoReel"
      component={PageAutoReel}
      fps={CANVAS.fps}
      width={CANVAS.width}
      height={CANVAS.height}
      durationInFrames={375}
      defaultProps={{ storySlug: "pageauto-demo" }}
      calculateMetadata={pageAutoReelMetadata}
    />
  </>
);
