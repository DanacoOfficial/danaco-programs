---
skill: honggfuzz
danaco-id: danaco-id-1022
program: honggfuzz
plik: references/triage-i-regresje.md
temat: "Triage awarii honggfuzz: raport, skrót stosu, odtworzenie, minimalizacja wejścia i testy regresji"
---

# Triage i regresje

## Kiedy czytać ten plik

Po znalezieniu awarii: ustalasz, co się stało, czy to jeden błąd czy kilka, i jak go utrwalić w testach.

## Raport

`HONGGFUZZ.REPORT.TXT` w katalogu `-W` zbiera wszystkie awarie sesji: `DESCRIPTION` (np. `AddressSanitizer: stack-buffer-overflow`), `SIGNAL`, `PC`, `STACK HASH` i stos. Nazwa pliku awarii koduje sygnał, adres i skrót stosu: `SIGABRT.PC.<adres>.STACK.<skrót>.CODE.-6....fuzz`. Ten sam skrót stosu oznacza ten sam błąd, nawet jeśli wywołało go wiele wejść. Znane i zaakceptowane błędy wyłączysz listą `--stackhash_bl`.

## Odtworzenie poza fuzzerem

Cel zbudowany nakładką hfuzz przyjmuje plik awarii jako argument albo na stdin (`Accepting input from '…'`):

```bash
ASAN_SYMBOLIZER_PATH=$(command -v llvm-symbolizer) ASAN_OPTIONS=symbolize=1:detect_leaks=0 ./cel awaria.fuzz
```

Wynik to pełny raport z funkcją i linią (`kopiuj cel.c:13`). Bez symbolizatora cel zbudowany clangiem pokazuje same adresy, a zbudowany gcc symbolizuje sam. Do analizy stosu z lokalnymi zmiennymi uruchom cel pod `gdb` z tym samym wejściem.

## Zawieszenia

Wejście, które przekracza `--timeout`, jest zapisywane jako timeout, nie jako awaria. Odtwórz je ręcznie z `timeout 10 ./cel plik`; zawieszenie bywa wolną pętlą (kosztowny algorytm na złośliwym wejściu), co też jest błędem odporności.

## Minimalizacja wejścia

Plik awarii bywa większy niż potrzeba. Skracaj go ręcznie, bajt po bajcie, aż awaria zniknie; pozostały rdzeń pokazuje, które bajty decydują o błędzie. Dla korpusu (nie pojedynczego pliku) służy `honggfuzz -M -i korpus -o minimalny`.

## Testy regresji

Plik awarii po naprawie zostaje w repozytorium testów (np. `tests/awarie/`). Test uruchamia cel na każdym pliku z katalogu i wymaga kodu 0:

```bash
for f in tests/awarie/*; do ./cel "$f" > /dev/null 2>&1 || { echo "REGRESJA: $f"; exit 1; }; done
```

Kod inny niż 0 oznacza, że błąd wrócił. Cel zbuduj w CI tą samą nakładką i flagami co do fuzzingu.

## Raport dla zgłoszenia błędu

Zbierz: opis ASan z linią, minimalny plik wejściowy (w base64 albo `xxd`), polecenie odtworzenia, wersję kodu i kompilatora, skrót stosu. Nie dołączaj sekretów z korpusu pochodzącego z prawdziwych danych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `honggfuzz` · danaco-id-1022 · plik `references/triage-i-regresje.md`
