---
skill: danaco-diagnostic
danaco-id: danaco-id-1221
program: danaco-diagnostic
plik: references/state-fields.md
temat: "Interpretacja pól JSON stanu z prawdziwego odczytu: co znaczy każda sekcja, jak ją wyciągnąć jq i gdzie jest pułapka"
---

# Pola stanu i ich czytanie

## Kiedy czytać ten plik

Gdy filtrujesz JSON `jq` i nie masz pewności, co znaczy pole, albo gdy wartość wydaje się sprzeczna z innym
polem. Wszystkie przykłady sprawdzono 11.10.2026 na odczycie z API (868 KB, kontrakt 1, wersja programu 992e18e).

## Poziom główny

| Pole | Znaczenie |
|---|---|
| `wygenerowano`, `zrodlo` | chwila złożenia dokumentu i serwer, który odpowiada na API |
| `progi` | 11 par `[ostrzeżenie, krytyczny]`; pamięć dostępna liczy się w dół: `[10, 5]` znaczy poniżej 10% i 5% |
| `serwery` | jeden klucz na monitorowany serwer; odpowiedź usługi na danaco-nexus zawiera klucz `danaco-nexus`; dokumenty przykładowe w `assets/` zawierają także wpisy serwerów wyłączonych |
| `akcje_mozliwe`, `akcje_powod`, `serwer_akcji` | czy API może przyjąć polecenia naprawcze; 13.11.2026: `false`, powód „Ten serwer nie przyjmuje hasła — naprawy wykonuje się z serwera danaco-nexus”. Do diagnozy nieistotne |
| `kolejnosc`, `adresy_strony` | kolejność serwerów w interfejsie i trzy adresy API (`127.0.0.1`, `10.77.0.2`, `10.77.0.1`) |

## Serwer wyłączony i osiągalny

```bash
jq -c '.serwery | to_entries[] | [.key, .value.osiagalny, .value.wylaczony, (.value.alarmy | length)]' stan.json
```

Wyłączony serwer ma tylko `serwer`, `osiagalny: false`, `wylaczony: true`, `powod`, `ostatni_stan` (null).
Brak sekcji `procesor` to brak danych, nie zero. `jq` z `.procesor.uzycie_proc` zwróci `null`; zawsze `// "brak"`.

## Procesor

| Pole | Znaczenie | Pułapka |
|---|---|---|
| `procesor.watki` | liczba wątków sprzętowych (32 na nexusie, 24 na danaco-kvm-gra2) | próg `obciazenie_na_watek` dzieli przez tę liczbę |
| `procesor.uzycie_proc` | średnie użycie w ostatnim przedziale | 99% przy PSI 5% to praca bez kolejki, nie awaria |
| `procesor.obciazenie` | trzy wartości: 1, 5, 15 min | pierwsza to wartość krytyczna dla alarmu; 211 przy 32 wątkach to 6,6 na wątek |
| `procesor.psi.cpu_some10`, `cpu_some60` | % czasu, gdy co najmniej jedno zadanie czekało na procesor | lepszy od load average: nie liczy zadań czekających na dysk |
| `procesor.psi.pamiec_full10`, `io_full10` | % czasu, gdy wszystkie zadania stały na pamięć albo dysk | `full` dla procesora jądro nie podaje |
| `procesor.najwiecej[]` | procesy według CPU | `cpu_proc` to suma po wątkach: 265,9 znaczy 2,66 wątku; `krytyczny: true` to proces z usługi chronionej, nie poziom alarmu |

Pola procesu: `pid` i `start` (para jednoznaczna po ponownym użyciu PID), `grupa` (usługa albo `session-N.scope
(konto)`), `rola` (`zwykly`, `czesc-uslugi`), `blokada_rodzaj` (`usluga-chroniona`, `sesja-aktywna`),
`polecenie_pelne` (tajne części maskowane znakami `•••`), `katalog_roboczy`, `rodzic_nazwa`. Przypisanie
obciążenia do pracy: grupa i `katalog_roboczy` mówią, czyj to program, `sesje.claude[].cel` mówi, po co.

```bash
jq -r '.serwery["danaco-nexus"].procesor.najwiecej[] | "\(.cpu_proc)\t\(.nazwa)\t\(.grupa)\t\(.katalog_roboczy)"' stan.json
```

## Pamięć

| Pole | Znaczenie |
|---|---|
| `razem_b`, `dostepne_b`, `uzyte_b`, `podreczna_b`, `wolne_b` | bajty; oceniaj `dostepne_b` (obejmuje odzyskiwalną pamięć podręczną), nie `wolne_b` (11.10: wolne 4 GB z 134 GB, dostępne 50 GB) |
| `swap_razem_b`, `swap_uzyte_b`, `swap_procesow_b` | zajęty swap i ile z niego trzymają procesy |
| `wymiana_we_na_s`, `wymiana_wy_na_s` | strony na sekundę z i do swapu; ważny jest zapis (`wy`): 2878/s przy progu 500 to aktywne wypychanie |
| `oom_od_rozruchu` | licznik zamknięć z braku pamięci od rozruchu, nie bieżący stan |
| `grupy[]` | zużycie według usług, sesji i kontenerów; `procesy_lista` w grupie |
| `najwieksze[]`, `najwieksze_swap[]` | procesy według pamięci i według swapu |

Swap 75% przy wymianie bliskiej zera to stare dane wypchnięte raz i niewołane; ten sam swap przy 2878 stronach na
sekundę to realne duszenie się. Zawsze czytaj razem `swap_uzyte_b` i `wymiana_wy_na_s`.

## Dyski

`dyski[]`: `punkt`, `urzadzenie`, `system_plikow`, `razem_b`, `wolne_b`, `uzycie_proc`, `inody_proc`. Punkty
na nexusie: `/` (md3, system), `/boot`, `/boot/efi`, `/danaco-nexus` (md5, dane),
trzy wolumeny maszyn `/danaco-nexus/danaco-vm/*` (pętle). Alarm dotyczy punktu montowania, więc jeden dysk
raportowany pod kilkoma ścieżkami to jeden alarm: nie licz dwa razy. `uzycie_proc` 94,3 w stanie i `95%` w `df` to zaokrąglenie w górę przez `df`.
Inody (`inody_proc`) pełne przy wolnym miejscu to inny problem niż brak miejsca; ma własny próg `inody_proc`.

## Usługi, zadania, kontenery

- `uslugi[]`: `jednostka`, `stan` (`dziala`, `zatrzymana`, `awaria`, `uruchamia`), `pod_stan`, `od`, `autostart`,
  `uwaga`, `blokady`. 11.10: 201 jednostek, w tym 84 działających i 1 w awarii. Zatrzymana nie znaczy zepsuta.
- `zadania.lista[]`: timery z `wynik` (`sukces`, `blad`, `brak`), `wynik_systemd` (`success`, `exit-code`,
  `exec-condition`), `kod_wyjscia`, `ostatnie`, `nastepne`, `dziala_teraz`, `zalegle`. `brak` to timer, który jeszcze
  nie zadziałał. Pole `wynik_systemd` rozstrzyga, czy `blad` jest prawdziwą awarią (`false-alarms.md`).
- `kontenery.lista[]`: `stan`, `zdrowie`, `restarty`, `oom`, `kod_wyjscia`; kontener w pętli restartów ma rosnące `restarty`.

## Kopie, kosz, strony, kontrole, konfiguracja

| Sekcja | Czytaj |
|---|---|
| `kopie.sesje[]` | `rodzaj: "Backup"` to kopia; inne rodzaje (`System`, `Mount`) to zdarzenia pomocnicze. 11.10: ostatnia kopia `failed`, `blad: "Snapshot overflow"` |
| `kopie.zadania[]` | harmonogram (codziennie 22:00) i retencja (14 dni) |
| `kosz` | `rozmiar_b`, `wpisy`, `najstarszy`, `nastepne_czyszczenie` (21:45 UTC codziennie) |
| `strony.wyniki[]` | kontrola adresów z zewnątrz i z serwera: `stan`, `kod`, `certyfikat_dni`, `dostepnosc` (`h24`, `d7`, `d30`) |
| `kontrole.zrodla[]` | wyniki zewnętrznych kontroli (`danaco-config`, `zajetosc-dysku`) z `zmierzono` i `waznosc_s` |
| `danaco_config` | zgodność konfiguracji Danaco Code CLI z rejestrem miejsc; nie dotyczy wydajności |
| `maszyny.strefy[]` | strefy maszyn wirtualnych: `gniazda`, `wolne_gniazda`, `wolne_gb`, `maszyny[].stan` |
| `sesje.claude[]` | sesje agentów: `konto`, `cel`, `stan_sesji` (`aktywna`, `bezczynna`), `bezczynna_od_s` |
| `siec` | interfejsy, `wireguard.peery[]` z `ostatnie_uzgodnienie`, `sasiedzi[]` z `opoznienie_ms` |
| `zdrowie_dyskow` | macierze md (`ocena`, `zdegradowana`, `bez_nadmiarowosci`) i stan nośników |

`zdrowie_dyskow.macierze.lista[].bez_nadmiarowosci: true` przy `poziom: raid0` to konstrukcja nexusa (md2, md3,
md5 to RAID 0), nie degradacja; ocenę daje `ocena` i `zdegradowana`.

## Alarm

`id` ma postać `obszar:klucz:poziom`. Poziomy: `krytyczny`, `ostrzezenie`, `informacja`. Pole `od` bywa bez
końcówki `Z` (pierwszy alarm procesora 11.10: `2026-10-11T00:21:12`), pozostałe z `Z`; obie formy to UTC.
`cel` wskazuje źródło (np. `zajetosc-dysku`), `rada` to zalecenie usługi, nie wiążące polecenie.

```bash
jq -r '.serwery["danaco-nexus"].alarmy[] | select(.poziom != "informacja") | [.poziom, .obszar, .id, .od] | @tsv' stan.json
```

## Trend

`trend.krok_s` (60) i `trend.punkty[]`: `t`, `cpu_proc`, `pamiec_uzyta_proc`, `swap_uzyte_b`, `obciazenie`,
`psi_cpu`, `psi_pamiec`, `psi_io`. Ostatnia godzina, maksymalnie 60 punktów. Opis: `trend-and-freshness.md`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `references/state-fields.md`
