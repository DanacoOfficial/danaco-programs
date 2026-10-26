<!-- skill: histoire · danaco-id-1083 · program: histoire · plik: assets/Przycisk.story.vue -->
<script setup lang="ts">
import { reactive } from "vue";
import Przycisk from "./Przycisk.vue";

const stan = reactive({ tekst: "Zamów", wariant: "glowny" as "glowny" | "drugi", disabled: false });
</script>
<template>
  <Story title="Przycisk">
    <Variant title="Główny"><Przycisk>Zamów</Przycisk></Variant>
    <Variant title="Drugi"><Przycisk wariant="drugi">Anuluj</Przycisk></Variant>
    <Variant title="Wyłączony"><Przycisk disabled>Zamów</Przycisk></Variant>
    <Variant title="Długi tekst"><Przycisk>Zamów ekspres z bezpłatną dostawą jutro do 12:00</Przycisk></Variant>
    <Variant title="Z kontrolkami">
      <Przycisk :wariant="stan.wariant" :disabled="stan.disabled">{{ stan.tekst }}</Przycisk>
      <template #controls>
        <HstText v-model="stan.tekst" title="Tekst" />
        <HstSelect v-model="stan.wariant" title="Wariant" :options="['glowny', 'drugi']" />
        <HstCheckbox v-model="stan.disabled" title="Wyłączony" />
      </template>
    </Variant>
  </Story>
</template>
<!-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. -->
