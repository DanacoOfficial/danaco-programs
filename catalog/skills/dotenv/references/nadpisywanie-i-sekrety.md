---
skill: dotenv
danaco-id: danaco-id-0694
program: dotenv
plik: references/nadpisywanie-i-sekrety.md
temat: "Nadpisywanie zmiennych przy dotenv run i load_dotenv w Pythonie, opcja --no-override, ostrożność wobec sekretów"
---

# Nadpisywanie zmiennych i sekrety

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy program uruchomiony przez `dotenv run` widzi inną wartość zmiennej, niż się spodziewasz,
gdy ładujesz plik `.env` z poziomu Pythona albo gdy plik zawiera dane poufne.

## Spis treści

1. Reguła nadpisywania w poleceniu
2. Opcja --no-override
3. Reguła w bibliotece Pythona
4. Zestawienie
5. Sekrety
6. Kontrola bez ujawniania wartości
7. Typowe błędy

## 1. Reguła nadpisywania w poleceniu

Podpolecenie `run` domyślnie nadpisuje zmienne już ustawione w środowisku wartościami z pliku. Jeśli powłoka ma
`A=zewn`, a plik zawiera `A=1`, uruchamiany program zobaczy `1`.

## 2. Opcja --no-override

Opcja `--no-override` zachowuje wartości już obecne w środowisku. Przy tych samych danych program zobaczy `zewn`.
Opcja stoi po podpoleceniu `run`, przed uruchamianym poleceniem:

```
A=zewn dotenv -f .env.t run --no-override sh -c 'echo $A'
```

Dla zmiennych, których w środowisku nie było, `--no-override` nic nie zmienia: wartość z pliku zostaje użyta.

## 3. Reguła w bibliotece Pythona

W bibliotece python-dotenv `load_dotenv()` domyślnie nie nadpisuje istniejących zmiennych (`override=False`),
a `load_dotenv(override=True)` nadpisuje je. Różni się to od domyślnej reguły polecenia `run`, co bywa źródłem
zaskoczeń. Biblioteka jest w środowisku `narzedzia`; uruchamiaj ją interpreterem
`/danaco-nexus/danaco-programs/code/python/srodowiska/narzedzia/bin/python`.

## 4. Zestawienie

| Sposób ładowania | Gdy zmienna już istnieje w środowisku |
|---|---|
| `dotenv run` | wartość z pliku wygrywa |
| `dotenv run --no-override` | wartość ze środowiska wygrywa |
| `load_dotenv()` w Pythonie | wartość ze środowiska wygrywa |
| `load_dotenv(override=True)` | wartość z pliku wygrywa |

Wybierając sposób, ustal, które źródło ma pierwszeństwo, i zapisz to w opisie zadania.

## 5. Sekrety

Plik `.env` bywa miejscem na hasła i klucze. Zasady:

1. Wartości sekretów nie trafiają na ekran, do logów, do rozmowy ani do repozytorium.
2. Podpolecenia `list` i `get` wypisują wartości, więc nie używa się ich na plikach z sekretami tam, gdzie wynik
   jest rejestrowany.
3. Plik z sekretami trzymaj z prawami 0600 w katalogu projektu, nie w katalogu domowym i nie w repozytorium.
4. Do szyfrowanych plików sekretów służy `sops`, do automatycznego ładowania przy wejściu do katalogu `direnv`.

## 6. Kontrola bez ujawniania wartości

Do sprawdzenia, czy klucz jest w pliku, użyj skryptów paczki, które wypisują wyłącznie nazwy:

```
bash $SKILL_DIR/scripts/klucze-env.sh .env
bash $SKILL_DIR/scripts/porownaj-klucze.sh .env.wzor .env
```

Drugi skrypt zestawia plik wzorcowy (same nazwy kluczy) z plikiem roboczym i wypisuje brakujące oraz nadmiarowe
klucze. Wartości nie są nigdzie wypisywane.

## 7. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| program widzi starą wartość | użyto `--no-override` lub `load_dotenv()` | zmień sposób ładowania |
| program widzi nową wartość zamiast środowiskowej | `run` nadpisuje | `--no-override` |
| sekret w logu | `list` lub `get` | skrypt paczki wypisujący nazwy |
| plik z sekretem w repozytorium | brak wykluczenia | usuń z repozytorium, rotuj sekret |
| `ModuleNotFoundError: dotenv` | zły interpreter | interpreter środowiska `narzedzia` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `dotenv` · danaco-id-0694 · plik `references/nadpisywanie-i-sekrety.md`
