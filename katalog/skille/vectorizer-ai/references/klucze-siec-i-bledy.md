---
skill: vectorizer-ai
danaco-id: danaco-id-0052
program: vectorizer-ai
plik: references/klucze-siec-i-bledy.md
temat: "Klucze konta Vectorizer.AI, sieć przez pośrednika, kody wyjścia, komunikaty błędów, warunki usługi zewnętrznej"
---

# Klucze, sieć i błędy vectorizer-ai

## Kiedy czytać ten plik

Czytaj go, gdy `vectorizer-ai` kończy się kodem 1, zgłasza brak danych konta, nie łączy się z siecią, albo
gdy trzeba ustalić, czego klient musi dostarczyć przed pierwszym wywołaniem płatnego API. Czytaj też przy
planowaniu zadania z twardym terminem, bo czas i dostępność usługi zależą od zewnętrznego dostawcy.

## Spis treści

1. Skąd program bierze klucze
2. Komunikat o braku kluczy i kod wyjścia
3. Tryb testowy też wymaga konta
4. Sieć i pośrednik w piaskownicy agenta
5. Warunki usługi i wynik dla klienta

## 1. Skąd program bierze klucze

`vectorizer-ai` potrzebuje dwóch wartości konta Vectorizer.AI: identyfikatora i sekretu. Program szuka ich w
tej kolejności:

1. zmienne środowiskowe `VECTORIZER_AI_ID` i `VECTORIZER_AI_SECRET`;
2. plik `/etc/danaco/klucze/vectorizer-ai` w postaci `ID:SECRET`.

Zasady dla agenta:

- Agent nigdy nie odczytuje ani nie wypisuje zawartości pliku z kluczami i nie cytuje wartości zmiennych.
  Pozwala programowi użyć kluczy samodzielnie.
- Plik w `/etc/danaco/klucze` jest czytelny dla programów klienckich, ale nie jest miejscem pracy agenta.
- Obecność kluczy sprawdzaj bez wypisywania wartości. Jedyny pewny sprawdzian to uruchomienie wywołania i
  odczytanie komunikatu oraz kodu wyjścia.
- Sekrety nie trafiają do poleceń, plików wyników ani logów.

Na serwerze, według stanu z 2 października 2026, klucze nie były skonfigurowane. Dlatego przepisy w `SKILL.md`,
które wymagają faktycznego wywołania płatnego API, są oznaczone jako przepisy bez uruchomienia.

## 2. Komunikat o braku kluczy i kod wyjścia

Bez kluczy program zgłasza czytelny komunikat zamiast niejasnego wyjątku sieciowego:

```
brak danych Vectorizer.AI: ustaw VECTORIZER_AI_ID i VECTORIZER_AI_SECRET albo plik /etc/danaco/klucze/vectorizer-ai (ID:SECRET)
```

Kod wyjścia procesu jest wtedy równy 1. Kod 0 oznacza sukces. W skryptach traktuj kod wyjścia jako pierwszą
automatyczną bramkę przed jakąkolwiek obróbką wyniku: nie otwieraj pliku wyniku, dopóki kod nie jest zerem.

| Sytuacja | Kod wyjścia | Co zrobić |
|---|---|---|
| sukces | 0 | przejdź do weryfikacji wyniku |
| brak kluczy | 1 | poproś właściciela konta o skonfigurowanie kluczy; do tego czasu użyj `autotrace`, `potrace` lub `vtracer` |
| inny błąd | różny od 0 | przeczytaj komunikat; sprawdź sieć i pośrednika (sekcja 4) |

## 3. Tryb testowy też wymaga konta

Oba tryby rozliczenia (`-t test` oraz `-t production`) zakończyły się identycznym komunikatem i kodem 1 przy
braku kluczy. Program sprawdza obecność kluczy przed rozróżnieniem trybu. Wniosek praktyczny: darmowy tryb
`test` jest darmowy co do kosztu kredytów API, ale nie co do wymogu posiadania konta.

Konsekwencje przy planowaniu pracy z klientem:

- Nie obiecuj „szybkiego podglądu bez zakładania konta”.
- Przed zleceniem, które ma użyć API, ustal, kto zakłada konto, kto płaci za kredyty i kto przechowuje klucze.
- Bezpieczny sposób sprawdzenia dostępnych opcji bez konta to `vectorizer-ai --help`: kończy się przed
  sprawdzeniem kluczy i nie próbuje połączenia z API.

## 4. Sieć i pośrednik w piaskownicy agenta

`vectorizer-ai` jest jedynym programem tej rodziny, który łączy się z internetem. W piaskownicy agenta sieć
wychodzi wyłącznie przez pośrednika na portach 80 i 443. Bezpośrednie połączenia wychodzące są blokowane.

- Ustaw zmienne `HTTPS_PROXY` i `HTTP_PROXY` na adres pośrednika, jeśli sesja ich nie ma, inaczej połączenie
  się nie nawiąże.
- Adresy publiczne na portach 80 i 443 przechodzą przez pośrednika.
- Argument `OBRAZ` może być adresem `http` lub `https`; wtedy pobranie obrazu też idzie przez pośrednika.
- `autotrace` i inne lokalne wektoryzatory nie potrzebują sieci w ogóle.

Limity środowiska `run_program`: 600 s domyślnie, 40 plików i 1,5 GB wyników. Dla `vectorizer-ai` istotny jest
czas, który zależy od odpowiedzi zewnętrznego API, a nie od serwera Nexusa.

## 5. Warunki usługi i wynik dla klienta

Sam skrypt kliencki nie ma odrębnej licencji ograniczającej użycie. Usługa, z którą się łączy (Vectorizer.AI),
działa na własnych, komercyjnych warunkach dostawcy. Cennik, prawa do przetworzonej grafiki i limity użycia
reguluje umowa lub regulamin dostawcy, a nie licencja otwartego oprogramowania. Przed komercyjnym
wykorzystaniem wyniku dla klienta sprawdź aktualny regulamin usługi, bo może się zmieniać niezależnie od tego
skilla.

Pliki wynikowe w trybie `test` mają znak wodny i nie nadają się do materiałów klienta. Do identyfikacji
wizualnej używaj wyniku z trybu `production` po akceptacji jakości.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `vectorizer-ai` · danaco-id-0052 · plik `references/klucze-siec-i-bledy.md`
