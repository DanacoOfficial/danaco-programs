---
skill: python-tekst-pl
danaco-id: danaco-id-0442
program: python-tekst-pl
plik: references/morfeusz-i-slowosiec.md
temat: "Morfeusz 2 (analiza, generowanie, tagi, ign) i Słowosieć 4.2 w pakiecie wn: struktura wyników, pułapki, zmienne środowiska, licencje"
---

# Morfeusz 2 i Słowosieć 4.2 w Pythonie

## Kiedy czytać ten plik

Czytaj go, gdy piszesz własny skrypt lematyzujący, odmieniający lub szukający znaczeń, gdy wynik `analyse` wygląda dziwnie
(nietypowy lemat, dopisek po dwukropku, tag `ign`), gdy `synsets()[0]` nie jest znaczeniem, o które chodzi, albo gdy
nakładka wskazuje inną bazę Słowosieci, niż oczekujesz. Wersje: morfeusz2 1.99.15, plWordNet 4.2 (sprawdzone 1 i 2
października 2026).

## Spis treści

1. Morfeusz: analiza
2. Morfeusz: generowanie form
3. Tagi i nazwy nieznane
4. Słowosieć w pakiecie wn
5. Zmienne środowiska i nakładka
6. Zastosowania w tekstach
7. Licencje

## 1. Morfeusz: analiza

```python
import morfeusz2
m = morfeusz2.Morfeusz()
m.analyse("kotami")
```

`analyse` zwraca listę krotek `(początek, koniec, interpretacja)`. Interpretacja to krotka
`(forma, lemat, tag, nazwy, kwalifikatory)`, więc lemat to `x[2][1]`, a tag `x[2][2]`. Morfeusz podaje wszystkie
możliwe interpretacje: pierwsza bywa nietypowa (dla „kotami” pierwsza to `('kotami', 'kota', 'subst:pl:inst:f')`),
dlatego przejrzyj wszystkie, zamiast brać `[0]`. Lemat bywa z dopiskiem po dwukropku (na przykład „mieć:v1”): obcinaj go
poleceniem `lemat.split(":")[0]`. Dla „domami” lematem jest „dom”.

## 2. Morfeusz: generowanie form

```python
[f[0] for f in m.generate("dom") if f[2].startswith("subst")]
```

`generate` zwraca krotki w tym samym układzie. Dla lematu „dom” wynik to dwanaście form rzeczownikowych: dom, domu, domowi
… domach (bez skrótów typu „d.”). Odmianę fraz (rzeczownik z przymiotnikiem i liczebnikiem) robi program `odmiana`; `generate`
nadaje się do pojedynczych słów.

## 3. Tagi i nazwy nieznane

- Tag `subst` oznacza rzeczownik; kolejne człony tagu to liczba (`sg`, `pl`), przypadek (`nom`, `gen`, `dat`, `acc`, `inst`,
  `loc`, `voc`) i rodzaj. Przypadki o tej samej formie łączy się kropką, na przykład `nom.voc`.
- Tag `ign` oznacza słowo nieznane słownikowi, na przykład „Danaco”. Takie nazwy odmienia się według ogólnych zasad (zakończenie,
  rodzaj). Przy nazwach firm ustal z klientem jedną formę (odmienną albo nieodmienną) i trzymaj się jej.
- Wyniki morfologii nie rozstrzygają znaczenia: „zamek” ma kilka lematów i znaczeń.

## 4. Słowosieć w pakiecie wn

```python
import wn
slowosiec = wn.Wordnet("plwn:4.2")
znaczenia = slowosiec.synsets("dom")
[(z.lemmas(), z.definition()) for z in znaczenia]
znaczenia[0].hypernyms()
```

- `synsets(słowo)` zwraca znaczenia (synsety) uporządkowane według znaczeń, więc `synsets("dom")[0]` nie musi oznaczać
  budynku. Zawsze sprawdzaj `definition()` i `lemmas()`.
- `lemmas()` podaje synonimy w znaczeniu; dla `synsets("dom")[1]` wynik zawiera między innymi „lokum”, „chata” i „własny kąt”.
- `hypernyms()` daje pojęcia nadrzędne (kategorie), a `hyponyms()` podrzędne (wyrazy węższe); `antonyms` obsługuje relacje
  antonimii. Dla znaczenia budynku nadrzędne to „budynek” i „nieruchomość”.
- Do doboru synonimu w nagłówku wybierz synset w zamierzonym znaczeniu, a nie pierwszy z listy.

## 5. Zmienne środowiska i nakładka

Nakładka `python-tekst-pl` zawsze ustawia `WN_DATA_DIR` na bazę Słowosieci programu; zmienna z otoczenia jest ignorowana.
Inną bazę wskażesz wyłącznie przez `TEKST_PL_WN_DATA_DIR`. Dlatego `wn.Wordnet("plwn:4.2")` działa bez żadnej konfiguracji,
a próba nadpisania `WN_DATA_DIR` nie ma efektu.

## 6. Zastosowania w tekstach

- Odmiana nazwy produktu przez przypadki do szablonów („w ofercie Nexusa”): `generate` dla pojedynczych słów, `odmiana` dla fraz.
- Lematy fraz kluczowych do SEO i analizy: `scripts/lematy.py`.
- Dobór synonimu do nagłówka: synsety w zamierzonym znaczeniu (`scripts/synsety.py`), a gotowe synonimy w formie z tekstu daje
  program `synonimy`.
- Kategorie nadrzędne do nawigacji sklepu: `hypernyms()`.

## 7. Licencje

Morfeusz 2 i słownik SGJP: licencja BSD-podobna z zachowaniem informacji o autorach. Słowosieć (plWordNet) 4.2: licencja plWordNet
(odrębna, z możliwością użycia komercyjnego); cytując definicje w materiale, podaj źródło. Dobór słowa bez cytowania nie rodzi
obowiązków.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-tekst-pl` · danaco-id-0442 · plik `references/morfeusz-i-slowosiec.md`
