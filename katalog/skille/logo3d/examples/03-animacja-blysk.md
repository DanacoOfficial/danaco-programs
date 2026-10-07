# Przykład 3: animowany „logo sting” (błysk światła po złotym logo)

**Zadanie.** 1–2 s intro do filmów klienta: złote logo, przez które przechodzi smuga światła.

**Polecenia (podgląd ruchu, potem finał):**
```bash
ROZ=480x270 PROBKI=16 bash scripts/animuj.sh examples/logo-3d.svg $TMPDIR/blysk blysk 24 -- --material zloto
# po akceptacji (w tle, długo):  ROZ=1920x1080 PROBKI=64 LIMIT=10800 bash scripts/animuj.sh … blysk 48 -- --material zloto
```
**Wynik podglądu (01.10.2026):** 24 klatki w 29 s (1,20 s/klatkę), `logo-blysk.mp4` 44 126 B,
`logo-blysk.webm` 85 905 B; różnica klatka→klatka: mediana 2,18%, max 4,42%, bez skoków.
Klatki 1, 8, 12, 16, 24: `animacja-blysk-klatki.jpg`.

**Ocena.** Ruch płynny (brak skoków > 3× mediany), odblask wędruje od sygnetu do napisu, logo
rozjaśnia się do pełnej jasności na końcu. Dwie poprzednie wersje efektu były niemal niewidoczne
(opis w `references/animacja.md`) – pomiar różnicy klatek wzrósł z ~1% do 2,2% po przeniesieniu
światła na podłogę, co potwierdza, że efekt jest w kadrze. Pozostałe typy sprawdzone tak samo:
`kolysanie` (chrom, sygnet) 21 s, bez skoków; `wjazd` 22 s, skoki w klatkach 1–5 (zamierzona
najszybsza faza ruchu).
