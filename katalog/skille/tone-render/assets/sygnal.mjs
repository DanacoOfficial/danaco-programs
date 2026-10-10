// skill: tone-render
// danaco-id: danaco-id-0534
// program: tone-render
// plik: assets/sygnal.mjs
export default async function (Tone, p) {
  const lim = new Tone.Limiter(-1).toDestination();
  const rev = new Tone.Reverb({ decay: 1.2, wet: 0.2 }).connect(lim);
  await rev.ready;
  const s = new Tone.PolySynth(Tone.Synth, {
    oscillator: { type: "triangle" },
    envelope: { attack: 0.005, decay: 0.2, sustain: 0.3, release: 0.6 } }).connect(rev);
  s.volume.value = -12;
  const k = p.transpozycja ?? 0;
  const t = 0.05;
  s.triggerAttackRelease(Tone.Frequency("C5").transpose(k), "8n", t);
  s.triggerAttackRelease(Tone.Frequency("E5").transpose(k), "8n", t + 0.15);
  s.triggerAttackRelease([Tone.Frequency("G5").transpose(k), Tone.Frequency("C6").transpose(k)], "4n", t + 0.30);
}

// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `tone-render` · danaco-id-0534 · plik `assets/sygnal.mjs`
