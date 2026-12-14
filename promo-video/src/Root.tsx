import React from "react";
import { Composition } from "remotion";
import { LibreFluentCommercial } from "./LibreFluentCommercial";
import { FPS, TOTAL_FRAMES } from "./theme";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="LibreFluentCommercial"
        component={LibreFluentCommercial}
        durationInFrames={TOTAL_FRAMES}
        fps={FPS}
        width={1920}
        height={1080}
      />
    </>
  );
};
