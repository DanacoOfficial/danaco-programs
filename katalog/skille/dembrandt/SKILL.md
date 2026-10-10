---
name: dembrandt
description: "Polecenie dembrandt (0.37.0) wyciąga tokeny projektowe z działającej strony przez prawdziwą przeglądarkę: kolory z rolami, typografię, odstępy, cienie, komponenty i logo, z eksportem do JSON, W3C DTCG, Tailwind v4, shadcn i DESIGN.md oraz z wykrywaniem dryfu wizualnego i kontrolą kontrastu WCAG. Sięgaj po ten skill, gdy pada: audyt identyfikacji strony klienta, motyw nowej strony na bazie obecnej, porównanie z konkurencją, wyciągnij kolory i fonty ze strony, tokeny DTCG ze strony, motyw Tailwind lub shadcn ze strony, czy wygląd strony się zmienił, EXTRACTION_FAILED, no-sandbox w piaskownicy. Ten sam silnik jako narzędzie agenta to dembrandt-mcp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1073
  program: dembrandt
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "0.37.0"
---

# dembrandt

Skill programu `dembrandt`: ekstrakcja tokenów projektowych ze strony. Ten plik jest rdzeniem i mapą paczki;
szczegóły tematyczne leżą w plikach `references/`, `scripts/` i `assets/`, opisanych w sekcji „Pliki paczki”.

## 1. Do czego służy `dembrandt`

`dembrandt` otwiera podany adres w prawdziwej przeglądarce (Chromium) i wyciąga z działającej strony system
projektowy: paletę kolorów z rolami semantycznymi, skalę typografii, odstępy, promienie zaokrągleń, cienie, style
komponentów (przyciski, pola formularzy, linki), punkty przełamania, favicony i logo. Eksportuje wynik do JSON,
W3C DTCG, Tailwind v4, shadcn i raportu DESIGN.md. Wykrywa wartości faktycznie renderowane, a nie tylko zapisane w
CSS.

Typowe zlecenia:

- audyt identyfikacji strony klienta,
- motyw nowej strony na bazie obecnej,
- porównanie z konkurencją,
- wykrycie niezamierzonej zmiany wyglądu (dryf).

Wejściem jest adres strony (opcjonalnie ścieżki podstron) i opcje. Wyjściem jest JSON na standardowe wyjście albo
pliki w katalogu `output/<domena>/`.

Czego `dembrandt` nie robi:

- nie tworzy nowych grafik ani nie projektuje marki (tylko odczytuje),
- nie zastępuje pełnego audytu systemu z komponentami, ruchem i dostępnością (to `designlang`),
- nie audytuje dostępności całej strony (to `pa11y`, `axe`),
- nie analizuje zdjęć ani zrzutów (to `okolors`).

## 2. Kiedy `dembrandt`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| tokeny z istniejącej strony | `dembrandt` |
| te same tokeny jako narzędzie agenta przez MCP | `dembrandt-mcp` |
| pełny audyt systemu projektowego z komponentami i ruchem | `designlang` |
| marka opisana plikiem `_brand.yml` | `python-brand-yml` |
| motyw shadcn z gotowych danych | `motyw-shadcn` |
| zrzut strony | `shot-scraper` |
| paleta ze zdjęcia | `okolors` |
| audyt dostępności WCAG całej strony | `pa11y`, `axe` |

Zasada wyboru: gdy punktem wyjścia jest działająca strona, użyj `dembrandt`; gdy marka jest już zapisana w pliku,
użyj `python-brand-yml`.

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `dembrandt` |
| ścieżka | `/danaco-nexus/danaco-programs/bin/dembrandt` |
| wersja | `dembrandt --version` |
| silnik | Node.js z Chromium |
| dziedzina w rejestrze | web |
| stan w rejestrze | działa, zweryfikowano 2026-10-10 |
| powiązane programy | `dembrandt-mcp`, `designlang`, `motyw-shadcn`, `shot-scraper` |

Gdzie działa:

- na `danaco-nexus` polecenie `dembrandt` uruchamiasz po nazwie,
- na innych serwerach przez serwer MCP `danaco-programy` i narzędzie `uruchom`.

Wyniki zapisuj w katalogu projektu, a pliki tymczasowe w `$TMPDIR`, nigdy w `~`.

## 4. Najważniejsze opcje

Wzorzec: `dembrandt URL [ścieżki...] [opcje]`. Pełna tabela opcji: `references/opcje-i-formaty-eksportu.md`.

| Opcja | Działanie |
|---|---|
| `--json-only` | czysty JSON na standardowe wyjście, komunikaty na stderr |
| `--save-output` | zapis do `output/<domena>/` |
| `--dtcg` | tokeny W3C DTCG |
| `--tailwind`, `--shadcn` | motywy Tailwind v4 i shadcn |
| `--design-md` | raport DESIGN.md |
| `--screenshot ŚCIEŻKA` | zrzut widoku |
| `--compare BAZA.json` | kontrola dryfu, kod 1 przy zmianie, 2 przy złej bazie |
| `--approve` | przyjęcie bieżącej ekstrakcji jako nowej bazy |
| `--wcag` | kontrast par kolorów palety |
| `--color-format oklch` | notacja kolorów w wyniku |
| `--dark-mode`, `--mobile`, `--slow` | wersja ciemna, mobilna, wolne strony |
| `--crawl [N]`, `--sitemap` | dociągnięcie podstron |
| `--no-sandbox` | wymagane w piaskownicy agenta |

## 5. Jak czytać wynik

- Kolory mają role (`background`, `text`, `primary`, `accent`) i pewność (wysoka, średnia, niska).
- Kolory o pewności niskiej to zwykle szum pojedynczych użyć.
- Wartości eksportu Tailwind i shadcn to szkic: pliki same to zaznaczają w komentarzu.
- Plik shadcn wylicza sloty, których nie wykryto; zostają na wartościach domyślnych.
- `--compare` zwraca liczbę dryfu względem progu 10 oraz kod wyjścia.

Warstwy tokenów i porządkowanie palety: `references/system-tokenow-ze-strony.md`.

## 6. Zasady działania

1. Zawsze dodawaj `--no-sandbox` w piaskownicy agenta.
2. Owijaj wywołania w `timeout` (60 do 120 s), bo pojedyncze zawieszenie nie może blokować zadania.
3. Przy `--json-only` kieruj stdout do pliku, a stderr osobno: `> tokeny.json 2> log.txt`.
4. Testuj na pełnej stronie: treść krótsza niż około 100 znaków kończy się `EXTRACTION_FAILED`.
5. Dla wolnych stron i aplikacji SPA dodaj `--slow`.
6. Wersję ciemną i mobilną wyciągaj osobnymi przebiegami.
7. Opcji `--stealth` używaj tylko za wyraźną zgodą właściciela strony.
8. Wyniki eksportu traktuj jako szkic do weryfikacji, a nie gotowy system.

## 7. Wydajność

| Operacja | Czas |
|---|---|
| pojedyncza ekstrakcja, dowolny format eksportu | od 12,8 do 13,9 s |
| python.org, JSON | 9,3 s |
| lokalna strona testowa, JSON | 8 s |
| `--crawl N` | proporcjonalnie do N |

Limit zadania w piaskownicy agenta wynosi 600 s, więc dla `--crawl` ogranicz liczbę podstron.

## 8. Przepisy

Wszystkie przepisy uruchamiaj w pustym katalogu. Zmienna `SKILL_DIR` wskazuje katalog tej paczki. Przepisy używają
strony testowej `assets/strona-testowa.html` serwowanej lokalnie przez skrypt `scripts/uruchom-na-stronie-lokalnej.sh`
(tymczasowy serwer na 127.0.0.1, zatrzymywany po zakończeniu). Każdy przepis jest samodzielny.

### Przepis 1: wersja programu

```bash przepis
dembrandt --version
# oczekiwane: 0.3
```

### Przepis 2: tokeny do JSON

```bash przepis
# limit: 300
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh $SKILL_DIR/assets/strona-testowa.html --json-only > tokeny.json 2> log.txt
grep -o '"colors"' tokeny.json | head -n 1
grep -o '#7c5cff' tokeny.json | head -n 1
# oczekiwane: "colors"
# oczekiwane: #7c5cff
```

Strona testowa ma tło `#0b0d14`, tekst `#e8e6f0` i akcent `#7c5cff`; wynik zawiera role `background`, `text`,
`primary` o tych wartościach.

### Przepis 3: eksport DTCG

```bash przepis
# limit: 300
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh $SKILL_DIR/assets/strona-testowa.html --dtcg --save-output > log.txt 2>&1
ls output/127.0.0.1
# oczekiwane: tokens.json
```

### Przepis 4: motyw Tailwind v4

```bash przepis
# limit: 300
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh $SKILL_DIR/assets/strona-testowa.html --tailwind > log.txt 2>&1
cat output/127.0.0.1/theme.css
# oczekiwane: This is a draft to check
```

### Przepis 5: motyw shadcn z raportem pokrycia

```bash przepis
# limit: 300
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh $SKILL_DIR/assets/strona-testowa.html --shadcn > log.txt 2>&1
grep -h 'slots were observed' output/127.0.0.1/shadcn.css
# oczekiwane: slots were observed
```

### Przepis 6: raport DESIGN.md

```bash przepis
# limit: 300
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh $SKILL_DIR/assets/strona-testowa.html --design-md > log.txt 2>&1
ls output/127.0.0.1 | grep -i 'md'
# oczekiwane: md
```

### Przepis 7: zrzut widoku

```bash przepis
# limit: 300
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh $SKILL_DIR/assets/strona-testowa.html --screenshot podglad.png > log.txt 2>&1
ls podglad.png
# oczekiwane: podglad.png
```

### Przepis 8: kontrola dryfu bez zmian

```bash przepis
# limit: 300
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh $SKILL_DIR/assets/strona-testowa.html --json-only > baza.json 2> log.txt
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh $SKILL_DIR/assets/strona-testowa.html --compare baza.json 2>&1
# oczekiwane: stable 0
```

### Przepis 9: kontrola dryfu przy zmianie koloru

```bash przepis
# limit: 400
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh $SKILL_DIR/assets/strona-testowa.html --json-only > baza.json 2> log.txt
sed 's/#7c5cff/#ff0000/g' $SKILL_DIR/assets/strona-testowa.html > zmieniona.html
if sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh zmieniona.html --compare baza.json > wynik.txt 2>&1; then echo "kod=0"; else echo "kod=$?"; fi
grep -a -o 'Drift vs baza.json (local): drift' wynik.txt
# oczekiwane: kod=1
# oczekiwane: drift
```

### Przepis 10: przyjęcie nowej bazy

```bash przepis
# limit: 400
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh $SKILL_DIR/assets/strona-testowa.html --json-only > baza.json 2> log.txt
sed 's/#7c5cff/#ff0000/g' $SKILL_DIR/assets/strona-testowa.html > zmieniona.html
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh zmieniona.html --compare baza.json --approve 2>&1
# oczekiwane: Baseline accepted
```

### Przepis 11: kolory w notacji OKLCH

```bash przepis
# limit: 300
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh $SKILL_DIR/assets/strona-testowa.html --json-only --color-format oklch > tokeny.json 2> log.txt
grep -o 'oklch(' tokeny.json | head -n 1
# oczekiwane: oklch(
```

### Przepis 12: kontrast WCAG palety

```bash przepis
# limit: 300
sh $SKILL_DIR/scripts/uruchom-na-stronie-lokalnej.sh $SKILL_DIR/assets/strona-testowa.html --wcag --json-only > tokeny.json 2> log.txt
grep -o 'contrastAgainst' tokeny.json | head -n 1
# oczekiwane: contrastAgainst
```

### Przepis 13: audyt publicznej strony z podstronami (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: wymaga sieci i pośrednika, a czas rośnie z liczbą podstron
timeout 300 dembrandt https://klient.pl --crawl 5 --design-md --screenshot podglad.png --no-sandbox
```

### Przepis 14: tryb ukrywania automatyzacji (nie uruchamiać)

```bash przepis-bez-uruchomienia
# powód: opcja stealth wolno używać tylko za wyraźną zgodą właściciela strony
dembrandt https://klient.pl --stealth --no-sandbox
```

## 9. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `EXTRACTION_FAILED` po około 2 minutach | strona z treścią krótszą niż około 100 znaków | pełna strona |
| zepsuty JSON | `2>&1` przy `--json-only` | `> plik.json 2> log.txt` |
| Chromium odmawia startu | brak `--no-sandbox` | dodaj `--no-sandbox` |
| wywołanie wisi | nieoczekiwana instalacja przeglądarki | `timeout 60` do `120` |
| niepełne dane na wolnej stronie | za krótkie limity | `--slow` |
| brak kolorów wersji ciemnej | przebieg jasny | `--dark-mode` |
| `--compare` zwraca kod 2 | nieczytelna baza | odtwórz bazę |
| tokeny nie pasują do strony (obce kolory, np. SearXNG) | stały port lokalnego serwera zajęty przez inną usługę | wolny port od systemu (skrypt paczki), sprawdź `<title>` |
| shadcn wypełnia sloty domyślnymi | slotów nie wykryto | uzupełnij ręcznie wymienione sloty |

## 10. Mapa: cel i polecenie

| Cel zlecenia | Polecenie |
|---|---|
| tokeny do JSON | `dembrandt URL --json-only --no-sandbox > tokeny.json 2> log.txt` |
| tokeny DTCG | `dembrandt URL --dtcg --save-output --no-sandbox` |
| motyw Tailwind | `dembrandt URL --tailwind --no-sandbox` |
| motyw shadcn | `dembrandt URL --shadcn --no-sandbox` |
| raport dla człowieka | `dembrandt URL --design-md --no-sandbox` |
| podgląd strony | `dembrandt URL --screenshot plik.png --no-sandbox` |
| kontrola dryfu | `dembrandt URL --compare baza.json --no-sandbox` |
| nowa baza | `dembrandt URL --compare baza.json --approve --no-sandbox` |
| kontrast palety | `dembrandt URL --wcag --json-only --no-sandbox` |
| wersja ciemna | `dembrandt URL --dark-mode --no-sandbox` |

## 11. Od ekstrakcji do systemu

1. Wyciągnij tokeny (JSON lub DTCG).
2. Uporządkuj paletę: scal pary o małej różnicy barw, ułóż skale odcieni, usuń szum.
3. Zapisz role i prymitywy w `_brand.yml` (`python-brand-yml`).
4. Wygeneruj zmienne CSS i inne formaty (`style-dictionary`).

Szczegóły: `references/system-tokenow-ze-strony.md`.

## 12. Diagnoza: ekstrakcja nie działa

### Błąd `EXTRACTION_FAILED`

1. Sprawdź, czy strona ma co najmniej około 100 znaków treści.
2. Dodaj `--slow`.
3. Otwórz stronę zrzutem `--screenshot` i sprawdź, czy się wyrenderowała.

### Brak startu przeglądarki

1. Dodaj `--no-sandbox`.
2. Sprawdź, czy adres jest osiągalny (w piaskownicy tylko przez pośrednika).
3. Powtórz z `timeout` i sprawdź log.

### Dane niepełne

1. Dodaj podstrony jako ścieżki albo `--crawl`.
2. Wyciągnij osobno wersję ciemną i mobilną.
3. Sprawdź kolumnę pewności kolorów.

### Dryf zgłaszany bez zmian na stronie

1. Zapisz bazę w tych samych warunkach (ta sama wersja ciemna lub mobilna).
2. Sprawdź, czy strona nie ma elementów zmiennych (reklamy, daty).
3. Podnieś próg lub odśwież bazę przez `--approve`.

## 13. Wzorce wywołań

Wzorzec ekstrakcji do pliku:

```
timeout 120 dembrandt https://adres --json-only --no-sandbox > tokeny.json 2> log.txt
```

Wzorzec ma zawsze część stałą i część wyboru:

- część stała: `timeout`, `--no-sandbox`, rozdzielone strumienie,
- część wyboru: eksport (`--dtcg`, `--tailwind`, `--shadcn`, `--design-md`), tryb (`--dark-mode`, `--mobile`,
  `--slow`), zakres (`--crawl`, `--sitemap`, ścieżki),
- kontrola: `--compare`, `--approve`, `--wcag`.

## 14. Szablon notatki do zlecenia

Przy zleceniu na tokeny zapisz w notatce zadania (nie w repozytorium):

| Pole | Wartość |
|---|---|
| adres strony | URL i ewentualne podstrony |
| zakres | wersja jasna, ciemna, mobilna |
| polecenie | pełne wywołanie z opcjami |
| role kolorów | tło, tekst, główny, akcent |
| liczba kolorów | przed i po porządkowaniu |
| format eksportu | JSON, DTCG, Tailwind, shadcn, DESIGN.md |
| baza dryfu | ścieżka `baza.json` i data |
| pliki | ścieżki wyników |

## 15. Czego nie robić

- Nie uruchamiaj `dembrandt` bez `--no-sandbox` w piaskownicy agenta.
- Nie mieszaj stdout i stderr przy `--json-only`.
- Nie używaj `--stealth` bez zgody właściciela strony.
- Nie przekazuj eksportu Tailwind lub shadcn klientowi jako gotowego systemu.
- Nie testuj na stronach prawie pustych.
- Nie zakładaj, że `--ai` jest wiarygodne: to funkcja eksperymentalna, porównaj z wynikiem standardowym.
- Nie zapisuj wyników w `~`.

## 16. Pytania do zleceniodawcy

Pytaj tylko wtedy, gdy odpowiedzi nie da się ustalić ze zlecenia:

1. Z jakiego adresu (i które podstrony) wyciągnąć tokeny?
2. Czy potrzebna jest wersja ciemna i mobilna?
3. W jakim formacie ma trafić wynik (JSON, DTCG, Tailwind, shadcn, raport)?
4. Czy strona wymaga logowania lub ciasteczek?
5. Czy mamy zgodę właściciela strony na automatyczny dostęp?

## 17. Pomiary

| Operacja | Wynik |
|---|---|
| role kolorów strony testowej | tło `#0b0d14`, tekst `#e8e6f0`, główny `#7c5cff` zgodne ze źródłem |
| wariant najechania | `#694ed9` dla `#7c5cff` |
| dryf po zmianie koloru głównego | 36 przy progu 10, kod 1 |
| kontrast czerwieni | 4,85 na ciemnym tle (AA tak), 4 na białym (AA nie) |
| shadcn | 4 z 18 slotów wykryte |

## 18. Lista kontrolna przed oddaniem wyniku

- [ ] Wywołanie miało `--no-sandbox` i `timeout`.
- [ ] JSON jest poprawny (strumienie rozdzielone).
- [ ] Role kolorów zgodne z wyglądem strony.
- [ ] Paleta uporządkowana, szum usunięty.
- [ ] Baza dryfu zapisana, jeśli zlecono monitoring.
- [ ] Eksporty opisane jako szkice.
- [ ] Wyniki w katalogu projektu; nic w `~`.

## 19. Scenariusze zleceń

### Audyt identyfikacji klienta

1. `dembrandt URL --crawl 5 --design-md --screenshot podglad.png`.
2. Przegląd raportu przez zespół.
3. Zapis marki w `_brand.yml`.

### Motyw nowej strony

1. Eksport `--tailwind` lub `--shadcn` ze starej strony.
2. Uzupełnienie brakujących odcieni i slotów ręcznie.
3. Kontrola kontrastu (`--wcag`).

### Monitoring wyglądu

1. Baza po akceptacji wyglądu.
2. Okresowe `--compare`.
3. Decyzja po niezerowym kodzie: `--approve` albo przywrócenie.

### Porównanie z konkurencją

1. Ekstrakcja JSON każdej strony.
2. Zestawienie palet i krojów.
3. Wnioski w raporcie.

## 20. Pojęcia

| Pojęcie | Znaczenie |
|---|---|
| token projektowy | nazwana wartość systemu projektowego (kolor, odstęp, krój) |
| DTCG | format W3C Design Tokens |
| rola koloru | znaczenie koloru: tło, tekst, główny, akcent |
| dryf | zmiana wyglądu względem zapisanej bazy |
| baza | zapisany JSON zatwierdzonego wyglądu |
| slot shadcn | pole motywu shadcn/ui |
| OKLCH | przestrzeń barw używana w Tailwind v4 |
| SPA | aplikacja jednostronicowa |

## 21. Decyzje, które podejmujesz sam

| Sytuacja | Decyzja |
|---|---|
| strona wolna lub aplikacja SPA | dodaj `--slow` |
| potrzebne tokeny do CSS | `--dtcg`, potem potok `style-dictionary` |
| brak sieci w piaskownicy | strona lokalna albo pośrednik |
| baza dryfu nieaktualna po świadomej zmianie | `--approve` |
| kolory o niskiej pewności | usuń jako szum |
| wynik dla klienta | raport DESIGN.md z zrzutem |

## 22. Co zapisać po zakończeniu pracy

- pełne polecenie `dembrandt` z opcjami, żeby wynik dało się powtórzyć,
- adres strony, datę i tryb (jasny, ciemny, mobilny),
- ścieżki wyników i bazy dryfu,
- liczbę kolorów przed i po porządkowaniu,
- wynik kontroli kontrastu,
- informację, które sloty eksportu uzupełniono ręcznie.

## 23. Pliki paczki

| Plik | Kiedy sięgnąć |
|---|---|
| `references/opcje-i-formaty-eksportu.md` | gdy trzeba dobrać opcje, formaty eksportu, kontrolę dryfu i kontrast albo rozwiązać błąd |
| `references/system-tokenow-ze-strony.md` | gdy wynik ma stać się systemem tokenów, audytem lub monitoringiem |
| `scripts/uruchom-na-stronie-lokalnej.sh` | gdy trzeba uruchomić `dembrandt` na lokalnym pliku HTML (przepisy 2 do 12) |
| `assets/strona-testowa.html` | gdy potrzebna jest strona wzorcowa do przepisów i prób |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dembrandt` · danaco-id-1073 · plik `SKILL.md`
