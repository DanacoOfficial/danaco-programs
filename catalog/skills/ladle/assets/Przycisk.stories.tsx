// skill: ladle
// danaco-id: danaco-id-1088
// program: ladle
// plik: assets/Przycisk.stories.tsx
import type { Story, StoryDefault } from "@ladle/react";
import { Przycisk, type PrzyciskProps } from "./Przycisk";

export default {
  title: "Formularze / Przycisk",
  args: { children: "Zamów", wariant: "glowny", disabled: false },
  argTypes: {
    wariant: { control: { type: "radio" }, options: ["glowny", "drugi"] },
    disabled: { control: { type: "boolean" } },
  },
} satisfies StoryDefault<PrzyciskProps>;

export const Glowny: Story<PrzyciskProps> = (props) => <Przycisk {...props} />;
Glowny.storyName = "Główny";

export const Drugi: Story<PrzyciskProps> = (props) => <Przycisk {...props} />;
Drugi.args = { wariant: "drugi", children: "Anuluj" };

export const Wylaczony: Story<PrzyciskProps> = (props) => <Przycisk {...props} />;
Wylaczony.storyName = "Wyłączony";
Wylaczony.args = { disabled: true };

export const DlugiTekst: Story<PrzyciskProps> = (props) => <Przycisk {...props} />;
DlugiTekst.storyName = "Długi tekst";
DlugiTekst.args = { children: "Zamów ekspres z bezpłatną dostawą jutro do 12:00" };
DlugiTekst.decorators = [
  (Komponent) => (
    <div style={{ width: 220 }}>
      <Komponent />
    </div>
  ),
];

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `ladle` · danaco-id-1088 · plik `assets/Przycisk.stories.tsx`
