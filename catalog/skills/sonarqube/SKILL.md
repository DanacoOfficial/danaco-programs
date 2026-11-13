---
name: sonarqube
description: "SonarQube Community Build 26.9 uruchamiany na żądanie w katalogu tymczasowym: analiza jakości i utrzymywalności kodu w ponad 20 językach, dług techniczny, duplikaty, kontrola jakości dla nowego kodu i API REST z wynikami. Sięgaj po ten skill przy zleceniach: pełny audyt jakości większego repozytorium, raport długu technicznego dla klienta, kontrola jakości w CI, odczyt metryk i zgłoszeń z SonarQube, uruchom instancję SonarQube na czas analizy. Instancja jest ciężka (kilka procesów JVM, katalog około 1,1 GB), więc cały cykl start, analiza, odczyt i zatrzymanie prowadź w jednym skrypcie na własnym porcie i zawsze sprzątaj. Edycja Community nie wykrywa wstrzyknięć SQL ani poleceń, więc bezpieczeństwo uzupełnij semgrep, bandit i gitleaks. Szybką kontrolę plików robią ruff, eslint i semgrep."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programs, narzędzie run"
metadata:
  danaco-id: danaco-id-0884
  program: sonarqube
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "26.9.0.129388"
---

# sonarqube — instancja analizy jakości kodu na żądanie

SonarQube to serwer analizy statycznej: reguły jakości dla ponad 20 języków, dług techniczny, duplikaty, pokrycie testami (z raportów
zewnętrznych) i kontroli jakości. Na tym serwerze nie działa jako stała usługa. Polecenie `sonarqube` zakłada instancję w wybranym katalogu,
uruchamia ją na pierwszym planie, a analizę wysyła do niej `sonar-scanner` (osobny skill). Cały cykl — start, analiza, odczyt wyniku,
zatrzymanie — prowadź w jednym skrypcie (`scripts/cykl-analizy.sh`).

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `sonarqube KATALOG_INSTANCJI [PORT]` → `/danaco-nexus/danaco-programs/bin/sonarqube`, Community Build 26.9.0.129388 |
| instalacja wzorcowa | `/danaco-nexus/danaco-programs/servers/sonarqube/program/sonarqube-26.9.0.129388` (tylko do odczytu) |
| katalog instancji | około 1,1 GB (dowiązania do `lib/` i `jres/`, kopie `elasticsearch/`, `web/`, `extensions/`); zakładany przy pierwszym wywołaniu w ciągu kilkunastu sekund |
| porty | web na `PORT`, Elasticsearch na `PORT+1`; domyślnie 9000, więc podawaj własny wolny port powyżej 20000 |
| adres nasłuchu | `127.0.0.1` (zmienna `SONAR_WEB_HOST` może to zmienić — nie zmieniaj) |
| baza | wbudowana H2, tylko do ewaluacji; trwała instancja z PostgreSQL to zadanie właściciela serwera |
| logowanie | świeża instancja przyjmuje `admin` / `admin`; token tworzy `POST /api/user_tokens/generate` |
| start do stanu UP | około 20–40 s; cały cykl małego projektu około 50–65 s |
| zasoby | kilka procesów JVM i Elasticsearch, wielowątkowo (w próbie około 3 minut czasu procesora na minutę); uruchamiaj z `nice -n 10` |

## Zasady pracy

1. **Jedno wywołanie, jeden skrypt.** Instancja żyje tylko, dopóki żyje jej proces; skan w innym wywołaniu jej nie zastanie. Skrypt paczki startuje, czeka
   na `"status":"UP"`, tworzy token, analizuje, czyta metryki i zatrzymuje instancję.
2. **Własny port, tylko pętla zwrotna.** Wybierz wolny port programowo; Elasticsearch zajmuje `PORT+1`. Nie wystawiaj instancji na zewnątrz.
3. **Poczekaj na gotowość pętlą**, nie stałym `sleep`: odpytuj `api/system/status` aż do `UP` i przerwij, jeśli proces instancji zniknął.
4. **Zawsze zatrzymaj i usuń katalog instancji** na końcu tego samego skryptu (`kill` numeru procesu, który uruchomiłeś, `wait`, potem `rm -r`).
   Instancja ma ponad tysiąc plików; pozostawiona zajmuje 1,1 GB i porty.
5. **Token przez `SONAR_TOKEN`**, nie przez `-Dsonar.token=` w wierszu poleceń (widać go w `ps` i historii). Nigdy nie wypisuj go na ekran.
6. **Kontrola dotyczy nowego kodu i wymaga historii git.** Pierwsza analiza projektu zawsze przechodzi; druga, z nowymi problemami w świeżych
   commitach, kończy się `FAILED` i kodem 3 skanera. Bez `.git` skaner ustawia `sonar.scm.disabled=true` i nowy kod nie jest rozpoznawany.
7. **Edycja Community mierzy jakość, nie bezpieczeństwo.** Wstrzyknięcie SQL przez sklejanie tekstu, `subprocess` z `shell=True` i stała z hasłem
   nie zostały zgłoszone (przepis 4); literał `password = "…"` na poziomie modułu zgłoszony został (przepis 3). Bezpieczeństwo uzupełniaj
   `semgrep`, `bandit` i `gitleaks`.
8. **Zmień hasło `admin`**, jeśli instancja ma żyć dłużej niż jedna analiza (`api/users/change_password`).
9. **Szybka kontrola nie wymaga instancji.** Pojedyncze pliki sprawdzi `ruff`, `eslint` albo `semgrep` w sekundy.

## Procedura

1. Sprawdź wolną pamięć (`free -h`) i wybierz projekt; dla repozytorium z historią zadbaj o pełne drzewo commitów.
2. Uruchom: `bash $SKILL_DIR/scripts/cykl-analizy.sh KATALOG_PROJEKTU KLUCZ_PROJEKTU`.
3. Odczytaj kod wyjścia: 0 kontrola przeszła, 3 niezaliczona, 1 błąd uruchomienia; metryki wypisane jako `metryka NAZWA WARTOŚĆ`.
4. Do raportu użyj API (`references/api-and-metrics.md`): zgłoszenia z liniami, status kontroli z warunkami, punkty bezpieczeństwa.
5. Potwierdź, że po skrypcie nie zostały procesy `sonar-application` ani katalog instancji.

## Przepisy

Pliki próbne w `assets/`: `analizowany.py` i `analizowany.js` (literał hasła, `eval`, zduplikowana gałąź) oraz `faktury.py` (SQL przez sklejanie,
`shell=True`, stała z hasłem).

### Przepis 1: instalacja wzorcowa i sposób użycia

```bash przepis
ls /danaco-nexus/danaco-programs/servers/sonarqube/program | grep -c '^sonarqube-26.9.0.129388$'
sonarqube > uzycie.txt 2>&1 || echo "kod=$?"
grep -m1 -o 'Uzycie: sonarqube KATALOG_INSTANCJI' uzycie.txt
# oczekiwane: 1
# oczekiwane: kod=2
# oczekiwane: Uzycie: sonarqube KATALOG_INSTANCJI
```

### Przepis 2: błędne użycie skryptu paczki

```bash przepis
bash "$SKILL_DIR/scripts/cykl-analizy.sh" /nie/ma/takiego/katalogu klucz > /dev/null 2> blad.txt || echo "kod=$?"
cat blad.txt
# oczekiwane: kod=2
# oczekiwane: użycie: cykl-analizy.sh KATALOG_PROJEKTU KLUCZ_PROJEKTU
```

### Przepis 3: pełny cykl dla projektu w dwóch językach

```bash przepis
# limit: 400
mkdir projekt && cp "$SKILL_DIR"/assets/analizowany.py "$SKILL_DIR"/assets/analizowany.js projekt/
bash "$SKILL_DIR/scripts/cykl-analizy.sh" projekt proba > wynik.txt
cat wynik.txt
# oczekiwane: instancja: UP
# oczekiwane: QUALITY GATE STATUS: PASSED
# oczekiwane: metryka vulnerabilities 2
# oczekiwane: metryka bugs 1
```

### Przepis 4: kontrola nowego kodu i granice edycji Community

```bash przepis
# limit: 400
mkdir projekt && cd projekt
git init -q
git config user.email agent@example.invalid
git config user.name agent
grep -v '^#' "$SKILL_DIR/assets/faktury.py" > faktury.py
git add . && git commit -qm "wersja 1.0"
cd ..
zmiana="printf 'def pomocnicza(x):\n    nieuzywana = 5\n    if x > 1:\n        return 1\n    elif x > 1:\n        return 1\n    return 0\n' >> faktury.py && git commit -qam zmiana"
bash "$SKILL_DIR/scripts/cykl-analizy.sh" projekt nowy "$zmiana" > wynik.txt || echo "kod=$?"
cat wynik.txt
# oczekiwane: QUALITY GATE STATUS: FAILED
# oczekiwane: kod=3
# oczekiwane: metryka vulnerabilities 0
```

### Przepis 5: stała instancja z PostgreSQL

```bash przepis-bez-uruchomienia
# powód: trwała instancja z własną bazą to zadanie administracyjne właściciela serwera, a nie próba agenta
# w pliku KATALOG_INSTANCJI/sq/conf/sonar.properties ustaw sonar.jdbc.url, sonar.jdbc.username i sonar.jdbc.password, potem
sonarqube /sciezka/instancji 29000
```

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| skan kończy się „Connection refused” | instancja jeszcze nie jest UP albo została zatrzymana wcześniej | czekaj na `UP`, licz limit czasu na cały cykl |
| kontrola zawsze `PASSED` | brak historii git (`sonar.scm.disabled=true`) albo pierwsza analiza | analizuj repozytorium z commitami i powtórz po zmianie |
| `HTTP 401` przy `qualitygate.wait` | brak tokenu | `SONAR_TOKEN` w środowisku skanera |
| port zajęty | domyślny 9000 lub zajęty `PORT+1` | wolny port powyżej 20000, para kolejnych portów |
| druga instancja zaraz po starcie: `Process[Web Server] is stopped` | wbudowana baza H2 domyślnie słucha na stałym 9092 | nakładka dobiera wolny port H2 sama; własny podaj w `SONAR_H2_PORT` |
| zero podatności w kodzie z SQL i `shell=True` | brak analizy przepływu danych w edycji Community | `semgrep`, `bandit`, `gitleaks` |
| zostały procesy lub 1,1 GB w katalogu | pominięte sprzątanie | `kill` i `wait` numeru procesu, `rm -r` katalogu instancji |
| `nice` nie ogranicza zużycia procesora | instancja jest wielowątkowa | uruchamiaj poza godzinami obciążenia, jedna naraz |

Szczegóły API, metryk i konfiguracji: `references/api-and-metrics.md`.

## Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [references/api-and-metrics.md](references/api-and-metrics.md) | gdy odczytujesz wyniki przez API, ustawiasz kontrolę jakości, importujesz pokrycie albo zmieniasz konfigurację instancji |
| [scripts/cykl-analizy.sh](scripts/cykl-analizy.sh) | gdy chcesz jednym poleceniem uruchomić instancję, przeanalizować projekt, odczytać metryki i posprzątać |
| [assets/analizowany.py](assets/analizowany.py) | gdy próbujesz wykrywanie literału hasła i zduplikowanej gałęzi w Pythonie |
| [assets/analizowany.js](assets/analizowany.js) | gdy próbujesz analizę drugiego języka (`eval`) w tym samym projekcie |
| [assets/faktury.py](assets/faktury.py) | gdy sprawdzasz granice edycji Community (SQL, `shell=True`, stała z hasłem) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sonarqube` · danaco-id-0884 · plik `SKILL.md`
