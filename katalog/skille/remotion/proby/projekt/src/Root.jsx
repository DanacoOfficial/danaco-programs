import { Composition } from "remotion";
import { Powitanie } from "./Powitanie";

export const RemotionRoot = () => {
  return (
    <Composition
      id="Powitanie"
      component={Powitanie}
      durationInFrames={60}
      fps={30}
      width={640}
      height={360}
      defaultProps={{ tekst: "Danaco Nexus" }}
    />
  );
};
