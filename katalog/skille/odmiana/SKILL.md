---
name: odmiana
description: "Odmienia polskie frazy przez siedem przypadków i obie liczby (Morfeusz 2, słownik SGJP): zgoda przymiotnika z rzeczownikiem, właściwy homonim (ekspresu, nie ekspresa), liczebniki (2 nowe produkty, 5 nowych produktów), wołacz (Panie Tomaszu, Pani Anno), nazwy marek zostawione bez zmian; jedna fraza, tabela albo cała lista z pliku, także w JSON. Używaj zawsze, gdy trzeba wstawić nazwę produktu, kategorii, firmy lub osoby w inny przypadek w szablonie, dobrać formę do liczby sztuk w koszyku, napisać zwrot w wołaczu w mailingu albo odmienić listę fraz, także gdy użytkownik nie wymienia programu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0424
  program: odmiana
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# odmiana — nazwy, liczebniki i wołacz w poprawnej polszczyźnie

`odmiana` rozbiera frazę nominalną Morfeuszem 2, znajduje rzeczownik główny, uzgadnia z nim
przymiotniki i zostawia bez zmian dopełnienia („do kawy”) oraz nazwy, których słownik nie zna
(marki, nazwiska po nazwie pospolitej). Zapytanie trwa ułamek sekundy, tekst nie opuszcza serwera.

## Kiedy odmiana, a kiedy inny program

- **odmiana** — gotowe formy fraz do szablonu, koszyka, mailingu, okruszków kategorii.
- **python-copy** — te same funkcje (`odmien_fraze`, `z_liczebnikiem`) wewnątrz własnego skryptu, gdy
  liczba albo nazwa jest zmienną.
- **synonimy** — zamiennik słowa w formie z tekstu; **kolokacje** — czy połączenie wyrazów jest naturalne.
- **python-tekst-pl** — analiza morfologiczna i lematy całego tekstu, nie odmiana fraz.
- **languagetool** — błędy odmiany w gotowym tekście (kontrola po fakcie).

## Zasady pracy

1. **Podawaj frazę w mianowniku liczby pojedynczej.** Program odmienia od formy wyjściowej; fraza
   w liczbie mnogiej („kurtki puchowe”) daje formy liczby mnogiej.
2. **Stawiaj rzeczownik pospolity przed marką.** „Aroma 3000” zostaje bez zmian (z uwagą „nie
   znaleziono rzeczownika”), a „ekspres Aroma 3000” odmienia się poprawnie: „ekspresem Aroma 3000”.
3. **Ułamek podawaj z kropką.** `--liczba 2.5` daje „2.5 litra”; przecinek w `--liczba 2,5` jest
   separatorem listy i daje dwie pozycje: „2 litry” i „5 litrów”. W tekście zamień kropkę na przecinek.
4. **Orzeczenie też zależy od liczebnika** („Została 1 sztuka”, „Zostały 3 sztuki”, „Zostało 5 sztuk”),
   a program odmienia tylko frazę — formę czasownika wybierz skryptem `forma-liczebnika.py`.
5. **Sprawdzaj uwagi pod wynikiem.** Słowo nieznane słownikowi zostaje bez zmian, a program kończy się
   kodem 0 — jedynym sygnałem jest wiersz `uwaga:`.

## Przepisy

Tabela siedmiu przypadków; homonim „ekspres” odmienia się jak urządzenie, dopełnienie zostaje:

```bash przepis
odmiana "ekspres do kawy"
# oczekiwane: D.  ekspresu do kawy
# oczekiwane: N.  ekspresem do kawy
```

Jedna forma do szablonu i marka po rzeczowniku pospolitym:

```bash przepis
odmiana "nowa kolekcja jesienna" -p dop
odmiana "ekspres Aroma 3000" -p narz
# oczekiwane: nowej kolekcji jesiennej
# oczekiwane: ekspresem Aroma 3000
# oczekiwane: bez odmiany (nieznane słownikowi — marka/nazwa obca): Aroma
```

Liczebniki w koszyku — sprawdzaj zawsze 1, 2, 5, 12, 22, 25:

```bash przepis
odmiana "nowy produkt" --liczby 1,2,5,12,22,25
# oczekiwane: 2 nowe produkty
# oczekiwane: 12 nowych produktów
# oczekiwane: 22 nowe produkty
```

Ułamek z kropką i ten sam zapis z przecinkiem (pułapka: dwie pozycje zamiast jednej):

```bash przepis
odmiana "litr" --liczba 2.5
odmiana "litr" --liczba 2,5
# oczekiwane: 2.5 litra
# oczekiwane: 5 litrów
```

Wołacz w korespondencji; tytuł i nazwisko kobiety zostają nieodmienione:

```bash przepis
odmiana "Pan Tomasz" -p wol
odmiana "Pani Katarzyna" -p wol
odmiana "Pani profesor Nowak" -p dop
# oczekiwane: Panie Tomaszu
# oczekiwane: Pani Katarzyno
# oczekiwane: Pani profesor Nowak
```

Lista kategorii z pliku, wynik w JSON do generatora opisów:

```bash przepis
printf '%s\n' 'buty trekkingowe' 'kurtka puchowa' 'plecak turystyczny' > kategorie.txt
odmiana --plik kategorie.txt -p ms
odmiana --plik kategorie.txt -p ms --json > kategorie.json
python3 -c "import json; print([r['loc'] for r in json.load(open('kategorie.json'))])"
# oczekiwane: kurtce puchowej
# oczekiwane: 'plecaku turystycznym'
```

Orzeczenie zgodne z liczbą sztuk (skrypt paczki; ułamek wymaga jawnej formy):

```bash przepis
for n in 1 2 5 12 22 25 101; do python3 "$SKILL_DIR/scripts/forma-liczebnika.py" "$n" Została Zostały Zostało; done | tr '\n' ' '; echo
python3 "$SKILL_DIR/scripts/forma-liczebnika.py" 2,5 Został Zostały Zostało --ulamek Zostało
# oczekiwane: Została Zostały Zostało Zostało Zostały Zostało Zostało
# oczekiwane: Zostało
```

Nieznany przypadek kończy się kodem 1:

```bash przepis
if odmiana "ekspres do kawy" -p xyz 2> blad.txt; then echo "kod 0"; else echo "kod $?"; fi
cat blad.txt
# oczekiwane: kod 1
# oczekiwane: nieznany przypadek: xyz
```

## Opcje

| Opcja | Działanie |
|---|---|
| `"FRAZA"` | tabela 7 przypadków, liczba pojedyncza i mnoga |
| `-p, --przypadek` | jedna forma: `mian/m`, `dop/d`, `cel/c`, `bier/b`, `narz/n`, `miejsc/ms`, `wol/w` albo `nom gen dat acc inst loc voc` |
| `--lp`, `--lm` | tylko liczba pojedyncza albo mnoga |
| `--liczba N` | fraza z liczebnikiem (ułamek z kropką) |
| `--liczby 1,2,5` | szereg liczebników do szablonu |
| `--plik PLIK` | wiele fraz, jedna w wierszu (z `-p` i `--json`) |
| `--json` | wynik maszynowy z polem `uwagi` |

## Dobór przypadka w szablonie

| Miejsce w zdaniu | Przypadek | Przykład |
|---|---|---|
| bez…, do…, dla…, brak… | dopełniacz `-p dop` | bez darmowej dostawy |
| dzięki…, przyglądając się… | celownik `-p cel` | dzięki nowej kolekcji |
| zamów…, wybierz…, kup… | biernik `-p bier` | zamów świeżo paloną kawę |
| z…, za pomocą… | narzędnik `-p narz` | z ekspresem do kawy |
| o…, w…, przy… | miejscownik `-p ms` | w kurtce puchowej |
| zwrot do osoby | wołacz `-p wol` | Szanowna Pani Anno |

## Pułapki

- Rzeczownik męskoosobowy przy liczebniku dostaje dopełniacz: `--liczby 2` daje „2 zadowolonych
  klientów”. Forma „dwaj zadowoleni klienci” też jest poprawna, ale program jej nie poda.
- Homonim bez określenia może wybrać nie to znaczenie; dodaj określenie („zamek błyskawiczny” →
  „zamku błyskawicznego”).
- Wołacz nazwiska („Panie Nowaku”) brzmi sztywno; w mailingu używaj imienia albo „Szanowny Panie”.
- Pusty plik `--plik` daje pusty wynik z kodem 0 — sprawdzaj liczbę wierszy wyniku względem wejścia.

## Weryfikacja wyniku

Wygeneruj próbne zdania dla produktów różnych rodzajów gramatycznych i liczb 1, 2, 4, 5, 12, 14, 22, 25,
101; przeczytaj je jak klient; sprawdź zgodę przymiotnika, rzeczownika i orzeczenia w całym zdaniu,
nazwy marek i wołacze; wiersze `uwaga:` przejrzyj ręcznie.

## Pliki paczki

- `scripts/forma-liczebnika.py` — wybiera formę czasownika lub rzeczownika zgodną z liczbą (1 / 2–4 /
  5 i więcej, ułamek przez `--ulamek`); użyj w komunikatach o dostępności i w koszyku.
- `references/liczebniki-wolacz-marki.md` — czytaj przy budowie szablonu: reguły liczebników
  i orzeczenia, ułamki, wołacz po tytułach, nazwy marek, homonimy i przypadki w okruszkach.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `odmiana` · danaco-id-0424 · plik `SKILL.md`
