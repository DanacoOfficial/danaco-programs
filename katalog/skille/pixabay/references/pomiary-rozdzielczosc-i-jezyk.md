---
skill: pixabay
danaco-id: danaco-id-0591
program: pixabay
plik: references/pomiary-rozdzielczosc-i-jezyk.md
temat: "pixabay: pomiary wyszukiwania zdjęć, rozdzielczość pobranych plików (1280 px mimo filtra --min-szer), wyszukiwanie po polsku, filmy, dobór opcji"
---

# Pomiary, rozdzielczość i język w pixabay

**Kiedy czytać ten plik.** Sięgnij po niego, gdy pobrany plik jest mniejszy, niż deklaruje wynik, planujesz użycie do druku lub tła 4K, szukasz fraz po polsku albo potrzebujesz filmu. Pomiary z 02.10.2026.

## Wyniki pomiarów

| Polecenie | Czas | Wynik |
|---|---|---|
| `pixabay szukaj "mountains fog" --typ photo --min-szer 3000 -n 5 --pobierz px` | 1,8 s | 5 zdjęć |
| `pixabay szukaj "góry mgła"` | — | wyniki z tagami i stronami w wersji polskiej |

## Rozdzielczość: najważniejsza pułapka

- Wynik wyszukiwania deklaruje oryginały o szerokości 5776–6000 px.
- Pobrany plik ma jednak 1280 px (na przykład 1280×720), bo API przez ten klient udostępnia wersję `largeImageURL`.
- Filtr `--min-szer` dotyczy oryginału, a nie pobieranego pliku.
- Dla polskiej frazy oryginały miały 4912–7952 px, a pobranie nadal 1280 px.

| Zastosowanie | Czy wystarcza 1280 px |
|---|---|
| strona WWW, makieta, miniatura | tak |
| tło ekranu 4K | nie |
| druk | nie |

Do druku lub tła 4K pobierz oryginał ręcznie ze strony obrazu (adres jest w wyniku) albo wybierz inne źródło: muzea (`muzea-cc0`) lub Wikimedia (`szukaj-zdjec --duze`).

## Język zapytań

- `--jezyk` wpływa na dopasowanie tagów w języku zapytania.
- Frazy polskie działają bez tłumaczenia na angielski: `pixabay szukaj "prezent świąteczny" --jezyk pl -n 10`.
- Opcja jest dostępna zarówno przy `szukaj`, jak i przy `filmy`.
- Wyniki w wersji polskiej mają polskie tagi i adresy stron.

## Typy zasobów

| Opcja | Wartości |
|---|---|
| `--typ` w `szukaj` | `photo`, `illustration`, `vector` |
| podkomenda `filmy` | osobne wyszukiwanie filmów, bez opcji `--typ` |

Filmy wyszukujesz osobną podkomendą: `pixabay filmy "ocean" -n 5 --pobierz filmy`.

## Dobór opcji

- `-n` ogranicza liczbę wyników; zacznij od małej liczby.
- `--pobierz KATALOG` pobiera pliki od razu do wskazanego katalogu.
- `--min-szer` zawęża wyniki do zdjęć, których oryginał jest odpowiednio duży, nawet gdy pobranie ma 1280 px.

## Przykłady zapytań

| Cel | Polecenie |
|---|---|
| zdjęcie gór po polsku | `pixabay szukaj "góry mgła" --jezyk pl -n 5` |
| duże zdjęcia do wyboru | `pixabay szukaj "mountains fog" --typ photo --min-szer 3000 -n 5` |
| wektor | `pixabay szukaj "icon set" --typ vector -n 10` |
| film morski | `pixabay filmy "ocean" -n 5 --pobierz filmy` |

Przy przeglądzie wyników zacznij od małego `-n`, a pliki pobieraj dopiero po wyborze kandydatów.

## Kontrola po pobraniu

1. Sprawdź rzeczywisty rozmiar pliku (`magick identify`).
2. Porównaj go z potrzebą publikacji.
3. Zapisz autora i adres strony z metadanych w dokumentacji projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `pixabay` · danaco-id-0591 · plik `references/pomiary-rozdzielczosc-i-jezyk.md`
