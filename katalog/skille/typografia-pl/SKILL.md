---
name: typografia-pl
description: "Poprawia polską typografię tekstu na stronę, do oferty i druku albo wypisuje uwagi: cudzysłowy „” i »«, półpauza w myślnikach i zakresach (10–20, 9:00–17:00), wielokropek, znak ×, twarde spacje po spójnikach jednoliterowych, skrótach, przed jednostkami i walutą, w sp. z o.o., grupowanie tysięcy, 2-go maja → 2 maja; tryb HTML z &nbsp; bez ruszania znaczników. Używaj zawsze, gdy zadanie brzmi: przygotuj tekst do publikacji, polskie cudzysłowy, sierotki, twarde spacje, popraw myślniki i zakresy, sprawdź typografię tekstu klienta, także gdy użytkownik mówi tylko o wykończeniu tekstu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0463
  program: typografia-pl
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# typografia-pl — polska typografia tekstu

Program warsztatu copywritera (`/danaco-nexus/danaco-programs/tresci/warsztat-copy/program/typografia.py`,
Python, bez sieci, poniżej sekundy). Czyta plik, `-` (stdin) albo `--tekst`, stosuje 13 reguł
i wypisuje poprawiony tekst (twarda spacja jako U+00A0) albo listę uwag. Adresy WWW, e-maile,
numery telefonów z dywizami, daty ISO, znaczniki HTML i kod w `…` zostają bez zmian.

## Kiedy typografia-pl, a kiedy inny program

- **typografia-pl** — ostatni krok przed publikacją tekstu po polsku: strona, oferta, PDF, newsletter.
- **typograf** — typograf-cli z regułami dla wielu języków w potokach Node; dla polszczyzny
  typografia-pl ma więcej reguł (skróty, jednostki, spółki, liczebniki porządkowe).
- **copy-sprawdz**, **languagetool** — pisownia, gramatyka i interpunkcja; typografia-pl ich nie
  sprawdza.
- **copy-styl**, **czytelnosc** — styl i zrozumiałość; uruchamiaj je przed typografią.

## Zasady pracy

1. **Typografia na samym końcu**, po wszystkich zmianach treści — każda późniejsza edycja może
   wprowadzić proste cudzysłowy i zwykłe spacje.
2. **HTML zawsze z `--html`.** Bez niej twarda spacja wchodzi jako niewidoczny znak U+00A0, co
   utrudnia przegląd zmian; `--html` wstawia `&nbsp;` i nie dotyka atrybutów ani znaczników.
3. **Nigdy na danych.** Na JSON, CSV i YAML program zamienia też cudzysłowy składni (`{"a": 1}` →
   `{„a”: 1}`) i psuje plik. Przetwarzaj tylko wartości tekstowe albo wyłącz reguły `--bez`.
4. **Przegląd przed zapisem:** `--pokaz` zastępuje twarde spacje znakiem `°`, `--sprawdz` wypisuje
   uwagi pogrupowane według reguł i kończy się kodem 1, gdy są uwagi — nadaje się do kontroli w CI.

## Przepisy

Tekst oferty z podglądem twardych spacji:

```bash przepis
typografia-pl --tekst 'Kup "Aroma 3000" - 10-20% taniej... Dostawa w 2 dni, ok. 5 kg, cena 12999 zł, 5x3 cm. Firma "Kawa i spółka" sp. z o.o. - 2-go maja' --pokaz
# oczekiwane: Kup „Aroma 3000”°– 10–20% taniej…
# oczekiwane: cena 12°999°zł, 5°×°3°cm
# oczekiwane: sp.°z°o.o.°– 2 maja
```

Lista uwag jako kontrola (kod 1) i tekst już poprawny (kod 0):

```bash przepis
printf 'Kawa "Arabica" - 10-20 zł\n' > tekst.txt
typografia-pl tekst.txt --sprawdz > uwagi.txt || echo "kod $?"
grep -o '^[a-z]* ([0-9])' uwagi.txt | sort
typografia-pl tekst.txt > gotowy.txt
typografia-pl gotowy.txt --sprawdz && echo "bez uwag"
# oczekiwane: kod 1
# oczekiwane: cudzyslowy (2)
# oczekiwane: zakresy (1)
# oczekiwane: bez uwag
```

HTML z `&nbsp;`, cudzysłów zagnieżdżony i nietknięte atrybuty:

```bash przepis
printf '<p class="a-b">Kup "kawę" - w <a href="x-y.html">sklepie</a> o 9:00-17:00</p>\n' > strona.html
typografia-pl strona.html --html
typografia-pl --tekst 'On rzekł: "Film "Rejs" jest dobry"'
typografia-pl --tekst 'On rzekł: "Film "Rejs" jest dobry"' --zagniezdzone-pojedyncze
# oczekiwane: <p class="a-b">Kup „kawę”&nbsp;– w&nbsp;<a href="x-y.html">sklepie</a> o&nbsp;9:00–17:00</p>
# oczekiwane: „Film »Rejs« jest dobry”
# oczekiwane: „Film ‚Rejs’ jest dobry”
```

Wyłączenie reguł i wynik w JSON do porównania wersji:

```bash przepis
typografia-pl --tekst 'Tel. 500-600-700, www.kawa.pl, 2026-10-10, "cytat"' --bez cudzyslowy
typografia-pl --tekst 'Kup "kawę"' --json > uwagi.json
grep -o '"liczba_uwag": [0-9]*' uwagi.json
# oczekiwane: Tel. 500-600-700, www.kawa.pl, 2026-10-10, "cytat"
# oczekiwane: "liczba_uwag": 2
```

## Reguły i opcje

| Reguła (`--bez`) | Działanie |
|---|---|
| `cudzyslowy` | „…”, zagnieżdżone »…« (albo ‚…’ z `--zagniezdzone-pojedyncze`) |
| `apostrof` | ’ w wyrazach (McDonald’s) |
| `myslnik` | ` - ` → twarda spacja + `– ` |
| `zakresy` | 10–20, 2020–2026, 9:00–17:00 bez spacji |
| `wielokropek`, `razy` | … oraz 5 × 3 |
| `sierotki` | twarda spacja po a, i, o, u, w, z |
| `skroty` | twarda spacja po ul., al., nr, tel., np., ok., godz., św., tzw., dr, prof., mgr, inż., pl., s., str., r., ust., art., pkt |
| `jednostki`, `tysiace` | 10 zł, 5 kg, 4 GB; 12 345 od pięciu cyfr |
| `spolka` | sp. z o.o., sp.j., S.A. z twardymi spacjami |
| `spacje` | podwójne spacje, spacja przed interpunkcją, brak spacji po przecinku |
| `porzadkowe` | 2-go maja → 2 maja |

Wyjście: domyślnie poprawiony tekst; `--pokaz` (° zamiast twardej spacji), `--html` (`&nbsp;`),
`--sprawdz` (uwagi, kod 1), `--json` (tekst, uwagi, liczba uwag).

## Pułapki

- Lista skrótów jest pisana małymi literami: `Tel.` albo `Np.` na początku zdania nie dostaje
  twardej spacji — popraw ręcznie albo przebuduj zdanie.
- Cztery cyfry nie są grupowane (`5000 zł`), pięć i więcej tak (`12 345 zł`); w jednym tekście
  nie mieszaj zapisów, więc przy cenach czterocyfrowych sprawdź spójność.
- Dywiz w cenie ujemnej (`-50%`) zostaje dywizem; znak minus `−` wstaw ręcznie, jeśli projekt go wymaga.
- Wynik z U+00A0 wygląda jak zwykła spacja; porównuj wersje przez `--pokaz` albo `--json`.

## Weryfikacja wyniku

`typografia-pl gotowy.txt --sprawdz` kończy się kodem 0, a przegląd `--pokaz` nie ma twardych
spacji w adresach, numerach telefonów i kodzie. Dla HTML: walidacja `vnu` po zmianie.

## Pliki paczki

Paczka nie ma plików dodatkowych — całość jest w tym `SKILL.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `typografia-pl` · danaco-id-0463 · plik `SKILL.md`
