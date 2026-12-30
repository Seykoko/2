import React from "react";
import { Composition } from "remotion";
import { ThreeDemo } from "./ThreeDemo";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="ThreeDemo"
      component={ThreeDemo}
      durationInFrames={2190}
      fps={30}
      width={1920}
      height={1080}
    />
  </>
);
