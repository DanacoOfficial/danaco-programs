---
skill: danaco-assets
danaco-id: danaco-id-0100
program: danaco-assets
plik: references/templates-and-multimedia.md
temat: "Ocena szablonu strony, kopiowanie modeli 3D, animacji i dźwięków do projektu"
---

# Szablony stron i zasoby multimedialne

## Kiedy czytać ten plik

Czytaj go, gdy `danaco-assets` wskazało szablon strony, model 3D, animację, ilustrację albo dźwięk i trzeba
ocenić go i skopiować do projektu. Ocena bibliotek npm jest w `references/npm-library-evaluation.md`.

## Ocena szablonu strony

Pomiar z 02.10.2026: `szukaj portfolio --rodzaj szablon --limit 0` zwraca 69 szablonów.

Zasady:

1. **Stos.** Kategoria w wyniku (`next, react, tailwind, shadcn | portfolio`) opisuje stos. Wybieraj szablon w
   stosie projektu, nie przepisuj szablonu Astro na Next.
2. **Treści demo.** Przed oddaniem usuń teksty i zdjęcia demonstracyjne. Pomaga wyszukanie typowych
   znaczników w katalogu źródeł, na przykład `lorem`, `john doe`, `example.com`.
3. **Pole `tier`.** Szablony mają je w wyniku `--json`. Rozstrzygnięcie, czy brać szablon z kolekcji, czy
   budować z Kit, należy do skilla `danaco-web-catalog`.
4. **Szablony archiwalne.** Są ukryte w wynikach, a pokazuje je `--wszystkie`.

## Zasoby multimedialne

Zasoby w `/danaco-nexus/danaco-programs/assets` są tylko do odczytu. Kopiuj je do projektu i przetwarzaj kopię.

| Rodzaj | Gdzie leży | Przetwarzanie kopii |
|---|---|---|
| `3d` | `/danaco-nexus/danaco-programs/assets/3d` | `gltf-transform optimize`, podgląd `f3d` |
| `dzwiek` | `/danaco-nexus/danaco-programs/assets/media` | `ffmpeg` |
| `animacja`, `ruch` | `/danaco-nexus/danaco-programs/assets/motion` | skill animacji, `lottie` |
| `grafika` | `/danaco-nexus/danaco-programs/assets/grafika` | edytor lub `magick` |
| `ikony` | `/danaco-nexus/danaco-programs/assets/web/ikony` | render przez `danaco-icon` |
| `kroj` | `/danaco-nexus/danaco-programs/assets/kroje` | kroje spoza Google Fonts; Google Fonts przez `danaco-kroj` |

Przykład wybrania modeli 3D:

```bash
danaco-assets szukaj character --rodzaj 3d --json | jq -r '.wyniki[] | "\(.id)\t\(.sciezka)"'
```

Kolejny krok to skopiowanie wybranego pliku do katalogu projektu (np. `public/modele/`) i dalsza praca na kopii.

## Język opisów

Opisy zasobów są w języku mieszanym. Pomiar: `szukaj postac --rodzaj 3d` zwróciło 0 trafień, a `character`
modele Kenney. Z kolei `szukaj klik --rodzaj dzwiek` zwróciło 2 trafienia, a `click` 0. Przy zerze powtórz
frazę po angielsku i po polsku, a potem pojedynczym słowem zamiast frazy.

## Kontrola przed oddaniem projektu

3. Z szablonu usunięto treści demo.
4. Nic nie zmieniono w `/danaco-nexus/danaco-programs/assets`; w projekcie są tylko kopie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-assets` · danaco-id-0100 · plik `references/templates-and-multimedia.md`
