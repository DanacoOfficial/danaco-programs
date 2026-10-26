---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/bledy-typowe-agenta.md
temat: "Błędy typowe agenta przy skanowaniu ZAP: złe i dobre postępowanie"
---

# Błędy typowe agenta

Kiedy czytać ten plik: przed pierwszym skanem w zleceniu i przed raportem.

| # | Błąd | Skutek | Dobrze |
|---|---|---|---|
| 1 | `zap --version` albo `--help` | uruchamia okno, proces wisi bez końca | `timeout 180 zap -cmd -version`; podwójny myślnik nigdy |
| 2 | ścieżki względne w `-autorun`, `reportDir`, `-quickout` | `directory … is not writable` | wszystko bezwzględne (`$PWD/…`) |
| 3 | skan aktywny „na próbę” na cudzym hoście albo produkcji | zmiana danych, naruszenie zgody | tylko cel lokalny na `127.0.0.1` lub pisemna zgoda; `kontrola-zap.sh` odmawia innych celów |
| 4 | pająk bez logowania, raport „czysto” | skan widział tylko stronę logowania | `references/skan-za-logowaniem.md`, `requestor` jako dowód |
| 5 | brak `passiveScan-wait` przed raportem | raport bez części alertów | zadanie `passiveScan-wait` po pająku i po skanie aktywnym |
| 6 | czytanie `riskdesc` | w polskim systemie „Średni”, w skrypcie nic nie pasuje | `riskcode` 0–3 |
| 7 | dwa raporty (JSON i SARIF) pod tą samą `reportFile` | SARIF nadpisuje JSON, parser widzi 0 alertów | osobne nazwy plików |
| 8 | `Off` bez cudzysłowu w `defaultThreshold` | YAML czyta `Off` jako `false`, plan odrzucony lub reguły włączone | `"Off"` w cudzysłowie |
| 9 | cały rejestr reguł aktywnych bez polityki | godziny skanu, szum, ryzyko dla celu | polityka z listą reguł dobraną do technologii |
| 10 | brak wykluczenia wylogowania | pająk wylogowuje sesję, reszta skanu anonimowa | `excludePaths` i `logoutAvoidance: true` |
| 11 | token lub hasło w planie YAML, w logu, w raporcie | sekret w repozytorium | `${ZMIENNA}` ze środowiska; raport przejrzyj przed wysłaniem |
| 12 | opis „poprawki”: „dodaj walidację” | alert zostaje | konkretna zmiana: parametryzacja, `html.escape`, nagłówek z wartością |
| 13 | łatanie objawu (filtr słowa `script`, usuwanie apostrofu) | omijalne, alert wraca z innym ładunkiem | poprawka przyczyny: kodowanie wyjścia, zapytania parametryzowane |
| 14 | wyciszanie alertu, żeby kontrola zazieleniała | ukryta luka | `alertFilter` tylko dla zweryfikowanego fałszu, z powodem |
| 15 | brak skanu potwierdzającego po poprawce | nie wiadomo, czy zadziałało | ten sam plan, `alerty.py --porownaj` |
| 16 | demon zostaje po zadaniu | port i 700 MB zajęte | `trap` z `core/action/shutdown` i `kill $ZPID`; nigdy `pkill zap` |
| 17 | dwa skany na tym samym `-port` | drugi startuje błędem lub łączy się z cudzym demonem | wolny port z `socket.bind(("127.0.0.1", 0))` |
| 18 | zaliczona kontrola po błędzie planu | kod 1 odczytany jako „znaleziono High” | dziennik `zap.log`: `Automation plan failures` z powodem |
| 19 | skan SPA samym pająkiem | pająk klasyczny nie wykonuje JS, widzi 1 stronę | `spiderAjax` (Firefox), nagranie HAR z testów albo ruch przez proxy demona |
| 20 | „skan nie znalazł luk, więc aplikacja jest bezpieczna” | fałszywe poczucie | „nie wykryto X w zakresie Y”; autoryzacja i logika są poza skanem |
| 21 | pierwszy start w nowym, pustym `-dir` | minuty pobierania dodatków | nakładka `zap` używa katalogu konta z gotowymi |
| 22 | brak limitów czasu | skan nieskończony | `maxDuration` planu, `maxScanDurationInMins`, `timeout` procesu |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/bledy-typowe-agenta.md`
