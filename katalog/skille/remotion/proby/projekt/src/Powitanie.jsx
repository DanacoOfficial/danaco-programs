import { useCurrentFrame, interpolate, AbsoluteFill } from "remotion";

export const Powitanie = ({ tekst }) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 20], [0, 1], { extrapolateRight: "clamp" });
  const skala = interpolate(frame, [0, 20], [0.8, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "#0f172a", justifyContent: "center", alignItems: "center" }}>
      <div style={{ opacity, transform: `scale(${skala})`, color: "#f8fafc", fontSize: 60, fontFamily: "sans-serif", fontWeight: "bold" }}>
        {tekst}
      </div>
    </AbsoluteFill>
  );
};
