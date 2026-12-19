import React from "react";
import { Composition } from "remotion";
import { Gyo } from "./Gyo";
import config from "../public/config.json";
export const RemotionRoot: React.FC = () => (
  <Composition id="Gyo" component={Gyo} durationInFrames={Math.floor((config as any).dur * 30)} fps={30} width={1080} height={1920} />
);
