---
skill: id
danaco-id: danaco-id-0283
program: id
plik: references/uid-gid-i-grupy.md
temat: "Odczyt UID, GID i grup konta: opcje id, różnica między grupami procesu a bazą, grupy kont serwera, typowe pytania o dostęp"
---

# UID, GID i grupy konta

## Kiedy czytać ten plik

Czytaj go, gdy trzeba ustalić, jako kto działa skrypt, czy konto ma dostęp przez grupę, dlaczego świeżo dodana grupa nie
działa w bieżącej sesji, albo gdy odczytujesz wynik `id` dla innego konta. Zasady użycia, przepisy i pułapki są w
`SKILL.md`, a pytania o hosta i polecenia w `references/kto-gdzie-co.md`.

## Co zwraca id

Bez opcji `id` wypisuje trzy części: `uid=<numer>(<nazwa>) gid=<numer>(<nazwa>) groups=<lista>`. Znaczenie:

| Część | Znaczenie |
|---|---|
| `uid` | numer i nazwa użytkownika, jako którego działa proces |
| `gid` | numer i nazwa grupy głównej |
| `groups` | wszystkie grupy, w których proces ma członkostwo |

## Opcje użyteczne w skryptach

| Opcja | Wynik |
|---|---|
| `-u` | sam numer UID |
| `-g` | sam numer GID grupy głównej |
| `-G` | numery wszystkich grup |
| `-n` | nazwy zamiast numerów (z `-u`, `-g` albo `-G`) |
| `-un` | nazwa użytkownika |
| `-nG` | nazwy wszystkich grup |
| `NAZWA` | dane wskazanego konta z bazy kont, a nie bieżącego procesu |

Wersja `id` na serwerze pochodzi z uutils coreutils 0.10. Opcji spoza tej tabeli nie dopisuj z pamięci; sprawdź je
w pomocy polecenia.

## Grupy procesu a grupy z bazy

`id` bez nazwy pokazuje grupy bieżącego procesu, ustalone przy logowaniu. `id NAZWA` pokazuje grupy zapisane w bazie
kont. Konsekwencje:

1. Grupa dodana do konta po zalogowaniu nie jest widoczna w bieżącej sesji. `id` bez nazwy jej nie pokaże, a `id
   NAZWA` tak.
2. Aby nowa grupa zadziałała, trzeba rozpocząć nową sesję (zalogować się ponownie).
3. Ocena, czy konto "w ogóle" ma dostęp przez grupę, wymaga `id NAZWA`; ocena, czy ma go bieżący proces, wymaga `id`.

## Grupy kont na serwerze danaco-nexus

Pomiar z 01.10.2026 (`id -un; id -nG`):

| Konto | Grupy |
|---|---|
| `admin` | `admin`, `docker`, `programy-zapis`, `ekran`, `kvm` |
| `agent` | `agent`, `programy-zapis` |

Konto `agent` nie należy do grup `admin` i `docker`. Dostęp do Dockera sprawdzaj więc poleceniem `id -nG agent`, a nie na
koncie `admin`. Konto `danaco-nexus` służy usługom i nie ma `sudo` ani SSH. Stan kont może się zmienić, dlatego przy
decyzji o dostępie zawsze wykonaj polecenie, a nie opieraj się na tej tabeli.

## Typowe pytania o dostęp

| Pytanie | Sposób sprawdzenia |
|---|---|
| jako kto działa skrypt | `id -un` i `id -u` |
| czy konto należy do grupy | `id -nG NAZWA` i wyszukanie nazwy grupy |
| czy bieżąca sesja ma daną grupę | `id -nG` bez nazwy |
| jakie prawa ma plik | `stat` albo `ls -l` (nie `id`) |
| który to serwer | `hostname` (nie `id`) |

## Grupa główna na liście grup

Grupa główna (z `id -g`) zwykle występuje także na liście z `id -G`. Skrypt może to sprawdzić, jeśli ufa
spójności bazy kont: `id -G | tr ' ' '\n' | grep -qx "$(id -g)"`.

## Konta nieistniejące

Dla nazwy, której nie ma w bazie kont, `id` kończy się błędem z komunikatem zawierającym `no such user` i kodem
wyjścia różnym od zera. Skrypt powinien sprawdzać kod wyjścia, a nie zakładać, że konto istnieje.

## Dobre praktyki

1. Nie ufaj nazwie konta z zewnątrz bez sprawdzenia `id NAZWA`.
2. Przy diagnozie "brak dostępu" porównaj grupy konta (`id NAZWA`) i grupy procesu (`id`).
3. Wynik `id` w raporcie podawaj bez wartości sekretnych; same numery i nazwy grup nie są tajne, ale opisują
   uprawnienia, więc umieszczaj je tylko tam, gdzie są potrzebne.
4. Do decyzji o uprawnieniach do pliku użyj `stat`, a nie wnioskuj z `id`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `id` · danaco-id-0283 · plik `references/uid-gid-i-grupy.md`
