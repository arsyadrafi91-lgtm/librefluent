import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile } from "remotion";
import { SCENES } from "./theme";
import { Scene1Hook } from "./scenes/Scene1Hook";
import { Scene2Hero } from "./scenes/Scene2Hero";
import { Scene3RibbonMorph } from "./scenes/Scene3RibbonMorph";
import { Scene4FontsShortcuts } from "./scenes/Scene4FontsShortcuts";
import { Scene5BentoGrid } from "./scenes/Scene5BentoGrid";
import { Scene6Outro } from "./scenes/Scene6Outro";

export const LibreFluentCommercial: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#000000" }}>
      <Audio src={staticFile("soundtrack.wav")} volume={0.85} />

      <Sequence from={SCENES.hook.start} durationInFrames={SCENES.hook.duration}>
        <Scene1Hook />
      </Sequence>

      <Sequence from={SCENES.hero.start} durationInFrames={SCENES.hero.duration}>
        <Scene2Hero />
      </Sequence>

      <Sequence from={SCENES.ribbon.start} durationInFrames={SCENES.ribbon.duration}>
        <Scene3RibbonMorph />
      </Sequence>

      <Sequence from={SCENES.fidelity.start} durationInFrames={SCENES.fidelity.duration}>
        <Scene4FontsShortcuts />
      </Sequence>

      <Sequence from={SCENES.bento.start} durationInFrames={SCENES.bento.duration}>
        <Scene5BentoGrid />
      </Sequence>

      <Sequence from={SCENES.outro.start} durationInFrames={SCENES.outro.duration}>
        <Scene6Outro />
      </Sequence>
    </AbsoluteFill>
  );
};
