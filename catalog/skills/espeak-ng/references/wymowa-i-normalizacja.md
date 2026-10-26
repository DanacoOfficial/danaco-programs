---
skill: espeak-ng
danaco-id: danaco-id-0494
program: espeak-ng
plik: references/wymowa-i-normalizacja.md
temat: "Jak espeak-ng czyta liczby, daty, skróty i nazwy oraz jak przygotować tekst dla lektora"
---

# Wymowa liczb, dat, skrótów i nazw; normalizacja tekstu przed syntezą

## Kiedy czytać ten plik

Czytaj, gdy przygotowujesz tekst dla lektora (espeak-ng, Piper, inne programy oparte na fonemach
eSpeak NG) i chcesz wiedzieć, jak zostaną przeczytane kwoty, daty, numery telefonów, skróty i nazwy
własne, oraz jak je przepisać. Wszystkie wyniki sprawdzono 10.10.2026 poleceniem
`espeak-ng -v pl -q --ipa "…"` (eSpeak NG 1.52.0).

## Jak przeczytał (IPA) i co zapisać zamiast tego

| Tekst | Wymowa według IPA | Zapisz dla lektora |
|---|---|---|
| `12,50 zł` | „dwanaście przecinek pięćdziesiąt zet eł” | „dwanaście złotych pięćdziesiąt groszy” |
| `29.09.2026` | „dwadzieścia dziewięć zero dziewięć dwa tysiące dwadzieścia sześć” | „dwudziestego dziewiątego września dwa tysiące dwudziestego szóstego roku” |
| `14:30` | „czternaście trzydzieści” | bez zmian |
| `ul. Długa` | „ul Długa” | „ulica Długa”, „przy ulicy Długiej” (odmiana ręcznie) |
| `3/5` | „trzy slesz pięć” | „trzy piąte” albo „trzy przez pięć” |
| `601 234 567` | „sześćset jeden milionów dwieście trzydzieści cztery tysiące…” | `601-234-567` (czytane grupami) albo słownie |
| `10%` | „dziesięć procent” | bez zmian |
| `API` | „api” (jako słowo) | „a pe i”, jeśli ma być literowane |
| `Shotcut` | „szottsut” | „Szotkat” |
| `Danaco` | „danatso” | „Danako” albo wejście fonemowe `[[dan'ako]]` |
| `Wrocław` | „wrocław” | bez zmian |

Program nie zna kontekstu gramatycznego: „2 zł” powinno brzmieć „dwa złote”, „5 zł” — „pięć złotych”.
Dlatego automatyczne zamiany ograniczaj do bezpiecznych gramatycznie, a resztę poprawiaj ręcznie.

## Bezpieczne reguły zamian (sed)

```sed
s/\bnp\. /na przykład /g
s/\btel\. /telefon /g
s/\([0-9]\+\),\([0-9][0-9]\) zł\b/\1 złotych \2 groszy/g
s/\([0-9]\{3\}\) \([0-9]\{3\}\) \([0-9]\{3\}\)/\1-\2-\3/g
```

Po zamianie wypisz skróty odmieniane, których reguły nie ruszają, i popraw je ręcznie:

```bash
grep -noE '\b(ul|al|pl|godz|pok|nr|ok|r|tys|mln)\. ' skrypt-lektor.txt
```

Reguły rozróżniają wielkość liter („Tel.” na początku zdania zostaje) — dopisz warianty, jeśli tekst
ich używa.

## Słownik wymowy nazw

```bash
while read -r n; do printf '%s\t%s\n' "$n" "$(espeak-ng -v pl -q --ipa "$n")"; done < nazwy.txt > slownik-wymowy.tsv
```

Tabelę nazw (marki, nazwiska, miejscowości) daj do akceptacji osobie odpowiedzialnej za materiał,
a poprawki zapisz w tekście, który trafi do lektora. Piper czyta zwykły tekst i nie rozumie wejścia
`[[…]]`, więc dla niego działa wyłącznie przepisanie („Danako”).

## Wejście fonemowe

Notacja fonemów eSpeak (wynik `-x`) wstawiona w `[[…]]` wymusza wymowę w espeak-ng:

```bash
espeak-ng -v pl -q -x "Danaco"                     # dan'atsO
espeak-ng -v pl -q --ipa "Firma [[dan'ako]] Nexus"  # fˈirma danˈako nˈɛksus
```

Apostrof przed samogłoską oznacza akcent. Słownika `pl_extra` nie skompilujesz (`--compile=pl`), bo
na serwerze nie ma plików źródłowych `pl_list` i `pl_rules`, a dane w `/usr/lib` są tylko do odczytu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `espeak-ng` · danaco-id-0494 · plik `references/wymowa-i-normalizacja.md`
