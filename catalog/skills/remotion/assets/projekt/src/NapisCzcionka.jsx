// skill: remotion
// danaco-id: danaco-id-1166
// program: remotion
// plik: assets/projekt/src/NapisCzcionka.jsx
import { AbsoluteFill, continueRender, delayRender, staticFile } from "remotion";
// Czcionka z public/ – działa bez sieci. delayRender wstrzymuje zrzut klatki do załadowania czcionki.
const uchwyt = delayRender("czcionka");
const font = new FontFace("Marka", `url('${staticFile("marka.ttf")}') format('truetype')`);
font.load().then(() => { document.fonts.add(font); continueRender(uchwyt); }).catch((e) => { console.error(e); continueRender(uchwyt); });
export const NapisCzcionka = () => <AbsoluteFill style={{ background: "#fff", justifyContent: "center", alignItems: "center", fontFamily: "Marka", fontSize: 120 }}>Zażółć gęślą</AbsoluteFill>;

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `remotion` · danaco-id-1166 · plik `assets/projekt/src/NapisCzcionka.jsx`
