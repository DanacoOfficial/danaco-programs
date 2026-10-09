---
name: gltf-waliduj
description: "Walidator modeli glTF 2.0 i GLB według specyfikacji Khronos: liczy błędy, ostrzeżenia, informacje i podpowiedzi, podaje statystyki modelu (trójkąty, wierzchołki, materiały, rozszerzenia) i zapisuje raport JSON. Przy błędach kończy się kodem 1, więc nadaje się na bramkę w potoku. OBOWIĄZKOWO użyj go, gdy dostajesz model 3D od klienta przed wstawieniem na stronę, po każdej obróbce gltf-transform albo gltfpack, gdy trzeba sprawdzić, czy plik GLB nie jest ucięty lub uszkodzony, albo gdy potrzebujesz liczby trójkątów, materiałów i użytych rozszerzeń modelu. Nie optymalizuje i nie naprawia plików."
license: "Treść skilla: © 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone. Program gltf-waliduj: Apache-2.0 (walidator Khronos glTF-Validator)"
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0018
  program: gltf-waliduj
  dziedzina: 3d
  plik: SKILL.md
  wersja-programu: "2.0.0-dev.3.10"
---

# gltf-waliduj

Polecenie `gltf-waliduj` sprawdza, czy plik glTF 2.0 (`.gltf`) albo jego kontener binarny (`.glb`) jest zgodny ze specyfikacją Khronos. Pod spodem działa walidator Khronos glTF-Validator napisany w JavaScripcie, więc polecenie nie renderuje modelu, nie otwiera okna i nie potrzebuje przeglądarki. Jeden przebieg trwa ułamki sekundy (na modelu o ponad dwóch tysiącach wierzchołków około 39 ms). Polecenie `gltf-waliduj` tylko diagnozuje: nie zmienia i nie poprawia sprawdzanego pliku.

Wynik ma dwie postaci. Na standardowym wyjściu pojawia się podsumowanie w postaci tekstu: liczba błędów, ostrzeżeń, informacji i podpowiedzi, a pod nią generator, wersja, siatki, wierzchołki, trójkąty, materiały i rozszerzenia. Opcja `--json` zapisuje do pliku pełny raport z listą komunikatów i dużo bogatszymi statystykami. Decyzje w skryptach opieraj na kodzie wyjścia polecenia `gltf-waliduj` albo na raporcie JSON, nigdy na wyszukiwaniu słów w tekście.

## Kiedy użyć gltf-waliduj, a kiedy innego programu

Użyj polecenia `gltf-waliduj`, gdy:

- dostajesz model 3D od klienta i musisz wiedzieć, czy nadaje się do wstawienia na stronę lub do sklepu, zanim ktokolwiek zacznie go obrabiać;
- skończyłeś obróbkę poleceniem `gltf-transform` albo `gltfpack` i chcesz upewnić się, że wynik jest nadal poprawny (kompresja geometrii i tekstur potrafi dać plik, którego część przeglądarek nie odczyta);
- podejrzewasz, że plik `.glb` został ucięty podczas pobierania lub przesyłania;
- potrzebujesz statystyk: liczby trójkątów, wierzchołków, wywołań rysowania, materiałów, tekstur, animacji, szkieletów, celów morfingu;
- budujesz automatyczną bramkę, która odrzuca modele z niepożądanymi cechami (na przykład ze szkieletem, gdy strona nie obsługuje animacji szkieletowych).

Nie używaj go, gdy:

- model trzeba zmniejszyć, spłaszczyć, skompresować albo naprawić: do tego służą `gltf-transform` i `gltfpack`;
- potrzebujesz obrazu modelu: kadr produktu robi `model-viewer-kadr`, szybki podgląd z dowolnego kąta `f3d`, pełny render `blender`;
- plik jest w innym formacie (OBJ, FBX, STL, USD): `gltf-waliduj` rozumie wyłącznie glTF 2.0.

## Instalacja i ścieżki na serwerze

Polecenie leży w `/danaco-nexus/danaco-programs/bin/gltf-waliduj` i jest w `PATH` na serwerze danaco-nexus, więc wywołujesz je po nazwie. Programy Danaco działają wyłącznie na danaco-nexus; z innych serwerów używaj serwera MCP `danaco-programy` i narzędzia `uruchom`. Wersja w rejestrze to 2.0.0-dev.3.10. Polecenie nie wymaga kluczy, kont ani dostępu do sieci i nie zapisuje niczego poza plikiem wskazanym opcją `--json`.

Zanim użyjesz polecenia `gltf-waliduj` po raz pierwszy w sesji, przeczytaj jego opis narzędziem `opis` serwera `danaco-programy`; bez tego uruchomienie jest blokowane przez hook serwera.

## Składnia i kody wyjścia

```
gltf-waliduj model.glb|model.gltf [--json raport.json] [--max-bledy 100]
```

| Opcja | Działanie |
|---|---|
| `--json raport.json` | zapisuje pełny raport w formacie JSON do wskazanego pliku; tekstowe podsumowanie nadal trafia na standardowe wyjście |
| `--max-bledy 100` | ogranicza liczbę komunikatów wypisywanych w raporcie; przy bardzo zepsutych plikach skraca wyjście |

| Kod wyjścia | Znaczenie |
|---|---|
| 0 | brak błędów (ostrzeżenia, informacje i podpowiedzi nie zmieniają kodu) |
| 1 | w modelu są błędy |
| 2 | złe wywołanie: plik nie istnieje albo użyto nieznanej opcji |

Kod 1 oznacza błędy, a nie ostrzeżenia. Model z ostrzeżeniami kończy się kodem 0; jeśli bramka ma odrzucać także ostrzeżenia, czytaj raport JSON (`issues.numWarnings`). Szczegóły budowy raportu leżą w `references/raport-i-format.md`, a wzorce potoków w `references/potoki-i-bramki.md`.

## Przepisy sprawdzalne

Wszystkie przepisy budują własny model skryptem `$SKILL_DIR/scripts/zbuduj-model.sh`: ten skrypt zapisuje w bieżącym katalogu `trojkat.gltf` (dane osadzone w identyfikatorze `data:`), `trojkat.glb` (ten sam trójkąt w kontenerze binarnym) i `bufor.bin`. Skrypty wywołuj przez `bash` albo `python3 -I`, bez zakładania bitu wykonywania.

Przepis 1: walidacja poprawnego modelu glTF w tekście.

```bash przepis
bash "$SKILL_DIR/scripts/zbuduj-model.sh"
gltf-waliduj trojkat.gltf
# oczekiwane: bledy 0
```

Przepis 2: ten sam model w kontenerze GLB.

```bash przepis
bash "$SKILL_DIR/scripts/zbuduj-model.sh"
gltf-waliduj trojkat.glb
# oczekiwane: bledy 0
```

Przepis 3: raport JSON i odczyt liczb skryptem. Skrypt `czytaj-raport.py` kończy się kodem 1, gdy raport zawiera błędy, więc cały blok przechodzi tylko dla poprawnego modelu.

```bash przepis
bash "$SKILL_DIR/scripts/zbuduj-model.sh"
gltf-waliduj trojkat.glb --json raport.json
test -s raport.json && echo raport-zapisany
python3 -I "$SKILL_DIR/scripts/czytaj-raport.py" raport.json
# oczekiwane: raport-zapisany
# oczekiwane: bledy=0
```

Przepis 4: plik uszkodzony. Obcięty kontener GLB musi dać kod 1. Konstrukcja `|| echo` pokazuje kod bez przerywania bloku.

```bash przepis
bash "$SKILL_DIR/scripts/zbuduj-model.sh"
head -c 60 trojkat.glb > uszkodzony.glb
gltf-waliduj uszkodzony.glb || echo "kod=$?"
# oczekiwane: kod=1
```

Przepis 5: ograniczenie liczby komunikatów opcją `--max-bledy` na pliku uszkodzonym; kod wyjścia nadal wynosi 1.

```bash przepis
bash "$SKILL_DIR/scripts/zbuduj-model.sh"
head -c 60 trojkat.glb > uszkodzony.glb
gltf-waliduj uszkodzony.glb --max-bledy 1 || echo "kod=$?"
# oczekiwane: kod=1
```

Przepis 6: bramka modelu. Skrypt `bramka-modelu.sh` uruchamia `gltf-waliduj`, decyduje po kodzie wyjścia i wypisuje werdykt.

```bash przepis
bash "$SKILL_DIR/scripts/zbuduj-model.sh"
bash "$SKILL_DIR/scripts/bramka-modelu.sh" trojkat.glb
# oczekiwane: model-przyjety
```

Przepis 7: partia modeli od klienta. Wymaga plików klienta, więc nie jest uruchamiany przy teście paczki.

```bash przepis-bez-uruchomienia
# powód: wymaga katalogu klient/ z modelami .glb dostarczonymi przez klienta
for plik in klient/*.glb; do
  bash "$SKILL_DIR/scripts/bramka-modelu.sh" "$plik" || echo "odrzucony: $plik"
done
```

## Najczęstsze pułapki

- Kod wyjścia 1 pojawia się tylko przy błędach. W potoku sprawdzaj `$?`, a w skrypcie z `set -e` pamiętaj, że kod 1 przerwie skrypt; jeśli chcesz zebrać wyniki dla wielu plików, używaj konstrukcji `polecenie || echo`.
- Model z ostrzeżeniami przechodzi bramkę kodu wyjścia. Ostrzeżenia dotyczą rzeczy dopuszczalnych, ale podejrzanych (na przykład nieużywane obiekty); decyzję o ich akceptacji podejmuje człowiek albo reguła w skrypcie czytającym raport JSON.
- Tekstowe podsumowanie jest skrótem. Pola takie jak `hasSkins`, `hasMorphTargets`, `drawCallCount` czy wymiary tekstur znajdziesz dopiero w raporcie JSON (`info`).
- Plik `.gltf` z zewnętrznymi zasobami (osobne `.bin` i tekstury) waliduj z miejsca, w którym leży razem z nimi; brakujący zasób jest zgłaszany jako problem modelu, a nie jako złe wywołanie.
- Poprawny według walidatora model nie musi być szybki w przeglądarce. Walidator ocenia zgodność ze specyfikacją, nie wagę pliku ani liczbę wywołań rysowania; do zmniejszania służą `gltf-transform` i `gltfpack`, a po nich ponowna walidacja.
- Walidacja uszkodzonego pliku GLB zwykle zwraca jeden błąd strukturalny kontenera, na przykład niespodziewany koniec danych fragmentu (`GLB_UNEXPECTED_END_OF_CHUNK_DATA`); reszta komunikatów, które widziałbyś w pełnym pliku, się nie pojawia, bo walidator nie dochodzi do zawartości sceny.
- Wynik zależy od wersji walidatora (w rejestrze 2.0.0-dev.3.10). Nowsze wersje mogą zgłaszać więcej ostrzeżeń niż starsze na tym samym pliku, więc przy porównywaniu raportów z różnych dat zapisuj pole `validatorVersion`.

## Weryfikacja wyniku

Po każdym uruchomieniu polecenia `gltf-waliduj` sprawdź trzy rzeczy: kod wyjścia (0, 1 albo 2), liczbę błędów w podsumowaniu (`bledy 0`) i, jeśli decyzja ma być automatyczna, wartość `issues.numErrors` w raporcie JSON. Gdy w potoku występują dwa kolejne kroki (obróbka, potem walidacja), waliduj wynik obróbki, a nie plik wejściowy: tylko to potwierdza, że obróbka nie zepsuła modelu. Sposób programowego odczytu raportu pokazuje skrypt `scripts/czytaj-raport.py`, a gotową bramkę `scripts/bramka-modelu.sh`.

Typowy łańcuch kontroli modelu od klienta: model dostarczony, `gltf-waliduj` (bramka), `gltf-transform` albo `gltfpack` (optymalizacja, jeśli potrzebna), ponowna walidacja poleceniem `gltf-waliduj`, a na końcu `model-viewer-kadr` (miniatura do karty produktu).

## Pliki paczki

- `references/raport-i-format.md` — sięgnij po niego, gdy musisz zrozumieć budowę modelu glTF, wagi komunikatów albo pola raportu JSON i decydować na ich podstawie.
- `references/potoki-i-bramki.md` — sięgnij po niego, gdy budujesz bramkę w skrypcie, przetwarzasz partię modeli albo łączysz `gltf-waliduj` z `gltf-transform`, `gltfpack` i `model-viewer-kadr`.
- `references/diagnostyka-bledow.md` — sięgnij po niego, gdy walidator zgłasza błędy lub ostrzeżenia i trzeba ustalić, co je powoduje oraz czym naprawić.
- `scripts/zbuduj-model.sh` — buduje najmniejszy poprawny model (trójkąt) w `.gltf` i `.glb`; używany przez wszystkie przepisy do wytworzenia danych wejściowych.
- `scripts/czytaj-raport.py` — czyta raport JSON, wypisuje komunikaty i liczby, zwraca kod 1 przy błędach.
- `scripts/bramka-modelu.sh` — gotowa bramka: wywołuje `gltf-waliduj`, decyduje po kodzie wyjścia, wypisuje `model-przyjety` albo `model-odrzucony`.

## Licencja programu

Polecenie `gltf-waliduj` opiera się na walidatorze Khronos glTF-Validator, udostępnianym na licencji Apache License 2.0. Licencja pozwala na użycie komercyjne. Polecenie nie zawiera modeli AI i nie wymaga kluczy API. Treść tego skilla jest własnością Danaco Holding Group Sp. z o.o.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltf-waliduj` · danaco-id-0018 · plik `SKILL.md`
