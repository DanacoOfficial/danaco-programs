---
skill: semgrep
danaco-id: danaco-id-0086
program: semgrep
plik: references/kryteria-jakosci.md
temat: "Po czym poznać dobry skan, dobrą regułę i dobry raport; lista kontrolna przed oddaniem"
---

# Kryteria jakości

Kiedy czytać ten plik: przed oddaniem raportu z audytu, przed dodaniem reguły do kontroli i przed ogłoszeniem kodu gotowym.

## Skan

| Miara | Próg | Skąd |
|---|---|---|
| plików przeskanowanych | równa liczbie plików źródłowych języków w projekcie (±wykluczenia) | `paths.scanned` w JSON, wiersz `plików=` kontroli |
| błędów parsowania | 0, albo każdy plik z błędem wymieniony w raporcie | `errors` w JSON |
| zestawów reguł | język + frameworki + `generic/secrets` + własne; co najmniej 1 zestaw na język w projekcie | `kontrola-sast.sh --pokaz` |
| `--no-git-ignore` albo tryb diff | zawsze jedno z dwóch | polecenie |
| czas | skan 3 małych aplikacji do ok. 2 minut; powyżej 10 minut ogranicz zestawy lub wyklucz katalogi | pomiar |

## Reguła własna

| Kryterium | Próg |
|---|---|
| test | co najmniej 1 `ruleid` i 1 `ok` (bezpieczny sobowtór), `semgrep scan --test` bez błędu |
| precyzja na próbce | 1,00 dla wagi ERROR (blokującej); dla WARNING dopuszczalny szum zmierzony i opisany |
| komunikat | co jest źle, dlaczego, jak poprawić, w jednym akapicie, po polsku |
| metadane | `cwe`, `category`, `owasp` — SARIF grupuje po nich |
| `fix` | tylko gdy poprawka jest jednoznaczna; test `.fixed` obowiązkowy |
| id | prefiks `danaco-` i język (`danaco-go-ssrf`) |

## Raport z audytu

Raport jest dobry, gdy czytelnik, który nie widział skanu, wie co poprawić jako pierwsze. Zawiera:

1. zakres: katalog, język, liczba plików, zestawy reguł, wersja semgrepa, tryb (pełny/diff);
2. tabelę miejsc: `plik:linia`, waga, CWE, jedno zdanie o przepływie danych, status (do poprawy / fałszywe / wyciszone z powodem);
3. liczby: trafienia → miejsca → prawdziwe → fałszywe (przy audycie poprawek: pozostałe);
4. poprawki wykonane i dowód (ponowny skan: 0 miejsc o wadze ≥ progu);
5. czego skan nie obejmuje (autoryzacja, zależności, konfiguracja, logika) i które narzędzie to obejmuje.

## Lista kontrolna przed oddaniem

- [ ] liczba plików w skanie zgadza się z projektem; brak błędów parsowania;
- [ ] zestawy dobrane do języka, nie cały rejestr;
- [ ] trafienia scalone w miejsca;
- [ ] każde miejsce ma status; wyciszenia mają sufiks reguły i powód;
- [ ] reguły wyłączone po pomiarze, z liczbą TP/FP przed i po;
- [ ] nowe reguły mają `ruleid` i `ok`, `--test` zielony;
- [ ] SARIF zawiera `version 2.1.0` i niepustą listę `results` tam, gdzie są miejsca;
- [ ] w raporcie jest akapit „czego ten skan nie widzi”.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `semgrep` · danaco-id-0086 · plik `references/kryteria-jakosci.md`
