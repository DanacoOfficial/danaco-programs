---
name: fog-pl
description: "fog-pl liczy wskaźnik mglistości FOG-PL tekstu polskiego (długość zdań i odsetek słów czterosylabowych i dłuższych), który pokazuje, czy tekst jest zrozumiały dla odbiorcy, i pozwala porównać wersje tekstu przed i po redakcji. Czyta plik albo standardowe wejście, zwraca wynik tekstowo lub w JSON (poziom, przykłady słów trudnych). Sięgaj po ten skill, gdy zlecenie brzmi: oceń zrozumiałość tekstu strony lub reklamy, sprawdź czy regulamin da się czytać, porównaj wersję przed i po redakcji, uprość tekst urzędowy, ustal czy tekst mieści się w progu dla odbiorcy. Pełną ocenę tekstu marketingowego daje copy-analiza, poprawność językową languagetool."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program fog-pl: skrypt wewnętrzny Danaco (nlp-pl)"
compatibility: "danaco-nexus: uruchamianie po nazwie fog-pl; pozostałe serwery: serwer MCP danaco-dokumenty, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0402
  program: fog-pl
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "nlp-pl"
---

# fog-pl — wskaźnik mglistości tekstu polskiego

## 1. Do czego służy i kiedy go użyć

`fog-pl` oblicza wskaźnik mglistości FOG-PL: z długości zdań i odsetka słów czterosylabowych i dłuższych. Wynik jest
orientacyjnym odpowiednikiem lat nauki potrzebnych do zrozumienia tekstu. Pomaga odpowiedzieć na pytanie „czy odbiorca
zrozumie ten tekst?” oraz porównać wersje tekstu przed i po redakcji.

Użyj `fog-pl`, gdy:

- trzeba ocenić zrozumiałość tekstu strony, reklamy, e-maila lub oferty;
- regulamin albo umowa mają być czytelniejsze, a trzeba pokazać postęp liczbą;
- porównujesz wersje tekstu przed i po redakcji;
- ustalasz, czy tekst mieści się w progu dla swojego odbiorcy (klient, B2B, regulamin);
- upraszczasz tekst urzędowy zgodnie z zasadami prostego języka.

Wejście: plik tekstowy albo standardowe wejście (`-`). Wyjście: wiersz tekstowy albo JSON z opcją `--json`.

## 2. Kiedy innego programu

| Pytanie | Program |
|---|---|
| pełna ocena tekstu marketingowego (FOG, wypełniacze, CTA, SEO) | `copy-analiza` |
| pełniejsza ocena czytelności z poradami poprawy | `czytelnosc` |
| poprawność językowa, gramatyka, interpunkcja | `languagetool` |
| pisownia | `cspell`, `hunspell`, `aspell` |
| styl marki | `vale` |
| zamiennik trudnego słowa | `synonimy` |
| analiza składni i encji | `python-nlp-pl` |

## 3. Instalacja i ścieżki

| Element | Wartość |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/fog-pl` |
| wersja | skrypt wewnętrzny nlp-pl |
| test działania | `echo 'Test zdania.' \| fog-pl - >/dev/null` |
| praca | lokalnie, bez sieci, milisekundy |

Wywołania:

```bash
fog-pl tekst.txt
fog-pl tekst.txt --json
fog-pl - --json < tekst.txt
```

Przykładowy wynik tekstowy: `FOG-PL 34.1 (bardzo trudny); slow 38, zdan 1, slow/zdanie 38.0, trudnych 47.4%`. Wynik JSON zawiera pola
`slowa`, `zdania`, `slow_na_zdanie`, `trudne_slowa_proc`, `fog_pl`, `poziom` i `przyklady_trudnych`.

## 4. Wzór i poziomy

```
FOG-PL = 0,4 × (słowa na zdanie + 100 × odsetek słów 4+ sylabowych)
```

| FOG-PL | Poziom |
|---|---|
| poniżej 10 | prosty |
| od 10 do 12 | średni |
| od 13 do 16 | trudny |
| 17 i więcej | bardzo trudny |

Progi według odbiorcy: strona dla klientów indywidualnych, reklama i e-mail do 9; oferta B2B i artykuł branżowy do 12;
regulamin i umowa do 14. Szczegóły i zasady prostego języka: `references/prosty-jezyk-i-progi.md`.

## 5. Procedura: ocena i poprawa zrozumiałości tekstu

1. Przygotuj tekst w UTF-8, od około 100 słów. Na krótkich próbkach wynik skacze skrajnie.
2. Usuń z tekstu liczby, skróty i nazwy własne, które zawyżają lub zaniżają liczenie sylab (albo oceń wynik z rezerwą).
3. Uruchom `fog-pl tekst.txt --json` i zapisz wynik, w tym `przyklady_trudnych`.
4. Porównaj z progiem odbiorcy: `fog-pl tekst.txt --json | python3 $SKILL_DIR/scripts/ocena-fog.py ocena --odbiorca klient`.
5. Jeśli wynik przekracza próg, skracaj zdania i zamieniaj długie słowa na krótsze, gdy znaczą to samo.
6. Powtórz pomiar po zmianach i porównaj z poprzednim wynikiem.
7. Przeczytaj tekst jako odbiorca: wskaźnik mierzy długość, a nie sens.
8. Zapisz w raporcie wynik przed i po, próg i listę zmian.

## 6. Przepisy

Przepisy uruchamiane używają programu `fog-pl` i skryptu `$SKILL_DIR/scripts/ocena-fog.py`. Liczby w przepisach ze skryptem
wynikają ze wzoru, a przepisy z programem opierają się na właściwościach wyniku.

**Przepis 1. Test działania programu**

```bash przepis
echo 'Test zdania.' | fog-pl - >/dev/null && echo dziala
# oczekiwane: dziala
```

**Przepis 2. Prosty tekst ma niski wskaźnik**

```bash przepis
echo 'Ala ma kota.' | fog-pl -
# oczekiwane: FOG-PL
# oczekiwane: prosty
```

**Przepis 3. Pola wyniku JSON**

```bash przepis
echo 'Ala ma kota.' | fog-pl - --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(sorted(k for k in ('slowa','zdania','fog_pl','poziom') if k in d))"
# oczekiwane: ['fog_pl', 'poziom', 'slowa', 'zdania']
```

**Przepis 4. Tekst urzędowy jest trudniejszy niż jego przeróbka**

```bash przepis
printf '%s\n' 'W związku z koniecznością zapewnienia prawidłowej realizacji zobowiązań umownych przedsiębiorstwo zastrzega sobie możliwość jednostronnego dostosowania harmonogramu świadczenia usług.' > urzedowy.txt
printf '%s\n' 'Chcemy dobrze wykonać umowę. Dlatego możemy zmienić harmonogram usług. Zrobimy to tylko wtedy, gdy wydarzy się coś, na co nie mamy wpływu.' > prosty.txt
urzedowy=$(fog-pl urzedowy.txt --json | python3 -c "import json,sys; print(json.load(sys.stdin)['fog_pl'])")
prosty=$(fog-pl prosty.txt --json | python3 -c "import json,sys; print(json.load(sys.stdin)['fog_pl'])")
python3 -c "import sys; print('urzedowy-trudniejszy' if float(sys.argv[1]) > float(sys.argv[2]) else 'blad')" "$urzedowy" "$prosty"
# oczekiwane: urzedowy-trudniejszy
```

Przeróbka na krótkie zdania w stronie czynnej obniżyła wskaźnik z poziomu „bardzo trudny” do „prosty”.

**Przepis 5. Plik i standardowe wejście dają ten sam wynik**

```bash przepis
printf '%s\n' 'Chcemy dobrze wykonać umowę. Dlatego możemy zmienić harmonogram usług.' > tekst.txt
z_pliku=$(fog-pl tekst.txt --json 2>&1)
ze_stdin=$(fog-pl - --json < tekst.txt 2>&1)
[ "$z_pliku" = "$ze_stdin" ] && echo wynik-ten-sam
# oczekiwane: wynik-ten-sam
```

**Przepis 6. Przeliczenie wzoru: zdanie urzędowe**

```bash przepis
python3 $SKILL_DIR/scripts/ocena-fog.py licz 38 1 18
# oczekiwane: FOG-PL 34.1 (bardzo trudny)
```

38 słów w jednym zdaniu, z czego 18 trudnych (47,4%): 0,4 × (38 + 47,4) ≈ 34,1.

**Przepis 7. Przeliczenie wzoru: krótka próbka**

```bash przepis
python3 $SKILL_DIR/scripts/ocena-fog.py licz 8 2 6
# oczekiwane: FOG-PL 31.6 (bardzo trudny)
```

Dwa zdania, osiem słów i 75% trudnych dają skrajny wynik 31,6. Dlatego oceniaj teksty od około 100 słów.

**Przepis 8. Granice poziomów**

```bash przepis
for slowa in 98 100 120 130 170; do python3 $SKILL_DIR/scripts/ocena-fog.py licz "$slowa" 4 0; done
# oczekiwane: FOG-PL 9.8 (prosty)
# oczekiwane: FOG-PL 10.0 (średni)
# oczekiwane: FOG-PL 12.0 (średni)
# oczekiwane: FOG-PL 13.0 (trudny)
# oczekiwane: FOG-PL 17.0 (bardzo trudny)
```

**Przepis 9. Wynik w progu dla klienta**

```bash przepis
echo '{"fog_pl": 8.5, "poziom": "prosty", "slowa": 120}' | python3 $SKILL_DIR/scripts/ocena-fog.py ocena --odbiorca klient; echo kod=$?
# oczekiwane: fog=8.5 poziom=prosty prog=9 wynik=OK
# oczekiwane: kod=0
```

**Przepis 10. Wynik ponad progiem dla oferty B2B**

```bash przepis
echo '{"fog_pl": 13.0, "poziom": "trudny", "slowa": 150}' | python3 $SKILL_DIR/scripts/ocena-fog.py ocena --odbiorca b2b; echo kod=$?
# oczekiwane: wynik=ZA-TRUDNY
# oczekiwane: kod=1
```

**Przepis 11. Ten sam wynik, różne progi odbiorców**

```bash przepis
for odbiorca in klient b2b regulamin; do
  echo '{"fog_pl": 11.0, "poziom": "średni", "slowa": 200}' | python3 $SKILL_DIR/scripts/ocena-fog.py ocena --odbiorca "$odbiorca"
done
# oczekiwane: prog=9 wynik=ZA-TRUDNY
# oczekiwane: prog=12 wynik=OK
# oczekiwane: prog=14 wynik=OK
```

**Przepis 12. Ostrzeżenie o krótkiej próbce**

```bash przepis
echo '{"fog_pl": 9.0, "poziom": "prosty", "slowa": 40}' | python3 $SKILL_DIR/scripts/ocena-fog.py ocena --odbiorca klient
# oczekiwane: uwaga=probka-krotka slow=40
```

**Przepis 13. Wejście, które nie jest wynikiem fog-pl**

```bash przepis
echo 'to nie jest json' | python3 $SKILL_DIR/scripts/ocena-fog.py ocena --odbiorca klient 2>&1; echo kod=$?
# oczekiwane: wejście nie jest wynikiem fog-pl
# oczekiwane: kod=1
```

Błąd zakończony komunikatem ma kod 1 (wyjście z komunikatem tekstowym), a nie wynik oceny.

**Przepis 14. Liczba zdań musi być dodatnia**

```bash przepis
python3 $SKILL_DIR/scripts/ocena-fog.py licz 10 0 2 2>&1; echo kod=$?
# oczekiwane: liczba słów i zdań musi być dodatnia
# oczekiwane: kod=1
```

**Przepis 15. Próg odbiorcy jest włączny**

```bash przepis
echo '{"fog_pl": 9.0, "poziom": "prosty", "slowa": 150}' | python3 $SKILL_DIR/scripts/ocena-fog.py ocena --odbiorca klient
echo '{"fog_pl": 9.1, "poziom": "prosty", "slowa": 150}' | python3 $SKILL_DIR/scripts/ocena-fog.py ocena --odbiorca klient
# oczekiwane: fog=9.0 poziom=prosty prog=9 wynik=OK
# oczekiwane: fog=9.1 poziom=prosty prog=9 wynik=ZA-TRUDNY
```

**Przepis 16. Przeliczenie ręczne zgadza się z oceną**

```bash przepis
fog=$(python3 $SKILL_DIR/scripts/ocena-fog.py licz 120 6 12 | awk '{ print $2 }')
printf '{"fog_pl": %s, "poziom": "x", "slowa": 120}\n' "$fog" | python3 $SKILL_DIR/scripts/ocena-fog.py ocena --odbiorca b2b
# oczekiwane: fog=12.0
# oczekiwane: wynik=OK
```

120 słów w sześciu zdaniach to 20 słów na zdanie, a 12 trudnych słów to 10%: 0,4 × (20 + 10) = 12,0.

**Przepis 17. Nieznany odbiorca to błąd użycia**

```bash przepis
echo '{"fog_pl": 5.0, "slowa": 150}' | python3 $SKILL_DIR/scripts/ocena-fog.py ocena --odbiorca nieznany 2>&1 | head -n 3; true
# oczekiwane: invalid choice
```

**Przepis 18. Raport dla katalogu tekstów**

```bash przepis
mkdir teksty
printf '%s\n' 'Ala ma kota. Kot ma Alę.' > teksty/a.txt
printf '%s\n' 'Chcemy dobrze wykonać umowę. Dlatego możemy zmienić harmonogram usług.' > teksty/b.txt
for plik in teksty/*.txt; do
  printf '%s ' "$plik"
  fog-pl "$plik" --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['poziom'])"
done
# oczekiwane: teksty/a.txt prosty
# oczekiwane: teksty/b.txt
```

Pętla po plikach pozwala zestawić poziom każdego tekstu strony w jednej tabeli.

**Przepis 19. Liczba słów w JSON zgadza się z tekstem**

```bash przepis
echo 'Ala ma kota.' | fog-pl - --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['slowa'], d['zdania'])"
# oczekiwane: 3 1
```

**Przepis 20. Tabela porównawcza dwóch wersji tekstu**

```bash przepis
printf '%s\n' 'Ala ma kota. Kot ma Alę.' > a.txt
printf '%s\n' 'Chcemy dobrze wykonać umowę. Dlatego możemy zmienić harmonogram usług.' > b.txt
for plik in a.txt b.txt; do
  fog-pl "$plik" --json | python3 -c "import json,sys; d=json.load(sys.stdin); print(sys.argv[1], d['slowa'], d['zdania'], d['poziom'])" "$plik"
done
# oczekiwane: a.txt 6 2 prosty
```

Tabela z liczbą słów, zdań i poziomem pozwala szybko zestawić wersje przed i po redakcji.

## 7. Interpretacja pól wyniku JSON

| Pole | Znaczenie |
|---|---|
| `slowa` | liczba słów w tekście |
| `zdania` | liczba zdań |
| `slow_na_zdanie` | średnia liczba słów w zdaniu |
| `trudne_slowa_proc` | odsetek słów czterosylabowych i dłuższych w procentach |
| `fog_pl` | wskaźnik FOG-PL |
| `poziom` | opis: prosty, średni, trudny albo bardzo trudny |
| `przyklady_trudnych` | próbka słów trudnych, kandydatów do zamiany na krótsze |

Najpierw patrz na `slow_na_zdanie` i `trudne_slowa_proc`: to dwa składniki wzoru. Jeśli zdania są długie, skracaj zdania; jeśli
dużo słów trudnych, zamieniaj je na krótsze. Wynik `fog_pl` tylko podsumowuje oba składniki.

## 7.1. Jak upraszczać, gdy wskaźnik jest za wysoki

1. Dziel długie zdania na krótsze, po jednej myśli (celuj w 10–15 słów).
2. Używaj strony czynnej i podmiotu, który działa.
3. Zamieniaj rzeczowniki odczasownikowe na czasowniki.
4. Zamieniaj długie słowa z `przyklady_trudnych` na krótsze o tym samym znaczeniu (`synonimy --min-zipf 3.5`).
5. Zwracaj się do odbiorcy bezpośrednio i konsekwentnie.
6. Zastępuj ogólniki konkretami.
7. Po każdej serii zmian mierz ponownie, żeby zobaczyć, który zabieg dał największy spadek.

## 7.2. Czego nie robić

- Nie oceniaj tekstu krótszego niż około 100 słów jako całości.
- Nie dąż do wyniku zero kosztem sensu: zbyt krótkie zdania psują spójność tekstu.
- Nie porównuj wyników tekstów o bardzo różnym charakterze (regulamin i hasło reklamowe) bez uwzględnienia progu odbiorcy.
- Nie traktuj wyniku jako gwarancji zrozumiałości: przeczytaj tekst jako odbiorca.
- Nie zostawiaj w mierzonym tekście liczb, skrótów i nazw własnych bez uwzględnienia ich wpływu na liczenie sylab.
- Nie wysyłaj tekstu klienta poza serwer: `fog-pl` działa lokalnie.

## 7.3. Redakcja według rodzaju tekstu

### Strona dla klientów indywidualnych

Próg: do 9. Strona jest czytana szybko i na ekranie, więc zdania powinny być krótkie, a słowa codzienne.

- Sprawdzaj każdą stronę osobno: wskaźnik dla całego serwisu uśrednia strony proste i trudne.
- Teksty z regulaminów linkowanych ze strony oceniaj osobno, z progiem dla regulaminu.
- Nagłówki i przyciski nie nadają się do pomiaru (za krótkie); mierz akapity treści.
- Przy wyniku powyżej progu zacznij od najdłuższych zdań, a potem od słów z listy `przyklady_trudnych`.

### Reklama i hasła

Próg: do 9 dla tekstu ciągłego. Pojedyncze hasło jest za krótkie na wskaźnik: oceniaj je czytaniem na głos i sprawdzeniem
słów w `synonimy` (częstość Zipfa).

- Reklamę długą (landing, ulotka) mierz od około 100 słów.
- Wersje A i B tej samej reklamy porównuj tym samym narzędziem i w tych samych warunkach (bez liczb i nazw własnych).
- Nie dąż do najniższego wyniku kosztem konkretu: zbyt ogólne zdania obniżają wskaźnik, ale nie sprzedają.

### E-mail do klientów

Próg: do 9. E-mail czytany jest w biegu, więc jedno zdanie powinno nieść jedną myśl.

- Pierwsze zdanie ma zawierać powód wiadomości, a wezwanie do działania stoi w osobnym, krótkim zdaniu.
- Zwracaj się do odbiorcy konsekwentnie („Ty” albo „Państwo”); formy grzecznościowe (wołacz) dobiera `odmiana`.

### Oferta B2B i artykuł branżowy

Próg: do 12. Odbiorca zna terminologię, więc dłuższe słowa branżowe są dopuszczalne, ale zdania nadal powinny być krótkie.

- Terminy branżowe zostaw, jeśli odbiorca ich używa; skracaj zdania, nie słownictwo.
- Wyjaśnij skrót przy pierwszym użyciu.
- Zamiast wyliczeń w jednym zdaniu użyj listy punktowanej, co obniża średnią długość zdania.

### Regulamin i umowa

Próg: dąż do 14. Prawnik i tak napisze trudniej, ale każdy punkt mniej to realnie łatwiejszy tekst.

- Mierz według sekcji, nie cały dokument: sekcja o odpowiedzialności bywa trudniejsza niż sekcja o dostawie.
- Zamieniaj konstrukcje biernie bezosobowe („zastrzega się możliwość”) na podmiot, który działa („możemy zmienić”).
- Rozdzielaj warunki na punkty zamiast jednego zdania wielokrotnie złożonego.
- Treści prawnie wiążące konsultuj z prawnikiem: uproszczenie nie może zmienić znaczenia zapisu.

### Porównanie wersji przed i po

1. Zachowaj oryginał; porównuj wersje tym samym programem i w tych samych warunkach.
2. Wyniki zapisuj w tabeli: wersja, liczba słów, słów na zdanie, odsetek trudnych, FOG-PL, poziom.
3. Poprawę liczbową zestawiaj z oceną człowieka: tekst ma być łatwiejszy, a nie tylko krótszy.
4. Dla każdej zmiany odnotuj zabieg (skrócenie zdania, zmiana strony, zamiana słowa), żeby wiadomo było, co zadziałało.

### Kolejność kroków redakcji

1. Treść i zrozumiałość (`fog-pl`): upraszczaj, zanim poprawiasz szczegóły.
2. Pisownia (`cspell`) i gramatyka (`languagetool`).
3. Typografia (`typograf` i skrypt półpauz oraz twardych spacji): ostatnia, bo każda redakcja treści po niej wymaga powtórki.
4. Kontrola końcowa: `cspell` z kodem 0, typografia bez uwag, FOG-PL w progu dla odbiorcy.

### Raport z oceny

Zapisz: rodzaj tekstu i odbiorcę, próg, wynik przed i po (`fog_pl`, `poziom`, `slowa`), zabiegi, które obniżyły wskaźnik,
zastrzeżenia (krótka próbka, liczby, nazwy własne) oraz decyzję, czy tekst mieści się w progu. Dołącz listę słów z
`przyklady_trudnych`, które zostawiono świadomie (terminy branżowe).

## 8. Scenariusze zleceń

| Zlecenie | Działanie |
|---|---|
| „czy tekst jest zrozumiały” | `fog-pl tekst.txt` i porównanie z progiem odbiorcy |
| „porównaj przed i po redakcji” | `fog-pl` na obu wersjach, różnica `fog_pl` |
| „czy regulamin się mieści” | `fog-pl regulamin.txt --json \| python3 scripts/ocena-fog.py ocena --odbiorca regulamin` |
| „które słowa są trudne” | pole `przyklady_trudnych` w JSON |
| „sprawdź wiele plików” | pętla po plikach z `--json` i zebranie `fog_pl` |
| „czy wynik ma sens dla krótkiej próbki” | nie: potrzeba około 100 słów |
| „ręczne sprawdzenie wzoru” | `python3 scripts/ocena-fog.py licz SŁOWA ZDANIA TRUDNE` |

## 8. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wynik skrajny (31,6 dla dwóch zdań) | krótka próbka | oceniaj od około 100 słów |
| zawyżony wskaźnik przy liczbach i skrótach | automatyczne liczenie sylab | usuń liczby, skróty i nazwy własne przed pomiarem |
| niski wskaźnik, a tekst niezrozumiały | metryka mierzy tylko długości | przeczytaj tekst jako odbiorca |
| brak wyniku dla pliku | zły plik lub kodowanie | UTF-8; plik istnieje |
| różne wyniki dla tego samego tekstu | zmieniony podział na zdania (kropki w skrótach) | ujednolić zapis skrótów |
| ocena sztywna dla krótkich ogłoszeń | próg dla odbiorcy zbyt niski | dopasuj próg do odbiorcy |

## 9. Weryfikacja wyniku

1. Tekst ma co najmniej około 100 słów.
2. Liczby, skróty i nazwy własne wzięto pod uwagę przy interpretacji.
3. Wynik porównany z progiem dla odbiorcy (klient do 9, B2B do 12, regulamin do 14).
4. Po redakcji pomiar powtórzony, a poprawa udokumentowana (przed i po).
5. Tekst przeczytany jako odbiorca: sens i spójność logiczna zachowane.
6. Pełniejszą ocenę wykonano `copy-analiza`, jeśli to tekst marketingowy.
7. Poprawność językowa sprawdzona `languagetool`, pisownia `cspell`.

## 10. Pytania, które padają najczęściej

**Dlaczego dwa zdania dają tak wysoki wynik?**
Na krótkich próbkach wskaźnik skacze skrajnie. W jednym z przykładów osiem słów i 75% trudnych dało 31,6.

**Jaki wynik jest dobry?**
Dla klientów indywidualnych poniżej 9, dla B2B poniżej 12, dla regulaminu możliwie poniżej 14.

**Czy wskaźnik mierzy sens?**
Nie. Mierzy długość zdań i słów. Tekst z żargonem i krótkimi zdaniami dostanie dobry wynik mimo niezrozumiałości.

**Jak obniżyć wynik?**
Skracaj zdania, używaj strony czynnej, czasowników zamiast rzeczowników odczasownikowych i konkretów zamiast ogólników.

**Czy tekst klienta wychodzi z serwera?**
Nie. Program działa lokalnie, bez sieci.

## 11. Łączenie z innymi programami

- `copy-analiza`: pełna ocena tekstu marketingowego z FOG, wypełniaczami, CTA i SEO.
- `czytelnosc`: pełniejsza ocena czytelności z poradami poprawy.
- `languagetool`: poprawność językowa po uproszczeniu.
- `cspell`: pisownia po redakcji.
- `synonimy`: krótsze zamienniki trudnych słów.
- `typograf`: typografia jako ostatni krok.

## 12. Licencja programu

`fog-pl` jest skryptem wewnętrznym Danaco bez osobnej licencji otwartoźródłowej. Wskaźnik FOG opiera się na publicznie znanej
formule mglistości. Wyniki są zwykłymi liczbami bez ograniczeń licencyjnych.

## 13. Pliki paczki

- `references/prosty-jezyk-i-progi.md` — sięgnij przy interpretacji wyniku, ustalaniu progu dla odbiorcy, upraszczaniu tekstu i wyjaśnianiu ograniczeń wskaźnika.
- `scripts/ocena-fog.py` — porównuje wynik z progiem odbiorcy i przelicza wzór z liczb; użyj po `fog-pl --json`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `fog-pl` · danaco-id-0402 · plik `SKILL.md`
