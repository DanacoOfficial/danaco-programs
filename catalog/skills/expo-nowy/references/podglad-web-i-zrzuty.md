---
skill: expo-nowy
danaco-id: danaco-id-1250
program: expo-nowy
plik: references/podglad-web-i-zrzuty.md
temat: "Podgląd web, zrzuty w 390 px, pomiar i osiem pytań do zrzutu"
---

# Podgląd web i zrzuty w szerokości telefonu

## Kiedy czytać ten plik

Po pierwszej wersji ekranu i po każdej większej zmianie wyglądu: eksport web, zrzuty w 390 px, pomiar, oglądanie Read-em i osiem pytań. Także gdy pytasz, jak zobaczyć aplikację bez urządzenia.

Na serwerze nie ma urządzenia ani emulatora z ekranem, a model bez obrazu nie widzi, co zbudował.
Dowodem wyglądu jest **wersja web** (`react-native-web`) zrzucona `playwright` w 390 px i obejrzana
narzędziem Read. Wersja web nie jest Androidem (kroje, zaokrąglenia systemowe, pasek zakładek różnią się),
ale wykrywa 90% usterek układu, kontrastu i dotyku; pozostałe 10% to emulator (`android-emulator`).

## Eksport i zrzuty

```bash
export __UNSAFE_EXPO_HOME_DIRECTORY="$TMPDIR/expo-dom" EXPO_NO_TELEMETRY=1 CI=1
./node_modules/.bin/expo export --platform web                     # 9 s, dist/
NODE_PATH=/danaco-nexus/danaco-programs/code/node/lib/node_modules \
  node $SKILL_DIR/scripts/zrzuty-ekranow.cjs dist zrzuty            # 8 s, 6 PNG + pomiar
```

Skrypt serwuje `dist/` z powrotem do `index.html` (SPA), otwiera trasy `/`, `/nowe`, `/zamowienie/1`
(własne: `'/trasa:nazwa'`) w jasnym i ciemnym motywie, 390 × 844, skala 2, i dla każdego zrzutu mierzy:

| Pomiar | Próg | Co oznacza |
|---|---|---|
| przepełnienie poziome | 0 px | coś wychodzi poza szerokość telefonu |
| małe cele | 0 | element dotykowy niższy lub węższy niż 44 px |
| słaby kontrast | 0 | tekst poniżej 4,5:1 (duży 3:1) względem tła faktycznie pod nim (`elementsFromPoint`) |

Kod wyjścia 1 przy jakiejkolwiek usterce. Pomiar pomija elementy niewidoczne (`opacity: 0`, `noscript`).

## Stany ekranu do zrzutu

Źródło w szablonie czyta `EXPO_PUBLIC_TRYB_ZRODLA` w czasie eksportu:

```bash
for t in blad pusty ladowanie; do
  EXPO_PUBLIC_TRYB_ZRODLA=$t ./node_modules/.bin/expo export --platform web --output-dir dist-$t --clear
  NODE_PATH=... node $SKILL_DIR/scripts/zrzuty-ekranow.cjs dist-$t zrzuty-$t /:lista
done
```

`--clear` zapewnia, że pakiet powstaje od nowa z bieżącą wartością zmiennej, a nie z pamięci podręcznej Metro.

## Obejrzyj każdy zrzut (Read) i odpowiedz na osiem pytań

1. Co jest największe i najmocniejsze na ekranie — czy to jest sedno ekranu?
2. Czy akcja główna jest jedna i widoczna bez przewijania?
3. Czy widać hierarchię w trzech poziomach (tytuł, treść, pomocnicze), a nie jednolitą szarość?
4. Czy odstępy mają rytm (te same wartości), a bloki układ, nie przypadek?
5. Czy kolor akcentu występuje oszczędnie i znaczy zawsze to samo?
6. Czy ciemny motyw jest osobno zaprojektowany (nie odwrócony), z czytelnymi granicami?
7. Czy pusty obszar jest świadomy (stan pusty z zaproszeniem), a nie zapomniany?
8. Czy ekran odróżnia się od „aplikacji z kursu” — czy po zmianie akcentu na niebieski straciłby sens?

Każde „nie” to poprawka. Zrzut w szerokości 320 px (najmniejszy telefon) ogląda się dla formularzy:
`zrzuty-ekranow.cjs` ma stały 390, więc dla 320 skopiuj skrypt z innym `viewport` albo użyj
`playwright` z `ocena-wizualna.mjs --szerokosci 320` (skill `playwright`, `references/petla-wzroku.md`).

## Granice podglądu web

| Czego nie pokaże | Jak sprawdzić |
|---|---|
| pasek stanu, wcięcie ekranu, nawigacja gestami | emulator lub urządzenie (`android-emulator`, `adb`) |
| `KeyboardAvoidingView`, zachowanie klawiatury | emulator |
| kroje systemowe Androida (Roboto) i iOS (SF) | emulator; w web działa kroj serwera |
| moduły natywne (kamera, powiadomienia) | budowa deweloperska, urządzenie |

Wydajność strony web (Core Web Vitals) i dostępność całej witryny — `lighthouse`, `pa11y`; tu aplikacja
jest eksportem „na próbę”, a nie produktem web. Jeśli produktem ma być strona, wybierz `vite` lub
generator statyczny (`wybor-technologii.md`).

## Serwer podglądu

`expo start --web` uruchamia serwer Metro w tle i wymaga zatrzymania po własnym PID (`SERWER=$!`,
`trap 'kill $SERWER' EXIT`); **nigdy `pkill`/`killall` po nazwie** — trafiasz w cudze procesy `node`.
Do zrzutów wystarcza statyczny eksport, który nie zostawia procesu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `expo-nowy` · danaco-id-1250 · plik `references/podglad-web-i-zrzuty.md`
