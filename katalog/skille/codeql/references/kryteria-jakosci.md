---
skill: codeql
danaco-id: danaco-id-0059
program: codeql
plik: references/kryteria-jakosci.md
temat: "Po czym poznać dobrą analizę CodeQL: progi liczbowe i lista kontrolna przed oddaniem"
---

# Kryteria jakości analizy

Kiedy czytać ten plik: przed oddaniem raportu z audytu i przy ocenie cudzej analizy.

## Progi

| Miara | Dobrze | Słabo |
|---|---|---|
| baza zawiera kod | `Successfully created database`, pliki wymienione w dzienniku, `print-baseline` niepusty | zero plików, kod kompilowany bez `--command` |
| zestaw | `security-extended` dla audytu, `code-scanning` dla kontroli w CI | `security-and-quality` jako kontrola bezpieczeństwa |
| model zagrożeń | dobrany do typu aplikacji (CLI: `all`) | domyślny dla skryptu wiersza poleceń |
| każdy alert | oceniony: prawdziwy / fałszywy z uzasadnieniem w jednej linii | surowa lista |
| precyzja na próbce z adnotacjami | ≥ 0,9 po wyłączeniu zmierzonego szumu (próbka: 0,79 → 1,00 po jednym zapytaniu) | wyłączanie zapytań bez pomiaru |
| czułość na próbce | 1,00 dla klas, które zapytanie obejmuje; ślepe punkty (np. deserializacja w Go) wymienione | brak informacji o klasach bez zapytania |
| poprawka | przyczyna zamknięta w ujściu, testy aplikacji przechodzą | alert zniknął po przeniesieniu wartości |
| potwierdzenie | nowa baza, alert zniknął, liczba miejsc spadła o naprawione | analiza na starej bazie |
| własny model lub zapytanie | test: kod z podatnością daje alert, sobowtór bezpieczny nie | tylko przypadek prawdziwy |
| czas | zmierzony i podany (budowa i analiza osobno) | „kilka minut” |

## Lista kontrolna przed oddaniem

1. Baza zbudowana świeżo; wymienione języki i tryb budowy.
2. Zestaw, model zagrożeń, wersja CodeQL (`codeql version`) zapisane w raporcie.
3. Liczba miejsc, nie wierszy SARIF; z podziałem na wagę i klasę CWE.
4. Dla każdego prawdziwego: ścieżka źródło → ujście (plik:linia), poprawka, wynik ponownej analizy.
5. Dla każdego fałszywego: powód (sanitizer, stała, nieosiągalne ujście).
6. Ślepe punkty: klasy bez zapytania w zestawie, języki bez bazy, kod generowany i testy poza bazą.
7. Odesłania: zależności (`trivy`, `osv-scanner`), sekrety (`gitleaks`), działająca aplikacja (`zap`), skan szybki (`semgrep`).
8. Pliki robocze (bazy, SARIF) usunięte po pracy albo wskazane jako wynik; bazy nie leżą w `~`.

## Granice wniosku

Pusty wynik z `security-extended` znaczy: „zapytania zestawu nie znalazły przepływu od znanych źródeł do znanych ujść”.
Nie znaczy: „aplikacja jest bezpieczna”. Autoryzacja, logika biznesowa, konfiguracja serwera i zależności leżą poza zasięgiem zapytań.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `codeql` · danaco-id-0059 · plik `references/kryteria-jakosci.md`
