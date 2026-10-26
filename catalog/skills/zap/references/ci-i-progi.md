---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/ci-i-progi.md
temat: "Kontrola w CI: exitStatus, progi, SARIF, plan nocny, wyciszenia z terminem"
---

# Progi i kod wyjścia do CI

Kiedy czytać ten plik: przy wpinaniu ZAP w potok CI lub w skrypt wdrożenia.

## Kod wyjścia planu

Zadanie `exitStatus` na końcu planu ustawia kod procesu `zap -cmd -autorun`:

| Kod | Znaczenie | Ustawienie |
|---|---|---|
| 0 | czysto | brak alertów od `warnLevel` w górę |
| 2 | ostrzeżenie | alert o ryzyku `warnLevel` lub wyższym, ale poniżej `errorLevel` |
| 1 | błąd | alert o ryzyku `errorLevel` lub wyższym **albo** błąd wykonania planu (zły parametr, niedostępny cel) |

Poziomy: `Informational`, `Low`, `Medium`, `High`. Kody 1 i 2 zmieniasz (`errorExitValue`, `warnExitValue`).
Kod 1 jest niejednoznaczny: odróżnij „znaleziono High” od „plan się nie wykonał” po dzienniku (`Automation plan failures`
z listą) albo po tym, czy powstał raport.

## Jakie progi

| Etap | `errorLevel` | `warnLevel` | Uzasadnienie |
|---|---|---|---|
| zatwierdzenie (skan pasywny) | High | Medium | brakujące nagłówki (średnie) blokują wydanie dopiero po decyzji zespołu, wysokie od razu |
| wydanie na produkcję | Medium | Low | świeżo naprawiona aplikacja ma zero średnich |
| nocny aktywny na środowisku testowym | High | Medium | raport trafia do zgłoszeń, nie zatrzymuje wszystkich |

Zacznij od progu, który dziś przechodzi, i go **zaostrzaj** — próg, który od pierwszego dnia czerwieni potok,
kończy wyłączeniem kontroli. Zasada „nie pogarszaj”: porównanie z raportem poprzedniego skanu
(`scripts/alerty.py --porownaj`) i porażka tylko przy nowych alertach.

## Pokrycie jako część kontroli

Kontrola zielona przy skanie, który nie dotarł do aplikacji, jest gorsza niż czerwona. Do planu dopisz test statystyki
pająka (`automation.spider.urls.added >= N`, `onFail: error`) i, dla logowania, `requestor` ze statusem 200 na stronie
chronionej. Dla API: liczba operacji z opisu = liczba zaimportowanych adresów.

## SARIF i zgłoszenia

`sarif-json` ładuje się do przeglądu wyników w GitHub (Code Scanning) i narzędziach IDE. Zapisuj go pod własną
nazwą (`zap-sarif`), inaczej nadpisze raport `traditional-json`. HTML zachowaj jako artefakt do czytania, JSON do
porównań. Przy wynikach wysokiego ryzyka zgłoszenie ma: adres, żądanie `attack`, odpowiedź `evidence`, poprawkę, termin.

## Wyciszenia z terminem

Alert znany i zaakceptowany wyciszasz w `alertFilter` z komentarzem: powód, osoba, data wygaśnięcia. Przegląd
wyciszeń co kwartał: lista, która tylko rośnie, to lista zaakceptowanych luk bez właściciela.

## Przykład potoku (skrypt)

```bash
"$SKILL_DIR/scripts/kontrola-zap.sh" "$SKILL_DIR/assets/plan-pasywny.yaml" "$ADRES_TESTOWY" wyniki
KOD=$?
[ $KOD -eq 0 ] || python3 "$SKILL_DIR/scripts/alerty.py" wyniki/zap-raport.json --min-ryzyko 2 --szczegoly
exit $KOD
```

`kontrola-zap.sh` odmawia celu spoza `127.0.0.1`, dopóki nie ustawisz `ZAP_CEL_UZGODNIONY=tak` — to świadomy krok, nie domyślność.
Szerszą kontrolę jakości zmiany (testy, lint, typy) prowadzi program `danaco-quality-check`; ZAP jest jednym z jej wejść dla zmian w aplikacji.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/ci-i-progi.md`
