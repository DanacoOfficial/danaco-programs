---
name: radamsa
description: "Generuje zniekształcone warianty plików i strumieni (JSON, XML, CSV, konfiguracje, formaty binarne) do testów odporności parserów, CLI i API, bez kompilacji i bez pojęcia o pokryciu kodu (Radamsa 0.8a). Mutatory celują w wartości graniczne typów, duplikują i obcinają fragmenty, mieszają separatory; to samo ziarno -s daje identyczny wynik, więc trafienie da się odtworzyć. Używaj, gdy pada: zmutowane dane testowe z przykładu, test odporności API na złe wejście, zbiór złośliwych plików regresyjnych, ziarna startowe dla fuzzera z pokryciem. Fuzzing sterowany pokryciem to afl-fuzz lub jazzer."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie radamsa; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-1051
  program: radamsa
  dziedzina: testy
  plik: SKILL.md
  wersja-programu: "0.8a"
---

# radamsa — mutator danych wejściowych do testów odporności

`radamsa` bierze przykładowy plik (albo strumień), miesza go serią sprawdzonych mutatorów —
duplikacja fragmentu, podmiana liczby na wartość graniczną typu (na przykład 2⁶³), obcięcie,
powtórzenie bajtu, zamiana separatorów — i zapisuje zniekształcone warianty. Nie kompiluje celu i
nie zna jego pokrycia kodu: to najszybszy pierwszy krok testu odporności dowolnego programu, który
czyta plik lub stdin.

## 1. Kiedy użyć, a kiedy innego programu

| Zadanie | Program |
|---|---|
| zmutowane warianty pliku dla dowolnego programu | `radamsa` |
| fuzzing sterowany pokryciem kodu natywnego (C/C++) | `afl-fuzz` |
| fuzzing kodu JVM (Java, Kotlin) | `jazzer` |
| testy API z kontraktu OpenAPI | `schemathesis` |

`radamsa` sam nie wykrywa awarii — podajesz jego wyniki programowi w pętli i sprawdzasz kod wyjścia
(kod powyżej 128 oznacza zabicie sygnałem, czyli prawdziwą awarię, nie zwykły błąd walidacji).

## 2. Opcje istotne w praktyce

| Opcja | Działanie |
|---|---|
| `-n LICZBA` / `-n inf` | ile wariantów wygenerować (bez `-n` jeden wariant na stdout) |
| `-o WZORZEC` | wzorzec nazwy pliku: `%n` numer, `%s` ziarno; `-` stdout; katalog musi istnieć |
| `-s, --seed LICZBA` | ziarno generatora — to samo ziarno daje identyczny wynik |
| `-m LISTA` | które mutatory włączyć (`radamsa -l` wypisuje listę z opisem) |
| `-p LISTA` | wzorzec kolejności mutacji (`od` jedna, `nd` kilka naraz) |
| `-r` | rekurencyjnie po podkatalogach wejścia |

## 3. Powtarzalność i raport

Bez `-s` radamsa losuje ziarno z czasu i PID, więc każde uruchomienie daje inne dane. Do odtworzenia
błędu zawsze zapisuj ziarno razem z plikiem, który spowodował awarię — bez tego nie powtórzysz
scenariusza. W zestawie regresyjnym trzymaj konkretne zniekształcone pliki (nie samą komendę), bo są
one niezależne od wersji narzędzia.

## 4. Przepisy

Uruchamiaj w pustym katalogu.

### Przepis 1: wersja

```bash przepis
radamsa --version
# oczekiwane: Radamsa 0.8a
```

### Przepis 2: powtarzalność przez ziarno

```bash przepis
echo '{"kwota":100,"pozycje":[1,2,3]}' > wzor.json
radamsa -s 42 -n 1 wzor.json > w1.out
radamsa -s 42 -n 1 wzor.json > w2.out
[ "$(sha256sum < w1.out)" = "$(sha256sum < w2.out)" ] && echo identyczne
# oczekiwane: identyczne
```

### Przepis 3: wiele wariantów do plików

```bash przepis
echo '{"kwota":100,"pozycje":[1,2,3]}' > wzor.json
mkdir -p warianty
radamsa -s 1 -n 5 -o 'warianty/%n.json' wzor.json
echo "plikow=$(ls warianty | wc -l)"
# oczekiwane: plikow=5
```

### Przepis 4: wariant różni się od wzorca

```bash przepis
echo '{"kwota":100,"pozycje":[1,2,3]}' > wzor.json
radamsa -s 7 -n 1 wzor.json > zmutowany.json
[ "$(sha256sum < wzor.json)" != "$(sha256sum < zmutowany.json)" ] && echo zmutowany
# oczekiwane: zmutowany
```

### Przepis 5: mutacja strumienia (stdin) i pętla fuzzująca

```bash przepis
printf '{"a":1,"b":[1,2,3]}' | radamsa -s 3 > probka.json
test -s probka.json && echo niepusty
# oczekiwane: niepusty
```

Wzorzec harnessu bez kompilacji: w pętli generuj wariant z kolejnym ziarnem, podaj go programowi
(`jq . < probka.json`, własny skrypt, binarka) i sprawdzaj kod wyjścia; kod powyżej 128 to awaria.

## 5. Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| każde uruchomienie daje inne dane | brak `-s` | ustaw ziarno i zapisz je z plikiem |
| `-o 'kat/%n.json'` nic nie zapisuje | katalog nie istnieje | utwórz katalog przed uruchomieniem |
| radamsa „nic nie znalazł” | sama nie uruchamia celu | podaj wyniki programowi i sprawdzaj kod wyjścia |
| pętla fuzzująca zgłasza tylko błędy składni | sprawdzasz walidację, nie awarię | reaguj na kod wyjścia powyżej 128 |

## 6. Weryfikacja wyniku

1. `radamsa --version` wypisuje `Radamsa 0.8a`.
2. To samo ziarno daje bajtowo identyczny wynik; różne wejście daje różne warianty.
3. W teście odporności liczy się kod wyjścia celu, nie sama liczba wygenerowanych plików.

## Pliki paczki

- `references/mutowanie-a-pokrycie.md` — gdy wybierasz między radamsa a fuzzerem z pokryciem dla parsera z głębokim błędem.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `radamsa` · danaco-id-1051 · plik `SKILL.md`
