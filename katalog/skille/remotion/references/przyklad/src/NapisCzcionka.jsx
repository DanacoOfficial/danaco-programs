import { AbsoluteFill, continueRender, delayRender, staticFile } from "remotion";
// Czcionka z public/ – działa bez sieci. delayRender wstrzymuje zrzut klatki do załadowania czcionki.
const uchwyt = delayRender("czcionka");
const font = new FontFace("Marka", `url('${staticFile("serif.ttf")}') format('truetype')`);
font.load().then(() => { document.fonts.add(font); continueRender(uchwyt); }).catch((e) => { console.error(e); continueRender(uchwyt); });
export const NapisCzcionka = () => <AbsoluteFill style={{ background: "#fff", justifyContent: "center", alignItems: "center", fontFamily: "Marka", fontSize: 120 }}>Zażółć gęślą</AbsoluteFill>;
