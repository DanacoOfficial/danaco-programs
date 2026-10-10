// skill: ladle
// danaco-id: danaco-id-1088
// program: ladle
// plik: assets/Przycisk.tsx
import type { ReactNode } from "react";

export type PrzyciskProps = {
  wariant?: "glowny" | "drugi";
  disabled?: boolean;
  children: ReactNode;
};

export function Przycisk({ wariant = "glowny", disabled = false, children }: PrzyciskProps) {
  const glowny = wariant === "glowny";
  return (
    <button
      disabled={disabled}
      style={{
        padding: "0.5rem 1rem",
        borderRadius: "var(--promien)",
        border: "1px solid var(--kolor-glowny)",
        background: glowny ? "var(--kolor-glowny)" : "transparent",
        color: glowny ? "var(--kolor-tekst-na-glownym)" : "var(--kolor-glowny)",
        font: "600 1rem system-ui",
        opacity: disabled ? 0.5 : 1,
      }}
    >
      {children}
    </button>
  );
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `ladle` · danaco-id-1088 · plik `assets/Przycisk.tsx`
