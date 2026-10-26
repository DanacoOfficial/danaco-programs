---
skill: qpdf
danaco-id: danaco-id-0444
program: qpdf
plik: references/strony-nakladki-i-podzial.md
temat: "Strony PDF: łączenie i zakresy, overlay i underlay, przeplatanie skanów, podział, obrót, zrzut struktury, załączniki"
---

# Strony, nakładki, podział i struktura

## Kiedy czytać ten plik

Czytaj go, gdy łączysz dokumenty albo wybierasz z nich strony, gdy nakładasz znak wodny lub papier firmowy,
gdy przeplatasz skany dwustronne, dzielisz duży plik, obracasz strony, dodajesz załączniki albo sprawdzasz
strukturę pliku dla skryptu.

## Wybór i łączenie stron

```bash
qpdf --empty --pages plik1.pdf 1-3,z plik2.pdf -- wybor.pdf
qpdf --empty --pages --file=plik1.pdf --range=5-6 --file=plik2.pdf -- wybor2.pdf
```

- `--empty` oznacza pusty plik bazowy. Bez niego metadane i formularze bierze pierwszy plik z listy.
- Lista stron kończy się znakiem `--`.
- Kolejność argumentów wyznacza kolejność stron; brak zakresu oznacza cały plik.
- Zakresy: `1-3,7,9-z`; `z` to ostatnia strona; `r1` ostatnia, `r3-r1` trzy ostatnie; `:odd` i `:even`.
- Składnia `--file=` i `--range=` jest czytelniejsza w skryptach.

Pomiar: wybór 5 stron z pliku 137-stronicowego trwał 0,04 s.

## Znak wodny i papier firmowy

```bash
qpdf plik.pdf --overlay znak.pdf --repeat=1 -- ze-znakiem.pdf
qpdf list.pdf --underlay papier-firmowy.pdf -- na-papierze.pdf
```

| Opcja | Znaczenie |
|---|---|
| `--overlay` | nakładka nad treścią |
| `--underlay` | nakładka pod treścią (papier firmowy, tło) |
| `--repeat=1` | powtarza stronę 1 nakładki na wszystkich stronach |
| `--from`, `--to` | wybierają strony docelowe |

Nakładka jest wektorowa, więc rozmiar rośnie nieznacznie. Pomiar: 137 stron z nakładką w 0,11 s. Plik znaku
wodnego powstaje z innego programu, na przykład `rsvg-convert -f pdf -o znak.pdf znak.svg`.

## Skany dwustronne

```bash
qpdf --empty --pages skan.pdf 1-10:odd -- nieparzyste.pdf
qpdf --empty --pages skan.pdf 1-10:even -- parzyste.pdf
qpdf --empty --collate --pages nieparzyste.pdf parzyste.pdf -- przeplecione.pdf
```

`--collate` przeplata strony z podanych plików. Gdy skaner daje tyły w odwrotnej kolejności, odwróć drugi plik
zakresem (`parzyste.pdf z-1`).

## Podział pliku

```bash
mkdir -p czesci
qpdf --split-pages=50 duzy.pdf czesci/duzy-%d.pdf
```

Powstają pliki z zakresem stron w nazwie (na przykład `duzy-001-050.pdf`). Pomiar: 137 stron na trzy pliki w
0,10 s. `--split-pages` bez liczby zapisuje każdą stronę osobno.

## Obrót

```bash
qpdf --rotate=+90:1-2 wejscie.pdf obrocone.pdf
```

`--rotate` ustawia atrybut `/Rotate`, więc treść nie jest przeliczana i nic nie traci.

## Zrzut struktury

```bash
qpdf --show-npages plik.pdf
qpdf --show-pages plik.pdf
qpdf --json --json-key=pages plik.pdf
```

JSON (format 2) pozwala skryptom zbadać strony, obiekty i szyfrowanie bez własnego parsowania PDF. Przykład:
`qpdf --json --json-key=pages enfuse.pdf | jq '.pages | length'` zwraca liczbę stron.

## Załączniki

```bash
qpdf faktura.pdf --add-attachment dane.json --description="Dane faktury" --mimetype=application/json -- z-zalacznikiem.pdf
qpdf --list-attachments z-zalacznikiem.pdf
qpdf --show-attachment=dane.json z-zalacznikiem.pdf
```

Załącznik JSON pozwala przekazać dane maszynowe razem z dokumentem dla człowieka (na przykład fakturę). Plik
załącznika musi mieć rozszerzenie dozwolone przez profil AppArmor (`.json` lub `.pdf`).

## Zadanie w JSON

```bash
qpdf --job-json-help > wzor-zadania.json
qpdf --job-json-file=zadanie.json
```

Całe polecenie (wejście, strony, szyfrowanie, wyjście) można zapisać w pliku `.json` i trzymać w repozytorium
jako powtarzalny przepis.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak `--` po liście stron lub opcjach nakładki | parser traktuje dalszy ciąg jako strony | zamykaj `--pages ... --`, `--overlay ... --` |
| znak wodny tylko na pierwszej stronie | brak `--repeat=1` | `--overlay znak.pdf --repeat=1 --` |
| metadane z pierwszego pliku | brak `--empty` | `--empty --pages ...` |
| pliki podziału o nieoczekiwanych nazwach | `%d` zastępowane zakresem | sprawdź listę wynikową |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `qpdf` · danaco-id-0444 · plik `references/strony-nakladki-i-podzial.md`
