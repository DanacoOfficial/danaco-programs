---
name: tqdm
description: "tqdm 4.70.1 (środowisko python-wiedza) jako filtr potoku powłoki: przepuszcza dane ze stdin na stdout i pokazuje na stderr pasek postępu z tempem i ETA; opcje --total, --bytes, --unit, --desc; w kodzie Pythona: from tqdm import tqdm. Sięgaj po tqdm przy „pasek postępu dla długiej operacji w potoku powłoki”, „postęp kompresji albo kopiowania dużego katalogu”, „licznik przetworzonych wierszy z ETA”. Bez --total nie ma ETA, przy danych binarnych dodaj --bytes, pasek idzie na stderr. Postęp i limit przepustowości strumienia w potoku to także pv."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program tqdm: MPL-2.0 i MIT (do wyboru)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-kod, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0898
  program: tqdm
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "4.70.1"
---

# tqdm — pasek postępu dla potoków i pętli

## Spis treści

1. Do czego służy i kiedy go użyć
2. Kiedy inny program
3. Instalacja i ścieżki na serwerze
4. Opcje i wzorce wywołań
5. Zasady pracy
6. Przepisy
7. Najczęstsze pułapki
8. Weryfikacja wyniku
9. Licencja programu
10. Procedury krok po kroku
11. Słownik pojęć
12. Najczęstsze pytania
13. Lista kontrolna przed oddaniem
14. Pliki paczki

## 1. Do czego służy i kiedy go użyć

`tqdm` pokazuje pasek postępu z tempem i szacowanym czasem końca (ETA).
Ma dwie postacie:

- **Filtr potoku powłoki.** Polecenie `tqdm` przepuszcza dane ze standardowego wejścia na standardowe wyjście i rysuje pasek na stderr. Dowolny potok tekstowy dostaje postęp bez zmiany programu źródłowego.
- **Biblioteka Pythona.** `from tqdm import tqdm` owija dowolną pętlę `for`.

Wersja z `PATH` to tqdm 4.70.1 ze środowiska `python-wiedza`.

### Kiedy użyć `tqdm`

- pasek postępu dla długiej operacji w potoku powłoki;
- postęp kompresji albo kopiowania dużego katalogu (`--bytes`);
- licznik przetworzonych wierszy z ETA;
- pasek wokół pętli w skrypcie interaktywnym.

### Kiedy nie używać

- Postęp i limit przepustowości strumienia w potoku powłoki: `pv`.
- Zadania wsadowe z logiem plikowym: zwykły `logging` co N elementów.
- Kod logujący strukturalnie (JSON w wierszu): `tqdm` miesza się z logiem.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| postęp i limit przepustowości strumienia | `pv` | alternatywa dla filtra `tqdm` |
| pasek w kodzie Pythona projektu | biblioteka `tqdm` w środowisku projektu | dodaj do zależności przez `uv` |
| log postępu w zadaniu wsadowym | `logging` | okresowy wpis co N elementów |
| liczenie wierszy | `wc -l` | osobny skill `wc` |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/tqdm` |
| Środowisko | `python-wiedza` (komenda `python-wiedza` uruchamia jego Pythona) |
| Wersja | 4.70.1 |
| Opis w rejestrze | `danaco-id-0898`, dział `kod` |

### Gdzie działa

- Program działa wyłącznie na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-kod`.
- To skrypt pakietu ze środowiska `python-wiedza`, zależność bibliotek ML, a nie celowo zainstalowane narzędzie; może zniknąć przy przebudowie środowiska.

## 4. Opcje i wzorce wywołań

```
POLECENIE | tqdm [--total N] [--bytes] [--unit TEKST] [--desc TEKST] [--mininterval X] | DALEJ
```

| Opcja | Działanie |
|---|---|
| `--total N` | oczekiwana liczba jednostek; daje procent i ETA |
| `--bytes` | liczy bajty zamiast wierszy |
| `--unit TEKST` | nazwa jednostki w pasku |
| `--desc TEKST` | etykieta paska |
| `--mininterval X` | minimalny odstęp odświeżania w sekundach |

Opisy opcji i przykłady: `references/filtr-potoku-i-opcje.md`.

### Wzorce wywołań

Postęp kompresji katalogu:

```
tar -cf - dane/ | tqdm --bytes --total $(du -sb dane | cut -f1) | gzip > dane.tar.gz
```

Licznik przetworzonych wierszy:

```
seq 1 500000 | tqdm --desc "Liczby" > /dev/null
```

Postęp z procentem i ETA:

```
cat duzy.csv | tqdm --total $(wc -l < duzy.csv) > /dev/null
```

Pasek wokół pętli w Pythonie:

```
python-wiedza -c "from tqdm import tqdm
for i in tqdm(range(5), desc='petla'): pass"
```

### Szczegóły zachowania

- Dane przechodzą przez filtr bez zmian.
- Pasek idzie na stderr, więc nie psuje wyniku potoku.
- Bez `--total` filtr pokazuje tylko licznik, bez ETA.
- Przy danych binarnych liczy „wiersze” po znakach nowej linii, jeśli nie podasz `--bytes`.

### Wzorce potoków

Postęp przetwarzania pliku wiersz po wierszu:

```
cat plik.csv | tqdm --total $(wc -l < plik.csv) | qsv count -
```

Postęp wyniku wyszukiwania:

```
rg --files | tqdm --desc "Pliki" > lista.txt
```

Postęp zapisu dużego strumienia do pliku:

```
tar -cf - katalog | tqdm --bytes --total $(du -sb katalog | cut -f1) > katalog.tar
```

Postęp w środku dłuższego potoku z kompresją:

```
cat duzy.log | tqdm --bytes --total $(stat -c %s duzy.log) | gzip > duzy.log.gz
```

Pasek bez zaśmiecania logu (stderr odrzucony):

```
seq 1 1000000 | tqdm --total 1000000 2> /dev/null | tail -1
```

### Porównanie z innymi sposobami pokazywania postępu

| Potrzeba | Najlepszy wybór |
|---|---|
| pasek w potoku powłoki bez zmiany programu | `tqdm` jako filtr |
| pasek i limit przepustowości strumienia | `pv` |
| pasek w pętli Pythona | biblioteka `tqdm` |
| postęp w zadaniu wsadowym z logiem plikowym | `logging` co N elementów |
| pasek w skrypcie, który ma działać też poza terminalem | `tqdm(…, disable=None)` |

## 5. Zasady pracy

- **Podaj `--total`.** Bez niego nie ma ETA ani procentu.
- **Binarne dane z `--bytes`.** Inaczej liczone są wiersze.
- **Stderr nie do logu.** Pasek zostawia w logu setki odświeżeń; przekieruj stderr lub zwiększ `--mininterval`.
- **W logach plikowych wyłącz pasek.** `disable=None` w kodzie albo `TQDM_DISABLE=1`.
- **Wsad bez `tqdm`.** W zadaniach wsadowych loguj postęp zwykłym `logging`.
- **Biblioteka w projekcie.** Dla trwałych rozwiązań dodaj `tqdm` do zależności projektu.

## 6. Przepisy

Przepisy nie wymagają plików wejściowych poza tworzonymi w przepisie.

### 6.1. Próba działania z rejestru

```bash przepis
seq 3 | tqdm > /dev/null 2>&1 && echo tqdm-dziala
# oczekiwane: tqdm-dziala
```

### 6.2. Dane przechodzą bez zmian

```bash przepis
seq 100000 | tqdm --total 100000 2> /dev/null | tail -1
# oczekiwane: 100000
```

### 6.3. Pasek na stderr z 100%

```bash przepis
seq 100000 | tqdm --total 100000 2>&1 > /dev/null | tr '\r' '\n' | awk '/100%/ {print "pasek-100"; exit}'
# oczekiwane: pasek-100
```

### 6.4. Etykieta paska

```bash przepis
seq 500000 | tqdm --desc "Liczby" 2>&1 > /dev/null | tr '\r' '\n' | awk '/Liczby/ {print "opis-jest"; exit}'
# oczekiwane: opis-jest
```

### 6.5. Tryb bajtów nie zmienia danych

```bash przepis
head -c 1048576 /dev/zero | tqdm --bytes --total 1048576 2> /dev/null | wc -c
# oczekiwane: 1048576
```

### 6.6. Postęp kompresji katalogu

```bash przepis
mkdir dane
seq 1 20000 > dane/liczby.txt
tar -cf - dane | tqdm --bytes --total "$(du -sb dane | cut -f1)" 2> /dev/null | gzip > dane.tar.gz
test -s dane.tar.gz && echo archiwum-gotowe
# oczekiwane: archiwum-gotowe
```

### 6.7. Pasek wokół pętli w Pythonie

```bash przepis
python-wiedza -c "
from tqdm import tqdm
suma = 0
for i in tqdm(range(5), desc='petla'):
    suma += i
print('suma:', suma)
" 2> /dev/null
# oczekiwane: suma: 10
```

### 6.8. Wyłączenie paska zmienną środowiska

```bash przepis
TQDM_DISABLE=1 python-wiedza -c "
from tqdm import tqdm
for i in tqdm(range(3)):
    pass
print('gotowe')
" 2>&1 | awk '{print NR ": " $0}'
# oczekiwane: 1: gotowe
```

W wyniku jest tylko właściwe wyjście, bez klatek paska.

### 6.9. Wyłączenie poza terminalem

```bash przepis
python-wiedza -c "
from tqdm import tqdm
for i in tqdm(range(300), disable=None):
    pass
" 2> blad.txt
wc -c < blad.txt | awk '{print "bajty-stderr: " $1}'
# oczekiwane: bajty-stderr: 0
```

Opcja `disable=None` wyłącza pasek, gdy stderr nie jest terminalem.

### 6.10. Postęp ogromnego strumienia

```bash przepis-bez-uruchomienia
# powód: wymaga rzeczywistego dużego katalogu klienta; czas zależy od serwera
tar -cf - duzy-katalog/ | tqdm --bytes --total "$(du -sb duzy-katalog | cut -f1)" | gzip > duzy.tar.gz
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak ETA i procentu | brak `--total` | podaj liczbę wierszy lub bajtów |
| dziwne liczby przy plikach binarnych | liczone wiersze po `\n` | dodaj `--bytes` |
| setki wierszy odświeżeń w logu | pasek na stderr | `2>/dev/null` albo `--mininterval` |
| log plikowy pełen `\r` | pasek pisany poza terminalem | `disable=None` albo `TQDM_DISABLE=1` |
| pasek miesza się z logiem JSON | wspólny strumień stderr | okresowy `logging` zamiast `tqdm` |
| polecenie zniknęło z `PATH` | zależność środowiska | `tqdm` w środowisku projektu |

## 8. Weryfikacja wyniku

- Dane wyjściowe filtra są identyczne z wejściowymi (liczba wierszy lub bajtów).
- Pasek pokazuje 100% na końcu przy podanym `--total`.
- Archiwum lub plik wynikowy istnieje i nie jest pusty (`test -s`).
- W logu agenta nie ma setek odświeżeń paska.
- W skryptach wsadowych postęp jest logowany zwykłym `logging`.

## 9. Licencja programu

`tqdm` jest udostępniany na licencji MIT i MPL-2.0, do wyboru.

Licencja zezwala na dowolne użycie, w tym komercyjne.
Nie dotyczy przetwarzanych danych.

## 10. Procedury krok po kroku

### 10.1. Pasek dla długiego potoku

1. Ustal, co ma być liczone: wiersze czy bajty.
2. Ustal oczekiwaną całość (`wc -l`, `du -sb`).
3. Wstaw `tqdm --total CAŁOŚĆ` (z `--bytes` dla bajtów) w środek potoku.
4. Przekieruj stderr do pliku lub terminala, nie do wspólnego logu.

### 10.2. Postęp kompresji albo kopiowania katalogu

1. Zmierz rozmiar: `du -sb katalog | cut -f1`.
2. Uruchom: `tar -cf - katalog | tqdm --bytes --total ROZMIAR | gzip > archiwum.tar.gz`.
3. Sprawdź archiwum: `test -s archiwum.tar.gz`.

### 10.3. Pasek w skrypcie Pythona

1. Zaimportuj: `from tqdm import tqdm`.
2. Owiń pętlę: `for x in tqdm(iterowalne, desc="etykieta"):`.
3. W zadaniach z logiem plikowym dodaj `disable=None` lub ustaw `TQDM_DISABLE=1`.
4. Dodaj `tqdm` do zależności projektu.

### 10.4. Ograniczenie śmieci w logu

1. Sprawdź, ile bajtów zajmuje stderr: `wc -c plik-bledow`.
2. Zwiększ `--mininterval` albo `mininterval=1.0` w kodzie.
3. Jeżeli to nie wystarcza, wyłącz pasek (`disable=None`, `TQDM_DISABLE=1`).
4. Zastąp pasek okresowym `logging`.

### 10.5. Pomiar tempa przetwarzania

1. Podaj `--desc` i `--total`.
2. Przekieruj dane do `/dev/null`.
3. Odczytaj tempo (`it/s`) z końcowej klatki paska.
4. Porównaj dla różnych wariantów polecenia.

### 10.6. Diagnoza „brak paska”

1. Sprawdź, czy stderr trafia do terminala.
2. Sprawdź, czy nie ustawiono `TQDM_DISABLE`.
3. Sprawdź, czy dane w ogóle przechodzą przez potok (`wc -l`).
4. Spróbuj `seq 1000 | tqdm > /dev/null`.

### 10.7. Postęp przetwarzania dużego pliku CSV

1. Policz wiersze: `wc -l < plik.csv`.
2. Uruchom potok z paskiem: `cat plik.csv | tqdm --total LICZBA | polecenie`.
3. Pamiętaj, że nagłówek jest liczony jako wiersz.
4. Stderr zostaw w terminalu albo odrzuć w logu.

### 10.8. Postęp archiwizacji

1. Zmierz rozmiar katalogu (`du -sb`).
2. Użyj `tar -cf - … | tqdm --bytes --total ROZMIAR | gzip > archiwum.tar.gz`.
3. Zweryfikuj archiwum (`test -s`).
4. Pamiętaj, że rozmiar po kompresji jest mniejszy; pasek mierzy dane przed kompresją.

### 10.9. Pętla w Pythonie z wieloma etapami

1. Nadaj każdemu etapowi osobny pasek z etykietą `desc`.
2. Owiń tylko pętle, które trwają dłużej niż sekundy.
3. W zadaniach w tle ustaw `disable=None`.
4. Wynik skryptu zapisuj poza stderr, aby pasek go nie zaśmiecał.

### 10.10. Wyłączenie pasków w całym zadaniu

1. Ustaw `TQDM_DISABLE=1` przed uruchomieniem skryptu.
2. Sprawdź, że w logu nie ma klatek paska.
3. Zastąp pasek okresowym wpisem `logging`.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| ETA | szacowany czas do końca operacji |
| filtr potoku | program czytający stdin i piszący stdout |
| stderr | strumień błędów; tu rysowany jest pasek |
| `it/s` | jednostek na sekundę (tempo) |
| `--total` | oczekiwana liczba jednostek |
| `mininterval` | minimalny odstęp między odświeżeniami paska |
| `TQDM_DISABLE` | zmienna wyłączająca paski |
| `pv` | narzędzie do postępu i limitu przepustowości strumienia |

## 12. Najczęstsze pytania

**Dlaczego nie ma ETA?**
Brakuje `--total`.

**Czy `tqdm` zmienia dane?**
Nie, przepuszcza je bez zmian.

**Gdzie jest pasek?**
Na stderr.

**Jak policzyć bajty, a nie wiersze?**
`--bytes`.

**Jak wyłączyć pasek bez zmiany kodu?**
`TQDM_DISABLE=1`.

**Czy działa w logu?**
Pisze klatki z `\r`; w logach plikowych wyłącz pasek lub zwiększ `mininterval`.

**Czy muszę instalować bibliotekę?**
W środowisku `python-wiedza` jest. W projekcie dodaj ją do zależności.

**Czym różni się od `pv`?**
`pv` dodatkowo ogranicza przepustowość; `tqdm` jest prostszy i działa też jako biblioteka.

**Czy pasek zwalnia przetwarzanie?**
Narzut jest pomijalny: ponad 5 milionów wierszy na sekundę.

**Jak nadać pasku nazwę?**
Opcją `--desc` w filtrze albo parametrem `desc` w bibliotece.

**Czy mogę użyć `tqdm` w zadaniu w tle?**
Tak, ale wyłącz pasek (`disable=None` lub `TQDM_DISABLE=1`).

**Dlaczego w logu jest tyle znaków `\r`?**
Pasek nadpisuje linię; w pliku zostają wszystkie klatki.

**Jak policzyć wiersze dla `--total`?**
`wc -l < plik`; dla CSV pamiętaj o nagłówku.

**Czy `tqdm` obsługuje dane binarne?**
Tak, z opcją `--bytes`.

**Co zrobić, gdy polecenie zniknie z `PATH`?**
Zainstaluj `tqdm` w środowisku projektu i użyj stamtąd.

**Czy pasek idzie do pliku wynikowego?**
Nie. Idzie na stderr; plik wynikowy zawiera wyłącznie dane.

## 13. Lista kontrolna przed oddaniem

- [ ] Podano `--total` tam, gdzie znana jest całość.
- [ ] Przy danych binarnych użyto `--bytes`.
- [ ] Stderr nie zaśmieca logu agenta.
- [ ] W logach plikowych pasek wyłączony.
- [ ] Wynik potoku sprawdzono (liczba wierszy lub bajtów).
- [ ] Biblioteka dodana do zależności projektu, jeśli kod zostaje.
- [ ] Pliki próbne z `$TMPDIR` usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/filtr-potoku-i-opcje.md](references/filtr-potoku-i-opcje.md) | gdy dodajesz pasek do potoku powłoki, liczysz bajty albo kompresujesz katalog z postępem |
| [references/biblioteka-i-logi.md](references/biblioteka-i-logi.md) | gdy owijasz pętlę w Pythonie, pasek zaśmieca log albo chcesz go wyłączyć |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tqdm` · danaco-id-0898 · plik `SKILL.md`
