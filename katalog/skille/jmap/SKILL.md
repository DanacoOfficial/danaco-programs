---
name: jmap
description: "Zrzuca stertę działającej JVM do pliku .hprof (także skompresowanego gzip) i wypisuje histogram obiektów według klas, statystyki class loaderów oraz obiekty czekające na finalizację (jmap z JDK 21.0.12.1 Temurin, Attach API). Używaj zawsze, gdy pada „wyciek pamięci w Javie”, „heap dump”, „zrzut sterty”, „co zajmuje pamięć JVM”, „OutOfMemoryError”, „które obiekty rosną”, „histogram klas”, także gdy użytkownik nie wymienia jmap."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (/danaco-nexus/danaco-programs/bin/jmap, JDK 21 w /danaco-nexus/danaco-programs/kod/java/jdk-21); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0751
  program: jmap
  dziedzina: kod
  plik: SKILL.md
  wersja-programu: "21.0.12.1+1"
---

# jmap — sterta działającej JVM

`jmap` dołącza się przez Attach API do JVM tego samego konta (PID z `jps -l`) i odpowiada na
pytanie „co zajmuje pamięć”: histogram klas w kilka sekund albo pełny zrzut sterty do analizy
w zewnętrznym analizatorze (Eclipse MAT, VisualVM).

## Polecenia

| Polecenie | Co robi |
|---|---|
| `jmap -histo:live <PID>` | histogram żywych obiektów (wymusza pełne GC) — liczba egzemplarzy i bajty na klasę |
| `jmap -histo <PID>` | histogram bez GC (z obiektami czekającymi na sprzątnięcie) — lżejszy dla produkcji |
| `jmap -histo:live,file=/ścieżka/h.txt <PID>` | histogram do pliku |
| `jmap -dump:live,format=b,file=/ścieżka/s.hprof <PID>` | pełny zrzut żywych obiektów |
| `jmap -dump:live,gz=1,file=/ścieżka/s.hprof.gz <PID>` | zrzut skompresowany gzip (ok. 10× mniejszy) |
| `jmap -clstats <PID>` | class loadery i liczba klas — przy wycieku metaspace |
| `jmap -finalizerinfo <PID>` | obiekty czekające na finalizację |

## Przepisy

Przepisy uruchamiają aplikację testową `pl.danaco.Magazyn` (`assets/Magazyn.java`) przez
`scripts/jvm-testowa.sh`; tryb `wyciek` stale dokłada zamówienia do listy statycznej.

Wyciek: dwa histogramy w odstępie — klasa, której żywych egzemplarzy przybywa, to podejrzany.
Opcja `live` usuwa śmieci, więc wzrost nie jest złudzeniem:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" wyciek 60)
trap 'kill $P 2>/dev/null || true' EXIT
sleep 1
a=$(jmap -histo:live "$P" | awk '$4 == "pl.danaco.Magazyn$Zamowienie" {print $2}')
sleep 2
b=$(jmap -histo:live "$P" | awk '$4 == "pl.danaco.Magazyn$Zamowienie" {print $2}')
[ "$b" -gt "$a" ] && echo "Zamowienie rośnie: $a -> $b"
# oczekiwane: Zamowienie rośnie:
```

Pełny zrzut sterty, skompresowany. Ścieżkę podawaj bezwzględną — względna liczy się od katalogu
roboczego procesu JVM, nie od Twojego. Plik dostaje prawa 0600, bo zawiera dane aplikacji:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60)
trap 'kill $P 2>/dev/null || true' EXIT
jmap -dump:live,gz=1,file="$PWD/sterta.hprof.gz" "$P"
stat -c '%a' sterta.hprof.gz
gzip -t sterta.hprof.gz && echo "archiwum poprawne"
# oczekiwane: Heap dump file created
# oczekiwane: 600
# oczekiwane: archiwum poprawne
```

Class loadery i finalizacja — przy rosnącym metaspace (wiele przeładowań aplikacji, generowane
klasy) i przy obiektach z `finalize()`:

```bash przepis
P=$(bash "$SKILL_DIR/scripts/jvm-testowa.sh" praca 60)
trap 'kill $P 2>/dev/null || true' EXIT
jmap -clstats "$P" | head -3
jmap -finalizerinfo "$P"
# oczekiwane: <boot class loader>
# oczekiwane: No instances waiting for finalization found
```

## Pułapki

- **`live` wymusza pełne GC** i zatrzymuje aplikację na czas GC i zrzutu. Na produkcji najpierw
  lekki `-histo` bez `live`; pełny zrzut tylko wtedy, gdy histogram nie wystarcza.
- **Zrzut ma rozmiar zajętej sterty** (gigabajty przy dużych usługach). Pisz do `$TMPDIR`
  (`/danaco-nexus/danaco-cache/konta/<konto>/tmp`, czyszczony po 2 dniach) albo katalogu projektu,
  nigdy do `~` (zamknięty do zapisu); używaj `gz=1`; sprawdź wolne miejsce `df -h`.
- **Zrzut zawiera dane klientów i hasła** z pamięci — nie przenoś go poza serwer bez zgody
  właściciela, usuń po analizie.
- Nazwy klas w kolumnie 4: tablice to `[B` (bajty), `[I` (int), `[Ljava.lang.Object;`. Wysoko
  `[B` i `String` to zwykle tekst — szukaj klasy aplikacji, która je trzyma.
- **Tylko JVM własnego konta**; `-XX:+DisableAttachMechanism` blokuje jmap. Zrzut przy awarii daje
  flaga startowa `-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=<katalog>`.

## Kiedy nie jmap

- Wszystko w jednym narzędziu — `jcmd <PID> GC.class_histogram`, `GC.heap_dump`; jmap jest
  krótszy przy samym histogramie.
- Czy GC nadąża, jak zapełnia się stara generacja — `jstat -gcutil`.
- Kto alokuje (miejsca w kodzie) — nagranie JFR i `jfr view allocation-by-class`.
- Zawieszenie, wątki — `jstack`. Zrzut z pliku core — `jhsdb jmap --core`.

## Pliki paczki

- `scripts/jvm-testowa.sh` — kompiluje i uruchamia w tle aplikację testową (`praca`, `wyciek`,
  `zakleszczenie`), wypisuje PID; użyj w przepisach i do ćwiczeń bez dotykania usług.
- `assets/Magazyn.java` — źródło aplikacji testowej; tryb `wyciek` dokłada rekordy `Zamowienie`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jmap` · danaco-id-0751 · plik `SKILL.md`
