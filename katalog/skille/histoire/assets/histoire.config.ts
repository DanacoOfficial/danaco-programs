// skill: histoire
// danaco-id: danaco-id-1083
// program: histoire
// plik: assets/histoire.config.ts
import { defineConfig } from "histoire";
import { HstVue } from "@histoire/plugin-vue";
import vue from "@vitejs/plugin-vue";

export default defineConfig({
  plugins: [HstVue()],
  vite: { plugins: [vue()] },
  setupFile: "/src/histoire-setup.ts",
  routerMode: "hash",
  collectMaxThreads: 2,
  storyMatch: ["src/**/*.story.vue"],
  theme: { title: "Kawa i Spółka", defaultColorScheme: "light", hideColorSchemeSwitch: false },
  responsivePresets: [
    { label: "Telefon", width: 390, height: 844 },
    { label: "Komputer", width: 1280, height: 800 },
  ],
  backgroundPresets: [
    { label: "Jasne", color: "#ffffff", contrastColor: "#14532d" },
    { label: "Ciemne", color: "#0f1f14", contrastColor: "#ecfdf5" },
  ],
});

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `histoire` · danaco-id-1083 · plik `assets/histoire.config.ts`
