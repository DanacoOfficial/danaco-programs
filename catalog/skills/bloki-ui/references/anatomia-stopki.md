---
skill: bloki-ui
danaco-id: danaco-id-1063
program: bloki-ui
plik: references/anatomia-stopki.md
temat: "Anatomia stopki: elementy, pięć archetypów z kolekcji, dane prawne dla polskiej firmy, cele dotyku i usterki"
---

# Anatomia stopki

Kiedy czytać ten plik: przed wyborem i przeróbką stopki. Stopka jest ostatnim miejscem, w którym odwiedzający szuka kontaktu,
danych firmy i regulaminu; błędy kosztują zaufanie (brak NIP, brak polityki prywatności) albo użyteczność (linki zbyt drobne
dla palca). Dobra stopka jest zorganizowana jak mapa: kolumny z nagłówkami, jeden wiersz prawny, jeden element nadający
charakter. Archetypy pochodzą z `bloki-html-tailwind-4/footer/*` (pomiar 0 błędów, zrzuty obejrzane).

## Elementy

| Element | Rola | Próg |
|---|---|---|
| znak i zdanie o firmie | kim jesteśmy | nazwa 20–24 px, zdanie ≤ 2 wiersze |
| nawigacja | gdzie iść dalej | 3–4 kolumny po 3–5 linków, nagłówki kolumn 12–14 px wersaliki lub waga 600 |
| kontakt | jak się odezwać | telefon i e-mail jako linki `tel:` i `mailto:`, adres, godziny |
| zapis do listy | opcjonalnie | etykieta pola, przycisk, zdanie o wypisaniu i odsyłacz do polityki prywatności |
| wiersz prawny | wymagane dane | nazwa podmiotu, NIP lub REGON, polityka prywatności, cookies |
| element charakteru | marka | znak dekoracyjny, wielki telefon, status systemu |

## Dane prawne dla polskiej firmy

Minimum w ostatnim wierszu strony firmowej: pełna nazwa podmiotu, NIP (dla spółek także KRS i REGON), adres, odsyłacze do
polityki prywatności i polityki cookies. Sklep dodaje regulamin i informację o prawie odstąpienia od umowy. Zapis na listę
mailingową: zgoda niezaznaczona domyślnie i informacja o możliwości wypisania. Nie wymyślaj numerów: jeśli klient ich nie podał,
zostaw pole wyraźnie do uzupełnienia w notatce zadania, a w kodzie wpisz numer przykładowy z domeny `example`, nigdy
prawdziwy cudzy.

## Pięć archetypów

| Blok | Kiedy | Konstrukcja |
|---|---|---|
| `footer-wielki-znak` | marka z mocną nazwą | ciemne tło, kolumna o firmie, trzy kolumny linków, wiersz prawny, nazwa marki w skali 31 vw jako ozdoba w tonie `night-2` (`aria-hidden`) |
| `footer-minimalna` | strona-wizytówka | jeden wiersz: nazwa i rok po lewej, pięć linków po prawej (po 44 px wysokości) |
| `footer-mapa-serwisu` | serwis z dużą treścią | tło `paper-2`, zdanie i zapis do newslettera po lewej, cztery kolumny po prawej, wiersz prawny |
| `footer-kontakt` | firma lokalna | telefon w skali 96 px jako link, e-mail pod nim, linia 2 px, cztery kolumny (adres, godziny, zamówienia, linki), NIP i REGON w ostatnim wierszu |
| `footer-aplikacji` | ekran aplikacji | pasek do 56 px: status systemu ze zieloną kropką, linki pomocy, wersja i data budowy w mono |

## Zasady

1. **Cel dotyku linku ≥ 40 px** (`min-h-10`), na telefonie 44 px: lista linków 14 px bez wysokości przegrywa na pomiarze i na palcu.
2. **Kontrast tekstu na ciemnym tle ≥ 4,5:1.** Stopki ciemne najczęściej robią szary tekst na granacie; `night-text` ma ≥ Lc 75.
3. **Element dekoracyjny nie zasłania treści** i jest `aria-hidden`. Wielki znak `footer-wielki-znak` leży pod wierszem prawnym, nie za nim.
4. **Jedna hierarchia:** nagłówki kolumn cichsze niż linki ważne (kontakt), ale wyraźniejsze niż wiersz prawny.
5. **Mniej kolumn.** Powyżej czterech kolumn stopka robi się mapą serwisu: przenieś nawigację do osobnej sekcji.
6. **Wiersz prawny na końcu**, 14 px, ton drugi; linki z podkreśleniem przy hoverze.

## Usterki typowe

| Usterka | Skutek | Naprawa |
|---|---|---|
| ikony mediów społecznościowych bez nazw | czytnik czyta „link” | `aria-label` albo tekst `sr-only` |
| linki 14 px bez wysokości | pomiar: cel dotyku < 24 px | `inline-flex min-h-10 items-center` |
| „© 2024 Company Name” | stare, obce | rok bieżący, nazwa podmiotu klienta |
| zapis do newslettera bez etykiety i informacji | niezgodność z zasadami zgody | `label for`, zdanie o wypisaniu, odsyłacz |
| szary tekst na granacie | kontrast 3:1 | `night-text` (≥ 4,5:1) |
| stopka wypełniona 40 linkami | nikt nie czyta | cztery kolumny po pięć, reszta w mapie serwisu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bloki-ui` · danaco-id-1063 · plik `references/anatomia-stopki.md`
