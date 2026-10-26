---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/sekrety-w-dzienniku.md
temat: "Sekrety w dzienniku systemd: gdzie się pojawiają, jak je maskować przed raportem, czego nie zapisywać do plików"
---

# Sekrety w dzienniku

## Kiedy czytać ten plik

Zawsze przed wklejeniem wyniku `journalctl` do raportu, rozmowy, pliku lub zgłoszenia. Wartości sekretów
nigdy nie trafiają na ekran ani do plików poza miejscami o prawach 0600.

## 1. Gdzie dziennik zawiera sekrety

| Źródło | Co bywa w wierszu |
|---|---|
| `sudo[PID]: konto : ... COMMAND=...` | pełny wiersz polecenia z hasłem, tokenem, kluczem w argumentach (`--password`, `-p`, `TOKEN=...`) |
| wiersze `sshd` | nazwy kont, adresy, odciski kluczy (nie klucze prywatne) |
| usługi piszące na stdout | nagłówki `Authorization`, ciasteczka, URL z `user:hasło@`, zrzuty konfiguracji |
| narzędzia z `systemd-cat`, skrypty | wszystko, co skrypt wypisze, w tym zmienne środowiska |
| ślady błędów | zrzuty zapytań SQL z danymi, parametry połączenia (`postgres://user:haslo@host`) |
| kontenery (`docker`, `containerd`) | zmienne środowiskowe kontenera przy błędzie startu |

Sekrety są też w polach innych niż `MESSAGE`: `_CMDLINE`, `_EXE`, `COMMAND` w `-o verbose` i `-o json`.
Ograniczaj pola (`--output-fields=`) i unikaj `-o verbose` w raportach.

## 2. Zasada pracy

1. Wszystko, co opuszcza tę sesję (raport, odpowiedź, plik), przechodzi przez maskę:

```bash
sudo journalctl -q --no-pager --since "-10min" -o short-iso | bash $SKILL_DIR/scripts/maskuj-sekrety.sh | cut -c1-220
```

2. Maska to siatka, nie gwarancja. Po niej przeczytaj wynik oczami: obce ciągi znaków, długie losowe napisy, URL z `@`.
3. Przy podejrzeniu, że sekret jest w dzienniku, nie wypisuj go; podaj w raporcie **gdzie** (jednostka, czas,
   pole) i że wymaga rotacji. Rotacja sekretu to decyzja właściciela.
4. Pliki robocze z dziennikiem (`$TMPDIR/*.ndjson`) mają prawa 0600 (`umask 077`) i są usuwane po pracy;
   nie zapisuj ich w `~` ani w repozytorium.
5. Szukanie sekretów w dzienniku w celu ich odczytu nie jest częścią diagnozy. Diagnozujesz awarię, nie zbierasz poświadczeń.

## 3. Co maskuje `scripts/maskuj-sekrety.sh`

Sprawdzone na próbie syntetycznej 11.10.2026 (wszystkie zamaskowane):

| Wejście | Wyjście |
|---|---|
| `https://admin:Tajne123@host/api` | `https://admin:***@host/api` |
| `Authorization: Bearer abcDEF1234567890xyz` | `Authorization: Bearer ***` |
| `OPENAI_API_KEY=wartosc-testowa` | `OPENAI_API_KEY=***` |
| `password=hunter2 user=jan` | `password=*** user=jan` |
| `--password mojehaslo --port 80` | `--password=*** --port 80` |
| `token ghp_` + 36 znaków | `token=***` |
| `haslo: bardzo-tajne` | `haslo=***` |
| ciąg szesnastkowy od 32 znaków | `***` |
| zwykły tekst, `pid 1234`, „Połączenie z bazą przerwane" | bez zmian |

Skrypt zamazuje także długie ciągi base64 od 40 znaków; może to objąć ścieżki lub skróty (nadmiar maski jest
lepszy od wycieku). Nie rozpoznaje sekretów bez wskazówki w nazwie ani kształcie (np. hasło w środku zdania
bez słowa „hasło"); dlatego krok ręcznej kontroli jest obowiązkowy.

## 4. Czego nie robić

- Nie wklejaj wyniku `sudo journalctl ... COMMAND=` bez maski.
- Nie przekazuj dziennika do zewnętrznych usług ani narzędzi sieciowych; poufność jest domyślna.
- Nie zapisuj odkrytych sekretów w raporcie, w historii poleceń ani w nazwach plików.
- Nie sprawdzaj, czy odkryty sekret „działa"; to poza zakresem diagnozy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/sekrety-w-dzienniku.md`
