---
skill: slugify
danaco-id: danaco-id-1106
program: slugify
plik: references/opcje-i-zachowanie-slugify.md
temat: "Opcje slugify: limit długości, granica słowa, stopwords, separator; zachowanie wobec polskich znaków, symboli i emoji; kolizje"
---

# Opcje i zachowanie `slugify`

## Kiedy czytać ten plik

Czytaj go, gdy budujesz adres URL lub nazwę pliku z tytułu, gdy slug jest zbyt długi albo ucięty w połowie
słowa, gdy lista `--stopwords` zjada tekst, gdy różne tytuły dają ten sam slug albo gdy trzeba dobrać separator.

## Co robi `slugify`

`slugify` (python-slugify 9.1) zamienia tekst na slug: małe litery ASCII bez polskich znaków, słowa połączone
łącznikiem. Przykład: `Zażółć gęślą jaźń` daje `zazolc-gesla-jazn`. Polecenie pochodzi ze środowiska
`dzwiek/glos`, gdzie biblioteka jest zależnością pośrednią; nie ma własnej nakładki w `bin/` i może zniknąć
przy przebudowie tamtego środowiska.

## Składnia

```bash
slugify [opcje] 'TEKST'
slugify --max-length 60 --word-boundary 'Cennik usług 2026 – Kraków i okolice'
```

## Opcje

| Opcja | Znaczenie |
|---|---|
| `--max-length N` | maksymalna długość sluga |
| `--word-boundary` | przycinanie na granicy słowa, nie w jego środku |
| `--stopwords SŁOWA...` | słowa pomijane w slugu |
| `--separator ZNAK` | własny separator zamiast łącznika |
| `--help` | pomoc programu |

Domyślnie `slugify` nie przycina. Dla adresów podawaj `--max-length 60 --word-boundary`, żeby nie ucinać słów.

## Lista --stopwords wymaga separatora `--`

Opcja `--stopwords` przyjmuje wiele słów, więc bez znaku `--` przed tekstem zjada również tekst, a wynik jest
pusty:

```bash
slugify --max-length 40 --word-boundary --stopwords i w z na -- 'Cennik usług 2026 – Kraków i okolice'
```

Wynik: `cennik-uslug-2026-krakow-okolice` (spójnik „i” pominięty).

## Zachowanie wobec znaków

| Wejście | Wynik |
|---|---|
| `Zażółć gęślą jaźń` | `zazolc-gesla-jazn` |
| `Cennik usług 2026 – Kraków i okolice` (z limitem 60 i granicą słowa) | `cennik-uslug-2026-krakow-i-okolice` |
| `C++` i `C#` | ten sam slug (znaki spoza ASCII i symbole usuwane) |
| emoji i symbole waluty | usuwane |

`slugify` usuwa wszystkie znaki spoza ASCII, także emoji i symbole waluty. Dlatego różne tytuły mogą dać ten sam
slug (`C++` i `C#`). W serwisie z adresami z tytułów sprawdzaj kolizje.

## Dobry slug

- krótki: 3 do 6 słów,
- bez spójników i krótkich słów bez znaczenia,
- bez dat, które się zdezaktualizują,
- unikalny w serwisie,
- małe litery ASCII i łączniki.

## Slug jako nazwa pliku

Nazwy plików i katalogów na serwerze mają być po polsku bez polskich znaków, małymi literami i z myślnikami, z
nazwy ma wynikać rola pliku. Slug spełnia te zasady, ale przy nazwach plików sprawdź też standard nazewnictwa
serwera (brak numerów wersji i przyrostków kopii).

## Kolizje

Dwa tytuły o tym samym slugu mają dać różne adresy. Sposoby:

1. Dodaj odróżniający element do tytułu (nazwa miasta, wersja produktu).
2. Dodaj liczbę na końcu sluga w ramach serwisu.
3. Zapisz mapę slug na tytuł i sprawdzaj unikalność przed publikacją.

## Normalizacja do analizy

Do normalizacji i lematyzacji polskiego tekstu pod analizę służy `python-tekst-pl`, nie `slugify`.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| slug ucięty w połowie słowa | brak `--word-boundary` | `--max-length N --word-boundary` |
| wynik pusty przy `--stopwords` | lista zjadła tekst | separator `--` przed tekstem |
| `C++` i `C#` dają ten sam slug | usuwanie znaków spoza ASCII | odróżnik w tytule, kontrola kolizji |
| polecenie zniknęło | przebudowa środowiska głosu | środowisko `python-tekst-pl` albo własny skrypt z biblioteką |
| slug za długi | brak limitu | `--max-length 60` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `slugify` · danaco-id-1106 · plik `references/opcje-i-zachowanie-slugify.md`
