---
skill: tesseract
danaco-id: danaco-id-0457
program: tesseract
plik: references/languages.md
temat: "Dodatkowe języki Tesseract (deu, fra, rus, ukr), katalog danych tessdata i Tesseract w WebAssembly (tesseract.js)"
---

# Dodatkowe języki i Tesseract w WebAssembly

Kiedy czytać ten plik: tekst jest po niemiecku, francusku, rosyjsku albo ukraińsku; trzeba połączyć kilka języków w jednym
przebiegu; albo Tesseract ma działać w Bun lub Node jako pakiet tesseract.js.

## Katalog danych z siedmioma językami

Pakiet systemowy ma tylko `pol`, `eng` i `osd`. Katalog `/danaco-nexus/danaco-programs/documents/tesseract/tessdata`
uzupełnia je o cztery języki wymagane przez Danaco Code CLI, w tym samym wydaniu danych (tessdata_fast 4.1.0).

| Język | Kod | Plik | Rozmiar | Stan przed uzupełnieniem |
|---|---|---|---|---|
| polski | `pol` | `pol.traineddata` | 4 765 518 B | jest w pakiecie systemowym |
| angielski | `eng` | `eng.traineddata` | 4 113 088 B | jest w pakiecie systemowym |
| orientacja i pismo | `osd` | `osd.traineddata` | 10 562 727 B | jest w pakiecie systemowym |
| niemiecki | `deu` | `deu.traineddata` | 1 525 436 B | dodany |
| francuski | `fra` | `fra.traineddata` | 1 130 365 B | dodany |
| rosyjski | `rus` | `rus.traineddata` | 3 861 738 B | dodany |
| ukraiński | `ukr` | `ukr.traineddata` | 3 825 102 B | dodany |

Pliki `pol`, `eng` i `osd` są w katalogu dowiązaniami do `/usr/share/tesseract-ocr/5/tessdata`; razem z dowiązaniami
`configs`, `tessconfigs` i `pdf.ttf` sprawiają, że formaty `pdf`, `tsv`, `hocr` i `alto` działają z tym katalogiem tak
samo jak z systemowym. Sumy SHA-256 siedmiu plików leżą w `SHA256SUMS` w katalogu danych.

## Wskazanie katalogu i łączenie języków

- `TESSDATA_PREFIX=/danaco-nexus/danaco-programs/documents/tesseract/tessdata tesseract skan.png - -l ukr` albo opcja
  `--tessdata-dir` z tą samą ścieżką. Bez nich `tesseract` czyta katalog systemowy i widzi tylko trzy zestawy.
- Języki łączy się znakiem `+`: `-l pol+deu` (dokument dwujęzyczny), `-l ukr+rus` (tekst mieszany). Pierwszy język ma
  pierwszeństwo, a każdy kolejny wydłuża rozpoznawanie, więc podawaj tylko te, które występują w tekście.
- Ukraiński zna litery `і`, `ї`, `є` i `ґ`, których model `rus` nie ma — dla tekstu ukraińskiego używaj `ukr`,
  a dla rosyjskiego `rus`; przy tekście mieszanym `ukr+rus`.
- Błąd `Error opening data file … .traineddata` oznacza brak ścieżki do katalogu danych: ustaw `TESSDATA_PREFIX`.
- Zdjęcia, zrzuty ekranu i trudne układy z cyrylicą daje dokładniej `rapidocr` z modelem rozpoznawania cyrylicy
  (skill `rapidocr`), a Tesseract wybieraj do czystych skanów i szybkich wsadów.

## Tesseract w WebAssembly (tesseract.js)

Pakiet tesseract.js 7.0.0 z domknięciem zależności leży w
`/danaco-nexus/danaco-programs/documents/tesseract/tesseract-js/node_modules` (13 pakietów, sumy SHA-512 w pliku
`INTEGRITY` obok). Danaco Code CLI osadza go w pliku wykonywalnym jako uzupełniające rozpoznawanie tekstu. W Bun
działa bez sieci, gdy podasz lokalny katalog danych, wyłączysz kompresję i pamięć podręczną:

```js
const { createWorker } = require("/danaco-nexus/danaco-programs/documents/tesseract/tesseract-js/node_modules/tesseract.js");
(async () => {
  const worker = await createWorker("ukr", 1, {
    langPath: "/danaco-nexus/danaco-programs/documents/tesseract/tessdata",
    gzip: false,
    cacheMethod: "none",
  });
  const wynik = await worker.recognize("skan.png");
  console.log(wynik.data.text);
  await worker.terminate();
})();
```

Bez `langPath` i `gzip: false` pakiet pobiera dane języka z internetu i próbuje je zapisać w pamięci podręcznej
przeglądarki albo katalogu bieżącego — na tym serwerze zapis w katalogu programów jest zabroniony, a sieć w
`danaco_programs_run` ma ograniczenia. Dla zwykłych zadań na serwerze używaj programu `tesseract`, który jest szybszy.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `tesseract` · danaco-id-0457 · plik `references/languages.md`
