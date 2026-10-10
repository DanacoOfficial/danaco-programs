---
name: cat
description: "Wypisuje pliki na wyjście i skleja kilka plików w jeden strumień; z -ET pokazuje tabulatory i końce wierszy CRLF bez psucia polskich liter (uutils coreutils 0.10 na danaco-nexus). Sięgaj po ten skill, gdy trzeba podejrzeć krótki plik konfiguracyjny, skleić części pliku z powrotem, sprawdzić, czy plik z Windows ma końce CRLF albo tabulatory zamiast spacji, policzyć puste wiersze albo ponumerować wiersze do cytowania. Długi plik czytaj przez head, tail albo sed -n, nie przez cat."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0109
  program: cat
  dziedzina: dane
  plik: SKILL.md
  wersja-programu: "uutils coreutils 0.10.0"
---

# cat

`cat` wypisuje zawartość plików w podanej kolejności. Na serwerze to uutils coreutils 0.10.0
(Rust), `/danaco-nexus/danaco-programs/bin/cat` → `/usr/lib/cargo/bin/coreutils/cat`; wersja GNU
jest dostępna jako `gnucat`.

## Kiedy `cat`, a kiedy inny program

| Zadanie | Wybór |
|---|---|
| krótki plik w całości, sklejenie części | `cat` |
| początek albo koniec dużego pliku | `head`, `tail` |
| zakres wierszy ze środka | `sed -n '100,150p' plik` |
| numery wierszy z formatowaniem | `nl -b a` (albo `cat -n`) |
| podgląd z kolorowaniem składni | `bat` |

Wypisanie dużego logu w sesji agenta zalewa kontekst — najpierw `wc -l plik`, potem `head` albo `tail`.

## Najczęstsze wywołania

```bash
cat -ET plik.env                 # ^I = tabulator, ^M$ = koniec CRLF; polskie litery czytelne
cat -n plik.txt                  # numery wierszy (puste też numerowane)
cat -s plik.txt                  # ściska serie pustych wierszy do jednego
cat czesc_* > calosc.txt         # sklejenie części w kolejności nazw
```

## Pułapki

- `cat -A` pokazuje polskie litery jako sekwencje bajtów (`zażółć` → `zaM-EM-<M-CM-3…`), bo
  `-A` = `-vET`, a `-v` zamienia bajty spoza ASCII. Do plików UTF-8 używaj `cat -ET`.
- `cat a b > a` czyści `a`, zanim zostanie przeczytany (powłoka otwiera plik wyjściowy pierwsza).
  Sklejaj do nowego pliku, a potem `mv`.
- Sklejanie części po `split -d` jest poprawne dzięki sortowaniu nazw przez powłokę; przy sufiksach
  bez zer wiodących (`cz1`, `cz10`, `cz2`) kolejność się rozjedzie — tnij z `-d` albo `-a`.
- `cat plik | polecenie` to zbędny proces; `polecenie < plik` działa tak samo i nie maskuje błędu
  braku pliku w potoku bez `pipefail`.

## Przepisy

```bash przepis
printf 'klucz=wartość\tx\r\n' > plik.env
cat -ET plik.env
# oczekiwane: klucz=wartość^Ix^M$
```

```bash przepis
seq 1 10 > dane.txt
split -l 3 -d dane.txt cz_
cat cz_* > calosc.txt
cmp calosc.txt dane.txt && echo identyczne
# oczekiwane: identyczne
```

```bash przepis
printf 'a\n\n\n\nb\n' | cat -s | wc -l
# oczekiwane: 3
```

```bash przepis
printf 'pierwszy\n\ntrzeci\n' | cat -n | tail -n 1
# oczekiwane: 3	trzeci
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `cat` · danaco-id-0109 · plik `SKILL.md`
