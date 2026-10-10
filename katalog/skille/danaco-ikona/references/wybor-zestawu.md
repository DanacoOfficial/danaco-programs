---
skill: danaco-ikona
danaco-id: danaco-id-0095
program: danaco-ikona
plik: references/wybor-zestawu.md
temat: "Wybór jednego zestawu ikon na cały projekt, porównanie zestawów lucide, tabler, ph, mdi i innych"
---

# Wybór zestawu ikon

**Kiedy czytać ten plik.** Sięgnij po niego, gdy zaczynasz nowy projekt i wybierasz zestaw ikon, gdy ikony w gotowym interfejsie wyglądają niespójnie. Liczby pochodzą z lokalnego zbioru Iconify na danaco-nexus (222 zestawy, 412 503 nazwy z aliasami), sprawdzone 02.10.2026.

## Zasada: jeden zestaw podstawowy

Mieszanie zestawów to najczęstszy błąd przy doborze ikon. Zestawy różnią się:

- grubością linii;
- zaokrągleniem rogów;
- siatką;
- stopniem wypełnienia.

Różnice widać od razu w pasku nawigacji. Dlatego:

1. Wybierz jeden zestaw podstawowy na cały produkt.
2. Z innego zestawu bierz wyłącznie to, czego w podstawowym nie ma (logotypy marek, flagi).
3. Zapisz listę `funkcja → zestaw:nazwa` w projekcie, żeby kolejne ekrany używały tych samych ikon.

## Najczęściej używane zestawy

| Zestaw | Ikon | Styl | Kiedy |
|---|---|---|---|
| `lucide` | 1853 | obrys 2 px, zaokrąglone końce | domyślny wybór do aplikacji i stron; ten sam zestaw co `lucide-react` w magazynie pnpm |
| `tabler` | 6220 | obrys 2 px, warianty `-filled` | gdy w `lucide` brakuje motywu; bardzo bliski styl |
| `ph` (Phosphor) | 9072 | 6 wariantów: `-thin`, `-light`, zwykły, `-bold`, `-fill`, `-duotone` | gdy potrzebna zmiana grubości w jednym stylu, np. aktywna zakładka `-fill` |
| `material-symbols` | 15717 | wypełnione; `-outline`, `-rounded`, `-sharp` | produkty w stylu Material lub Android |
| `mdi` | 7447 | wypełnione, gęste | panele techniczne; dużo motywów branżowych |
| `heroicons` | 1288 | obrys 1,5 px | strony w stylu Tailwind UI |
| `simple-icons` | 3461 | jednobarwne logotypy marek | logotypy w stopce, przyciski „zaloguj przez” |
| `logos` | 1935 | wielobarwne logotypy | logotypy w oryginalnych kolorach; koloru nie da się zmienić |

Wykaz wszystkich zestawów z kategorią daje `danaco-ikona zestawy`; listę zawęzisz opcją `--kategoria`
z dokładnym tekstem kategorii, na przykład `"UI 24px"`, `"Material"` albo `"Logos"`.

## Jak wybrać zestaw w praktyce

1. Wypisz funkcje interfejsu wymagające ikon: nawigacja, akcje, statusy.
2. Zawęź listę: `danaco-ikona zestawy --kategoria "UI 24px"`.
3. Zbuduj arkusz porównawczy kilku kandydatów (`scripts/arkusz-ikon.sh`) i oceń spójność w 16 i 24 px.
4. Zapisz wybór w dokumentacji projektu.

## Warianty stanu w jednym zestawie

Stan aktywny pokazuj wariantem wypełnionym z tej samej rodziny, nie ikoną z innego zestawu:

| Zestaw | Zwykły | Aktywny |
|---|---|---|
| `ph` | `ph:house` | `ph:house-fill` |
| `tabler` | `tabler:home` | `tabler:home-filled` |

Zasady dla logotypów marek leżą w `SKILL.md`, w rozdziale 5.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-ikona` · danaco-id-0095 · plik `references/wybor-zestawu.md`
