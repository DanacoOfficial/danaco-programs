---
name: copy-ab
description: "Liczy statystykę testów A/B tekstów (nagłówki, tematy e-maili, reklamy, CTA, strony): wielkość próby i liczbę dni testu przed startem, wynik testu z p-wartością, 95% przedziałem ufności, prawdopodobieństwem bayesowskim P(B większe od A) i oczekiwaną stratą oraz test wielu wariantów z chi-kwadrat i poprawką Holma. Używaj zawsze, gdy pada: ile odsłon potrzeba do testu, ile dni ma trwać test, czy wariant B naprawdę wygrał, porównaj trzy tematy e-maila, kiedy zakończyć test, czy różnica jest istotna — także gdy użytkownik podaje tylko liczby kliknięć i wyświetleń."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0378
  program: copy-ab
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# copy-ab — statystyka testów A/B tekstów

Program ma trzy tryby: `proba` (ile odsłon i dni przed testem), `wynik` (czy B jest lepszy od A)
i `wiele` (trzy i więcej wariantów). Liczy lokalnie w Pythonie (scipy 1.18), poniżej sekundy.
Wejście to zawsze liczby: współczynnik bazowy albo pary `konwersje/odsłony`. Danych z GA4, Google Ads
czy narzędzia mailingowego program nie pobiera — przepisz je z panelu klienta.

## Kiedy copy-ab, a kiedy inny program

- **copy-ab** — decyzja na liczbach: plan próby, istotność, wybór zwycięzcy.
- **copy-naglowki** — ranking wariantów nagłówka przed testem (bez danych z ruchu); wybierz nim
  2–4 kandydatów różnych kątów, dopiero potem test.
- **copy-limity** — czy warianty mieszczą się w limitach kanału, zanim trafią do testu.
- **copy-ton** — czy warianty różnią się tonem (dobry test porównuje różne kąty, nie przecinki).
- Analizy kampanii (atrybucja, segmenty, lejki) program nie robi; do tabel użyj `duckdb` albo notatnika.

## Zasady pracy

1. **Próbę licz przed testem** (`copy-ab proba`) i nie kończ testu przy pierwszym p < 0,05.
   Wielokrotne podglądanie zawyża liczbę fałszywych zwycięzców kilkukrotnie, a program nie ma
   korekty sekwencyjnej — zakłada jeden odczyt po osiągnięciu próby.
2. **`--mde` jest względny**: `--bazowa 3% --mde 20%` oznacza wykrycie zmiany 3,0% → 3,6%, nie 3% → 23%.
   Wartości podawaj jako `3%` albo `0.03`; liczba ≥ 1 bez znaku `%` też jest czytana jako procent.
3. **Werdykt „B wygrywa” wymaga obu warunków**: p < α i P(B>A) > 95%. Istotne p przy P(B>A) < 95%
   program opisuje jako brak rozstrzygnięcia — tak go raportuj.
4. **Przy 3+ wariantach decyduj po `p(Holm)`**, nie po surowym p z pary. Planując taki test, podaj
   `--warianty 3`: próba na wariant rośnie, bo α dzieli się przez liczbę porównań z kontrolą.
5. **`--ruch` to odsłony dziennie łącznie** dla wszystkich wariantów; liczba dni ma minimum 7
   (pełny tydzień), bo dni tygodnia różnią się zachowaniem odbiorców.

## Przepisy

Plan testu tematu e-maila: CTR 3%, chcemy wykryć poprawę o 20% względnie, 1500 wysyłek dziennie:

```bash przepis
copy-ab proba --bazowa 3% --mde 20% --ruch 1500
# oczekiwane: Potrzeba 13 914 odsłon na wariant
# oczekiwane: ok. 19 dni
```

Odczyt wyniku — wygrana pewna co do kierunku, niepewna co do skali (szeroki przedział):

```bash przepis
copy-ab wynik --a 120/2400 --b 151/2380
# oczekiwane: 95% CI [+0.03; +2.66] pp
# oczekiwane: p = 0.04445 → ISTOTNY
# oczekiwane: P(B > A) = 97.7%
# oczekiwane: Werdykt: B wygrywa
```

Brak rozstrzygnięcia — 86% szans na lepsze B to nie jest wygrana:

```bash przepis
copy-ab wynik --a 230/1000 --b 251/1000
# oczekiwane: p = 0.27189 → nieistotny
# oczekiwane: P(B > A) = 86.4%
# oczekiwane: Werdykt: brak rozstrzygnięcia
```

Trzy warianty: surowe p pary A–B jest poniżej 0,05, ale po poprawce Holma już nie:

```bash przepis
copy-ab wiele "A:412/5000" "B:468/5000" "C:455/5000"
# oczekiwane: p = 0.12016 → brak dowodu różnicy
# oczekiwane: A vs B: różnica +1.12 pp, p = 0.04807, p(Holm) = 0.14421
```

Wynik maszynowy do raportu (klucze JSON są stałe):

```bash przepis
copy-ab wynik --a 120/2400 --b 151/2380 --json > wynik.json
python3 -c "import json; w = json.load(open('wynik.json')); print('istotny', w['istotny'], 'P(B>A)', w['bayes_P_B_lepszy'])"
# oczekiwane: istotny True P(B>A) 0.977
```

Błędne dane (więcej konwersji niż odsłon) kończą się czytelnym komunikatem i kodem 1:

```bash przepis
if copy-ab wynik --a 300/200 --b 10/100 2>blad.txt; then echo "przeszło"; else echo "kod $?"; fi
cat blad.txt
# oczekiwane: kod 1
# oczekiwane: odsłony muszą być większe od zera
```

## Opcje

| Tryb i opcja | Działanie |
|---|---|
| `proba --bazowa P --mde M` | próba na wariant dla konwersji bazowej P i względnego efektu M |
| `proba --alfa 0.05 --moc 0.8` | poziom istotności i moc (domyślne wartości) |
| `proba --warianty N` | liczba wariantów z kontrolą; dla N > 2 α dzielone przez N−1 |
| `proba --ruch R` | odsłony dziennie łącznie → liczba dni (minimum 7) |
| `wynik --a X/N --b X/N` | dwie proporcje: różnica w pp i względnie, 95% CI, z, p, Bayes, strata |
| `wiele "A:X/N" "B:X/N" …` | chi-kwadrat i porównania parami z poprawką Holma; nazwa przed `:` opcjonalna |
| `--json` (każdy tryb) | wynik maszynowy; kod wyjścia 0 także przy wyniku nieistotnym |

Kody wyjścia: 0 — obliczenie wykonane (niezależnie od werdyktu), 1 — złe dane wejściowe,
2 — błąd składni wywołania (argparse). O wygranej mówi treść wyniku, nie kod.

## Odczyt wyniku

- **Różnica i 95% CI w punktach procentowych** — jeśli przedział zaczyna się tuż nad zerem
  (`[+0.03; +2.66]`), prawdziwy efekt może być znikomy; nie obiecuj klientowi „+27%”.
- **P(B > A)** — z rozkładów Beta(1,1), 200 000 losowań, ziarno stałe (wynik powtarzalny).
- **Oczekiwana strata przy wyborze B** — ile punktów procentowych średnio tracisz, jeśli B jednak
  jest gorszy; wartość bliska zeru przy dużym P(B>A) oznacza bezpieczną decyzję.
- **A = 0%** — wzrost względny nie istnieje (dzielenie przez zero); program wypisuje
  „brak (A = 0%)”, a w JSON `wzrost_wzgledny_proc: null`.
- **Komunikat „bardzo duża próba”** (powyżej 50 000 na wariant) — testuj mocniejszą zmianę
  (inny kąt komunikacji) albo metrykę wyżej w lejku (kliknięcie zamiast zakupu).

## Pułapki

- Otwarcia e-maili są zawyżane przez ochronę prywatności poczty (Apple Mail); do testów tematów
  bierz kliknięcia albo konwersje, nawet jeśli próba wychodzi większa.
- Test kreacji Meta zmienia jednocześnie tekst i grafikę — wynik nie mówi, co zadziałało.
  Zmieniaj jedną rzecz albo opisz wynik jako test całych kreacji.
- `wiele` z jednym wariantem nie zgłasza błędu, tylko wypisuje bezwartościowe „p = 1.0”; to tryb
  dla 3+ wariantów (dla dwóch użyj `wynik`, który daje też przedział i Bayesa).
- Warianty bez nazwy (`"412/5000"`) dostają nazwę `?` i pary wyglądają jak `? vs ?` — nadawaj nazwy.

## Weryfikacja wyniku

Przed ogłoszeniem zwycięzcy sprawdź: osiągnięto próbę z `copy-ab proba`, test trwał pełne tygodnie,
p < 0,05 i P(B>A) > 95% (albo p(Holm) przy 3+ wariantach), a przedział ufności nie zaczyna się
od wartości bez znaczenia biznesowego. Zapisz wynik `--json` razem z hipotezą testu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-ab` · danaco-id-0378 · plik `SKILL.md`
