---
skill: lv2apply
danaco-id: danaco-id-0509
program: lv2apply
plik: references/plugin-compatibility.md
temat: "Zgodność wtyczek LV2 z lv2apply na danaco-nexus: spis wyników 02.10.2026, kody wyjścia, dostawcy LSP x42 Dragonfly Calf, rozpoznawanie wtyczek problematycznych"
---

# Zgodność wtyczek LV2 z minimalnym hostem lv2apply

## Kiedy czytać ten plik

Czytaj go, gdy wybierasz wtyczkę LV2 do nałożenia na plik, gdy `lv2apply` kończy się błędem lub błędem ochrony pamięci, gdy chcesz wiedzieć z góry, które rodziny
wtyczek działają w tym hoście, albo gdy planujesz własny spis zgodności. Przepisy efektów opisuje `references/effect-recipes.md`.

## Dlaczego część wtyczek nie działa

`lv2apply` jest minimalnym hostem LV2: obsługuje porty audio i porty sterujące, a nie zapewnia dodatkowych funkcji hosta. Wtyczka, która deklaruje wymagane lub
opcjonalne funkcje spoza tego zestawu, kończy się błędem. Dwa rodzaje objawów:

| Objaw | Kod wyjścia | Przyczyna |
|---|---|---|
| komunikat o błędzie ochrony pamięci (segfault) | 139 | wtyczka deklaruje opcjonalne funkcje hosta, na przykład `worker#schedule` lub `inlinedisplay#queue_draw` |
| `error: Port N has unsupported type` | 5 lub 6 | wtyczka ma port innego typu, na przykład port atom do komunikacji z interfejsem lub MIDI |
| `Options feature missing` | niezerowy | wtyczka wymaga funkcji opcji hosta |
| `error: Unknown port 'x'` | niezerowy | symbol parametru podany w `-c` nie istnieje; symbole są wrażliwe na wielkość liter |

## Spis wyników z 02.10.2026

Wszystkie 311 wtyczek z `/usr/lib/lv2` uruchomiono w `lv2apply` na 1 s szumu (stereo, a przy błędzie portów mono):

| Dostawca | Liczba | Działa | Segfault (139) | Nieobsługiwane porty (5/6) |
|---|---|---|---|---|
| LSP | 194 | 50 | 134 | 10 |
| x42 (gareus.org) | 113 | 35 | 4 | 74 |
| Dragonfly Reverb | 4 | 0 | 1 | 3 |

Działają między innymi: LSP `chorus`, `flanger`, `phaser`, `filter`, `clipper`, `mb_clipper`, `slap_delay`, `art_delay`, `comp_delay`, `crossover`, `impulse_reverb`,
`room_builder`, `loud_comp`, `surge_filter`; x42 `darc` (kompresor), `meters#*` (mierniki), `nodelay`, `stereoroute`, `xfade`, `mixtri`. Z wtyczek systemowych w
`/usr/lib/x86_64-linux-gnu/lv2` sprawdzono ponadto Calf Compressor, Limiter i Reverb, które nakładają się na plik poprawnie.

Nie działają: wszystkie kompresory LSP (24), limitery LSP (8), korektory `para_equalizer` i `graph_equalizer` (20), noise gate'y, ekspandery i `dyna_processor` (48) oraz wszystkie
wersje z sidechainem `sc_*` (segfault); x42 `dpl` (limiter true peak), `fil4` (korektor), `fat1` (autotune) i wtyczki MIDI (nieobsługiwane porty atom); pogłosy Dragonfly.

## Wniosek wyboru

`lv2apply` jest dobry do efektów modulacyjnych, opóźnień, filtrów i pogłosu splotowego oraz do kilku kompresorów i limiterów z listy działających. Kompresję,
limitowanie i korekcję z wtyczek LSP rób przez `pedalboard` z wtyczkami VST3 (skill `python-dzwiek`), efekty Airwindows przez program `airwindows`, a graf wielu efektów
przez `python-dawdreamer`. Przed zbudowaniem łańcucha uruchom wtyczkę na 1 s pliku i sprawdź kod wyjścia.

## Rozpoznanie wtyczki problematycznej bez uruchamiania

```bash
lv2info URI 2>&1 | grep -A3 'Required Features\|Optional Features'
lv2info URI 2>&1 | grep -c 'AtomPort'
```

Funkcje `worker#schedule` lub `inlinedisplay` w wyniku, a także porty typu `AtomPort`, są sygnałem ostrzegawczym. Wtyczki bez tych elementów, jak x42 `darc` albo
rubberband, działały niezawodnie. Sygnał nie jest dowodem: zawsze potwierdź próbą na krótkim pliku.

## Własny spis zgodności

Skrypt `scripts/spis-wtyczek.sh [KATALOG_LV2]` uruchamia każdą wtyczkę widoczną dla `lv2ls` na 1 s szumu i zapisuje `wtyczki.tsv` (URI, wejście, kod, komunikat), po czym
wypisuje liczność kodów wyjścia. Trwa około 4 minut, zostawia ponad sto komunikatów o zrzucie pamięci (bez plików `core` na tym serwerze) i trzeba go uruchamiać
w katalogu roboczym w `$TMPDIR`. Wyniku z 02.10.2026 nie powtarzaj bez potrzeby, na przykład po aktualizacji pakietów wtyczek.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lv2apply` · danaco-id-0509 · plik `references/plugin-compatibility.md`
