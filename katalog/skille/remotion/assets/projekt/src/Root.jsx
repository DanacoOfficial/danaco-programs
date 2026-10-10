// skill: remotion
// danaco-id: danaco-id-1166
// program: remotion
// plik: assets/projekt/src/Root.jsx
import { Composition } from "remotion";
import { Karta } from "./Karta";
import { NapisCzcionka } from "./NapisCzcionka";
export const RemotionRoot = () => (
  <><Composition id="NapisCzcionka" component={NapisCzcionka} durationInFrames={1} fps={30} width={1200} height={400} />
  <Composition id="Karta" component={Karta} durationInFrames={150} fps={30} width={1920} height={1080}
    defaultProps={{ nazwa: "Fotel Wenecja", cena: "1 299 zł", akcent: "#c2410c" }} /></>
);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `remotion` · danaco-id-1166 · plik `assets/projekt/src/Root.jsx`
