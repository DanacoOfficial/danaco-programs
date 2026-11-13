---
skill: gltf-waliduj
danaco-id: danaco-id-0018
program: gltf-waliduj
plik: references/pipelines-and-verification.md
temat: "Kontrole jakości i potoki z gltf-waliduj: kody wyjścia, partie modeli, łączenie z gltf-transform, gltfpack i model-viewer-kadr"
---

# Potoki i kontrole z gltf-waliduj

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy `gltf-waliduj` ma działać jako krok automatycznego procesu: kontrola przed publikacją modelu, kontrola po obróbce, przetwarzanie partii plików od klienta albo łańcuch kilku programów. Plik opisuje, jak użyć kodów wyjścia i raportu JSON, i podpowiada, jak zbudować reguły odrzucania. Budowę raportu znajdziesz w `report-and-format.md`, a rozwiązywanie problemów zgłoszonych przez walidator w `error-diagnostics.md`.

## Spis treści

1. Zasada: decyduje kod wyjścia i raport, nie tekst
2. Kontrola na kod wyjścia
3. Kontrola na raport JSON
4. Partia modeli
5. Walidacja po obróbce
6. Łańcuch z model-viewer-kadr
7. Skrypty w potokach z set -e
8. Co zapisywać w dzienniku

## 1. Zasada: decyduje kod wyjścia i raport, nie tekst

Polecenie `gltf-waliduj` kończy się kodem 0 przy braku błędów, 1 przy błędach i 2 przy złym wywołaniu. Dla potoku to wystarcza w prostym przypadku. Nie zgaduj wyniku z napisów w tekście: układ podsumowania jest przeznaczony dla człowieka. Wyjątkiem jest sprawdzenie, czy w pierwszej linii występuje `bledy 0`, co jest stałą częścią podsumowania i bywa wygodne w krótkim przepisie. Gdy decyzja zależy od cech modelu, zamiast tego odczytaj raport JSON.

## 2. Kontrola na kod wyjścia

Najprostsza kontrola to warunek na kodzie polecenia:

```bash
if gltf-waliduj model.glb; then
  echo "model-przyjety"
else
  echo "model-odrzucony"
fi
```

Taką kontrolę dostarcza gotowy skrypt `scripts/kontrola-modelu.sh`: wywołuje `gltf-waliduj` z opcją `--json`, po sukcesie wypisuje liczby przez `scripts/czytaj-raport.py`, a potem `model-przyjety`; po niepowodzeniu wypisuje `model-odrzucony` i kończy się kodem 1. Skrypt wywołuj przez `bash`, bo pliki paczki nie mają zagwarantowanego bitu wykonywania.

Kod 2 oznacza błąd wywołania (brak pliku, zła opcja). W kontroli traktuj go inaczej niż kod 1: kod 1 mówi, że z modelem jest problem i trzeba go zwrócić dostawcy, a kod 2, że potok jest źle skonfigurowany. Gdy skrypt ma rozróżniać oba przypadki, zapisz kod w zmiennej:

```bash
gltf-waliduj "$plik" --json raport.json
kod=$?
case "$kod" in
  0) echo "przyjety" ;;
  1) echo "odrzucony" ;;
  *) echo "blad wywolania: $kod" >&2; exit 2 ;;
esac
```

W skrypcie z `set -e` takie przypisanie przerwie skrypt przy kodzie 1, zanim `case` się wykona; zastosuj `gltf-waliduj "$plik" --json raport.json || kod=$?` z wcześniejszym ustawieniem `kod=0`.

## 3. Kontrola na raport JSON

Raport pozwala odrzucać modele z powodów, których kod wyjścia nie obejmuje. Przykłady reguł, każdą wyrażasz odczytem pola z `info` lub `issues`:

- model nie może zawierać szkieletu: `info.hasSkins` ma być fałszem, gdy strona nie obsługuje animacji szkieletowych;
- budżet geometrii: `info.totalTriangleCount` poniżej limitu uzgodnionego dla strony mobilnej;
- budżet rysowania: `info.drawCallCount` poniżej limitu;
- brak ostrzeżeń: `issues.numWarnings` równe zero, gdy klient wymaga modelu bez uwag;
- brak tekstur, jeśli model ma być lekki: `info.hasTextures` fałsz;
- wymiary tekstur: pętla po `info.resources` i porównanie wymiarów z limitem.

Skrypt `scripts/czytaj-raport.py` jest podstawą: kończy się kodem 1 przy błędach i wypisuje stałą linię `bledy=… ostrzezenia=… trojkaty=… materialy=…`. Własne reguły dopisuj do niego jako kolejne warunki albo kopiuj go do własnego narzędzia. Granice liczbowe (limity trójkątów i wywołań rysowania) ustala projekt strony, nie ten skill; nie wpisuj ich z pamięci, tylko z wymagań projektu.

## 4. Partia modeli

Dla katalogu z wieloma plikami waliduj każdy plik osobno i zbieraj wyniki, zamiast przerywać na pierwszym błędzie:

```bash
odrzucone=0
for plik in klient/*.glb; do
  bash "$SKILL_DIR/scripts/kontrola-modelu.sh" "$plik" || odrzucone=$((odrzucone + 1))
done
echo "odrzucone: $odrzucone"
```

Każde wywołanie `gltf-waliduj` trwa ułamki sekundy, więc partia kilkuset plików mieści się w minutach i nie wymaga równoległości. Raport JSON zapisuj pod nazwą wynikającą z nazwy pliku (`raporty/model.json`), żeby po przebiegu dało się wrócić do konkretnego pliku i przeczytać wskaźniki `pointer` jego komunikatów. Modele `.gltf` z zewnętrznymi plikami waliduj z katalogu, w którym leżą razem z zasobami.

## 5. Walidacja po obróbce

Każdy program, który przepisuje model, może wyprodukować plik niezgodny ze specyfikacją albo poprawny, ale niedekodowalny na stronie docelowej. Dlatego po `gltf-transform` i `gltfpack` waliduj wynik, nie wejście:

1. zwaliduj oryginał (`gltf-waliduj oryginal.glb`): jeśli ma błędy, obróbka ich nie naprawi i warto je zgłosić dostawcy;
2. wykonaj obróbkę (kompresja geometrii, tekstur, spłaszczenie, usunięcie nieużywanych danych);
3. zwaliduj wynik (`gltf-waliduj wynik.glb --json raport-po.json`) i porównaj `info` przed i po: liczba trójkątów i materiałów nie powinna spaść, jeśli obróbka nie miała tego robić;
4. sprawdź w `extensionsUsed` (raport i tekstowe podsumowanie), jakie rozszerzenia pojawiły się po obróbce: kompresja geometrii i tekstur wymaga dekodera po stronie przeglądarki.

Kompresja geometrii (Draco, Meshopt) i tekstur (KTX2, WebP, AVIF) zmienia zestaw rozszerzeń. Walidator sprawdzi poprawność pliku, ale nie powie, czy strona klienta je zdekoduje.

## 6. Łańcuch z model-viewer-kadr

Po pozytywnej walidacji model można pokazać. Polecenie `model-viewer-kadr` robi kadr produktu z pliku GLB lub glTF w Chrome bez okna. Gdy kadr się nie udaje (komunikat o niepowodzeniu ładowania modelu), pierwszym krokiem diagnozy jest właśnie `gltf-waliduj` na tym samym pliku: poprawny wynik walidatora i niepowodzenie kadru wskazują zwykle na rozszerzenie, którego dekoder nie jest dostępny w renderze, a nie na uszkodzony plik. Duże GLB ładują się w kadrze długo, więc najpierw zmniejsz je poleceniem `gltf-transform` albo `gltfpack`, potem zwaliduj, potem rób kadr.

## 7. Skrypty w potokach z set -e

Gdy cały skrypt działa z `set -e`, kod 1 z `gltf-waliduj` zatrzymuje skrypt. Dla kontroli, która ma przerwać proces, to zachowanie właściwe. Dla partii, w której chcesz zebrać wszystkie wyniki, osłoń wywołanie przez `||`:

```bash
gltf-waliduj "$plik" || echo "odrzucony: $plik"
```

Nie ukrywaj kodu przez `|| true` bez zapisania, że model odrzucono; potem trudno ustalić, który plik był zły.

## 8. Co zapisywać w dzienniku

Przy kontroli przed publikacją zapisuj dla każdego modelu: nazwę pliku, kod wyjścia, wersję walidatora (`validatorVersion` z raportu), liczbę błędów i ostrzeżeń oraz czas. Wersja walidatora ma znaczenie, bo nowsze wydania zgłaszają dodatkowe ostrzeżenia na tym samym pliku, a bez wersji w dzienniku różnica wyglądałaby jak zmiana w modelu. Raporty JSON przechowuj obok modeli, których dotyczą; mają niewielki rozmiar, a pozwalają odtworzyć decyzję kontroli.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltf-waliduj` · danaco-id-0018 · plik `references/pipelines-and-verification.md`
