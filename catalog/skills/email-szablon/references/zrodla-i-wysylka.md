---
skill: email-szablon
danaco-id: danaco-id-1077
program: email-szablon
plik: references/zrodla-i-wysylka.md
temat: "Źródła szablonów e-mail, formaty, wymogi wysyłki newslettera i poczty transakcyjnej"
---

# Źródła szablonów i wymogi wysyłki

Kiedy czytać ten plik: gdy własne szablony Danaco nie wystarczają i wybierasz szablon z innego
źródła albo gdy wiadomość ma trafić do systemu wysyłki (newsletter,
poczta transakcyjna).

## Źródła w kolekcji

| `--zrodlo` | Format | Uwagi |
|---|---|---|
| `danaco` | MJML | 10 szablonów po polsku z danymi przykładowymi |
| `colorlib` | MJML i gotowy HTML | 28 układów; newsletter: `colorlib/24` Brief, `colorlib/28` Pulse (ciemny), `colorlib/7` Winter |
| `postmark` | HTML (Mustachio), wersje z wpisanym CSS i `content.txt` | poczta transakcyjna: invoice, dunning, trial-expiring |
| `cerberus` | HTML | odporne układy hybrydowe |
| `foundation` | Inky (`templates/`), gotowe `skompilowane/` | wymaga Foundation for Emails do zmian |
| `react-email` | TSX | projekt z `react-email` |
| `mailgun`, `sendwithus`, `konsav`, `leemunroe` | HTML | proste transakcyjne |
| `mailchimp` | HTML | Mailchimp Blueprints: newslettery i kampanie |
| `mjml-nk`, `react-email-community` | MJML, TSX | wzory układów wiadomości znanych serwisów |

Rodzaje (`email-szablon rodzaje`): ogolny, powiadomienie, aktywacja, powitanie, promocja, newsletter,
reset-hasla, zamowienie, wysylka, faktura, koszyk, wydarzenie, ankieta, subskrypcja.

## Kompilacja i zmienne

- `--dane` obsługuje `{{zmienna}}` (z zamianą znaków HTML), `{{{html}}}` (bez zamiany),
  sekcje `{{#lista}}…{{/lista}}` i odwrócone `{{^pusta}}…{{/pusta}}` — ten sam zapis, którego używają
  Handlebars i Mustache w systemach wysyłki.
- `--minifikuj` zmniejsza HTML; przy granicy 102 KB najpierw usuń zbędne sekcje i obrazy w kodzie.
- MJML można wskazać zmienną `MJML_SCIEZKA`, gdy projekt ma własną wersję.

## Newsletter — wymogi wysyłki

1. Zapis tylko z podwójnym potwierdzeniem (`danaco/potwierdzenie-zapisu`) i zapisaną zgodą.
2. W każdej wiadomości marketingowej link wypisu działający jednym kliknięciem oraz nagłówki
   `List-Unsubscribe` i `List-Unsubscribe-Post: List-Unsubscribe=One-Click` (wymóg Gmaila i Yahoo).
3. Domena nadawcy z SPF, DKIM i DMARC (kontrola: `checkdmarc`).
4. Szerokość 600 px, tekst czytelny bez obrazów, `alt` przy obrazach, wersja tekstowa.
5. Tryb ciemny: szablony Danaco mają `@media (prefers-color-scheme: dark)` dla karty; logo na
   przezroczystym tle sprawdź na obu tłach.

## Poczta transakcyjna

Reset hasła, potwierdzenie zamówienia, faktura i wysyłka nie są marketingiem — nie wymagają zgody
na newsletter, ale nie mogą zawierać treści promocyjnych. Link resetu jednorazowy i z terminem
ważności (`{{waznosc_minut}}`), informacja o miejscu żądania (`{{lokalizacja_przyblizona}}`),
w stopce dane firmy (nazwa, adres, NIP) i link do polityki prywatności.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `email-szablon` · danaco-id-1077 · plik `references/zrodla-i-wysylka.md`
