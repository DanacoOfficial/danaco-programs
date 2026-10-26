---
skill: florence2
danaco-id: danaco-id-0034
program: florence2
plik: references/jakosc-i-pulapki-opisow.md
temat: "Jakość opisów i ramek florence2: alt-teksty, halucynacje, wybór między od, regiony i fraza"
---

# Jakość opisów i ramek, halucynacje i pułapki

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy opis z `florence2` trafia do klienta (alt-tekst, katalog, opis produktu),
gdy wybierasz między zadaniami `od`, `regiony` i `fraza`, gdy wynik wygląda na zmyślony albo
sprzeczny, gdy fraza po polsku nie działa albo gdy opis trzeba przetłumaczyć na polski.

## Opis modelu to szkic

Opis z `florence2` jest po angielsku i ma charakter szkicu. Zanim trafi do publikacji:

1. Przetłumacz go (`translateLocally -m en-pl-tiny` albo `madlad`) i przeredaguj.
2. Skróć i usuń zwroty typu „The image shows” oraz „Obraz pokazuje”.
3. Sprawdź kolory, liczby i nazwy własne na obrazie.
4. Usuń nazwy marek, osób, miejsc i modeli produktów, chyba że potwierdza je brief zlecenia.

Przykład łańcucha dla opisu kawy (10,4 s razem):

```bash
florence2 kawa.jpg --zadanie opis 2>/dev/null | translateLocally -m en-pl-tiny
```

Wynik tłumaczenia: „Obraz pokazuje filiżankę espresso siedzącego na drewnianym stole, z spodkiem i
łyżką obok niego. Kubek jest wypełniony ciemnym płynem, prawdopodobnie espresso, a spodek ma jasny
kolor. łyżka jest srebrna i ma zakrzywiony uchwyt.” To szkic do redakcji: błędy to „siedzącego”,
„z spodkiem” i mała litera. Po redakcji: „Filiżanka espresso na spodku z łyżeczką, na drewnianym
stole.”

## Alt-tekst według WCAG

Alt-tekst mówi, co jest na obrazie i po co obraz jest na stronie, więc zależy od kontekstu strony,
którego model nie zna. Zwykle mieści się w 125 znakach i nie zaczyna się od „zdjęcie przedstawia”.
Opis z modelu to materiał wyjściowy; kontekst dopisuje redaktor.

## Halucynacje nazw własnych

Model zmyśla nazwy własne. Logo Danaco opisał jako „Instagram logo”: „The image shows the Instagram
logo in the center of a dark background…”. Ikonę Nexusa opisał jako „a colorful icon with a white
letter 'n'… likely a representation of the app 'napp', which is available for both Android and iOS
devices”. Kształt i kolory były opisane poprawnie, nazwy marek wymyślone.

Zasada: `florence2` opisuje to, co widać, nie identyfikuje. Nie używaj go do rozpoznawania marek,
osób, miejsc, modeli produktów ani faktów historycznych o obiekcie. Z opisu usuń każdą nazwę własną,
której nie potwierdza kontekst zadania.

## Sprzeczności między zadaniami i ustawieniami

- Ten sam spodek w zadaniu `opis` był „light color”, a w zadaniu `dlugi-opis` „red”.
- Opis rakiety nocą z `--beams 3` zawierał „clear blue sky”, a z `--beams 1` „starry sky”.

Gdy dwa warianty się wykluczają, zajrzyj do obrazu. Porównanie dwóch zadań albo ustawień jest tanim
sposobem wykrycia halucynacji: szczegół, który zmienia się między wariantami, jest podejrzany.

## Który wybrać: od, regiony czy fraza

| Sytuacja | Zadanie |
|---|---|
| wiesz, czego szukasz (produkt, logo, oko, łyżka) | `fraza` z angielską frazą w `--tekst` |
| nie wiesz, co jest na obrazie, chcesz listę elementów | `regiony` |
| chcesz obiekty z ustalonego słownika klas | `od` |

Zadanie `od` zwraca tylko obiekty, których model jest „pewny” w swoim zbiorze klas, i potrafi
pominąć najważniejszy obiekt kadru. Na zdjęciu rakiety zwróciło dwie latarnie („street light”) bez
rakiety, którą znalazły `regiony` i opisy. Dlatego nie traktuj pustej albo niepełnej listy z `od`
jako dowodu, że obiektu nie ma.

## Fraza po polsku nie działa

Zadanie `fraza` z polską frazą `--tekst "oczy kota"` dało dwie ramki prawie całego obrazu z etykietą
„oczy kota”. Model nie rozumie polskiego i zwraca „cokolwiek”. Frazy zawsze po angielsku;
polską frazę przetłumacz (`translateLocally -m pl-en-tiny`).

Symptom nieudanego grounding to ramka pokrywająca ponad 90% obrazu. Odrzucaj takie ramki: model nie
znalazł frazy.

## Kontrola wzrokowa ramek

Ramki zawsze obejrzyj, zanim użyjesz ich do kadrowania lub masek:

```bash
florence2 kot.jpg --zadanie od 2>/dev/null > od.json
"$PY" "$SKILL_DIR/scripts/rysuj_ramki.py" kot.jpg od.json kot-od.png
```

Skrypt wypisuje liczbę ramek i ścieżkę podglądu (na przykład „1 ramek -> kot-od.png”). Na próbie
ramka obejmowała kota, co potwierdził podgląd. Liczbę obiektów daje także `jq '.bboxes|length'`.

## Limity

- Wyjście wyłącznie po angielsku.
- Brak dowolnych pytań o obraz: tylko zadania z listy. Pytania typu „czy tekst jest czytelny?” to
  zadanie dla `llama-mtmd-cli` z modelem Qwen2.5-VL.
- Brak segmentacji pikselowej: do dokładnych masek `sam3` z ramką z `florence2` jako podpowiedzią,
  albo `rembg` i `transparent-background`.
- Najwyżej 1024 tokeny na odpowiedź.
- Tylko obrazy. Dla PDF najpierw rasteryzacja: `pdftoppm -r 150 -png`.

## Pułapki i ich naprawy: zestawienie

| Pułapka | Naprawa |
|---|---|
| polskie znaki w OCR znikają | `paddleocr`, `tesseract -l pol` |
| fraza po polsku | tłumaczenie na angielski |
| obraz skalowany do 768 × 768 bez proporcji | kafle o proporcjach do 3:1 |
| halucynacje nazw własnych i sprzeczne szczegóły | weryfikacja wzrokowa, porównanie zadań |
| `od` pomija obiekty | `regiony` albo `fraza` |
| ramka na cały obraz w `fraza` | odrzucić, fraza niepoznana |
| pamięć 5 GB | nie uruchamiać równolegle, nie ustawiać limitu poniżej 6 GB |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `florence2` · danaco-id-0034 · plik `references/jakosc-i-pulapki-opisow.md`
