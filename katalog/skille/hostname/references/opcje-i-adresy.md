---
skill: hostname
danaco-id: danaco-id-0280
program: hostname
plik: references/opcje-i-adresy.md
temat: "Opcje hostname: nazwa maszyny, pełna nazwa domenowa, adresy IP; adresy mostków Dockera; tylko odczyt"
---

# Opcje `hostname` i adresy IP

## Kiedy czytać ten plik

Czytaj go, gdy ustalasz, na którym serwerze działa skrypt, gdy potrzebujesz adresów IP maszyny do logu lub
raportu, gdy lista `hostname -I` wydaje się zbyt długa albo gdy ktoś prosi o zmianę nazwy maszyny.

## Wersja i zakres

`hostname` 3.25 pokazuje nazwę maszyny. Na serwerze jest nią `danaco-nexus`. W tym skillu `hostname` służy
wyłącznie do odczytu. Zmiana nazwy należy do operatora.

## Opcje

| Wywołanie | Wynik |
|---|---|
| `hostname` | nazwa maszyny (tu `danaco-nexus`) |
| `hostname -f` | pełna nazwa domenowa |
| `hostname -s` | krótka nazwa (bez domeny) |
| `hostname -I` | wszystkie adresy IP maszyny (IPv4 i IPv6) |
| `hostname --version` | wersja programu |

Wywołanie z rejestru: `hostname -I`.

## Adresy IP: `hostname -I`

`hostname -I` wypisuje wszystkie adresy IP maszyny w jednym wierszu, oddzielone spacją. Pomiar z 01.10.2026
na `danaco-nexus`: kilka adresów, w tym adres publiczny na pierwszym miejscu, adres sieci prywatnej i adresy
mostków Dockera.

Zasady czytania:

1. Pierwszy adres z listy jest adresem publicznym.
2. Adresy z zakresu `172.17.x.x` i `172.18.x.x` to mostki Dockera, nie adresy usług.
3. Adresy sieci prywatnej (na przykład `10.x.x.x`) służą do komunikacji wewnętrznej.
4. Do skryptów wymagających stałego adresu użyj polecenia `ip -4 addr`, które wskazuje interfejsy.

Przykład wybrania pierwszego adresu IPv4:

```bash
hostname -I | awk '{print $1}'
```

## Dlaczego nie podawać argumentu

`hostname NAZWA` próbuje zmienić nazwę systemu. Bez uprawnień administratora kończy się błędem, a sama zmiana
nazwy należy do operatora. W skryptach używaj wyłącznie `hostname` bez argumentu albo z opcjami `-f`, `-s`,
`-I`.

## Kiedy nie `hostname`

| Potrzeba | Program |
|---|---|
| szczegóły interfejsów i tras | `ip` |
| nazwa DNS z zewnątrz | `dig` |
| nasłuchujące porty | `ss -ltnp` |
| kto jest zalogowany i na jakim koncie | `id` |
| wersja jądra | `uname -r` |

## Zastosowania adresów w pracy

| Potrzeba | Co zrobić |
|---|---|
| raport o maszynie | zapisz nazwę i pierwszy adres jako publiczny |
| sprawdzenie, czy usługa nasłuchuje | `ss -ltnp`, nie lista adresów |
| konfiguracja zapory | dane od operatora, nie z `hostname -I` |
| łączenie między serwerami Danaco | `ssh <nazwa serwera>`, nie adres IP |

Adresów maszyny nie wpisuj na stałe do skryptów ani dokumentacji klienta: mogą się zmienić po przebudowie
sieci albo kontenerów.

## Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| `hostname -I` zwraca adresy 172.17 | mostki Dockera | pierwszy adres jest publiczny |
| błąd przy `hostname nazwa` | próba zmiany nazwy | nie podawaj argumentu |
| `hostname -f` zwraca samą nazwę | brak domeny w konfiguracji | użyj `hostname` albo `-s` |
| adres publiczny nie jest pierwszy | zmieniona kolejność interfejsów | `ip -4 addr` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `hostname` · danaco-id-0280 · plik `references/opcje-i-adresy.md`
