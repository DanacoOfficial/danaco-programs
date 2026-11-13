---
skill: mockup
danaco-id: danaco-id-0022
program: mockup
plik: references/business-card-scene-options.md
temat: "Opcje sceny wizytowka polecenia mockup: znaczenie, wartości domyślne, zależności i dobór"
---

# Opcje sceny `wizytowka` polecenia `mockup`

## Kiedy czytać ten plik

Czytaj ten plik, gdy trzeba ustawić konkretną opcję polecenia `mockup wizytowka` — folię, tłoczenie,
blat, kąt kamery, rozdzielczość, liczbę próbek, transformację widoku — albo gdy wynik nie zgadza się z
oczekiwaniem i trzeba ustalić, która opcja za to odpowiada. Przygotowanie plików wejściowych opisuje
`references/input-preparation.md`, a kolor marki — `references/color-and-exposure.md`.

## Spis treści

1. Składnia i położenie sceny
2. Tabela opcji
3. Zależności między opcjami
4. Opcje a koszt czasu
5. Dobór ustawień do celu
6. Przepisy

## 1. Składnia i położenie sceny

Polecenie ma postać `mockup <scena> [opcje]`. Bez argumentu `mockup` wypisuje listę scen. Na razie jest
jedna scena, `wizytowka`, a jej opcje wypisuje `mockup wizytowka --help`. Oba wywołania nie uruchamiają
Blendera i kończą się w ułamku sekundy.

Plik sceny to `/danaco-nexus/danaco-programs/assets/sceny-mockupow/sceny/wizytowka.py`. Obok leży katalog
`przyklady/wizytowka/` z przykładowymi wejściami: `front.png`, `tyl.png`, `folia.png` i `normal.png`.
Przykładowa składnia pełnego wywołania:

```bash
mockup wizytowka --front front.png --folia maska.png --normal normal.png -o wynik.png
```

## 2. Tabela opcji

| Opcja | Znaczenie | Domyślnie |
|---|---|---|
| `--front` (wymagana) | grafika przodu, proporcje 85:55 (1700×1100 px odpowiada 508 ppi) | brak |
| `--tyl` | druga karta w kadrze (tył) | brak |
| `--folia` | maska folii: biel to folia, czerń to papier, ten sam rozmiar co front | brak |
| `--normal` | mapa normalnych tłoczenia; działa tylko pod folią, gdy jest maska | brak |
| `--blat` | katalog z `zasoby/3d/ambientcg` albo `jasny`; literówka daje cichy płaski blat | `Concrete025` |
| `--kolor-folii` | `zloto`, `srebro`, `miedz` albo `#RRGGBB` | `zloto` |
| `--kat` | nachylenie kamery od pionu w stopniach | 35 |
| `--szer`, `--wys` | rozdzielczość renderu | 1600×1067 |
| `--probki` | maksymalna liczba próbek, adaptacyjnie, próg szumu 0,02 | 96 |
| `--widok` | transformacja widoku: `Filmic`, `Standard`, `AgX` (dodana 02.10.2026) | `Filmic` |
| `--ekspozycja` | korekta ekspozycji w EV (dodana 02.10.2026) | 0 |
| `-o` | plik wynikowy PNG | — |

## 3. Zależności między opcjami

- **`--normal` bez `--folia` nie daje efektu.** Tłoczenie jest widoczne wyłącznie pod folią, więc mapa
  normalnych bez maski jest ignorowana. Zawsze podawaj obie opcje razem.
- **`--folia` ma ten sam rozmiar co `--front`.** Maska, która nie pokrywa się z grafiką, daje folię
  przesuniętą względem elementów.
- **`--kolor-folii` działa tylko tam, gdzie maska jest biała.** Bez `--folia` kolor folii nie ma
  zastosowania.
- **`--tyl` dodaje drugą kartę do kadru**, więc zmienia kompozycję; podgląd kadru wykonaj z `--tyl`, jeśli
  finał ma ją zawierać.
- **`--widok` i `--ekspozycja` działają razem.** Sama zmiana na `Standard` bez ujemnej ekspozycji przepala
  papier — zob. `references/color-and-exposure.md`.
- **`--blat` przyjmuje nazwę katalogu**, nie ścieżkę. Nazwy odczytasz poleceniem
  `ls /danaco-nexus/danaco-programs/assets/3d/ambientcg`. Wartość `jasny` daje jasny blat bez tekstury.

## 4. Opcje a koszt czasu

Pomiary z 02.10.2026: pełny render w 1600×1067 przy 64 próbkach trwa około 6,2–7 s renderu plus około
1,5 s startu. Podgląd `--probki 24 --szer 800 --wys 533` to około 1 s renderu. Z opcji kosztowych
decyduje więc liczba próbek i rozdzielczość: obie obniża się na podglądzie i podnosi do finału. Próg szumu
0,02 sprawia, że `--probki` jest górnym limitem, a nie stałą liczbą — gładkie powierzchnie kończą
wcześniej.

## 5. Dobór ustawień do celu

| Cel | Ustawienia |
|---|---|
| sprawdzenie kadru i układu | `--probki 24 --szer 800 --wys 533` |
| wierny kolor marki | `--widok Standard --ekspozycja -2.5` |
| folia złota na białym papierze | `--kat 45`–`55`, żeby folia łapała odblask |
| folia na ciemnej karcie | domyślny kąt 35 wystarcza |
| tekst drobny, wydruk powiększony | większy `--front` i `--szer`, na przykład 3400×2200 przy `--szer 3200` |
| ujęcie nastrojowe | domyślny `Filmic`, bez korekty ekspozycji |

## 6. Przepisy

Lista scen i opcje sceny:

```bash przepis
mockup 2>&1 | grep -q wizytowka && echo scena-wizytowka-na-liscie
mockup wizytowka --help 2>&1 | grep -q -- '--front' && echo opcja-front-opisana
# oczekiwane: scena-wizytowka-na-liscie
# oczekiwane: opcja-front-opisana
```

Render z podwyższonym kątem kamery dla folii na jasnym papierze:

```bash przepis
sh $SKILL_DIR/scripts/wejscia-wizytowki.sh .
env -u DISPLAY mockup wizytowka --front front.png --folia folia.png --kolor-folii srebro --kat 50 --probki 24 --szer 800 --wys 533 -o srebro.png
test -s srebro.png && echo plik-utworzony
# oczekiwane: plik-utworzony
```

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mockup` · danaco-id-0022 · plik `references/business-card-scene-options.md`
