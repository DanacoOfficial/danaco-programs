# Przykład 02: tryb PR – blokuj tylko NOWE problemy w starym kodzie

**Zadanie.** Repozytorium klienta ma dług bezpieczeństwa (kod jak `01-audyt-aplikacji/przed`, 15 miejsc
problemów). Bramka w PR nie może blokować zespołu długiem, ale musi zatrzymać każdy nowy błąd.

**Polecenia (sprawdzone 02.10.2026).**
```bash
S=/danaco-nexus/danaco-programs/katalog/skille/semgrep/scripts
mkdir -p $TMPDIR/repo && cp -a /danaco-nexus/danaco-programs/katalog/skille/semgrep/examples/01-audyt-aplikacji/przed/. $TMPDIR/repo/
cd $TMPDIR/repo && git init -q && git add -A && git -c user.email=t@t -c user.name=t commit -qm "stary kod"
cat >> app.py <<'PY'


@app.route("/raport")
def raport():
    rok = request.args.get("rok")
    db = sqlite3.connect("sklep.db")
    return {"wiersze": db.execute("SELECT * FROM sprzedaz WHERE rok = " + rok).fetchall()}
PY
git -c user.email=t@t -c user.name=t commit -qam "nowy raport"
$S/bramka-sast.sh . --baseline HEAD~1 --wyniki ../w-pr     # tylko nowe
$S/bramka-sast.sh . --wyniki ../w-pelny                    # wszystko
```
**Wynik.**
```
--baseline HEAD~1: trafienia=2 miejsca=1 (ERROR 1)
  [ERROR] app.py:55  CWE-704, CWE-89  tainted-sql-string | danaco-sql-z-danych-zadania     → kod 1
pełny skan:        trafienia=29 miejsca=15 (ERROR 11, WARNING 3, INFO 1)
```
Nowy endpoint z SQL injection zatrzymany; 14 starych miejsc nie blokuje PR (prowadź je jako osobny
plan naprawy z pełnym skanem cyklicznym). Czas trybu PR: 8,6 s (dwa przebiegi: baza i zmiany).
