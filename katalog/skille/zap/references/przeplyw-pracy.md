---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do raportu: zgoda i cel, skan pasywny, skan aktywny, poprawka, skan potwierdzający"
---

# Przepływ pracy: od zlecenia do raportu

Kiedy czytać ten plik: na początku każdego zlecenia skanu aplikacji WWW lub API.

## Zasada

Skan to pomiar, nie werdykt. Wartość daje pętla: **skan → alert → poprawka konkretnej przyczyny → ten sam skan → różnica**.
Raport bez skanu potwierdzającego mówi tylko, co było źle, a nie, że jest dobrze.

## Kroki

| Krok | Co robisz | Decyzja |
|---|---|---|
| 1. Cel i zgoda | adres, środowisko, kto zgodził się na skan aktywny | produkcja i hosty cudze: tylko skan pasywny albo zgoda na piśmie; w pracy własnej cel to aplikacja próbna na `127.0.0.1` |
| 2. Zakres | jakie ścieżki, czy logowanie, czy API, co wykluczyć (`/wyloguj`, usuwanie, płatności, wysyłka poczty) | wykluczenia dopisz do `excludePaths` zanim ruszy pająk |
| 3. Rozpoznanie | pająk klasyczny (`spider`), dla aplikacji JS dodatkowo `spiderAjax`; dla API import opisu | policz adresy: pająk, który znalazł 1 adres, nie pokrył aplikacji |
| 4. Skan pasywny | `passiveScan-wait` po pająku | brakujące nagłówki, ciasteczka, wersje, ujawnienia; zero ataków |
| 5. Skan aktywny | tylko cel testowy, polityka z listą reguł, limit czasu | `references/pasywny-czy-aktywny.md` |
| 6. Czytanie alertów | tabela `scripts/alerty.py`, szczegóły trafień, odrzucenie fałszywych | `references/alerty-i-falszywe-trafienia.md` |
| 7. Poprawka | jedna przyczyna, jedna zmiana w kodzie lub konfiguracji | `references/poprawki.md` |
| 8. Skan potwierdzający | ten sam plan, ten sam cel, porównanie | `scripts/alerty.py --porownaj` |
| 9. Raport | cel, zakres, zgoda, wersja ZAP, alerty z poprawkami, wynik ponownego skanu, czego nie testowano | `references/kryteria-jakosci.md` |

## Pierwszy skan w 3 poleceniach (cel próbny)

```bash
python3 "$SKILL_DIR/scripts/aplikacja-podatna.py" port.txt &        # cel na 127.0.0.1, port w port.txt
"$SKILL_DIR/scripts/kontrola-zap.sh" "$SKILL_DIR/assets/plan-pasywny.yaml" "http://127.0.0.1:$(cat port.txt)" wyniki
python3 "$SKILL_DIR/scripts/alerty.py" wyniki/zap-raport.json --szczegoly
```

Proces w tle zatrzymuj po PID (`kill $!`), nigdy po nazwie.

## Czas i obciążenie

Plan pasywny małej strony: około 25 s i 700 MB pamięci. Skan aktywny jest ciężki: na serwerze z wieloma
sesjami uruchamiaj go przez wspólny mechanizm kolejki ciężkich prób i w tle, a w tym czasie czytaj alerty
pasywne. Limity zawsze jawne: `maxDuration` planu, `maxScanDurationInMins`, `maxRuleDurationInMins`, `timeout` procesu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/przeplyw-pracy.md`
