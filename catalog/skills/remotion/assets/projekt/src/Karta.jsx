// skill: remotion
// danaco-id: danaco-id-1166
// program: remotion
// plik: assets/projekt/src/Karta.jsx
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
export const Karta = ({ nazwa, cena, akcent }) => {
  const f = useCurrentFrame(); const { fps, durationInFrames } = useVideoConfig();
  const wej = spring({ frame: f, fps, config: { damping: 200 } });           // bez odbicia
  const zoom = interpolate(f, [0, durationInFrames], [1.0, 1.08]);            // Ken Burns
  const tekst = spring({ frame: f - 12, fps, config: { damping: 18, stiffness: 120 } });
  const cenaOp = interpolate(f, [30, 45], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const wyj = interpolate(f, [durationInFrames - 15, durationInFrames], [1, 0], { extrapolateLeft: "clamp" });
  return (
    <AbsoluteFill style={{ background: "linear-gradient(135deg,#0f172a,#1e293b)", opacity: wyj }}>
      <AbsoluteFill style={{ left: 960, overflow: "hidden" }}>
        <Img src={staticFile("foto.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 140, top: 380, transform: `translateY(${(1 - tekst) * 40}px)`, opacity: tekst,
                    color: "#f8fafc", fontFamily: "Inter, sans-serif" }}>
        <div style={{ fontSize: 96, fontWeight: 700, letterSpacing: -2 }}>{nazwa}</div>
        <div style={{ fontSize: 64, color: akcent, marginTop: 24, opacity: cenaOp, fontWeight: 600 }}>{cena}</div>
      </div>
      <div style={{ position: "absolute", left: 140, top: 360, height: 6, width: 400 * wej, background: akcent }} />
    </AbsoluteFill>
  );
};

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `remotion` · danaco-id-1166 · plik `assets/projekt/src/Karta.jsx`
