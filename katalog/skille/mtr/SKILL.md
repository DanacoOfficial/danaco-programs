---
name: mtr
description: "Trasa do hosta połączona z pomiarem strat i opóźnień na każdym przeskoku (mtr 0.95): tryb raportu do skryptu (-r -c N), szeroki raport (-w), JSON (-j), sondy TCP albo UDP na wybrany port zamiast ICMP (-T -P 443), numery systemów autonomicznych (-z). Używaj zawsze, gdy połączenie z serwerem jest wolne albo się zrywa, trzeba ustalić, gdzie po drodze giną pakiety, przygotować raport trasy dla dostawcy łącza albo sprawdzić, czy port TCP przechodzi przez zapory po drodze. Sama osiągalność to ping, DNS to dig, odpowiedź usługi HTTP to curl."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie, bez roota (mtr-packet z cap_net_raw), tylko tryb raportu; w piaskownicy run_program ICMP nie działa; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0309
  program: mtr
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "0.95"
---

# mtr — trasa ze stratami i opóźnieniami

## Zasady

1. W skrypcie i sesji agenta zawsze tryb raportu `-r -c N`. Bez niego `mtr` uruchamia interfejs
   pełnoekranowy i zawiesza wywołanie.
2. `-n` wyłącza odwrotne DNS; bez niego każdy przeskok czeka na nazwę.
3. Oceniaj ostatni wiersz (cel). Strata, która zaczyna się na przeskoku N i trwa do celu, to problem.
   100% strat w środku trasy przy 0% na celu to router ograniczający odpowiedzi ICMP, nie awaria.
4. Wysokie opóźnienie jednego przeskoku przy niskim na kolejnych to wolna odpowiedź routera na ICMP,
   nie opóźnienie ruchu.
5. Zapora po drodze może przepuszczać tylko wybrane porty: wtedy sondy TCP na port usługi
   (`-T -P 443`) pokazują prawdziwą trasę ruchu.

## Opcje

| Opcja | Znaczenie |
|---|---|
| `-r`, `-c N` | raport po N sondach na przeskok |
| `-w` | szeroki raport (pełne nazwy) |
| `-n` | bez DNS |
| `-z` | numery AS przeskoków |
| `-j` | JSON |
| `-T -P PORT` | sondy TCP na port |
| `-u` | sondy UDP |
| `-i S` | odstęp między sondami |
| `-4`, `-6` | wymuszenie IPv4 albo IPv6 |

## Przepisy

### Przepis 1. Raport do pętli zwrotnej (test działania)

```bash przepis
mtr -r -c 2 -n 127.0.0.1
# oczekiwane: Loss%
# oczekiwane: 127.0.0.1
```

### Przepis 2. Strata na celu z raportu JSON

```bash przepis
mtr -j -c 3 -n 127.0.0.1 | python3 -c "import json, sys
h = json.load(sys.stdin)['report']['hubs']
print('cel', h[-1]['host'], 'strata', h[-1]['Loss%'])"
# oczekiwane: cel 127.0.0.1 strata 0.0
```

### Przepis 3. Trasa do hosta w internecie

```bash przepis
mtr -r -w -c 3 -n 1.1.1.1 | tail -1
# limit: 60
# oczekiwane: 1.1.1.1
```

### Przepis 4. Sondy TCP na port usługi

```bash przepis-bez-uruchomienia
# powód: wynik zależy od zapór po drodze i trwa do kilkudziesięciu sekund
mtr -r -w -c 10 -n -T -P 443 danacogroup.com.pl
```

### Przepis 5. Raport dla dostawcy łącza

```bash przepis-bez-uruchomienia
# powód: pełny raport 100 sond trwa około 100 sekund i zależy od sieci zewnętrznej
mtr -r -w -z -c 100 -n HOST > mtr-raport.txt
```

Dołącz godzinę pomiaru (UTC) i ten sam raport w przeciwnym kierunku, jeśli masz dostęp do drugiej
strony (`ssh danaco-web mtr -r -w -c 50 -n ADRES_NEXUSA`).

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| wywołanie wisi | interfejs pełnoekranowy | `-r -c N` |
| raport trwa długo | odwrotne DNS | `-n` |
| 100% strat w środku, 0% na końcu | router ogranicza ICMP | oceniaj cel |
| `???` na końcu trasy | cel nie odpowiada na ICMP | `-T -P port` |
| brak wyniku w `run_program` | ICMP nie przechodzi przez pośrednika | uruchom w sesji konta |

## Powiązane programy

`ping` i `tracepath` (osiągalność, MTU), `dig` (DNS), `ss` (połączenia lokalne), `curl` (odpowiedź
usługi), `iperf3` (przepustowość), `tcpdump` (pakiety).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mtr` · danaco-id-0309 · plik `SKILL.md`
