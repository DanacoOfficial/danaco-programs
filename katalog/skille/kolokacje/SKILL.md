---
name: kolokacje
description: "Pokazuje, z czym naprawdę łączy się polskie słowo: przymiotniki, czasowniki, dopełnienia i przysłówki z korpusu FineWeb-2 (około 1 mld słów, miara logDice), kolokacje i frazeologizmy z Wikisłownika oraz zdania z korpusu (konkordancje z wyrażeniem regularnym), lokalnie w ułamku sekundy. Używaj zawsze, gdy zlecenie brzmi: jakie przymiotniki pasują do produktu, jaki czasownik do wezwania do działania, czy to połączenie brzmi po polsku, czy to kalka z angielskiego, frazeologizm do hasła, jak ludzie piszą o produkcie, także gdy użytkownik nie wymienia kolokacji."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0408
  program: kolokacje
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# kolokacje — słowa, które do siebie pasują

`kolokacje` odpowiada na pytanie „z czym łączy się to słowo?”. Szuka w bazie 3,22 mln połączeń
z polskiej części korpusu FineWeb-2, ocenia siłę związku miarą logDice, dokłada kolokacje
i frazeologię z Wikisłownika i pokazuje prawdziwe zdania z próbki korpusu. Słowo podajesz w dowolnej
formie — wynik dotyczy lematu. Zapytanie trwa około 0,3 s i nie wysyła tekstu poza serwer.

## Kiedy kolokacje, a kiedy inny program

- **kolokacje** — dobór przymiotnika, czasownika lub frazeologizmu do rzeczownika; kontrola, czy
  połączenie jest naturalne, czy jest kalką.
- **synonimy** — gdy trzeba zamienić samo słowo (znaczenie, siła, rejestr), nie jego sąsiadów.
- **odmiana** — gdy połączenie jest wybrane i trzeba je postawić w przypadku albo przy liczebniku.
- **copy-styl** — gdy szukasz kalek i frazesów w całym tekście; `kolokacje` sprawdza pojedyncze połączenia.
- **copy-podpowiedzi** — słownictwo, którym ludzie szukają w wyszukiwarce (popyt), a nie którym piszą.
- **python-copy** — własne zestawienia z tej samej bazy w skrypcie.

## Zasady pracy

1. **Wybierz wzorzec opcją `-w`.** Bez niej program wypisuje wszystkie grupy naraz; `przym` daje
   przymiotniki przed i po rzeczowniku, `czas` czasowniki, `dop` dopełniacze, `przysł` przysłówki,
   `rzecz` rzeczowniki do przymiotnika.
2. **Decyduj według logDice, nie według n.** logDice (0–14) mierzy siłę związku niezależnie od
   częstości słów: powyżej 7 silna kolokacja, 5–7 typowa, poniżej 4 luźna. Liczba wystąpień n mówi
   tylko, jak dobrze połączenie jest udokumentowane — „mieć potrzebę” ma n 15 164, ale logDice 6,3.
3. **Przymiotnik przed i po rzeczowniku to dwie różne rzeczy.** Przed („aromatyczna kawa”) opisuje
   doświadczenie i nadaje się do leadu; po („kawa ziarnista”) nazywa kategorię i nadaje się na filtr
   sklepu i frazę SEO.
4. **Brak połączenia albo niski logDice przy wyrazie z tekstu oznacza kalkę** — chyba że to świadoma,
   świeża fraza. „Adresować potrzeby” nie występuje wśród czasowników przy „potrzeba”, a „zaspokoić”
   ma logDice 8,1.
5. **Zdania z konkordancji są materiałem badawczym.** Nie przenoś ich do tekstu klienta; czytaj je dla
   szyku, metafor i słów oceny.

## Przepisy

Przymiotniki do opisu produktu (przed rzeczownikiem — doświadczenie, po — kategorie):

```bash przepis
kolokacje kawy -w przym --limit 5
# oczekiwane: aromatyczny (8.1; 1315)
# oczekiwane: ziarnisty (8.4; 1429)
```

Czasowniki do wezwania do działania — „Sprawdź ofertę” i „Skorzystaj z oferty” są naturalne:

```bash przepis
kolokacje oferta -w czas --limit 5
# oczekiwane: sprawdzić (8.2; 9715)
# oczekiwane: skorzystać (7.3; 4467)
```

Kontrola kalki „adresować potrzeby” — połączenia nie ma, a polszczyzna mówi „zaspokoić potrzeby”:

```bash przepis
kolokacje potrzeba -w czas --limit 15 > czasowniki.txt
if grep -q 'adresować' czasowniki.txt; then echo "jest w korpusie"; else echo "brak: kalka"; fi
head -2 czasowniki.txt
# oczekiwane: brak: kalka
# oczekiwane: zaspokoić (8.1; 4278)
```

Rzeczowniki do przymiotnika i frazy z Wikisłownika w jednym wyniku:

```bash przepis
kolokacje bezpłatny -w rzecz --limit 4
# oczekiwane: konsultacja (8.4; 2150)
# oczekiwane: Wikisłownik — kolokacje
```

Konkordancja: prawdziwe zdania z wyrażeniem (wyrażenie regularne, bez wielkości liter):

```bash przepis
kolokacje "świeżo palon" --konkordancja 3
# oczekiwane: [świeżo palon]
```

Wynik maszynowy do skryptu — klucze grup to `wzorzec|pozycja`:

```bash przepis
kolokacje kawa -w przym --limit 2 --json > kawa.json
python3 -c "import json; d=json.load(open('kawa.json')); print(sorted(d['korpus'])); print(d['korpus']['przym+rzecz|w2'][0]['wyraz'])"
# oczekiwane: przym+rzecz|w2
# oczekiwane: poranny
```

Słowo spoza bazy kończy się kodem 1 — w skrypcie obsłuż to jawnie:

```bash przepis
if kolokacje qwertyuiop 2> blad.txt; then echo "kod 0"; else echo "kod $?"; fi
cat blad.txt
# oczekiwane: kod 1
# oczekiwane: brak kolokacji
```

Własne zestawienie z bazy (tylko odczyt) — przymiotniki smaku z co najmniej 200 wystąpieniami:

```bash przepis
sqlite3 -readonly /danaco-nexus/danaco-programs/tresci/warsztat-copy/dane/kolokacje.sqlite \
  "SELECT w1, n, logdice FROM kolokacja WHERE w2='smak' AND wzorzec='przym+rzecz' AND n>=200 ORDER BY logdice DESC LIMIT 4"
# oczekiwane: słodki|2192|8.24
```

## Opcje

| Opcja | Działanie |
|---|---|
| `-w, --wzorzec` | `przym`, `czas`, `dop`, `przysł`, `rzecz` albo `wszystkie` (domyślnie) |
| `--limit N` | liczba wyników na grupę |
| `--min-n N`, `--min-logdice X` | odcina połączenia rzadkie albo słabe |
| `--sort logdice\|n` | kolejność według siły związku (domyślnie) albo liczby wystąpień |
| `--frazeologia` | tylko Wikisłownik: kolokacje i związki frazeologiczne |
| `--konkordancja N` | N zdań z próbki korpusu zawierających wyrażenie regularne |
| `--z-zaimkami` | nie pomija „nasz”, „swój”, „każdy”, „ten” |
| `--json` | wynik maszynowy |

## Pułapki

- Forma wspólna dwóch lematów miesza znaczenia: `kolokacje rabaty -w przym` daje obok „atrakcyjne
  rabaty” także „rabaty kwiatowe” i „bylinowe” (rabata w ogrodzie). Podaj formę podstawową
  jednoznacznego słowa albo odrzuć grupę niepasującą do tematu.
- `--sort n` wyciąga na górę słowa po prostu częste („zielona kawa” przed „poranną”); do wyboru słowa
  zostaw domyślne sortowanie po logDice.
- Konkordancja przeszukuje próbkę około 350 tys. akapitów, nie cały korpus: brak zdań dla długiej frazy
  nie znaczy, że połączenie nie istnieje — skróć wzorzec (`"świeżo palon"` zamiast pełnej frazy).
- Zdania z konkordancji pochodzą z internetu — bywają z emoji, reklamami i błędami. Do pisania bierz
  z nich szyk i metafory, nie poprawność.
- Słowo nieznane kończy się kodem 1 (komunikat na stderr), więc w `set -e` przerwie skrypt.

## Weryfikacja wyniku

Wybrane połączenie ma logDice powyżej 5 (najlepiej powyżej 7) i sensowne n; sprawdzono oba kierunki
(rzeczownik z przymiotnikiem i z czasownikiem); kalki z tekstu klienta zastąpiono połączeniami z listy;
mocne słowa („najlepszy”, „bezpłatny”) przeszły `copy-claimy`; gotowy tekst przeszedł `copy-sprawdz`
albo `languagetool`.

## Pliki paczki

- `references/dane-logdice-i-baza.md` — czytaj, gdy trzeba wyjaśnić klientowi pochodzenie i wiarygodność
  kolokacji, zbudować własne zapytanie SQL do bazy (tabele, wzorce, kolumny)
  albo zdiagnozować komunikat o braku danych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `kolokacje` · danaco-id-0408 · plik `SKILL.md`
