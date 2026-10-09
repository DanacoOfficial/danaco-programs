---
name: bat
description: "bat 0.26.1: wyświetla pliki z podświetlaniem składni (183 języki), numerami linii, znacznikami zmian git, zakresami linii z kontekstem i widocznymi znakami niedrukowalnymi. W potoku działa jak cat (czysty tekst), z -n dodaje numery, z --decorations=always i --color=always pełny wygląd. Sięgaj po bat przy „pokaż fragment pliku z numerami przy analizie błędu” (plik:linia z kompilatora, testu, lintera), „które linie zmieniły się względem git”, „znajdź tabulatory, CRLF i twarde spacje”, „podgląd w fzf”. Agent zawsze dodaje --paging=never (bez niego uruchomi się pager), do raportów --color=never bez -H, a do dokładnego odtworzenia wcięć --tabs=0. Przetwarzanie tekstu w potoku to cat i sed, diff dwóch wersji delta i difft."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program bat: MIT lub Apache-2.0 do wyboru"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-kod, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0637
  program: bat
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "0.26.1"
---

# bat — podgląd plików z podświetlaniem i numerami linii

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

`bat` czyta pliki albo standardowe wejście, rozpoznaje język po rozszerzeniu, nazwie lub pierwszej linii i wypisuje treść z:

- podświetlaniem składni (183 języki według `bat -L`);
- numerami linii, nagłówkiem z nazwą i rozmiarem pliku oraz siatką;
- znacznikami zmian względem git w lewym marginesie;
- zakresami linii z kontekstem i podświetleniem wskazanych linii;
- widocznymi znakami specjalnymi (tabulator, spacja, CRLF, NUL).

Najważniejsza cecha w pracy agenta: gdy wyjście nie jest terminalem (potok, plik, przechwycenie przez narzędzie), bat przechodzi w tryb „jak cat”.
Nie ma wtedy kolorów, numerów, nagłówków ani pagera.
Numery w potoku daje `-n`, a pełny wygląd `--decorations=always` i `--color=always`.

### Kiedy użyć `bat`

- błąd wskazuje `plik:linia` (kompilator, test, linter) i trzeba pokazać fragment z numerami;
- trzeba zobaczyć, które linie pliku zmieniły się względem git, bez pełnego diffa;
- szukasz problemów niewidocznych: tabulatory zamiast spacji, CRLF, spacje na końcu, bajty NUL;
- podgląd plików w `fzf` i ładne wyświetlanie dla człowieka w terminalu.

### Kiedy nie używać

- Przetwarzanie tekstu w potoku: `cat`, `sed`.
- Różnice dwóch wersji z treścią usuniętych linii: `delta`, `difft`.
- Kolorowanie do HTML lub dokumentów: `pygmentize`.
- Szukanie w treści z numerami linii: `rg -n`.

## 2. Kiedy inny program

| Zadanie | Narzędzie | Uwaga |
|---|---|---|
| przetwarzanie tekstu w potoku | `cat`, `head`, `tail`, `sed -n` | szybsze, bat w potoku i tak działa jak cat |
| przewijanie długich plików przez człowieka | `less` | bat używa go jako pagera w terminalu |
| czytelny diff dwóch wersji | `delta` | pokazuje treść usuniętych linii |
| diff strukturalny rozumiejący składnię | `difft` | |
| kolorowanie do HTML, LaTeX, RTF | `pygmentize` | bat koloruje tylko w terminalu (ANSI) |
| szukanie w treści | `rg -n` | numery linii w wyniku |
| renderowanie Markdown | `pandoc` | bat tylko koloruje źródło |
| wybór pliku do pokazania | `fd`, `fzf` | bat jako podgląd |

## 3. Instalacja i ścieżki na serwerze

| Co | Wartość |
|---|---|
| Polecenie w `PATH` | `/danaco-nexus/danaco-programs/bin/bat` |
| Wersja | 0.26.1 |
| Plik konfiguracji | `~/.config/bat/config` (nie istnieje) |
| Cache składni i motywów | `/danaco-nexus/danaco-cache/konta/$USER/xdg/bat` (nie istnieje, dopóki nie zbudujesz własnego) |
| Diagnostyka | `bat --diagnostic` |
| Opis w rejestrze | `danaco-id-0637`, dział `kod` |

### Gdzie działa

- Program działa na danaco-nexus, lokalnie i bez sieci.
- Uruchamiasz go po nazwie w Bash albo przez narzędzie `uruchom` serwera MCP `danaco-kod`.
- Przy zwykłym wyświetlaniu bat niczego nie zapisuje.
- Własne składnie i motywy wymagają `bat cache --build`; wynik zapisuj w `$TMPDIR` lub w katalogu projektu i wskazuj zmienną `BAT_CACHE_PATH`.
- Konfigurację trzymaj w pliku projektu lub w `$TMPDIR` i wskazuj zmienną `BAT_CONFIG_PATH`.

## 4. Opcje i wzorce wywołań

```
bat [OPCJE] [PLIK …]
bat cache --build | --clear
```

| Opcja | Znaczenie |
|---|---|
| `--paging=never` (`-P`) | wyłącza pager; zawsze dodawaj w pracy agenta |
| `-n` | numery linii |
| `-r N:M` | zakres linii; `N::K` to linia N z kontekstem K |
| `-A` | znaki niedrukowalne |
| `-d` | linie zmienione względem git |
| `-l JĘZYK` | wymusza język |
| `--tabs=0` | zachowuje oryginalne tabulatory |
| `--decorations=always` | dekoracje także w potoku |
| `--color=never` | bez kodów ANSI |
| `--strip-ansi=always` | usuwa kody ANSI z wejścia |

Pełny przegląd opcji, zakresy i styl: `references/opcje-zakresy-i-styl.md`.
Znaki niewidoczne, git, własne składnie i wydajność: `references/znaki-git-skladnie-i-wydajnosc.md`.

### Wzorce wywołań

Fragment wokół linii z komunikatu błędu:

```
bat --paging=never -n -r 35::1 plik.py
```

Zakres z numerami:

```
bat --paging=never -n --line-range 40:80 plik.py
```

Znaki niewidoczne:

```
bat --paging=never -A plik.txt
```

Zgłoszenia lintera z kontekstem (skrypt paczki):

```
staticcheck ./... | bash scripts/kontekst-zgloszen.sh -k 2
```

### Skrypt paczki

`scripts/kontekst-zgloszen.sh` czyta zgłoszenia w formacie `plik:linia:kolumna: komunikat` i dla każdego pokazuje fragment pliku z numerami.

| Opcja skryptu | Znaczenie |
|---|---|
| `-k LICZBA` | liczba wierszy kontekstu po obu stronach (domyślnie 1) |
| `-m LICZBA` | najwyższa liczba pokazywanych zgłoszeń (domyślnie 20) |

## 5. Zasady pracy

- **Zawsze `--paging=never`.** Bez niego w terminalu uruchamia się pager i czeka na klawisz.
- **Do potoku `--color=never`.** Przy `--color=always` kody ANSI trafiają do potoku.
- **Numery w potoku daje `-n`.** Pełny wygląd wymaga `--decorations=always`.
- **Wcięcia kopiuj z `--tabs=0` albo czystego wyjścia.** Z numerami tabulatory są rozwijane do spacji.
- **W raportach bez `-H`.** Podświetlenie linii koloruje tło kodami ANSI nawet przy `--color=never`.
- **Język podawaj dla standardowego wejścia.** `-l` lub `--file-name`.
- **Nieznane pliki sprawdź `file`.** W potoku bat przepuszcza binaria jak cat.
- **Zmiany git: bat dla orientacji, `delta` dla treści.** `--diff` nie pokazuje usuniętych linii.

### Jak działa program

1. Bat wczytuje plik albo standardowe wejście.
2. Rozpoznaje język i ładuje składnię z cache.
3. Sprawdza, czy wyjście jest terminalem; jeśli nie, wyłącza dekoracje, kolory i pager.
4. Stosuje zakres linii, styl i motyw.
5. Wypisuje wynik.

## 6. Przepisy

Przepisy używają pliku próbnego paczki `assets/przyklad.py` (20 wierszy; w wierszu 7 jest `wynik = wynik + wartosc`).

### 6.1. Próba działania z rejestru

```bash przepis
bat --version > /dev/null 2>&1 && echo bat-dziala
# oczekiwane: bat-dziala
```

### 6.2. Wersja programu

```bash przepis
bat --version | awk '{print $2}'
# oczekiwane: 0.26.1
```

### 6.3. Fragment wokół linii z kontekstem

```bash przepis
bat --paging=never -n -r 7::1 /danaco-nexus/danaco-programs/katalog/skille/bat/assets/przyklad.py | awk 'END {print "wierszy: " NR}'
# oczekiwane: wierszy: 3
```

### 6.4. Dwie ostatnie linie

```bash przepis
bat --paging=never -n -r -2: /danaco-nexus/danaco-programs/katalog/skille/bat/assets/przyklad.py | awk 'END {print "wierszy: " NR}'
# oczekiwane: wierszy: 2
```

### 6.5. W potoku bat działa jak cat

```bash przepis
bat --paging=never /danaco-nexus/danaco-programs/katalog/skille/bat/assets/przyklad.py | cmp -s - /danaco-nexus/danaco-programs/katalog/skille/bat/assets/przyklad.py && echo identyczny
# oczekiwane: identyczny
```

### 6.6. Sam styl w potoku nic nie zmienia

```bash przepis
bat --paging=never --style=numbers,header /danaco-nexus/danaco-programs/katalog/skille/bat/assets/przyklad.py | cmp -s - /danaco-nexus/danaco-programs/katalog/skille/bat/assets/przyklad.py && echo bez-zmian
# oczekiwane: bez-zmian
```

### 6.7. Pełny wygląd z nagłówkiem

```bash przepis
bat --paging=never --decorations=always --color=never --style=full -r 7:8 /danaco-nexus/danaco-programs/katalog/skille/bat/assets/przyklad.py --terminal-width 70 | awk '/File:/ {print "naglowek-z-nazwa"}'
# oczekiwane: naglowek-z-nazwa
```

### 6.8. Tabulator rozwijany do spacji

```bash przepis
printf 'a\tb\n' > tab.txt
bat --paging=never -n tab.txt | awk '/\t/ {n++} END {print (n > 0) ? "tabulator-zachowany" : "tabulator-rozwiniety"}'
# oczekiwane: tabulator-rozwiniety
```

### 6.9. Opcja --tabs=0 zachowuje tabulator

```bash przepis
printf 'a\tb\n' > tab.txt
bat --paging=never -n --tabs=0 tab.txt | awk '/\t/ {n++} END {print (n > 0) ? "tabulator-zachowany" : "tabulator-rozwiniety"}'
# oczekiwane: tabulator-zachowany
```

### 6.10. Znaki niewidoczne

```bash przepis
printf 'a\tb  \r\n' > znaki.txt
bat --paging=never -A znaki.txt | awk '/├─┤b··␍␊/ {print "znaki-widoczne"}'
# oczekiwane: znaki-widoczne
```

### 6.11. Standardowe wejście z nazwą pliku

```bash przepis
printf 'SELECT 1;\n' | bat --paging=never --file-name zapytanie.sql --decorations=always --color=never | awk '/File:/ {print "nazwa-z-wejscia"}'
# oczekiwane: nazwa-z-wejscia
```

### 6.12. Usuwanie kodów ANSI z wejścia

```bash przepis
printf '\033[31mczerwony\033[0m\n' | bat --paging=never --strip-ansi=always -n | awk '/czerwony/ && index($0, "\033") == 0 {print "ansi-usuniete"}'
# oczekiwane: ansi-usuniete
```

### 6.13. Numery z pliku konfiguracji

```bash przepis
printf -- '--style=numbers\n' > bat.conf
BAT_CONFIG_PATH=bat.conf bat --paging=never --decorations=always --color=never -r 1:1 /danaco-nexus/danaco-programs/katalog/skille/bat/assets/przyklad.py | awk '/^ *1 / {print "numer-z-konfiguracji"}'
# oczekiwane: numer-z-konfiguracji
```

### 6.14. Liczba motywów wbudowanych

```bash przepis
bat --list-themes | awk 'END {print NR}'
# oczekiwane: 28
```

### 6.15. Kontekst zgłoszenia lintera

```bash przepis
printf '%s\n' "/danaco-nexus/danaco-programs/katalog/skille/bat/assets/przyklad.py:7:1: uwaga" | bash /danaco-nexus/danaco-programs/katalog/skille/bat/scripts/kontekst-zgloszen.sh | awk '/wynik = wynik \+ wartosc/ {print "kontekst-pokazany"}'
# oczekiwane: kontekst-pokazany
```

### 6.16. Zmiany względem git

```bash przepis-bez-uruchomienia
# powód: wymaga repozytorium git z niezatwierdzonymi zmianami
bat --paging=never --diff --decorations=always --color=never konfig.py
```

### 6.17. Podgląd w fzf

```bash przepis-bez-uruchomienia
# powód: fzf działa interaktywnie w terminalu
fd -t f | fzf --preview 'bat --color=always --style=numbers --line-range :200 {}'
```

## 7. Najczęstsze pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| polecenie czeka na klawisz | pager `less` w terminalu | `--paging=never` albo `-P` |
| brak kolorów i numerów w wyniku | wyjście nie jest terminalem | `-n`, `--decorations=always`, `--color=always` |
| `--style=…` nie działa w potoku | dekoracje wyłączone | `--decorations=always` |
| wcięcia różnią się od oryginału | rozwijanie tabulatorów przy numerach | `--tabs=0` lub czyste wyjście |
| polskie litery jako `\u{17c}` | `-A` pokazuje nie-ASCII jako kody | `cat -A` lub `rg` do wykrycia CRLF i tabulatorów |
| `[48;5;236m` w raporcie | `-H` koloruje tło mimo `--color=never` | nie używaj `-H` poza terminalem |
| `--diff` pusty mimo zmian | zmiany dodane do indeksu | `git diff --cached` lub `delta` |
| nieznana składnia przy `-m` | podano rozszerzenie zamiast nazwy | nazwa z `bat -L` |
| wolno na dużym pliku z kolorami | analiza składni od początku pliku | bez kolorów, `sed -n`, `head` |
| binarny śmietnik w potoku | bat przepuszcza bajty | `file`, `--decorations=always`, `xxd` |

## 8. Weryfikacja wyniku

- Polecenie nie czeka na klawisz (podano `--paging=never`).
- Wynik przeznaczony do raportu nie zawiera kodów ANSI.
- Numery linii zgadzają się z komunikatem błędu.
- Wcięcia skopiowane do poprawki są oryginalne (`--tabs=0`).
- Język standardowego wejścia podano jawnie.
- Dla zmian git użyto `delta`, jeśli potrzebna jest treść usuniętych linii.
- Nieznane pliki sprawdzono poleceniem `file`.
- Cache i konfiguracja leżą w `$TMPDIR` lub w katalogu projektu.

## 9. Licencja programu

`bat` jest udostępniany na licencji MIT lub Apache-2.0 do wyboru.
Pliki `LICENSE-MIT` i `LICENSE-APACHE` leżą obok programu.
Licencja zezwala na dowolne użycie, w tym komercyjne.

Licencje wbudowanych składni i motywów wypisuje polecenie `bat --acknowledgements`.

## 10. Procedury krok po kroku

### 10.1. Pokazanie miejsca błędu

1. Odczytaj `plik:linia` z komunikatu kompilatora, testu lub lintera.
2. Uruchom `bat --paging=never -n -r LINIA::3 plik`.
3. Przeczytaj fragment i kontekst.
4. Kilka miejsc naraz: powtórz `-r` dla każdego.

### 10.2. Kontekst dla wszystkich zgłoszeń lintera

1. Uruchom linter w formacie `plik:linia:kolumna: komunikat`.
2. Przekaż wynik do `scripts/kontekst-zgloszen.sh`.
3. Ogranicz liczbę zgłoszeń opcją `-m`.
4. Zwiększ kontekst opcją `-k`, jeśli fragment jest za krótki.

### 10.3. Szukanie niewidocznych znaków

1. Uruchom `bat --paging=never -A plik`.
2. Szukaj `├─┤` (tabulator), `·` (spacja na końcu), `␍` (CRLF), `␀` (NUL).
3. Do samych końców linii użyj `cat -A` lub `rg -n '\r$'`.
4. Popraw plik i powtórz sprawdzenie.

### 10.4. Zmiany względem git

1. Uruchom `bat --paging=never --diff --decorations=always --color=never plik`.
2. Odczytaj znaczniki `+`, `~`, `_`.
3. Pamiętaj, że porównanie idzie względem indeksu git.
4. Treść usuniętych linii obejrzyj w `delta` lub `git diff`.

### 10.5. Fragment do raportu

1. Użyj `--decorations=always --color=never --style=header,numbers`.
2. Ustaw `--terminal-width` na szerokość raportu.
3. Nie używaj `-H`.
4. Wklej wynik do raportu.

### 10.6. Standardowe wejście z potoku

1. Podaj język: `-l python` albo nazwę: `--file-name nazwa.sql`.
2. Dodaj `-n` dla numerów.
3. Uruchom polecenie w potoku.

### 10.7. Plik o nietypowym rozszerzeniu

1. Wskaż język opcją `-l`.
2. Albo przypisz składnię: `-m '*.build:Python'`.
3. Nazwę składni sprawdź w `bat -L`.

### 10.8. Własna konfiguracja

1. Zapisz opcje, po jednej w linii, w pliku w `$TMPDIR` lub w projekcie.
2. Wskaż plik zmienną `BAT_CONFIG_PATH`.
3. Pamiętaj, że wiersz poleceń i `BAT_STYLE` mają pierwszeństwo przed plikiem.

### 10.9. Własna składnia

1. Przygotuj plik `.sublime-syntax` w katalogu `syntaxes` źródła.
2. Zbuduj cache: `bat cache --build --source ŹRÓDŁO --target CEL`.
3. Wskaż cache zmienną `BAT_CACHE_PATH`.
4. Sprawdź listę języków `bat -L`.

### 10.10. Duży plik

1. Dla logów i zrzutów użyj `--color=never` albo `sed -n`.
2. Zakres z końca dużego pliku też wymaga analizy składni, gdy włączone są kolory.
3. Dla plików binarnych najpierw `file`.

### 10.11. Podgląd w wyszukiwaniu plików

1. Połącz `fd` z `fzf`.
2. Ustaw podgląd `bat --color=always --style=numbers --line-range :200 {}`.
3. Używaj tego tylko interaktywnie, dla człowieka w terminalu.

### 10.12. Sprzątanie

1. Usuń pliki próbne z `$TMPDIR` poleceniem `rm`.
2. Usuń cache zbudowany w `$TMPDIR`, jeśli nie jest potrzebny.

## 11. Słownik pojęć

| Pojęcie | Znaczenie |
|---|---|
| podświetlanie składni | kolorowanie elementów języka programowania |
| dekoracje | numery, nagłówek, siatka, znaczniki zmian |
| pager | program przewijający wynik, np. `less` |
| zakres `N::K` | linia N z K liniami kontekstu |
| ANSI | kody sterujące kolorami w terminalu |
| CRLF | zakończenie linii typowe dla Windows |
| NUL | bajt zerowy |
| indeks git | obszar zmian dodanych poleceniem `git add` |
| składnia | opis języka do podświetlania (`.sublime-syntax`) |
| motyw | zestaw kolorów podświetlania |

## 12. Najczęstsze pytania

**Czy bat zapisuje pliki?**
Nie przy zwykłym wyświetlaniu. Zapisuje tylko przy `bat cache --build`.

**Dlaczego wynik w potoku nie ma kolorów ani numerów?**
Poza terminalem bat działa jak cat. Dodaj `-n`, `--decorations=always` lub `--color=always`.

**Jak uniknąć pagera?**
`--paging=never` albo `-P`.

**Jak pokazać linię z kontekstem?**
`-r N::K`, np. `-r 35::1`.

**Jak skopiować wcięcia bez zmian?**
Użyj `--tabs=0` albo wyjścia bez numerów.

**Jak znaleźć tabulatory i CRLF?**
Opcją `-A`.

**Czy `--diff` pokazuje usunięte linie?**
Nie. Pokazuje tylko znacznik w miejscu usunięcia. Treść daje `delta` lub `git diff`.

**Dlaczego `--diff` jest pusty?**
Zmiany są już dodane do indeksu git.

**Jak wskazać język dla standardowego wejścia?**
`-l python` albo `--file-name nazwa.sql`.

**Jak ustawić własne opcje?**
W pliku wskazanym zmienną `BAT_CONFIG_PATH`.

**Ile motywów ma bat?**
W wersji 0.26.1 jest ich 28.

**Dlaczego duży plik z kolorami jest wolny?**
Bat analizuje składnię od początku pliku. Wyłącz kolory albo użyj `sed -n`.

**Czy bat chroni przed plikami binarnymi w potoku?**
Nie. Sprawdź plik poleceniem `file`.

## 13. Lista kontrolna przed oddaniem

- [ ] Każde wywołanie ma `--paging=never`.
- [ ] Wynik do raportu nie zawiera kodów ANSI.
- [ ] Nie użyto `-H` poza terminalem.
- [ ] Numery linii zgadzają się z komunikatem błędu.
- [ ] Wcięcia kopiowano z `--tabs=0`.
- [ ] Język standardowego wejścia podano jawnie.
- [ ] Zmiany git sprawdzono także w `delta`, jeśli potrzebna jest treść.
- [ ] Nieznane pliki sprawdzono poleceniem `file`.
- [ ] Cache i konfiguracja leżą w `$TMPDIR` lub w projekcie.
- [ ] Pliki próbne usunięto poleceniem `rm`.

## 14. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/opcje-zakresy-i-styl.md](references/opcje-zakresy-i-styl.md) | gdy potrzebujesz pełnej listy opcji, składni zakresu, stylu, motywu lub konfiguracji |
| [references/znaki-git-skladnie-i-wydajnosc.md](references/znaki-git-skladnie-i-wydajnosc.md) | gdy szukasz niewidocznych znaków, oglądasz zmiany git, dodajesz składnię albo plik jest duży |
| [scripts/kontekst-zgloszen.sh](scripts/kontekst-zgloszen.sh) | gdy chcesz pokazać fragment pliku dla każdego zgłoszenia lintera |
| [assets/przyklad.py](assets/przyklad.py) | plik próbny do przepisów |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `bat` · danaco-id-0637 · plik `SKILL.md`
