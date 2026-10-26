---
skill: danaco-diagnostic
danaco-id: danaco-id-1221
program: danaco-diagnostic
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do raportu: kolejność kroków diagnozy zaczynanej od stanu serwerów i decyzje na każdym etapie"
---

# Przepływ pracy diagnozy

## Kiedy czytać ten plik

Na początku każdej diagnozy serwera: „dlaczego zwalnia", „co się dzieje", „czy wszystko w porządku",
„czy kopia się wykonała", „ile miejsca". Pokazuje kolejność kroków i to, po czym poznać, że można przejść dalej.

## Zasada: najpierw stan, potem narzędzie

Model, zapytany o wolny serwer, zwykle od razu uruchamia `top` albo `journalctl`. To pomiar jednego
wycinka bez wiedzy, który wycinek ma znaczenie. Usługa `danaco-diagnostic` zebrała już 5 serwerów, policzyła
progi i podała `alarmy` z `rada`. Jedno zapytanie (ok. 870 KB, 11.10.2026) mówi, od którego programu zacząć.

## Siedem kroków

1. **Pobierz stan do pliku, nie na ekran.** `curl -s -m 20 http://127.0.0.1:9180/api/stan > "$TMPDIR/stan.json"`.
   Sprawdź `wygenerowano` i `serwery.<nazwa>.zebrano`: różnica ponad 2 minuty znaczy, że zbieranie utknęło
   (zwykle 10-20 s; `czas_zbierania_ms` na nexusie to ok. 10 s, na danaco-server poniżej 1 s).
2. **Przegląd skryptem.** `python3 $SKILL_DIR/scripts/podsumuj-stan.py "$TMPDIR/stan.json" --bez-informacji`.
   Czytasz kolejno: osiągalność serwerów, PSI i obciążenie na wątek, pamięć i swap, dyski ponad progiem, alarmy
   od krytycznych.
3. **Posortuj alarmy na wymagające dowodu i resztę.**
   `python3 $SKILL_DIR/scripts/rozpoznaj-falszywe.py "$TMPDIR/stan.json" --serwer danaco-nexus`. Klasy inne
   niż `do-dowodu` odnotuj w raporcie jednym zdaniem i odłóż (`references/falszywe-alarmy.md`).
4. **Trend i porównanie.** `trend-stanu.py` mówi, czy problem rośnie, trwa, czy był skokiem;
   `porownaj-serwery.py` mówi, czy to cecha jednego serwera, czy całej floty (`references/trend-i-swiezosc.md`,
   `references/porownanie-serwerow.md`).
5. **Jeden alarm do dowodu innym programem.** Wybierz z `references/od-alarmu-do-programu.md` program dla obszaru
   alarmu; ten program daje dowód, którego stan nie zawiera (wiersz dziennika, kto trzyma pamięć, które urządzenie).
6. **Przyczyna to łańcuch, nie alarm.** Alarmy z jednej chwili często są jednym zdarzeniem widzianym trzy razy
   (dysk pełny, więc kopia nie ma miejsca na migawkę, więc alarm kopii). Zapisz kolejność przyczyn.
7. **Raport w pięciu częściach**: stan, alarm, dowód, przyczyna, zalecenie (`references/raport-diagnozy.md`).

## Decyzje po drodze

| Co widzisz | Decyzja |
|---|---|
| `osiagalny: false` bez `wylaczony: true` | serwer nie odpowiada: najpierw sieć (`siec.sasiedzi`, `ping`, `ssh`), nie diagnoza usług |
| `osiagalny: false` i `wylaczony: true` | stan zamierzony, brak danych; nie raportuj jako awarii |
| zero alarmów, ale użytkownik skarży się na wolne działanie | alarm jest progiem, nie oceną: sprawdź PSI, `procesor.najwiecej`, trend; próg nie widzi pojedynczej usługi |
| alarm krytyczny starszy niż godzina z `od` dalekim od teraz | trwały stan, nie incydent: sprawdź, co zmieniło się w `od` (dziennik w oknie) |
| alarm informacyjny z `powiadomienie:` w id | zdarzenie z ostatniej doby (usługa się zatrzymała), już po fakcie; dowód w `journalctl -u` |
| wskaźnik na progu, trend płaski | stały poziom pracy serwera; nie szukaj awarii, opisz obciążenie źródłami |

## Kiedy skończyć

Diagnoza jest skończona, gdy każdy alarm krytyczny i ostrzeżenie ma jedną z trzech etykiet: przyczyna z dowodem,
fałszywy z uzasadnieniem, albo niezwiązany z pytaniem. Alarm bez etykiety to luka w raporcie.

## Czego ten program nie zrobi

Stan nie zawiera treści dziennika, nie pokazuje historii starszej niż godzina (`trend`), nie widzi zdarzeń między
zbieraniami (co ok. 20-60 s) i nie rozstrzyga o przyczynie. Alarm mówi, że próg przekroczono, nie dlaczego.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-diagnostic` · danaco-id-1221 · plik `references/przeplyw-pracy.md`
