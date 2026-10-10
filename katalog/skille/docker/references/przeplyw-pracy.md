---
skill: docker
danaco-id: danaco-id-1211
program: docker
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do wdrożonego obrazu i stosu: kolejność kroków, decyzje i punkty pomiaru"
---

# Przepływ pracy: od zlecenia do obrazu i stosu

## Kiedy czytać ten plik

Sięgnij po ten plik: na początku każdego zlecenia „zrób Dockerfile”, „dockeryzuj usługę”, „postaw stos compose”, „zmniejsz obraz”.
Model piszący Dockerfile z głowy oddaje zwykle jednoetapowy obraz z kompilatorem, działający jako root, bez kontroli
zdrowia i bez żadnego pomiaru. Poniższa kolejność zamienia to w pętlę: zbuduj, zmierz, popraw, wybierz.

## 0. Gdzie wolno budować

Demon `docker` na danaco-nexus obsługuje usługi i produkty, więc eksperymenty nie wchodzą w jego listę kontenerów bez
potrzeby. Zasady:

- Obraz i stos, które są wynikiem zlecenia (usługa, produkt), buduje i uruchamia `docker`. Wszystko próbne dostaje
  prefiks nazwy (`k4-`, `proba-`), żeby dało się je wskazać i usunąć: `docker rm -f`, `docker rmi`, `docker compose -p NAZWA down -v`.
- Budowa jest ciężką próbą (kompilacja, pobieranie obrazów, skan): uruchamiaj ją po jednej, nie równolegle z innymi.
- Maszyny innych systemów (Windows, Android) to strefy `danaco-srodowisko`, nie Docker.
- Kontener, który ma tylko sprawdzić polecenie jednorazowo, uruchom rootless: `podman run --rm`. Budowa bez demona
  i z pamięcią kompilatora: `buildah` (rozdział „Budowa i pamięć” w `budowa-i-pamiec.md`).
- Kasowanie obrazów i woluminów cudzych projektów nie należy do zlecenia; usuwasz tylko to, co sam założyłeś.

## 1. Rozpoznanie (5 minut)

1. Język, sposób uruchomienia, port, ścieżka kontroli zdrowia, co usługa zapisuje na dysku (to jedyne miejsca na wolumeny).
2. Czy binarium da się zbudować statycznie (Go: `CGO_ENABLED=0`, Rust: cel musl, Node/Python: nie) — decyduje o obrazie
   końcowym: `scratch`, `distroless`/`alpine` albo `-slim`.
3. Zależności zewnętrzne (baza, pamięć podręczna, kolejka): każda z nich to usługa w compose z własną kontrolą zdrowia.
4. Sekrety, które usługa potrzebuje: lista nazw, nigdy wartości (`sekrety-i-siec.md`).

## 2. Punkt „przed”

Zanim cokolwiek poprawisz, zmierz stan wyjściowy, jeśli istnieje obraz lub prosty Dockerfile:
`scripts/pomiar-obrazu.sh KONTEKST DOCKERFILE k4-przed`. Bez liczb „przed” nie da się wykazać poprawy ani złapać regresji.
Gdy nie ma niczego, punktem „przed” jest naiwna wersja (jeden etap, pełny obraz bazowy); budujesz ją raz, żeby mieć miarę.

## 3. Dockerfile

Patrz `dockerfile-wieloetapowy.md`. Kolejność pracy: szkielet wieloetapowy z `assets/przyklad-go/Dockerfile`,
`.dockerignore`, użytkownik bez uprawnień, `HEALTHCHECK`, `hadolint`.

## 4. Pomiar „po” i skan

`scripts/pomiar-obrazu.sh KONTEKST Dockerfile k4-po` daje wiersz: rozmiar na dysku, rozmiar pobierany, czas budowy,
liczbę podatności i liczbę HIGH/CRITICAL z poprawką. Potem `scripts/kontrola-obrazu.sh Dockerfile k4-po`: hadolint,
trivy config, użytkownik, kontrola zdrowia, podatności z poprawką. Cele liczbowe są w `kryteria-jakosci.md`.

## 5. Stos compose

Patrz `compose-stos.md`: usługi z zależnościami na zdrowie, sekrety z plików, sieć wewnętrzna dla zaplecza, wolumeny
nazwane, ograniczenia zasobów. Uruchomienie próbne `docker compose -p k4-proba up -d --wait`, odczyt stanu, `down -v`.

## 6. Dowód uruchomienia

Obraz „zbudował się” to za mało. Dowodem jest: kontener ma stan `healthy`, odpowiedź usługi przyszła przez opublikowany
port, sekret został wczytany, zaplecze nie ma wyjścia do internetu (jeśli miało nie mieć). Bez tych czterech zdań
w raporcie wdrożenie nie jest sprawdzone.

## 7. Sprzątanie i raport

Usuń wszystko, co sam założyłeś w demonie: kontenery, sieci i woluminy projektu próbnego (`down -v`), obrazy z prefiksem
próby. Raport: tabela przed/po z `pomiar-obrazu.sh`, wynik bramki, stan zdrowia stosu, lista rzeczy niesprawdzonych.
Zmiany na produkcyjnych stosach (`up`, `down`, `restart`, `prune`) bez polecenia Właściciela opisujesz jako zalecenie.

## Decyzje na rozwidleniach

| Pytanie | Rozstrzygnięcie |
|---|---|
| `scratch` czy `alpine` na końcu | `scratch`, gdy binarium statyczne i nie potrzebuje powłoki w kontenerze; `alpine`, gdy potrzebny `sh` do diagnozy lub skrypt startowy |
| Jeden kontener z kilkoma procesami | nie; jeden proces na kontener, reszta to osobna usługa |
| Plik `.env` z hasłami | nie; sekrety plikami (`secrets:`), zmienne tylko dla ustawień nietajnych |
| Port na `0.0.0.0` | nie; `127.0.0.1:port:port`, a publiczny dostęp daje `caddy` |
| Obraz z `latest` | nie; tag wersji, a w produkcji digest |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `references/przeplyw-pracy.md`
