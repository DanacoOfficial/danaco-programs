# Przykład 1: off-by-one w C, który nie powoduje awarii

**Objaw.** Zgłoszenie: „czasem dziwne znaki na końcu nazwiska w raporcie”. Program `pliki/bufor.c`
skleja imię i nazwisko; uruchomiony normalnie kończy się poprawnie.

```bash
gcc -g -O0 pliki/bufor.c -o bufor && ./bufor            # „koniec”, kod 0
bash scripts/awaria-natywna.sh --zrodlo pliki/bufor.c -- ./bufor
```
**Wynik (02.10.2026):**
1. gdb: `[Inferior 1 (process …) exited normally]` – brak awarii, debugger sam nic nie pokaże.
2. valgrind: `Invalid write of size 1 … sprintf … pelne (bufor.c:8) … Address … is 0 bytes after a
   block of size 29 alloc'd … malloc … pelne (bufor.c:7)`.
3. ASan (z `ASAN_SYMBOLIZER_PATH`): `heap-buffer-overflow … in pelne bufor.c:8:5`, region 29 B
   z `malloc` w `bufor.c:7:15`. Bez symbolizera ten sam raport miał tylko adresy.

**Przyczyna (jednym zdaniem).** `malloc(strlen(i) + 1 + strlen(n))` nie rezerwuje bajtu na `'\0'`,
więc `sprintf` pisze 1 bajt za blok; glibc zaokrągla bloki, dlatego program zwykle nie pada.
**Poprawka:** `+ 2` albo `snprintf` z długością / `asprintf`. **Regresja:** test pod ASan w CI
(`-fsanitize=address`) – zwykły test funkcjonalny przechodził przed poprawką.
