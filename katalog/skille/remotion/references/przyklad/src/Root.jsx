import { Composition } from "remotion";
import { Karta } from "./Karta";
import { NapisCzcionka } from "./NapisCzcionka";
export const RemotionRoot = () => (
  <><Composition id="NapisCzcionka" component={NapisCzcionka} durationInFrames={1} fps={30} width={1200} height={400} />
  <Composition id="Karta" component={Karta} durationInFrames={150} fps={30} width={1920} height={1080}
    defaultProps={{ nazwa: "Fotel Wenecja", cena: "1 299 zł", akcent: "#c2410c" }} /></>
);
