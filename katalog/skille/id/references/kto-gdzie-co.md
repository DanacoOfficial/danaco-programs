---
skill: id
danaco-id: danaco-id-0283
program: id
plik: references/kto-gdzie-co.md
temat: "Kim jestem, gdzie jestem, co uruchomię: id, hostname, uname, command -v i type -a, funkcje powłoki w sesji Claude"
---

# Kim jestem, gdzie jestem, co uruchomię

## Kiedy czytać ten plik

Czytaj go, gdy wynik skryptu zależy od konta, serwera lub wersji jądra, gdy polecenie zachowuje się inaczej w sesji
Claude niż w skrypcie, albo gdy `which` pokazuje inną ścieżkę niż ta, która faktycznie działa. Odczyt UID i grup opisuje
`references/uid-gid-i-grupy.md`.

## Trzy pytania w jednym wywołaniu

```bash
id; hostname; uname -r
command -v find; type -a find
```

| Pytanie | Polecenie | Uwaga |
|---|---|---|
| jako kto działam | `id` | UID, GID i grupy procesu |
| na jakiej maszynie | `hostname` | nazwa hosta, np. danaco-nexus |
| jaka wersja jądra | `uname -r` | jądro serwera to 7.0.0-34 (pomiar z 01.10.2026) |
| co zostanie uruchomione pod nazwą | `command -v NAZWA` | wbudowane polecenie powłoki, funkcja lub plik |
| wszystkie możliwe znaczenia nazwy | `type -a NAZWA` | funkcje, aliasy i pliki |

## Funkcje powłoki w sesji Claude

W sesji Claude polecenia `find` i `grep` bywają funkcjami powłoki (odpowiednio `bfs` i `ugrep`), a nie plikami z
katalogu `PATH`. Polecenie `which` szuka tylko w `PATH`, więc ich nie widzi i może wskazać inny plik niż ten, który
faktycznie działa. `type -a` pokazuje także funkcje i aliasy. W skryptach i pomiarach pisz pełne ścieżki
(`/usr/bin/find`, `/usr/bin/grep`), żeby wynik nie zależał od powłoki.

## Strefa czasowa i data serwera

Serwer działa w strefie UTC (`timedatectl show -p Timezone --value`). Godzinę "9:00" dla klienta w Polsce zapisuj z
`TZ=Europe/Warsaw`, a terminy w skryptach w UTC albo z przesunięciem (`date +%FT%T%:z`). Ta wskazówka dotyczy
polecenia `date`, nie `id`, ale jest częścią tego samego pytania "gdzie jestem".

## Kiedy odczyt z id nie wystarcza

| Potrzeba | Właściwe narzędzie |
|---|---|
| prawa do konkretnego pliku | `stat`, `ls -l` |
| kto trzyma plik lub port | `lsof`, `ss` |
| czy konto może wykonać `sudo` | polityka serwera (zasady kont), nie wynik `id` |
| nazwa maszyny | `hostname` |
| wersja jądra | `uname -r` |

## Przykład odczytu w raporcie

Raport z konfiguracji serwera zaczynaj od krótkiego bloku identyfikującego środowisko, w którym wykonano polecenia:

| Pole | Skąd |
|---|---|
| host | `hostname` |
| konto | `id -un` |
| grupy konta | `id -nG` |
| jądro | `uname -r` |
| strefa czasowa | `timedatectl show -p Timezone --value` |

Dzięki temu czytelnik raportu wie, na jakim koncie i na której maszynie uzyskano wyniki, a rozbieżności między
serwerami (danaco-nexus, danaco-server, danaco-system, danaco-web, danaco-data) nie prowadzą do błędnych wniosków.

## Zasady dla skryptów

1. Nie zakładaj konta z góry; odczytaj je poleceniem `id -un`.
2. Nie zakładaj, że polecenie jest plikiem; sprawdź `command -v`.
3. Dla poleceń o wątpliwym znaczeniu w sesji Claude użyj pełnej ścieżki.
4. Wynik zapisuj do raportu razem z nazwą hosta, gdy zlecenie dotyczy konfiguracji serwera.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `id` · danaco-id-0283 · plik `references/kto-gdzie-co.md`
