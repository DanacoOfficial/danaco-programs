---
skill: sd-cpp
danaco-id: danaco-id-0047
program: sd-cpp
plik: references/bledy-typowe-agenta.md
temat: "Czego agent zwykle nie robi albo robi źle przy generowaniu obrazów w sd-cpp, w układzie źle i dobrze z dowodami z pomiarów"
---

# Błędy typowe agenta

## Kiedy czytać ten plik

Czytaj przed pierwszym generowaniem w zadaniu i przy każdej serii, która „nie wychodzi”. Model językowy pisze prompt jak do rozmowy, ocenia wynik po tym, że plik
powstał, a przy modelu dyfuzyjnym oba nawyki kosztują minuty i dają obrazy bez myśli.

## 1. Prompt bez koncepcji

Źle: `honey jar, professional product photo, high quality, 4k, modern, beautiful`.
Dobrze: rdzeń, cztery kierunki o różnych ideach, scena z kadrem, światłem i wolnym miejscem na tekst (`references/koncepcja-obrazu.md`).
Dowód: ten sam model i ziarno; wynik bez koncepcji to poprawny słoik na tle bez myśli, wynik z ideą „miód jako światło” to słoik świecący w oknie z plamą
światła na ścianie i gładką ścianą na nagłówek (`references/przyklady-pasieka.md`).

## 2. Ocena po tym, że plik powstał

Źle: „wygenerowano 4 obrazy, gotowe”. Kod wyjścia 0 mówi tylko, że proces się zakończył.
Dobrze: każdy obraz otwierasz narzędziem Read i odpowiadasz na pytania z `references/ocena-i-wybor.md`: czy widać ideę, czy podmiot jest cały, czy jest miejsce
na tekst, czy geometria jest poprawna, czy napis jest poprawny. Pomiar skryptem uzupełnia oko, nie zastępuje go.
Dowód: kierunek „kapelusz pszczelarza” miał oba obrazy poprawne technicznie (werdykt OK), ale model narysował zwykły słomkowy kapelusz bez siatki, więc idea
(nieobecność pszczelarza) przestała się czytać; tylko oko to widzi.

## 3. Jeden obraz zamiast planszy

Źle: jeden prompt, jedno ziarno, „to jest ten”.
Dobrze: cztery kierunki × dwa ziarna na planszy (`scripts/seria-wariantow.sh`). Dwa ziarna pokazują, czy to prompt, czy przypadek: w serii pasieki ten sam
kierunek dawał dwa podobne obrazy, ale „cień lipy” w obu wypełnił cały kadr stołem. Taką wadę kierunku widać dopiero na dwóch próbach.

## 4. Brak polecenia o kadrze i wolnej przestrzeni

Źle: prompt kończy się na nastroju. Model wybiera kadr ciasno, podmiot na środku, nagłówku brak miejsca.
Dobrze: dwa zdania: gdzie stoi podmiot i że jest cały, co jest puste i po której stronie. Sprawdź miarą `spokoj_L` i `spokoj_P`
z `scripts/ocena-wariantow.sh`: strona pod tekst ma mieć wartość poniżej 1,5; zmierzone: gładka ściana 0,4, zajęty blat stołu 6–9.
Uwaga: model nie zawsze słucha. W kierunku „cień lipy” prośba „the right half left empty” została zignorowana; wtedy zmień scenę (mniej stołu, szerszy kadr), nie dopisuj
trzeciego zdania.

## 5. Słowa o jakości zamiast opisu sceny

Źle: `…, masterpiece, best quality, 8k, ultra detailed, award-winning`.
Dobrze: aparat, obiektyw, światło, materiał (`50mm photograph, soft window light, matte plaster`). Enkodery tych modeli czytają zdania, a nie tagi; słowa o jakości
zmieniają kompozycję bez zysku ostrości.

## 6. Domyślne parametry

Źle: `sd-cpp $Z_IMAGE -p "…"` bez `--cfg-scale 1 --steps 4`, bez `-o`, bez ziarna. Domyślnie CFG 7, 20 kroków, ziarno 42 i zapis do `./output.png`: model destylowany
pracuje kilka razy dłużej, obraz jest przepalony, a kolejne uruchomienia nadpisują ten sam plik albo dają ten sam obraz.
Dobrze: parametry z tabeli modeli w `references/modele.md` i skrypt `seria-wariantow.sh`, który je ustawia.

## 7. Zmiana wielu rzeczy naraz

Źle: nowy prompt, nowe ziarno, nowy rozmiar i nowa liczba kroków w jednej próbie.
Dobrze: jedna zmiana, to samo ziarno i kroki, porównanie obok siebie (`magick a.png b.png +append`). Liczba kroków i rozmiar zmieniają kompozycję tak samo jak ziarno.

## 8. Finał przez zmianę rozmiaru

Źle: „zrobię finał w większym rozmiarze z tym samym ziarnem”. Ziarno w innym rozmiarze daje inną scenę.
Dobrze: wybrany szkic zostaje kompozycją; powiększ go (`--hires`, ESRGAN) albo, jeśli scena ma zostać, przejdź na model docelowy i obejrzyj wynik od nowa
(`references/ocena-i-wybor.md`, sekcja o finale).

## 9. Napis klienta w obrazie

Źle: „SKLEP Z MIODEM, od 1998 roku, ul. Lipowa 5” w prompcie. Drobne napisy kończą się wymyślonymi literami (zmierzone: etykieta słoika w briefie bez koncepcji).
Dobrze: obraz bez tekstu, napis w `magick` albo HTML z fontem marki. Wyjątek: duży, krótki napis w scenie (szyld „MIÓD LIPOWY” wyszedł poprawnie w Z-Image-Turbo i Qwen-Image w jednej próbie), sprawdzony literka po literce.

## 10. Obiekt bez sprawdzenia geometrii

Źle: akceptujesz kubek, rękę, krzesło po ogólnym wrażeniu. FLUX.2 klein narysował kubek z dwoma uchami w próbie audytu serwera (02.10.2026).
Dobrze: przy każdym wariancie liczysz uszy, palce, nogi mebla, okna. Błąd geometrii naprawia inne ziarno, nie `img2img`.

## 11. Dwa ciężkie procesy naraz

Źle: seria w tle i kolejny `sd-cpp`, ComfyUI albo serwer HTTP obok. Każdy model zajmuje 10–24 GB, a jeden proces zużywa wszystkie rdzenie.
Dobrze: jeden proces dyfuzyjny, `nice -n 10`, `timeout`; `ps -eo pid,rss,args | grep '[s]d-cli'` przed startem.

## 12. Obraz jako dowód albo znak

Źle: obraz z dyfuzji jako zdjęcie produktu, logo do rejestracji, wizerunek osoby.
Dobrze: wizualizacja koncepcyjna z adnotacją dla klienta. Wierny produkt to render (`blender`) albo fotografia, logo to wektor (`inkscape`).

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sd-cpp` · danaco-id-0047 · plik `references/bledy-typowe-agenta.md`
