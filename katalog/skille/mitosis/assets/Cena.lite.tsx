// skill: mitosis
// danaco-id: danaco-id-1092
// program: mitosis
// plik: assets/Cena.lite.tsx
import { For, Show, useStore } from "@builder.io/mitosis";

export interface CenaProps {
  kwota: number;
  poprzedniaKwota?: number;
  uwagi?: string[];
}

export default function Cena(props: CenaProps) {
  const state = useStore({
    formatuj(wartosc: number) {
      return new Intl.NumberFormat("pl-PL", { style: "currency", currency: "PLN" }).format(wartosc);
    },
    get obnizka() {
      return props.poprzedniaKwota ? Math.round((1 - props.kwota / props.poprzedniaKwota) * 100) : 0;
    },
  });

  return (
    <div class="cena" css={{ display: "flex", gap: "8px", alignItems: "baseline" }}>
      <strong>{state.formatuj(props.kwota)}</strong>
      <Show when={props.poprzedniaKwota}>
        <s>{state.formatuj(props.poprzedniaKwota as number)}</s>
        <span>-{state.obnizka}%</span>
      </Show>
      <For each={props.uwagi}>{(uwaga) => <small>{uwaga}</small>}</For>
    </div>
  );
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `mitosis` · danaco-id-1092 · plik `assets/Cena.lite.tsx`
