---
skill: danaco-zasoby
danaco-id: danaco-id-0100
program: danaco-zasoby
plik: references/szablony-i-multimedia.md
temat: "Ocena szablonu strony, licencje szablonów, kopiowanie modeli 3D, animacji i dźwięków do projektu, zestawienie licencji"
---

# Szablony stron i zasoby multimedialne

## Kiedy czytać ten plik

Czytaj go, gdy `danaco-zasoby` wskazało szablon strony, model 3D, animację, ilustrację albo dźwięk i trzeba
zdecydować, czy wolno go użyć w produkcie klienta, jak go skopiować do projektu oraz jak udokumentować
licencje. Ocena bibliotek npm jest w `references/ocena-biblioteki-npm.md`.

## Ocena szablonu strony

Pomiar z 02.10.2026 dla `szukaj portfolio --rodzaj szablon --limit 0` (69 szablonów): 49 z licencją MIT,
5 z Apache, 12 bez licencji, 2 z GPL-3.0 i 1 z CC-BY-NC-4.0.

| Licencja szablonu | Użycie w produkcie klienta |
|---|---|
| MIT, Apache | dozwolone z zachowaniem informacji o licencji |
| brak licencji (brak pliku LICENSE) | wszystkie prawa zastrzeżone; nie wolno kopiować kodu, można wzorować się na układzie i pomyśle |
| GPL | obejmuje kod szablonu, więc dla strony klienta niepraktyczne |
| CC-BY-NC | nigdy komercyjnie |

Dalsze zasady:

1. **Stos.** Kategoria w wyniku (`next, react, tailwind, shadcn | portfolio`) opisuje stos. Wybieraj szablon w
   stosie projektu, nie przepisuj szablonu Astro na Next.
2. **Treści demo.** Przed oddaniem usuń teksty i zdjęcia demonstracyjne. Pomaga wyszukanie typowych
   znaczników w katalogu źródeł, na przykład `lorem`, `john doe`, `example.com`.
3. **Pole `tier`.** Szablony mają je w wyniku `--json`. Rozstrzygnięcie, czy brać szablon z kolekcji, czy
   budować z Kit, należy do skilla `danaco-web-katalog`.
4. **Szablony archiwalne.** Są ukryte w wynikach, a pokazuje je `--wszystkie`.

## Zasoby multimedialne

Zasoby w `/danaco-nexus/danaco-programs/zasoby` są tylko do odczytu. Kopiuj je do projektu i przetwarzaj kopię.

| Rodzaj | Gdzie leży | Przetwarzanie kopii |
|---|---|---|
| `3d` | `/danaco-nexus/danaco-programs/zasoby/3d` | `gltf-transform optimize`, podgląd `f3d` |
| `dzwiek` | `/danaco-nexus/danaco-programs/zasoby/media` | `ffmpeg` |
| `animacja`, `ruch` | `/danaco-nexus/danaco-programs/zasoby/motion` | skill animacji, `lottie` |
| `grafika` | `/danaco-nexus/danaco-programs/zasoby/grafika` | edytor lub `magick` |
| `ikony` | `/danaco-nexus/danaco-programs/zasoby/web/ikony` | render przez `danaco-ikona` |
| `kroj` | `/danaco-nexus/danaco-programs/zasoby/kroje` | kroje spoza Google Fonts; Google Fonts przez `danaco-kroj` |

Przykład wybrania modeli 3D i ich licencji:

```bash
danaco-zasoby szukaj character --rodzaj 3d --json | jq -r '.wyniki[] | "\(.id)\t\(.licencja)\t\(.sciezka)"'
```

Kolejny krok to skopiowanie wybranego pliku do katalogu projektu (np. `public/modele/`) i dalsza praca na kopii.

## Język opisów

Opisy zasobów są w języku mieszanym. Pomiar: `szukaj postac --rodzaj 3d` zwróciło 0 trafień, a `character`
modele Kenney. Z kolei `szukaj klik --rodzaj dzwiek` zwróciło 2 trafienia, a `click` 0. Przy zerze powtórz
frazę po angielsku i po polsku, a potem pojedynczym słowem zamiast frazy.

## Przypisanie autorstwa

Licencja CC-BY wymaga wskazania autora. Zapisz w pliku podziękowań projektu: autora, tytuł, licencję i źródło
z pola `zrodlo` wyniku `--json`. Licencja CC0 nie wymaga przypisania, ale warto zapisać pochodzenie zasobu.

## Zestawienie licencji użytych zasobów

Plik z listą użytych zasobów i ich licencji oddaj razem z projektem. Klient dostaje jasną informację, czego
użyto i na jakich warunkach:

```bash
for id in react:recharts react:@tanstack/react-table; do
  danaco-zasoby szukaj "${id#*:}" --rodzaj biblioteka --json |
    jq -r --arg i "$id" '.wyniki[] | select(.id==$i) | "\(.id)\t\(.licencja)\t\(.zrodlo // "")"'
done > "$PROJEKT/LICENCJE-ZASOBOW.tsv"
```

## Kontrola przed oddaniem projektu

1. Każdy zasób ma licencję permisywną albo zapisaną zgodę klienta.
2. Zasoby CC-BY mają przypisanie autora w projekcie.
3. Z szablonu usunięto treści demo.
4. Nic nie zmieniono w `/danaco-nexus/danaco-programs/zasoby`; w projekcie są tylko kopie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-zasoby` · danaco-id-0100 · plik `references/szablony-i-multimedia.md`
