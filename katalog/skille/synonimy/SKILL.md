---
name: synonimy
description: "Podaje polskie synonimy i wyrazy bliskie z trzech słowników naraz (Słowosieć 4.2 z definicjami znaczeń, Wikisłownik, tezaurus OpenOffice), odmienione do formy słowa z tekstu (szybkiej → błyskawicznej), z częstością Zipfa, rejestrem (pot., książk., posp.) i ładunkiem emocji; daje też wyrazy węższe (konkret zamiast ogólnika), szersze i antonimy. Używaj zawsze, gdy zlecenie brzmi: znajdź synonim, słowo się powtarza, zamień ogólnik typu oferta lub rozwiązanie na konkret, mocniejszy przymiotnik, słowo w innym rejestrze, antonim do hasła kontrastowego, także gdy użytkownik nie wymienia programu."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0455
  program: synonimy
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "1.0 (warsztat-copy 2026-10-01)"
---

# synonimy — zamiennik, konkret i siła słowa

`synonimy` grupuje wynik według znaczeń Słowosieci (z definicją i przykładem), pod spodem dokłada
synonimy z Wikisłownika i tezaurusa OpenOffice, a przy każdym wyrazie podaje rejestr, emocję
(plWordNet-emo, od −1 do +1) i znacznik `[rzadkie]` dla słów poniżej Zipf 3. Gdy podasz słowo
odmienione, zamienniki wracają w tej samej formie z lematem w nawiasie: `błyskawicznej (błyskawiczny)`.

## Kiedy synonimy, a kiedy inny program

- **synonimy** — zamiana słowa w zdaniu: znaczenie, siła, częstość, rejestr, forma.
- **tezaurus** — sam słownik mythes bez odmiany, częstości i znaczeń (szybki podgląd).
- **kolokacje** — czy wybrany zamiennik łączy się z resztą zdania (kalka czy naturalne połączenie).
- **odmiana** — zamiennik wielowyrazowy albo bez formy w nawiasie trzeba odmienić osobno.
- **copy-styl** — znajduje powtórzenia i frazesy w całym tekście; stąd przychodzisz tu po zamiennik.
- **czytelnosc** — wskazuje słowa trudne i rzadkie, które warto zamienić na częstsze.

## Zasady pracy

1. **Wybieraj znaczenie, nie słowo.** Czytaj definicję przy grupie: „żywej” z tezaurusa pasuje do
   „szybkiej” tylko w innym znaczeniu. Pierwszy wyraz z listy rzadko jest najlepszy.
2. **Kolejność kryteriów:** znaczenie → siła i emocja → częstość (w B2C Zipf co najmniej 3,5,
   `--min-zipf 3.5`) → rejestr zgodny z tonem marki → połączenie (`kolokacje`).
3. **Konkret zamiast ogólnika:** `--wezsze` rozpisuje „ofertę” na menu, kartę, okazję; liczby i nazwy
   dopisz z briefu.
4. **Rzeczownik niepoliczalny podawaj w formie podstawowej.** „pieniądze” daje zamienniki w liczbie
   mnogiej, bo program dopasowuje formę.
5. **Mocne słowa to claimy.** „Idealny”, „najlepszy”, „perfekcyjny” sprawdź w `copy-claimy`, zanim
   trafią do reklamy.

## Przepisy

Zamiennik powtórzonego słowa w formie z tekstu:

```bash przepis
synonimy szybkiej --limit 8
# oczekiwane: Forma wzorcowa: „szybkiej”
# oczekiwane: błyskawicznej (błyskawiczny)
# oczekiwane: sprawnej (sprawny) [+0.68]
```

Ogólnik na konkret — wyrazy węższe:

```bash przepis
synonimy oferta --wezsze --limit 8
# oczekiwane: węższe: program, działanie, okazja, karta, menu
```

Rejestr: potoczne i pospolite synonimy, potem lista bez nich:

```bash przepis
synonimy pieniądz --limit 10
synonimy kupić --bez-rejestru "pot.,posp."
# oczekiwane: hajs [posp.]
# oczekiwane: synonimy: sprawić, nabyć, zakupić
```

Jedna część mowy i dwa znaczenia słowa „tani” (w reklamie bywa odbierane jako „kiepski”):

```bash przepis
synonimy tani --pos przym --min-zipf 3
# oczekiwane: taki, który ma niewielką wartość
# oczekiwane: antonimy: drogi [+0.75]
```

Lemat z wymuszoną formą wzorcową i antonim do hasła kontrastowego:

```bash przepis
synonimy szybki --forma szybkiej --limit 3
synonimy hałaśliwy --limit 4
# oczekiwane: błyskawicznej (błyskawiczny)
# oczekiwane: antonimy: cichy [+0.25]
```

Wynik maszynowy — znaczenia i inne źródła w osobnych kluczach:

```bash przepis
synonimy szybki --json > s.json
python3 -c "import json; d=json.load(open('s.json')); print(sorted(d)); print(d['znaczenia'][1]['definicja'])"
# oczekiwane: 'inne_zrodla'
# oczekiwane: taki, który trwa krótko
```

Słowo nieznane kończy się kodem 1:

```bash przepis
if synonimy qwertyuiop 2> blad.txt; then echo "kod 0"; else echo "kod $?"; fi
cat blad.txt
# oczekiwane: kod 1
# oczekiwane: brak synonimów dla „qwertyuiop”
```

## Opcje

| Opcja | Działanie |
|---|---|
| `SŁOWO` | dowolna forma; forma odmieniona staje się wzorcem dla wyniku |
| `--forma F` | wymusza formę wzorcową, gdy podajesz lemat |
| `--pos rzecz\|czas\|przym\|przysł` | tylko jedna część mowy |
| `--min-zipf N` | odrzuca wyrazy rzadsze niż N (domyślnie 2,0) |
| `--bez-rejestru LISTA` | pomija kwalifikatory, np. `"książk.,specj.,daw."` |
| `--wezsze`, `--szersze` | hiponimy (konkret) albo hiperonimy |
| `--limit N` | długość list w każdej grupie |
| `--json` | klucze `wejscie`, `lematy`, `forma_wzorcowa`, `znaczenia`, `inne_zrodla` |

## Pułapki

- Fraza wielowyrazowa trafia najpierw na hasło słownikowe: `synonimy "bardzo dobry"` pokazuje
  znaczenie „ocena szkolna, piątka” i synonimy „5, bdb.”; mocne przymiotniki („świetny”, „doskonały”)
  są dopiero w wierszu tezaurusa.
- Nazwa własna nie daje błędu, tylko inne hasło: „Warszawa” zwraca samochód FSO i „stolicę” — marek
  i nazw nie zamieniaj tym programem.
- `--limit` skraca listy w grupach, ale nie liczbę znaczeń — przy słowach wieloznacznych wynik i tak
  bywa długi; zawęź `--pos`.
- Wyraz z tezaurusa bez formy w nawiasie („nie cierpiący zwłoki”) nie został odmieniony — odmień go
  programem `odmiana` albo przebuduj zdanie.
- Słowo nieznane kończy się kodem 1; w pętli po liście słów obsłuż to jawnie.

## Weryfikacja wyniku

Zamiennik pasuje do znaczenia w zdaniu (definicja), ma tę samą formę gramatyczną, Zipf odpowiedni dla
odbiorcy, rejestr zgodny z tonem, naturalne połączenie (`kolokacje`), a mocne słowa przeszły
`copy-claimy`. Po zamianach uruchom ponownie `copy-styl` i porównaj liczbę powtórzeń.

## Pliki paczki

- `references/zrodla-i-dane.md` — czytaj, gdy trzeba ustalić pochodzenie synonimu, objaśnić
  skalę Zipfa i kwalifikatory rejestru albo
  zdiagnozować brak danych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `synonimy` · danaco-id-0455 · plik `SKILL.md`
