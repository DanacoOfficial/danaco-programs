---
skill: docker
danaco-id: danaco-id-1211
program: docker
plik: references/kryteria-jakosci.md
temat: "Po czym poznać dobry obraz i stos: progi liczbowe, pomiary przed i po, lista kontrolna przed oddaniem"
---

# Kryteria jakości obrazu i stosu

## Kiedy czytać ten plik

Sięgnij po ten plik: przed oddaniem każdego Dockerfile lub compose oraz gdy trzeba uzasadnić, że wynik jest lepszy od punktu wyjścia.
Przymiotniki („lekki”, „bezpieczny”) nie są wynikiem; wynikiem jest wiersz z `scripts/pomiar-obrazu.sh`.

## Progi

| Miara | Próg dobrego wyniku | Narzędzie | Wzorzec zmierzony |
|---|---|---|---|
| rozmiar obrazu usługi w języku kompilowanym | poniżej 30 MB (statyczne binarium w `scratch`/`distroless`) | `pomiar-obrazu.sh` | 8,7 MB |
| rozmiar obrazu usługi w Node/Python | poniżej 250 MB, bez kompilatora i narzędzi budowy w obrazie | `docker image ls` | nie mierzono w paczce |
| HIGH i CRITICAL z poprawką | 0 w kontroli (`--ignore-unfixed`); pozostałe w raporcie ryzyka z terminem | `trivy image` | 3 (stdlib Go 1.25) |
| wszystkie podatności | raportowane jako liczba i trend, nie jako warunek | `trivy image` | 13 (przed: 8505) |
| zimna budowa po pobraniu obrazów bazowych | do 30 s dla małej usługi | `pomiar-obrazu.sh --bez-pamieci` | 12–19 s |
| budowa po zmianie jednego pliku kodu | poniżej 15 s; z pamięcią kompilatora poniżej 5 s | `pomiar-obrazu.sh`, `buildah` | 8–14 s; 2 s |
| budowa bez zmian | poniżej 1 s (wszystkie warstwy z pamięci) | `pomiar-obrazu.sh` | 0,1 s |
| hadolint | 0 zgłoszeń | `hadolint --no-color` | 0 |
| trivy config | 0 HIGH i CRITICAL (root, brak `USER`) | `trivy config` | 0 |
| użytkownik w obrazie | numeryczny, różny od 0 | `docker image inspect` | 10001 |
| kontrola zdrowia | jest w obrazie lub w compose | `docker image inspect` | jest |
| stan stosu | wszystkie usługi `healthy` w czasie do 60 s od `up` | `docker compose ps` | 14 s |

Regresja: pogorszenie rozmiaru o ponad 20% albo nowy HIGH/CRITICAL z poprawką między dwiema budowami to powód, by
cofnąć zmianę w Dockerfile, nie by go „wyjaśnić”.

## Pomiary przed i po (usługa Go, 10.10.2026)

| | Przed (jeden etap, `golang:1.24`) | Po (trzy etapy → `scratch`, `golang:1.25-alpine`) |
|---|---|---|
| obraz na dysku | 1,44 GB | 8,7 MB |
| pobranie (skompresowany) | 348 MB | 2 MB |
| podatności razem | 8505 | 13 |
| CRITICAL / HIGH | 23 / 1386 | 0 / 3 |
| HIGH+CRITICAL z poprawką | 1254 | 3 |
| zimna budowa | 19–21 s | 12–17 s |
| działa jako | root | 10001 |
| kontrola zdrowia | brak | jest |
| hadolint / trivy config | DL3025 / DS-0002, DS-0026 | 0 / 0 |

Zimna budowa „po” nie jest szybsza o rząd wielkości — zysk leży w rozmiarze, powierzchni ataku i szybkości kolejnych budowy
z pamięci. Nie obiecuj klientowi przyspieszenia, którego pomiar nie pokazał.

## Lista kontrolna przed oddaniem

1. `hadolint --no-color Dockerfile` bez zgłoszeń; wyjątki tylko z komentarzem `# hadolint ignore=` i powodem.
2. `.dockerignore` istnieje i wyklucza sekrety, `.git`, `node_modules`.
3. Obraz końcowy jest minimalny; kompilator i narzędzia budowy nie trafiły do niego (`docker history OBRAZ`).
4. `USER` numeryczny; `HEALTHCHECK` lub `healthcheck:` w compose.
5. W `docker history --no-trunc` ani w `docker inspect` nie ma sekretów.
6. `scripts/kontrola-obrazu.sh Dockerfile OBRAZ` zwraca kod 0 albo każda uwaga jest w raporcie z uzasadnieniem.
7. Stos: `docker compose config --quiet` bez błędów, `up -d --wait` kończy się sukcesem, `ps` pokazuje `healthy`.
8. Porty tylko na `127.0.0.1` (albo uzasadniony wyjątek), zaplecze w sieci `internal`.
9. Usługa odpowiada przez opublikowany port, a sekret został wczytany (dowód: odpowiedź, nie sam stan kontenera).
10. Obiekty próbne usunięte: `docker ps -a`, `docker network ls`, `docker volume ls`, `docker images` bez prefiksu próby.
11. Raport zawiera wiersz przed/po i listę rzeczy niesprawdzonych (np. brak testu pod obciążeniem, brak ponownego
    uruchomienia po restarcie demona).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `docker` · danaco-id-1211 · plik `references/kryteria-jakosci.md`
