---
skill: svgo
danaco-id: danaco-id-0613
program: svgo
plik: references/plugins-and-pitfalls.md
temat: "Wtyczki preset-default SVGO 4.1.0: kategorie, ryzyko wizualne, szukanie wtyczki, która zepsuła plik"
---

# Wtyczki preset-default i pułapki agresywnej optymalizacji

Kiedy czytać ten plik: gdy zoptymalizowany SVG wygląda inaczej niż oryginał, gdy piszesz własny
`svgo.config.mjs` albo musisz uzasadnić, którą wtyczkę wyłączyć dla danego rodzaju grafiki.

## Kategorie wtyczek w `preset-default`

**Czyszczenie metadanych (zawsze bezpieczne, żadnego ryzyka wizualnego):**
- `removeComments` — usuwa komentarze XML (np. `<!-- Wygenerowane w Ilustratorze -->`).
- `removeMetadata` — usuwa blok `<metadata>` (informacje o programie źródłowym, historii edycji).
- `removeEditorsNSData` — usuwa przestrzenie nazw i atrybuty specyficzne dla edytorów (`inkscape:`,
  `sodipodi:`, atrybuty Illustratora typu `id="Warstwa_1"`).
- `removeXMLProcInst` — usuwa deklarację `<?xml version="1.0"?>` (niepotrzebna dla SVG wstawianego
  inline w HTML, może być potrzebna dla plików `.svg` otwieranych jako samodzielny dokument w
  niektórych starszych czytnikach — rzadki przypadek na współczesnym webie).
- `removeDoctype`, `removeXMLNS` (ta ostatnia poza domyślnym presetem, bo `xmlns` bywa wymagany przy
  osadzaniu SVG jako samodzielnego pliku `<img src="...svg">`, nie tylko inline).

**Redukcja geometrii (bezpieczne przy typowych ikonach, testuj na bardzo precyzyjnej grafice):**
- `convertPathData` — przelicza i skraca zapis ścieżek (`M`, `L`, `C` itd.) do równoważnej, krótszej
  formy, z zaokrągleniem do zadanej precyzji. Zweryfikowane w głównym pliku: `M 10,10 L 90,10 L
  90,90 L 10,90 Z` skrócone do `M10 10h80v80H10Z` (użycie względnych poleceń `h`/`v` zamiast
  bezwzględnych `L`, gdzie to możliwe).
- `cleanupNumericValues` — przycina nadmiarową precyzję liczb (`50.0000` → `50`).
- `removeUselessStrokeAndFill` — usuwa `stroke`/`fill`, które efektywnie nic nie renderują (np.
  szerokość obrysu bliska zeru — zweryfikowane w głównym pliku: `stroke-width="0.000001"` usunięty
  całkowicie razem z powiązanym `stroke`).
- `mergePaths` — łączy wiele ścieżek w jedną, gdy da się to zrobić bez zmiany wyniku renderowania
  (mniej elementów w drzewie DOM SVG = szybszy parsing).

**Scalanie i upraszczanie struktury (zwykle bezpieczne, ale sprawdzaj przy złożonych plikach):**
- `collapseGroups` — spłaszcza zbędne zagnieżdżone grupy `<g>` bez własnych atrybutów transformacji/
  stylu.
- `convertShapeToPath` — zamienia proste kształty (`<rect>`, `<circle>` bez zaokrągleń) na
  równoważny `<path>`, gdy to krótsze w zapisie — **uwaga:** to może zaskoczyć przy code review, jeśli
  ktoś szuka `<circle>` w kodzie źródłowym po optymalizacji i go nie znajduje, mimo że wizualnie
  element nadal jest kołem.
- `cleanupIds` — usuwa nieużywane ID, minifikuje (skraca) używane. **Najbardziej ryzykowna wtyczka
  dla plików z zewnętrznymi odwołaniami** (patrz sekcja pułapek niżej) — w testach na tym serwerze z
  wersją 4.1.0 zachowanie było zachowawcze (ID przetrwało), ale nie polegaj na tym bez sprawdzenia
  dla każdego nowego typu pliku/wersji svgo.

## Wtyczki ryzykowne — kiedy wyłączyć

| Wtyczka | Ryzyko | Kiedy wyłączyć |
|---|---|---|
| `cleanupIds` | Może usunąć/przemianować ID używane przez `<use href="#id">` z INNEGO pliku, przez JS (`document.getElementById`), albo przez animacje SMIL/CSS odwołujące się po nazwie | Sprite'y ikon (`<symbol>`/`<use>`), pliki z animacjami, SVG manipulowane przez JS w runtime |
| `removeViewBox` (poza `preset-default` w 4.1.0; działa tylko dopisana jawnie) | Usuwa `viewBox`, jeśli `width`/`height` są ustawione — łamie responsywne skalowanie SVG w CSS (`width: 100%` bez `viewBox` nie przeskaluje proporcjonalnie) | Ikony/logo, które mają być skalowane przez CSS zamiast mieć sztywny rozmiar w pikselach |
| `convertPathData` z bardzo niską `--precision` | Widoczne artefakty na szczegółowych krzywych (mapy, portrety wektorowe, precyzyjne ilustracje) | Precyzyjna grafika — zostaw domyślną precyzję albo podnieś ją zamiast obniżać |
| `removeUnknownsAndDefaults` | Może usunąć atrybut, który wygląda na „domyślny", ale jest celowo nadpisany przez CSS zewnętrzny w sposób niewidoczny dla svgo analizującego tylko dany plik | SVG, których wygląd zależy od arkusza stylów strony hosta, nie tylko od własnej zawartości pliku |
| `inlineStyles` | Przenosi reguły z `<style>` bezpośrednio jako atrybuty — może kolidować, gdy strona hosta ma własne reguły CSS celujące w te same selektory wewnątrz SVG | SVG osadzane inline w HTML, gdzie strona ma zewnętrzne style celujące w klasy wewnątrz SVG |

## Wzorzec configu „bezpiecznego dla sprite'ów ikon"

Dla zestawu ikon SVG używanych jako `<symbol>`/`<use>` (typowy wzorzec dla systemu ikon Danaco):

```js
export default {
  plugins: [
    {
      name: "preset-default",
      params: {
        overrides: {
          cleanupIds: false,       // ID muszą przetrwać dla <use href="#id">
        },
      },
    },
  ],
};
```

## Integracja z hookiem gita/kontrolą web Danaco

Podobnie jak `prettier`/`eslint`, svgo warto uruchamiać automatycznie przed commitem na nowo dodanych
plikach `.svg`:

```yaml
# fragment lefthook.yml
pre-commit:
  commands:
    svgo:
      glob: "*.svg"
      run: svgo --multipass {staged_files} && git add {staged_files}
```

W przeciwieństwie do `prettier --write`, `svgo` bez `-o` **nadpisuje plik w miejscu** — w hooku
pre-commit to pożądane (chcemy zoptymalizowaną wersję trafiającą do commita), ale przy pierwszym
ręcznym uruchomieniu na nieznanym zestawie plików zawsze używaj `-o` do osobnego pliku/katalogu, żeby
mieć możliwość porównania przed automatycznym nadpisaniem oryginałów w repozytorium.

## Debugowanie różnicy wizualnej po optymalizacji — checklist

1. Wyrenderuj oba pliki do PNG (`rsvg-convert`) i porównaj (`magick compare -metric AE`) — patrz
   przepis 12 głównego pliku. Zero różniących się pikseli = bezpiecznie.
2. Jeśli są różnice: uruchom optymalizację z `--show-plugins`, następnie z configem wyłączającym
   wtyczki po kolei (zacznij od `cleanupIds`, `removeUselessStrokeAndFill`, `convertShapeToPath` —
   najczęstsi winowajcy), aż różnica zniknie.
3. Sprawdź, czy plik oryginalny nie polegał na czymś nietypowym: stylach zdefiniowanych w
   zewnętrznym arkuszu CSS strony (nie w samym pliku SVG) celujących w klasy/ID, które svgo
   przemianowało lub usunęło — to jedyny przypadek, gdzie sam plik SVG „wygląda poprawnie" w
   izolacji, ale przestaje działać poprawnie w kontekście strony.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `svgo` · danaco-id-0613 · plik `references/plugins-and-pitfalls.md`
