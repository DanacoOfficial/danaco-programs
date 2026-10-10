---
skill: scancode
danaco-id: danaco-id-0867
program: scancode
plik: references/audyt-licencji.md
temat: "Audyt licencji projektu i zależności: kategorie licencji, wyrażenia SPDX, kolejność pracy, raport dla klienta"
---

# scancode — audyt licencji dla klienta

Kiedy czytać ten plik: przed audytem licencyjnym projektu albo jego zależności, który ma się
skończyć raportem z decyzjami dla klienta, oraz gdy trzeba zinterpretować wynik (licencje do
wyboru, copyleft, brak licencji, wyniki `tallies` i polityki). To wiedza ogólna, nie porada
prawna — sporne przypadki kieruj do prawnika klienta.

## Kategorie licencji

| Kategoria | Klucze ScanCode / SPDX | Ryzyko w zamkniętym produkcie klienta |
|---|---|---|
| permisywne | `mit`, `isc`, `bsd-new` (BSD-3-Clause), `bsd-simplified`, `zlib`, `apache-2.0` | niskie — zachowaj informację o prawach, tekst licencji, przy Apache-2.0 także `NOTICE` |
| słaby copyleft plikowy | `mpl-2.0`, `epl-2.0` | niskie bez modyfikacji biblioteki |
| słaby copyleft biblioteczny | `lgpl-2.1`, `lgpl-3.0-plus` | średnie — uwaga na linkowanie statyczne i bundlowanie |
| silny copyleft | `gpl-2.0`, `gpl-3.0-plus` | wysokie przy dystrybucji aplikacji |
| sieciowy copyleft | `agpl-3.0-plus` | wysokie dla SaaS i stron WWW |
| ograniczenia użycia | `json`, `sspl-1.0`, `bsl-1.1`, `cc-by-nc-4.0` | decyzja prawna przed użyciem |
| brak licencji | brak wykrycia i brak deklaracji | wszelkie prawa zastrzeżone — nie używać bez zgody autora |

Wyrażenia: `A OR B` — wybór jednej licencji; `A AND B` — obowiązki obu naraz; `-only`
i `-or-later` mają znaczenie przy łączeniu GPL-2.0 z kodem GPL-3.0 i Apache-2.0. Zależność tylko
deweloperska (lint, testy, budowa), która nie trafia do produktu, nie przenosi obowiązków.

## Kolejność pracy

1. Szybki spis z manifestów (sekundy): pole `license` z `package.json` pakietów najwyższego
   poziomu, metadane `importlib.metadata` dla Pythona, `Cargo.toml` dla Rusta. Podział na
   kategorie z tabeli.
2. Głęboki skan tylko spornych katalogów (`OR`, brak licencji, copyleft, licencje nietypowe):

   ```
   nice -n 19 scancode -clpi -n 8 --classify --summary --tallies \
     --license-policy polityka.yml --json-pp "$TMPDIR/wynik.json" node_modules/pakiet
   ```

3. Odczyt: `scripts/podsumuj.py "$TMPDIR/wynik.json"`; `tallies.detected_license_expression`
   daje liczbę plików na licencję (pozycja `None` to pliki bez nagłówków — normalne).
4. Dla zależności dystrybuowanych zbierz teksty licencji i `NOTICE` do `THIRD-PARTY-LICENSES`
   dołączanego do produktu.
5. Raport: pakiet | wersja | licencja | kategoria | decyzja (wybrana opcja przy `OR`,
   uzasadnienie przy copyleft) | dystrybuowany tak/nie.

## Interpretacja typowych wyników

| Objaw | Znaczenie | Działanie |
|---|---|---|
| polityka zgłasza GPL w pakiecie `MIT OR GPL-3.0-or-later` | licencja do wyboru | zapisz wybór MIT, pakiet zostaje |
| wykrycie z pliku pakietu różni się od `declared_license_expression` | heurystyka plikowa pomyliła wersję GPL | ufaj deklaracji i plikowi LICENSE |
| `cc0-1.0` w raporcie projektu | skanowany dokument SPDX albo `LICENSES/` | wyklucz artefakty `--ignore` |
| `dco-1.1`, `cc-by-4.0` w plikach dokumentacji | licencja dokumentu, nie kodu | oceniaj osobno |
| `--summary requires … --classify` (kod 2) | brak opcji zależnej | dodaj `--classify` |
| pakiet bez licencji | autor nie nadał licencji | nie dystrybuuj bez zgody; szukaj zamiennika |

## Kody i błędy

Kod 0 oznacza zakończony skan niezależnie od znalezisk; kod 2 — błąd wywołania (np. brak opcji
zależnej). Pliki, których skan przekroczył `--timeout` (domyślnie 120 s na plik), trafiają do
`headers[0].errors` — sprawdzaj tę listę przed wydaniem werdyktu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `scancode` · danaco-id-0867 · plik `references/audyt-licencji.md`
