---
skill: tee
danaco-id: danaco-id-0224
program: tee
plik: references/kody-wyjscia-i-pipefail.md
temat: "Kod wyjścia potoku z tee: pipefail, PIPESTATUS, SIGPIPE przy head, wzorzec bezpiecznego skryptu"
---

# Kody wyjścia potoków z tee

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy skrypt z `tee` ma wykrywać porażkę polecenia, gdy potok kończy się kodem 141,
gdy zwraca sukces mimo błędu albo gdy piszesz skrypt, który uruchamia polecenia z logowaniem.

## Spis treści

1. Co zwraca potok
2. pipefail
3. PIPESTATUS
4. SIGPIPE i kod 141
5. set -euo pipefail
6. Wzorzec uruchomienia z logiem
7. Przykłady zmierzone skryptem sprawdz-tee.sh
8. Typowe błędy

## 1. Co zwraca potok

Domyślnie kod wyjścia potoku to kod ostatniego polecenia. W `polecenie 2>&1 | tee -a log.txt`
ostatnim poleceniem jest `tee`, które prawie zawsze kończy się kodem 0. Błąd polecenia ginie:
skrypt, niepodejrzewający niczego, uzna przebieg za udany.

## 2. pipefail

`set -o pipefail` zmienia regułę: kod potoku to kod ostatniego polecenia zakończonego błędem (niezerowym).
Dzięki temu porażka polecenia przed `tee` jest widoczna:

```
bash -c 'false | tee /dev/null; echo $?'                       # 0
bash -c 'set -o pipefail; false | tee /dev/null; echo $?'      # 1
```

Skrypt `$SKILL_DIR/scripts/sprawdz-tee.sh` wypisuje oba wiersze: `kod bez pipefail: 0` i
`kod z pipefail: 1`. Zasada z rejestru programów: w skryptach z `tee` ustaw `set -o pipefail`, żeby
błąd polecenia nie zginął.

## 3. PIPESTATUS

Zmienna `PIPESTATUS` (bash) zawiera kody wszystkich elementów ostatniego potoku:

```
polecenie 2>&1 | tee -a log.txt
echo "${PIPESTATUS[0]} ${PIPESTATUS[1]}"
```

`${PIPESTATUS[0]}` to kod polecenia, `${PIPESTATUS[1]}` kod `tee`. Odczytaj ją natychmiast po
potoku, bo kolejne polecenie nadpisuje tablicę. Skrypt `uruchom-z-logiem.sh` używa tej techniki, żeby
zwrócić kod polecenia, a nie `tee`.

## 4. SIGPIPE i kod 141

Z `pipefail` pojawia się inny efekt przy ucinaniu strumienia:

```
seq 1 1000000 | head -1      # z pipefail: kod 141
```

Kod 141 to 128 + 13 (SIGPIPE): `head` zamknął wejście, a producent dostał sygnał przy próbie zapisu.
To nie jest błąd polecenia. Dotyczy także `tee`, jeśli zamknie się odbiorca za nim (np.
`... | tee log.txt | head -5`). Postępowanie:

1. Tam, gdzie celowo ucinasz strumień, zaakceptuj kod 141 jawnie: `|| [ $? -eq 141 ]`.
2. Albo ogranicz producenta, zamiast zamykać odbiorcę (`sed -n '1,10p'`).
3. Nie używaj `| head` za `tee` tam, gdzie log ma być kompletny; `tee` przestanie zapisywać, gdy
   odbiorca zamknie potok.

## 5. set -euo pipefail

W skrypcie produkcyjnym stosuj komplet:

```
set -euo pipefail
```

`-e` przerywa skrypt przy błędzie, `-u` przy użyciu niezdefiniowanej zmiennej, `pipefail` uwzględnia
błędy w potokach. Przy poleceniach, które wolno zakończyć błędem, jawnie dopisz `|| true` albo
obsłuż kod.

## 6. Wzorzec uruchomienia z logiem

```
bash $SKILL_DIR/scripts/uruchom-z-logiem.sh logi/migracja.log ./migruj.sh
echo "kod: $?"
```

Skrypt zwraca kod polecenia. Dalsze kroki (powiadomienie, zatrzymanie potoku) opieraj na tym kodzie,
a nie na obecności pliku logu.

## 7. Przykłady zmierzone skryptem sprawdz-tee.sh

| Wiersz wyniku | Znaczenie |
|---|---|
| `nadpisanie bez -a: ok` | `tee` bez `-a` zostawia tylko ostatnie wejście |
| `dopisywanie z -a: 2 wiersze` | `tee -a` kumuluje wejścia |
| `stderr bez 2>&1: 1 wiersz w pliku` | stderr nie trafia do pliku |
| `stderr z 2>&1: 2 wiersze w pliku` | stderr trafia do pliku |
| `kilka plików: 2 wiersze` | jedno wejście zapisane do dwóch plików |
| `kod bez pipefail: 0` | błąd polecenia zgubiony |
| `kod z pipefail: 1` | błąd polecenia widoczny |

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| zawsze kod 0 | brak `pipefail` | `set -o pipefail` |
| kod 141 po `\| head` | SIGPIPE | zaakceptuj jawnie albo ogranicz producenta |
| `PIPESTATUS` pokazuje tylko jeden element | odczyt po kolejnym poleceniu | odczytaj zaraz po potoku |
| log urwany w połowie | odbiorca za `tee` zamknął potok | nie ucinaj strumienia za `tee` |
| skrypt przerywa się na nieszkodliwym kodzie | `-e` z `pipefail` | `\|\| true` tam, gdzie błąd jest dozwolony |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tee` · danaco-id-0224 · plik `references/kody-wyjscia-i-pipefail.md`
