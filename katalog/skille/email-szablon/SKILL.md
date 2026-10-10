---
name: email-szablon
description: "Wyszukuje, kopiuje i kompiluje szablony wiadomości e-mail: 335 szablonów (10 własnych MJML Danaco po polsku, Colorlib, Postmark, Cerberus, Foundation, React Email, Mailchimp, Mailgun i inne); kompilacja MJML 5.4 do HTML z wersją tekstową, podstawianie danych testowych, walidacja i podgląd PNG. Używaj zawsze, gdy zadanie brzmi: newsletter, mail powitalny, reset hasła, potwierdzenie zamówienia, faktura, porzucony koszyk, zaproszenie na wydarzenie, skompiluj MJML, pokaż, jak wygląda mail, także gdy użytkownik nie wymienia email-szablon."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1077
  program: email-szablon
  dziedzina: web
  plik: SKILL.md
  wersja-programu: "mjml 5.4.1, indeks 2026-09-29"
---

# email-szablon — szablony e-mail i kompilacja MJML

Narzędzie Danaco nad kolekcją `/danaco-nexus/danaco-programs/zasoby/web/szablony-email` (indeks
`indeks.json`) i MJML 5.4.1 z półki npm (`web-biblioteki/inne`). Szablony własne
(`mjml-danaco/`) są po polsku i mają stopkę z danymi firmy, powodem otrzymania i wypisem;
zmienne zapisano jako `{{zmienna}}` i sekcje `{{#lista}}…{{/lista}}`.

| Polecenie | Działanie |
|---|---|
| `lista [--zrodlo Z] [--rodzaj R] [--format F]` | wykaz: id, format, rodzaj, opis |
| `szukaj FRAZA` | szukanie po nazwie, opisie i rodzaju |
| `rodzaje` | rodzaje z liczbą szablonów |
| `pokaz ID [--tresc]` | ścieżka, opis, treść |
| `kopiuj ID KATALOG` | kopia szablonu z obrazkami |
| `kompiluj PLIK.mjml [-o P.html] [--dane D.json] [--tekst] [--minifikuj]` | MJML → HTML do wysyłki |
| `sprawdz PLIK.mjml` | walidacja ścisła, kod 1 przy błędach |
| `podglad PLIK\|ID -o P.png [--szer 640] [--dane D.json]` | zrzut wiadomości (shot-scraper, Chromium) |

## Kiedy email-szablon, a kiedy inny program

- **email-szablon** — układ i kod wiadomości: newsletter, poczta transakcyjna, kompilacja MJML.
- **copy-szablon** — szkielet treści wiadomości (temat, preheader, PS) przed wstawieniem do układu.
- **mailpit** — lokalny serwer SMTP do sprawdzenia wysyłki i nagłówków.
- **listmonk** — wysyłka newsletterów do list z obsługą wypisów.
- **bloki-ui** — sekcje stron WWW; nie nadają się do poczty (klienci pocztowi nie obsługują CSS stron).

## Zasady pracy

1. **Do systemu wysyłki kompiluj bez `--dane`.** `--dane` wpisuje wartości na stałe — służy do podglądu
   i testów; zmienne odbiorcy podstawia ESP (Postmark, Mailgun, SendGrid, listmonk).
2. **`sprawdz` przed `kompiluj`.** Kompilacja przepuszcza nieznane znaczniki, walidacja ścisła je
   zgłasza z numerem wiersza.
3. **Zawsze wersja tekstowa (`--tekst`)** i HTML poniżej 102 KB (Gmail obcina dłuższe wiadomości
   i chowa stopkę z wypisem; program ostrzega przy przekroczeniu).
4. **Obrazy z pełnymi adresami `https://`** — ścieżki względne nie działają w skrzynkach odbiorców,
   a Outlook domyślnie blokuje obrazy, więc treść musi być zrozumiała bez nich.

## Przepisy

Szablon resetu hasła: kopia, walidacja, kompilacja z wersją tekstową, zmienne zostają dla ESP:

```bash przepis
email-szablon kopiuj danaco/reset-hasla ./emails
email-szablon sprawdz emails/reset-hasla.mjml
email-szablon kompiluj emails/reset-hasla.mjml -o reset.html --tekst
grep -o '{{link_resetu}}' reset.html | head -1
grep -c 'Ustaw nowe hasło' reset.txt
# oczekiwane: emails/reset-hasla.mjml
# oczekiwane: MJML poprawny
# oczekiwane: zapisano: reset.txt
# oczekiwane: {{link_resetu}}
# oczekiwane: 1
```

Dane testowe z pętlą i błąd walidacji nieznanego znacznika:

```bash przepis
printf '{"imie": "Anna", "produkty": [{"nazwa": "Kawa"}, {"nazwa": "Kubek"}]}\n' > dane.json
printf '<mjml><mj-body><mj-section><mj-column><mj-text>Cześć {{imie}}</mj-text>{{#produkty}}<mj-text>- {{nazwa}}</mj-text>{{/produkty}}</mj-column></mj-section></mj-body></mjml>\n' > koszyk.mjml
email-szablon kompiluj koszyk.mjml --dane dane.json -o koszyk.html
grep -o 'Cześć Anna\|- Kawa\|- Kubek' koszyk.html
sed 's/<mj-text>Cześć/<mj-tekst>Cześć/; s/{{imie}}<\/mj-text>/{{imie}}<\/mj-tekst>/' koszyk.mjml > zly.mjml
email-szablon sprawdz zly.mjml || echo "kod $?"
# oczekiwane: Cześć Anna
# oczekiwane: - Kawa
# oczekiwane: - Kubek
# oczekiwane: Element mj-tekst doesn't exist
# oczekiwane: kod 1
```

Wykaz, szukanie po rodzaju i podgląd PNG z danymi przykładowymi:

```bash przepis
# limit: 240
email-szablon lista | tail -1
email-szablon szukaj faktura > faktury.tsv
head -1 faktury.tsv
email-szablon podglad danaco/reset-hasla -o podglad.png --dane /danaco-nexus/danaco-programs/zasoby/web/szablony-email/mjml-danaco/dane-przykladowe.json > podglad.log 2>&1
python3 -c 'import struct; print("szerokość", struct.unpack(">II", open("podglad.png", "rb").read(24)[16:24])[0])'
# oczekiwane: 335 szablonów
# oczekiwane: danaco/faktura
# oczekiwane: szerokość 640
```

## Szablony własne Danaco

`danaco/newsletter`, `powitanie`, `potwierdzenie-zapisu` (double opt-in z klauzulą RODO),
`potwierdzenie-zamowienia` (pętla `{{#pozycje}}`, 14 dni na odstąpienie), `wysylka`, `faktura`
(NIP, netto, VAT, brutto, numer KSeF), `porzucony-koszyk`, `reset-hasla`, `powiadomienie`,
`zaproszenie-wydarzenie` (plik `.ics`). Dane przykładowe dla wszystkich:
`zasoby/web/szablony-email/mjml-danaco/dane-przykladowe.json`.

Źródła zewnętrzne, formaty i wymogi wysyłki (List-Unsubscribe, SPF, DKIM, DMARC, tryb
ciemny): `references/zrodla-i-wysylka.md`.

## Pułapki

- Bez `-o` HTML trafia na stdout; przy kompilacji wielu plików podawaj wyjście jawnie.
- Szablony Postmark (`html (Mustachio)`), Foundation (`inky`) i React Email (`tsx`) nie są MJML —
  `kompiluj` ich nie przetworzy; React Email wymaga projektu z `@react-email/components`.
- `podglad` renderuje w Chromium — to obraz zbliżony do Gmaila w przeglądarce, nie do Outlooka;
  ostateczny test w realnych klientach pocztowych.

## Weryfikacja wyniku

`sprawdz` z kodem 0, HTML poniżej 102 KB, plik `.txt` obok, podgląd PNG obejrzany w szerokości 640
i 375 px, wiadomość testowa przez `mailpit` z poprawnymi nagłówkami wypisu.

## Pliki paczki

- `references/zrodla-i-wysylka.md` — czytaj, gdy wybierasz szablon spoza własnych Danaco,
  przygotowujesz newsletter do wysyłki albo pocztę transakcyjną dla systemu ESP.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `email-szablon` · danaco-id-1077 · plik `SKILL.md`
