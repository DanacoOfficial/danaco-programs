// skill: mitosis
// danaco-id: danaco-id-1092
// program: mitosis
// plik: assets/Panel.lite.tsx
import { onMount, Show, Slot, useRef, useStore } from "@builder.io/mitosis";

export interface PanelProps {
  tytul: string;
  otwarty?: boolean;
  children?: any;
}

export default function Panel(props: PanelProps) {
  const pole = useRef<HTMLDivElement>(null);
  const state = useStore({
    widoczny: props.otwarty ?? false,
    przelacz() {
      state.widoczny = !state.widoczny;
    },
  });

  onMount(() => {
    if (pole) {
      pole.dataset.gotowy = "tak";
    }
  });

  return (
    <section ref={pole} class="panel">
      <button onClick={() => state.przelacz()}>{props.tytul}</button>
      <Show when={state.widoczny}>
        <div class="tresc">
          <Slot />
        </div>
      </Show>
    </section>
  );
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `mitosis` · danaco-id-1092 · plik `assets/Panel.lite.tsx`
