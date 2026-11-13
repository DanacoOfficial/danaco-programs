---
skill: afl-fuzz
danaco-id: danaco-id-1000
program: afl-fuzz
plik: references/corpus-and-dictionaries.md
temat: "Ziarna, słowniki, minimalizacja korpusu i przypadków, afl-addseeds i praca na wielu rdzeniach"
---
# Korpus i słowniki

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy fuzzing nie rusza z miejsca, korpus rośnie bez przyrostu pokrycia albo trzeba
rozłożyć pracę na kilka rdzeni.

## Ziarna

- Używaj 1 do 5 małych, poprawnych plików różnych podtypów formatu (każdy poniżej 1 KB, jeśli format pozwala).
- Ziarno blisko błędu przyspiesza znalezienie: seed `FUA` dla warunku `FUZ` daje awarię w sekundach dzięki etapowi
  deterministycznemu, a ziarno `AAA` wymaga losowych mutacji i bywa nieskuteczne w 40 s.
- Brak ziarna: `echo 0 > ziarna/zero` — AFL++ potrzebuje przynajmniej jednego pliku.
- `afl-addseeds -o wyniki ziarna/` dodaje ziarna do trwającej sesji.

## Słownik

Plik tekstowy z wpisami `nazwa="wartość"`, w tym bajty `\xNN`:

```
sygnatura="\x89PNG"
tag_otwierajacy="<html"
klucz="Content-Length:"
```

`afl-fuzz -x slownik.dict` (do 4 słowników). Dobry słownik zawiera słowa kluczowe formatu, nagłówki i
magiczne liczby; w repozytorium AFL++ są gotowe słowniki dla popularnych formatów (`dictionaries/`).

## Minimalizacja

| Narzędzie | Zadanie | Przykład |
|---|---|---|
| `afl-cmin` | zostawia ziarna o unikalnym pokryciu | `afl-cmin -i korpus -o mniejszy -- ./cel` |
| `afl-tmin` | skraca jeden przypadek zachowując zachowanie | `afl-tmin -t 2000 -i awaria -o maly -- ./cel` |
| `afl-showmap` | pokazuje pokrycie przypadku | `afl-showmap -o mapa.txt -- ./cel < przypadek` |

`afl-tmin` i `afl-fuzz` oceniają awarię z limitem czasu; przy domyślnym 1000 ms awarie z zrzutem przez `apport`
bywają widziane jako zawieszenia, więc podawaj `-t 2000`. `afl-cmin` uruchamiają programy bez limitu `-t`;
dla celów czytających plik użyj `@@`.

## Wiele rdzeni

Jeden proces główny i pomocnicze z tym samym katalogiem wyników:

```bash
afl-fuzz -i ziarna -o wyniki -M glowny -- ./cel &
afl-fuzz -i ziarna -o wyniki -S pomocniczy1 -- ./cel &
afl-whatsup wyniki
```

Serwer jest współdzielony: zacznij od jednego procesu, a kolejne dodawaj tylko przy wyraźnej potrzebie
(najwyżej 4 naraz). Zatrzymuj procesy po numerach, które uruchomiłeś.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `afl-fuzz` · danaco-id-1000 · plik `references/corpus-and-dictionaries.md`
