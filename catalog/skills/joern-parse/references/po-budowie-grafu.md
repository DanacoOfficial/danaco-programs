---
skill: joern-parse
danaco-id: danaco-id-0067
program: joern-parse
plik: references/po-budowie-grafu.md
temat: "Co zrobić z grafem cpg.bin: konsola joern, joern-scan, serwer REST; różnica między joern-parse a importCode"
---

# Dalsze kroki po zbudowaniu grafu

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy graf `cpg.bin` już powstał i zastanawiasz się, jak go użyć: otworzyć w
konsoli, uruchomić zapytania, skan albo serwer, albo gdy wybierasz między osobnym krokiem
`joern-parse` a `importCode` wewnątrz skryptu.

## Spis treści

1. Rola cpg.bin w rodzinie Joern
2. joern-parse czy importCode
3. Otwarcie grafu w konsoli
4. Zapytania w skryptach
5. Skan podatności
6. Serwer REST
7. Granice tego skilla

## 1. Rola cpg.bin w rodzinie Joern

`joern-parse` jest samodzielnym krokiem budowy grafu własności kodu (CPG). Z kodu źródłowego
tworzy plik binarny, który potem otwiera `joern` (zapytania CPGQL), czytają `joern-scan` i serwer
REST. Podział pracy w rodzinie:

| Polecenie | Rola | Skill |
|---|---|---|
| `joern-parse` | budowa grafu do pliku | `joern-parse` |
| `joern` | zapytania CPGQL, skrypty, serwer REST | `joern` |
| `joern-scan` | gotowe reguły podatności | `joern-scan` |

## 2. joern-parse czy importCode

| Kryterium | `joern-parse` | `importCode` w skrypcie `.sc` |
|---|---|---|
| Moment budowy | osobny krok, plik na dysku | wewnątrz sesji lub skryptu |
| Powtarzanie zapytań | graf budowany raz, wiele zapytań | graf w katalogu `workspace/` |
| Użycie w CI | prosty krok bez powłoki | wymaga skryptu |
| Kontrola nazwy wyniku | opcja `-o` | katalog `workspace/<projekt>/` |
| Wybór języka | opcja `--language` | wybór automatyczny |

Wybierz `joern-parse`, gdy graf ma powstać w skrypcie lub CI, gdy chcesz mieć plik grafu do
ponownego użycia albo gdy trzeba wymusić język.

## 3. Otwarcie grafu w konsoli

Wczytanie grafu do konsoli: `joern cpg.bin`. Jest to praca interaktywna człowieka. W
automatyzacji nie uruchamiaj `joern` bez `--script` i `< /dev/null`, bo polecenie wejdzie w
powłokę i zawiesi proces. Zasady uruchamiania nieinteraktywnego: skill `joern`.

## 4. Zapytania w skryptach

Przykład z rejestru programów:

```
joern-parse src/ -o cpg.bin && joern --script zapytanie.sc --param cpgFile=cpg.bin
```

Forma skryptu z parametrem `cpgFile` nie została sprawdzona na serwerze w tej paczce. Sprawdzone
wywołania skryptów (z `importCode`) opisuje skill `joern`.

## 5. Skan podatności

`joern-scan` buduje graf i skanuje go gotowymi regułami, a przy pierwszym uruchomieniu pobiera
zapytania przez sieć. Gotowe reguły i ich ograniczenia: skill `joern-scan`. Szeroki skan SAST to
zadanie dla `semgrep` albo `codeql`; `joern-parse` służy do budowy grafu, nie do skanowania.

## 6. Serwer REST

Serwer `joern --server` obsługuje zapytania przez HTTP (`POST /query`, `GET /result/<uuid>`) na
`127.0.0.1`. Pozwala uniknąć kosztu startu JVM przy każdym zapytaniu. Opis w skillu `joern`.

## 7. Granice tego skilla

- `joern-parse` nie analizuje i nie raportuje podatności; buduje graf.
- Błędy kodu źródłowego, których parser nie rozumie, mogą dać niepełny graf; sprawdź go
  zapytaniem kontrolnym.
- Aktualizacja źródeł wymaga ponownej budowy grafu; stary `cpg.bin` nie śledzi zmian.
- Wynik analizy zależy od jakości grafu, więc najpierw upewnij się, że graf zawiera znane funkcje.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `joern-parse` · danaco-id-0067 · plik `references/po-budowie-grafu.md`
