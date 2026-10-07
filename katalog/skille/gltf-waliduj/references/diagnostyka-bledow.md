---
skill: gltf-waliduj
danaco-id: danaco-id-0018
program: gltf-waliduj
plik: references/diagnostyka-bledow.md
temat: "Diagnostyka komunikatów walidatora glTF: kategorie przyczyn, kolejność sprawdzania i właściwe narzędzie naprawy"
---

# Diagnostyka błędów zgłaszanych przez gltf-waliduj

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy polecenie `gltf-waliduj` zakończyło się kodem 1 albo gdy raport zawiera ostrzeżenia i trzeba ustalić, skąd się biorą i kto powinien je naprawić. Plik porządkuje przyczyny według kategorii, a nie według pełnego katalogu kodów, bo kodów jest wiele, a ich lista zmienia się między wersjami walidatora. Dokładną treść komunikatu zawsze czytaj z wyniku konkretnego uruchomienia. Opisu budowy raportu szukaj w `raport-i-format.md`.

## Spis treści

1. Kolejność postępowania
2. Błędy kontenera GLB
3. Błędy dokumentu JSON
4. Błędy odwołań i zasobów zewnętrznych
5. Błędy akcesorów i danych geometrii
6. Błędy materiałów, tekstur i rozszerzeń
7. Ostrzeżenia, informacje i podpowiedzi
8. Kto naprawia: dostawca modelu czy narzędzie obróbki
9. Czego walidator nie sprawdza

## 1. Kolejność postępowania

1. Uruchom `gltf-waliduj plik --json raport.json` i zapisz kod wyjścia. Kod 2 to błąd wywołania: popraw ścieżkę lub opcję i uruchom ponownie.
2. Przy kodzie 1 przeczytaj pierwszy komunikat. Walidator zwykle raportuje najpierw przyczynę, a kolejne komunikaty bywają jej skutkami (na przykład uszkodzony indeks powoduje kilka błędów akcesorów).
3. Odczytaj `pointer` komunikatu: to ścieżka do wadliwego elementu w dokumencie JSON. Dla pliku `.glb` wyjmij fragment JSON i obejrzyj element pod wskazanym wskaźnikiem.
4. Napraw jedną przyczynę i uruchom walidację ponownie; liczba błędów powinna spaść o całą grupę skutków.
5. Przy plikach, które mają setki komunikatów, ogranicz wyjście opcją `--max-bledy` i zajmij się pierwszymi.

## 2. Błędy kontenera GLB

Błędy kontenera dotyczą nagłówka i fragmentów pliku `.glb`: złego napisu początkowego, wersji kontenera innej niż 2, długości w nagłówku niezgodnej z rozmiarem pliku, fragmentów o niewłaściwym typie lub kolejności, braku wyrównania do czterech bajtów oraz przedwczesnego końca danych. Charakterystyczny przykład to `GLB_UNEXPECTED_END_OF_CHUNK_DATA`, który daje plik ucięty w środku fragmentu.

Przyczyny w praktyce: przerwane pobieranie lub kopiowanie, ucięcie przy przesyłaniu przez pocztę lub komunikator, zapis do pełnego dysku, plik pobrany jako strona HTML z komunikatem błędu zamiast modelu. Pierwsza kontrola to porównanie rozmiaru pliku z rozmiarem u nadawcy i sprawdzenie pierwszych czterech bajtów (powinny tworzyć napis `glTF`). Naprawa polega na ponownym pobraniu pliku; model uszkodzony na poziomie kontenera nie nadaje się do ręcznego ratowania. Obcięty plik wygenerowany przepisem 4 z `SKILL.md` pokazuje ten przypadek w kontrolowanych warunkach.

## 3. Błędy dokumentu JSON

Fragment JSON (w pliku `.gltf` cały plik) musi być poprawnym dokumentem JSON zakodowanym w UTF-8, a jego obiekty muszą mieć pola wymagane przez specyfikację i pola o dozwolonych typach i wartościach. Walidator zgłasza: niepoprawną składnię, brak pola obowiązkowego (na przykład `asset.version`), pole o złym typie, wartość spoza dozwolonego zakresu, nieznane pole tam, gdzie specyfikacja go nie dopuszcza.

Przyczyny: ręczna edycja pliku, eksporter niezgodny ze specyfikacją, kodowanie inne niż UTF-8 (na przykład z markerem BOM na początku). Napraw w eksporterze, a gdy nie ma takiej możliwości, w programie obróbki, który przepisuje model od nowa (`gltf-transform` zapisuje dokument od nowa na podstawie danych odczytanych z pliku). Po naprawie waliduj wynik.

## 4. Błędy odwołań i zasobów zewnętrznych

Model odwołuje się do elementów po indeksie, a bufory i obrazy mogą być plikami zewnętrznymi. Komunikaty tej kategorii dotyczą: indeksu spoza zakresu tablicy, odwołania do elementu, którego typ nie pasuje, pliku zewnętrznego, którego nie ma obok modelu, identyfikatora `data:` o niepoprawnym kodowaniu, rozmiaru bufora innego niż zadeklarowany w `byteLength`.

Przyczyny: przeniesienie samego pliku `.gltf` bez towarzyszących `.bin` i tekstur, zmiana nazw plików po eksporcie, ręczne usunięcie elementu z tablicy bez poprawienia indeksów. Waliduj model z katalogu, w którym leży razem z zasobami. Jeśli klient przysłał sam plik `.gltf`, poproś o komplet albo o wersję `.glb`, która nosi zasoby w środku i nie ma tego problemu.

## 5. Błędy akcesorów i danych geometrii

To najliczniejsza grupa. Akcesor mówi, jak czytać bajty z widoku bufora; walidator sprawdza, czy opis zgadza się z danymi:

- akcesor wychodzi poza widok bufora albo widok poza bufor;
- przesunięcie lub krok nie są wielokrotnością rozmiaru składowej;
- deklarowane `min` i `max` nie zgadzają się z faktycznymi wartościami (w modelu przykładowym z `scripts/zbuduj-model.sh` zgodne wartości zadeklarowano jawnie, bo akcesor położenia musi je mieć);
- indeks prymitywu wskazuje wierzchołek, którego nie ma (wartość większa niż liczba wierzchołków minus jeden);
- liczba indeksów nie dzieli się przez trzy dla trybu trójkątów;
- wartości zmiennoprzecinkowe nie są liczbami skończonymi;
- wektory normalne nie są jednostkowe, styczne mają niedozwoloną współrzędną znaku;
- atrybuty jednego prymitywu mają różne liczby elementów.

Przyczyny: błąd eksportera, ręczne przepisywanie danych, kompresja stratna zastosowana na danych, które nie powinny jej podlegać. Naprawa zwykle wymaga ponownego eksportu z programu źródłowego z poprawnymi ustawieniami; `gltf-transform` potrafi przeliczyć część pól pochodnych (na przykład `min` i `max`), ale uszkodzonych danych geometrii nie odtworzy. Gdy walidator zgłasza wiele komunikatów o jednym akcesorze, to zwykle jeden błąd i jego skutki.

## 6. Błędy materiałów, tekstur i rozszerzeń

Komunikaty tej kategorii dotyczą: współczynników materiału poza dozwolonym przedziałem, tekstury wskazującej brakujący obraz lub próbnik, obrazu w formacie niezgodnym z deklaracją typu `mimeType`, użycia rozszerzenia bez zadeklarowania go w `extensionsUsed`, deklaracji rozszerzenia wymaganego (`extensionsRequired`), którego dane nie występują w modelu, oraz niezgodności parametrów rozszerzenia z jego specyfikacją.

Walidator zna wiele rozszerzeń KHR i EXT. Rozszerzenie nieznane zgłasza jako informację; nie jest to błąd, ale aplikacja docelowa musi je obsługiwać. Jeśli po obróbce w `extensionsUsed` pojawiły się rozszerzenia kompresji (geometrii lub tekstur), upewnij się, że strona i narzędzia kadrowania mają odpowiednie dekodery. Walidator tego nie zbada, bo sprawdza tylko plik.

## 7. Ostrzeżenia, informacje i podpowiedzi

Ostrzeżenia (waga 1) nie zmieniają kodu wyjścia, ale mówią o rzeczach, które zwykle są pomyłką lub marnotrawstwem: obiekty zadeklarowane i nieużywane (węzły, materiały, tekstury, akcesory bez odwołań), podejrzane wartości przekształceń, brak wygładzonych normalnych tam, gdzie materiał ich oczekuje. Informacje (waga 2) dotyczą cech dopuszczalnych, lecz wartych odnotowania, na przykład użycia rozszerzenia nieznanego walidatorowi. Podpowiedzi (waga 3) to sugestie usprawnień.

Przy odbiorze modelu od klienta rozsądna reguła brzmi: błędy odrzucają model, ostrzeżenia trafiają do wiadomości dostawcy, informacje i podpowiedzi zostają w raporcie. Jeśli klient wymaga modelu bez uwag, bramka powinna czytać `issues.numWarnings` z raportu JSON; sam kod wyjścia 0 tego nie gwarantuje. Zbędne obiekty zwykle usuwa `gltf-transform` (operacje czyszczące), co jest bezpiecznym usprawnieniem po uzgodnieniu z dostawcą.

## 8. Kto naprawia: dostawca modelu czy narzędzie obróbki

| Kategoria | Naprawia zwykle | Uwaga |
|---|---|---|
| uszkodzony kontener GLB | dostawca (ponowne przesłanie) | nie ratuj ręcznie |
| niepoprawny JSON, brak pól | autor eksportera lub dostawca | po naprawie waliduj ponownie |
| brakujące zasoby zewnętrzne | dostawca lub osoba kompletująca pliki | waliduj z katalogu z zasobami |
| błędy geometrii i akcesorów | dostawca (nowy eksport) | `gltf-transform` poprawia tylko pola pochodne |
| rozszerzenia i tekstury | dostawca lub operator obróbki | sprawdź dekodery po stronie strony |
| ostrzeżenia o nieużywanych obiektach | operator obróbki | czyszczenie modelu poleceniem `gltf-transform` |

Zasada ogólna: nie poprawiaj ręcznie binarnych danych modelu. Jeżeli jedyną drogą jest ręczna edycja dokumentu JSON, rób ją na pliku `.gltf` w edytorze tekstu, a po każdej zmianie waliduj plik ponownie.

## 9. Czego walidator nie sprawdza

- Wydajności: waga pliku, liczba trójkątów i liczba wywołań rysowania nie są kryterium zgodności. Odczytasz je z `info` i porównasz z wymaganiami projektu.
- Wyglądu: poprawny model może być brzydki, źle oświetlony lub w złej skali. Do oceny wyglądu użyj kadru z `model-viewer-kadr`.
- Praw autorskich i licencji modelu: walidator o nich nic nie wie.
- Zdolności dekodowania rozszerzeń po stronie odbiorcy.
- Poprawności znaczeniowej: model przedstawiający coś innego niż zamówiono przejdzie walidację.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gltf-waliduj` · danaco-id-0018 · plik `references/diagnostyka-bledow.md`
