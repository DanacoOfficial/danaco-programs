<!-- skill: histoire · danaco-id-1083 · program: histoire · plik: assets/Przycisk.vue -->
<script setup lang="ts">
defineProps<{ wariant?: "glowny" | "drugi"; disabled?: boolean }>();
</script>
<template>
  <button :class="['przycisk', wariant ?? 'glowny']" :disabled="disabled"><slot /></button>
</template>
<style scoped>
.przycisk { padding: 0.5rem 1rem; border-radius: var(--promien); border: 1px solid var(--kolor-glowny); background: var(--kolor-glowny); color: var(--kolor-tekst-na-glownym); font: 600 1rem system-ui; }
.drugi { background: transparent; color: var(--kolor-glowny); }
.przycisk:disabled { opacity: 0.5; }
</style>
<!-- © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone. -->
