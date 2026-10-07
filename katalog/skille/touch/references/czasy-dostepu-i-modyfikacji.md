---
skill: touch
danaco-id: danaco-id-0353
program: touch
plik: references/czasy-dostepu-i-modyfikacji.md
temat: "Które czasy pliku zmienia touch: -a, -m, bez opcji; ctime; zachowywanie czasów przy kopiowaniu; granice czasu jako dowodu"
---

# Czasy dostępu i modyfikacji w touch

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy chcesz zmienić tylko czas modyfikacji albo tylko dostępu, gdy dziwi cię, że `touch`
zmienił dwa czasy naraz, albo gdy zachowujesz czasy przy kopiowaniu plików.

## Spis treści

1. Trzy czasy pliku
2. Domyślne zachowanie touch
3. Opcje -m i -a
4. Pomiar skryptem pokaz-czasy.sh
5. Czas zmiany i-węzła
6. Zachowanie czasów przy kopiowaniu
7. Czas jako dowód
8. Typowe błędy

## 1. Trzy czasy pliku

| Czas | Znaczenie | Zmienia go touch |
|---|---|---|
| modyfikacji (mtime) | ostatnia zmiana zawartości | tak |
| dostępu (atime) | ostatni odczyt | tak |
| zmiany i-węzła (ctime) | ostatnia zmiana metadanych | nie da się ustawić; zmienia się sam przy każdej zmianie |

## 2. Domyślne zachowanie touch

`touch plik` i `touch -d data plik` zmieniają oba czasy: dostępu i modyfikacji. Z tego powodu samo `touch`
nie nadaje się, gdy ma zostać zachowany czas dostępu.

## 3. Opcje -m i -a

| Opcja | Zmienia |
|---|---|
| `-m` | tylko czas modyfikacji |
| `-a` | tylko czas dostępu |

Przykład: `touch -m -d '2026-02-02 00:00' plik` ustawia tylko mtime; atime pozostaje taki, jaki był.

## 4. Pomiar skryptem pokaz-czasy.sh

```
bash $SKILL_DIR/scripts/pokaz-czasy.sh
```

Skrypt tworzy plik w katalogu tymczasowym i wykonuje cztery kroki, wypisując po każdym `dostęp / modyfikacja`
(daty w UTC):

| Krok | Dostęp | Modyfikacja |
|---|---|---|
| `touch -d 2026-01-01` | 2026-01-01 | 2026-01-01 |
| `touch -m -d 2026-02-02` | 2026-01-01 | 2026-02-02 |
| `touch -a -d 2026-03-03` | 2026-03-03 | 2026-02-02 |
| `touch -d 2026-04-04` | 2026-04-04 | 2026-04-04 |

Wnioski: `-m` i `-a` zmieniają po jednym czasie, a bez nich zmieniają się oba.

## 5. Czas zmiany i-węzła

`ctime` nie da się ustawić poleceniem `touch`. Zmienia się przy każdej zmianie metadanych (prawa, nazwa,
dowiązania) i zawartości. Dlatego `ctime` jest wiarygodniejszym śladem zmiany niż `mtime`. Odczyt:
`stat -c %z plik`.

## 6. Zachowanie czasów przy kopiowaniu

- `cp` bez `-a` nadaje kopii bieżący czas; narzędzia porównujące czasy (`make`, `rsync` bez `-c`) uznają
  wszystko za nowe.
- `cp -a` zachowuje czasy, prawa i dowiązania.
- Po kopiowaniu bez `-a` możesz skopiować czasy: `touch -r zrodlo kopia`.

## 7. Czas jako dowód

Czas modyfikacji da się ustawić dowolnie przez `touch -d`, więc nie dowodzi, kiedy plik powstał ani czy
jego treść się nie zmieniła. Do niezmienności treści służą sumy `sha256sum`. Zmiana czasu pliku w
dokumentacji zadania wymaga uzasadnienia (kto, po co, jaka data).

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| atime zmienił się mimo `touch -m` | inny proces odczytał plik albo ustawienia systemu plików | nie polegaj na atime |
| ctime inne niż ustawiony mtime | ctime nie da się ustawić | to oczekiwane |
| kopia ma bieżący czas | `cp` bez `-a` | `cp -a` albo `touch -r` |
| czas starszy niż limit sprzątania | brak odświeżenia | `touch` i przeniesienie wyniku do projektu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `touch` · danaco-id-0353 · plik `references/czasy-dostepu-i-modyfikacji.md`
