---
skill: copy-analiza
danaco-id: danaco-id-0379
program: copy-analiza
plik: references/seo-i-title-meta.md
temat: "Frazy SEO, gęstość, title i meta description: opcje --frazy --title --meta, zasady fraz w języku polskim, struktura treści pod SEO"
---

# SEO w copy-analiza: frazy, title i meta

## Kiedy czytać ten plik

Czytaj go, gdy oceniasz tekst strony lub sklepu pod kątem fraz kluczowych, gdy sprawdzasz długość title i meta description albo gdy
ustalasz, ile razy fraza może wystąpić w tekście. Odczyt pozostałych wskaźników opisuje `references/odczyt-wyniku.md`.

## Opcje SEO

Frazy, title i meta program ocenia tylko wtedy, gdy podasz je jawnie:

```bash
copy-analiza opis.txt --frazy "ekspres do kawy,espresso" --title "Tytuł strony" --meta "Opis strony"
```

| Opcja | Znaczenie |
|---|---|
| `--frazy` | frazy kluczowe rozdzielone przecinkami |
| `--title` | tytuł strony do oceny długości |
| `--meta` | meta description do oceny długości |
| `--json` | wynik w formacie JSON |

Bez tych opcji raport nie zawiera oceny SEO. Opcji spoza tej tabeli nie dopisuj z pamięci.

## Co ocenia program dla fraz

- liczbę wystąpień frazy,
- gęstość w procentach (słowa frazy podzielone przez wszystkie słowa tekstu),
- obecność frazy w pierwszym akapicie.

Dopasowanie odbywa się po rdzeniu, więc odmiana ("ekspresu do kawy") też się liczy. Gęstość powyżej 3% program traktuje jako ryzyko upychania.

## Zasady fraz w języku polskim

- **Fraza główna** jedna na stronę; frazy poboczne i synonimy wplataj naturalnie.
- **Odmiana:** wyszukiwarki rozpoznają formy fleksyjne, więc pisz "ekspresu do kawy", "ekspresem do kawy", a nie mianownik na siłę.
- **Miejsca obowiązkowe:** title, H1, pierwsze 100 słów, co najmniej jeden H2, adres URL, opis alternatywny głównej grafiki, meta description.
- **Gęstość:** nie ma magicznej liczby; w praktyce 0,5–2,5%. Powyżej 3% program ostrzega.
- **Intencja wyszukiwania:** fraza "jak wyczyścić ekspres" wymaga poradnika, "ekspres ciśnieniowy cena" listy produktów, "serwis ekspresów
  Warszawa" strony usługi. Tekst niezgodny z intencją nie wyjdzie wysoko niezależnie od liczby fraz.
- **Frazy z długim ogonem i pytania** (sekcja FAQ) łatwiej zdobyć i trafiają do odpowiedzi AI.

## Title i meta description

| Element | Długość | Zasada |
|---|---|---|
| title | 50–60 znaków (około 580 px) | fraza na początku, wyróżnik, marka na końcu po znaku `\|` lub półpauzie |
| meta description | 120–160 znaków (mobile około 120) | korzyść, wyróżnik i CTA; unikalna dla każdej podstrony |
| H1 | do około 70 znaków | jeden na stronę, może różnić się od title |
| URL | krótki | małe litery, myślniki, bez polskich znaków |

Meta description nie wpływa na ranking, ale jest pogrubiana w wynikach i podnosi klikalność.

Przykład:

- title: `Ekspres do kawy Aroma 3000 – espresso w 25 s | Kawex` (52 znaki),
- meta: `Ekspres do kawy Aroma 3000 do biura: 60 filiżanek z jednego zbiornika, samoczyszczenie. Wysyłka w 24 h, 3 lata gwarancji. Sprawdź cenę!`
  (137 znaków).

## Struktura treści pod SEO

- Nagłówki H2 i H3 co 200–300 słów, jako odpowiedzi lub pytania, które zadaje użytkownik.
- Pierwszy akapit odpowiada na pytanie z frazy (zwłaszcza w poradnikach); to szansa na fragment wyróżniony.
- Linkowanie wewnętrzne z opisowym tekstem kotwicy ("zobacz ekspresy kolbowe"), a nie "kliknij tutaj".
- E-E-A-T: autor z imieniem i doświadczeniem, daty aktualizacji, źródła danych, własne zdjęcia i testy.
- Treść wygenerowana przez AI bez redakcji, faktów i własnego doświadczenia to ryzyko: każde twierdzenie sprawdź i dodaj coś, czego nie ma u
  konkurencji (dane, test, opinia eksperta).

## Lista kontrolna SEO

- [ ] Fraza główna w title, H1, pierwszym akapicie, jednym H2, URL, opisie alternatywnym grafiki.
- [ ] Title 50–60 znaków, meta 120–160 znaków, oba unikalne.
- [ ] Gęstość frazy poniżej 2,5%, naturalna odmiana.
- [ ] Nagłówki co 200–300 słów, FAQ z pytaniami użytkowników.
- [ ] Linki wewnętrzne z opisową kotwicą.
- [ ] Ocena `copy-analiza` z `--frazy`, `--title` i `--meta` bez ostrzeżeń.

## Dane do raportu SEO

Dla każdej strony zapisz w raporcie: frazę główną, liczbę wystąpień i gęstość, obecność frazy w pierwszym akapicie, długość title i meta oraz
uwagi. Jeśli strona ma wiele podstron, uruchom analizę dla każdej osobno, bo title i meta muszą być unikalne.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `copy-analiza` · danaco-id-0379 · plik `references/seo-i-title-meta.md`
