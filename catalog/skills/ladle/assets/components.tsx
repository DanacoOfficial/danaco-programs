// skill: ladle
// danaco-id: danaco-id-1088
// program: ladle
// plik: assets/components.tsx
import type { GlobalProvider } from "@ladle/react";
import "./tokeny.css";

export const Provider: GlobalProvider = ({ children, globalState }) => (
  <div data-motyw={globalState.theme} style={{ padding: "1rem" }}>
    {children}
  </div>
);

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `ladle` · danaco-id-1088 · plik `assets/components.tsx`
