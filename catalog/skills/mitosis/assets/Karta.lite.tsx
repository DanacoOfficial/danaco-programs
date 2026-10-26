// skill: mitosis
// danaco-id: danaco-id-1092
// program: mitosis
// plik: assets/Karta.lite.tsx
import { useStore } from "@builder.io/mitosis";

export interface KartaProps {
  tytul: string;
  tresc: string;
}

export default function Karta(props: KartaProps) {
  const state = useStore({
    otwarta: false,
    przelacz() {
      state.otwarta = !state.otwarta;
    },
  });

  return (
    <article class="karta">
      <button onClick={() => state.przelacz()}>{props.tytul}</button>
      {state.otwarta && <p>{props.tresc}</p>}
    </article>
  );
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `mitosis` · danaco-id-1092 · plik `assets/Karta.lite.tsx`
