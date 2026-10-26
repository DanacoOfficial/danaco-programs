---
skill: zap
danaco-id: danaco-id-0091
program: zap
plik: references/kryteria-jakosci.md
temat: "Po czym poznać dobry skan i dobry raport: progi, pokrycie, lista kontrolna"
---

# Kryteria jakości skanu i raportu

Kiedy czytać ten plik: przed oddaniem raportu i przed ogłoszeniem aplikacji bezpieczną.

## Skan

| Miara | Próg | Skąd |
|---|---|---|
| pokrycie pająka | liczba adresów ≥ liczba stron znanych z mapy aplikacji (±wykluczenia); dla celu próbnego: wszystkie ścieżki z `/_trafienia` | statystyka `automation.spider.urls.added`, liczniki |
| uwierzytelnienie | `requestor` na stronie chronionej = 200; po skanie ZAP nadal zalogowany | `responseStatusCode`, weryfikacja sesji |
| API | liczba operacji OpenAPI = liczba zaimportowanych adresów | raport, `/_trafienia` |
| skan pasywny | `passiveScan-wait` przed raportem, `recordsToScan = 0` | plan, demon |
| skan aktywny | polityka z listą reguł, limity czasu, wykluczenia, cel testowy | plan |
| powtarzalność | ten sam plan w repozytorium, wersja ZAP w raporcie | plik planu |
| czas | plan pasywny małej strony do ok. 1 min; aktywny celu próbnego 2–4 min; powyżej godziny zawęź politykę | pomiar |

## Raport

Raport dobry odpowiada na pytania: co skanowano (adresy, rodzaj, zgoda), czym (wersja ZAP, plan), co znaleziono
(alerty wg `riskcode`, każdy z dowodem), co zrobić (poprawka przyczyny), czy zadziałało (porównanie przed/po),
czego nie sprawdzono (logika, autoryzacja obiektowa, kontrola dostępu między kontami, TLS, zależności).

| Kryterium | Próg |
|---|---|
| alert średni i wyższy | ma `uri`, `param`, `attack`/`evidence` i powtórzenie ręczne |
| poprawka | wskazuje plik lub ustawienie, nie ogólnik („waliduj dane”) |
| skan potwierdzający | ten sam plan; naprawione alerty zniknęły, nowe wyjaśnione |
| fałszywe trafienia | wymienione z uzasadnieniem, nie wyciszone po cichu |
| zakres nietestowany | wymieniony wprost |

## Lista kontrolna przed oddaniem

1. Zgoda i cel zapisane; skan aktywny tylko na środowisku testowym.
2. Pokrycie udowodnione liczbą (pająk, import API, logowanie).
3. Alerty czytane po `riskcode` i `confidence`, instancje obejrzane.
4. Każdy alert średni i wyższy: poprawka + skan potwierdzający.
5. Sekrety (hasło konta testowego, token) nie trafiły do planu, dziennika ani raportu.
6. Procesy zakończone po PID: `ss -ltnp` nie pokazuje portu demona ani celu.
7. Raport nie twierdzi „aplikacja jest bezpieczna”, tylko „skan nie wykrył X w zakresie Y”.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `zap` · danaco-id-0091 · plik `references/kryteria-jakosci.md`
