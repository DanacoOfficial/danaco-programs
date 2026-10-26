---
skill: tqdm
danaco-id: danaco-id-0898
program: tqdm
plik: references/filtr-potoku-i-opcje.md
temat: "tqdm jako filtr potoku powłoki: opcje --total, --bytes, --unit, --desc, pasek na stderr, kompresja i kopiowanie katalogu z postępem, koszt narzutu"
---

# tqdm jako filtr potoku

**Kiedy czytać ten plik.** Sięgnij po niego, gdy chcesz dodać pasek postępu do dowolnego potoku powłoki bez zmiany programu źródłowego, mierzysz postęp kompresji lub kopiowania albo musisz zrozumieć, dlaczego pasek nie pokazuje ETA. Fakty z rejestru (tqdm 4.70.1, zweryfikowano 2026-10-01) i prób z 28.09.2026.

## Jak działa filtr

- Polecenie `tqdm` czyta dane ze standardowego wejścia i przepuszcza je bez zmian na standardowe wyjście.
- Pasek postępu z tempem i szacowanym czasem końca (ETA) rysuje na standardowym wyjściu błędów (stderr).
- Dzięki temu potok `polecenie | tqdm | dalej` zachowuje dane, a postęp widać osobno.
- Test: `seq 100000 | tqdm --total 100000` przepuścił 100000 wierszy na stdout i wypisał na stderr pasek 100% z tempem.
- Narzut jest pomijalny: ponad 5 milionów wierszy na sekundę (`seq 1 500000 | tqdm --desc "Liczby" > /dev/null` dało `Liczby: 500000it [00:00, 5250112.03it/s]`).

## Opcje

| Opcja | Działanie |
|---|---|
| `--total N` | oczekiwana liczba jednostek; daje procent i ETA |
| `--bytes` | liczy bajty zamiast wierszy; pokazuje rozmiar i przepustowość |
| `--unit TEKST` | nazwa jednostki w pasku |
| `--desc TEKST` | etykieta paska |
| `--mininterval X` | minimalny odstęp odświeżania paska w sekundach |

Pełną listę opcji pokazuje `tqdm --help`.

## Liczenie wierszy czy bajtów

- Bez `--bytes` filtr liczy wiersze, czyli znaki nowej linii.
- Przy danych binarnych dodaj `--bytes`, inaczej wiersze są liczone po znakach nowej linii i pasek nie ma sensu.
- Bez `--total` filtr nie zna końca i pokazuje tylko licznik, bez ETA i procentu. Podaj liczbę wierszy albo bajtów.

## Postęp kompresji katalogu

```
tar -cf - dane/ | tqdm --bytes --total $(du -sb dane | cut -f1) | gzip > dane.tar.gz
```

- `du -sb dane | cut -f1` daje rozmiar katalogu w bajtach.
- `--total` z tym rozmiarem pozwala policzyć procent.
- Pasek idzie na stderr, więc archiwum trafia czysto do pliku.
- Alternatywą dla postępu i limitu przepustowości strumienia jest `pv`.

## Postęp przetwarzania wierszy

```
seq 1 500000 | tqdm --desc "Liczby" > /dev/null
cat duzy.csv | tqdm --total $(wc -l < duzy.csv) > /dev/null
```

Pierwsze wywołanie pokazuje tylko licznik, drugie ma procent i ETA, bo podano `--total`.

## Pasek w logach i skryptach

- Pasek jest rysowany na stderr, więc w logu agenta zostawia setki odświeżeń.
- Przekieruj stderr (`2>/dev/null`) albo zwiększ `--mininterval`.
- W zadaniach wsadowych loguj postęp zwykłym logiem co N elementów, a `tqdm` zostaw do pracy interaktywnej.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak ETA i procentu | brak `--total` | podaj liczbę wierszy lub bajtów |
| dziwne liczby przy plikach binarnych | liczone wiersze po `\n` | dodaj `--bytes` |
| setki wierszy odświeżeń w logu | pasek na stderr | `2>/dev/null` albo `--mininterval` |
| brak paska w potoku | stderr przekierowany | pozostaw stderr połączony z terminalem |
| polecenie zniknęło z `PATH` | to skrypt zależności środowiska | użyj biblioteki w środowisku projektu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tqdm` · danaco-id-0898 · plik `references/filtr-potoku-i-opcje.md`
