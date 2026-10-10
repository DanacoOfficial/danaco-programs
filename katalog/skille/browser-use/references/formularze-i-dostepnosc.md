---
skill: browser-use
danaco-id: danaco-id-1064
program: browser-use
plik: references/formularze-i-dostepnosc.md
temat: "Wybór elementu przez drzewo dostępności, formularze, ramki z innej witryny, wgrywanie plików i błędy agenta"
---

# Formularze, drzewo dostępności i ramki

## Kiedy czytać ten plik

Gdy strona ma coś więcej niż jeden prosty formularz: wiele kontrolek bez stabilnych selektorów, ramki, pole pliku, framework kontrolujący pola albo logowanie.

## Znajdowanie elementów: najpierw drzewo dostępności

Drzewo dostępności zawiera rolę, nazwę i identyfikator węzła każdego elementu, a selektor CSS często zmienia się wraz z wersją strony. `scripts/kontrolki.py` wypisuje kontrolki z rolami interakcji i środkami w pikselach widoku:

```
textbox	Imię i nazwisko	(272, 151)
spinbutton	Liczba sztuk	(272, 239)
combobox	Dostawa	(272, 324)
button	Wyślij zamówienie	(272, 388)
```

Środek elementu liczy się z `DOM.getBoxModel` (średnia czterech narożników pola `content`). Współrzędne poza widokiem (ujemne albo większe niż `page_info()["h"]`) oznaczają, że trzeba przewinąć. Do HTML przez `js(...)` sięgaj, gdy elementu nie ma w drzewie (canvas, nietypowe kontrolki).

## Kolejność kroków przy formularzu

1. `fill_input(selektor, tekst)` dla pól tekstowych i liczbowych; pomocnik wywołuje zdarzenia, które zauważa React i Vue (zwykłe ustawienie `value` bywa ignorowane).
2. Lista wyboru: ustaw `value` i wyślij `change`, `js("const s = document.querySelector('#dostawa'); s.value = 'paczkomat'; s.dispatchEvent(new Event('change', {bubbles: true}))")`.
3. Kliknięcie przycisku: środek z `getBoundingClientRect` albo z `kontrolki.py`, potem `click_at_xy(x, y)`.
4. Potwierdzenie skutku: `wait_for_element("#wynik:not(:empty)", timeout=5)` i odczyt tekstu. Strona próbna dopisuje wynik po 400 ms, więc odczyt natychmiast po kliknięciu dałby pusty tekst.
5. Polskie znaki w `fill_input` przechodzą bez dodatkowych ustawień (sprawdzono: `Zażółć Gęślą`).

## Ramki

- Ramka z tej samej witryny jest częścią dokumentu: `js("document.querySelector('iframe').contentDocument.querySelector('#kod').value")`.
- Ramka z innej witryny (inny host, np. `localhost` wobec `127.0.0.1`) jest osobnym celem. Pobierz go: `t = iframe_target("fragment-adresu-ramki")`, potem `js("...", target_id=t)`. Wynik `None` z `iframe_target` w ramce tej samej witryny nie jest błędem, tylko dowodem, że to nie osobny cel.
- Kliknięcia myszą przez `click_at_xy` przechodzą przez ramki bez zmian, bo działają na poziomie okna.

## Wgrywanie plików

`upload_file("#plik", "/ścieżka/bezwzględna/dane.txt")` ustawia plik w polu przez protokół, bez okna wyboru; strona dostaje zdarzenie `change` (sprawdzono: nazwa i rozmiar pojawiły się w stronie). Plik musi istnieć przed wywołaniem.

## Okna dialogowe

Nieobsłużone `alert`, `confirm` i `prompt` blokują JavaScript na karcie: kolejne `js(...)` kończą się `Runtime.evaluate timed out` (sprawdzono). Włącz domenę `Page`, odczytaj zdarzenie z `drain_events()` i zamknij okno:

```python
cdp("Page.enable")
# ... akcja, która otwiera okno ...
zdarzenia = [e for e in drain_events() if e.get("method") == "Page.javascriptDialogOpening"]
print([e["params"]["message"] for e in zdarzenia])
cdp("Page.handleJavaScriptDialog", accept=True)
```

Do `prompt` dodaj `promptText="tekst"`. `Page.enable` wywołaj przed akcją, bo zdarzenia sprzed włączenia domeny nie wracają.

## Pobieranie plików

Katalog pobierania ustawia (sprawdzono: plik `zamowienie.html` pojawił się w katalogu) metoda protokołu `Browser.setDownloadBehavior` (`behavior="allow"`, `downloadPath` jako ścieżka bezwzględna) wywołana przez `cdp(...)`; plik pojawia się w katalogu po zakończeniu pobierania, więc czekaj na jego obecność, nie na kliknięcie.

## Błędy, które popełnia agent

| Błąd | Skutek | Poprawka |
|---|---|---|
| zrzut albo przewijanie na karcie w tle | 5 s lub 60 s oczekiwania i wyjątek | `activate_tab(current_tab())` po `new_tab` |
| kliknięcie bez potwierdzenia skutku | raport „zrobione” przy niezmienionej stronie | po akcji odczytaj tekst, adres albo stan elementu |
| `time.sleep` zamiast warunku | losowe błędy, gdy strona jest wolniejsza | `wait_for_element`, `wait_for_network_idle` |
| `new_tab` w każdym wywołaniu | kilka kart tego samego adresu | `current_tab()` i `list_tabs(include_chrome=False)` |
| nazwa lub tytuł karty z emoji w raporcie | pomyłka z oznaczeniem demona | `BH_TAB_MARKER=0` przed startem demona |
| stałe współrzędne z poprzedniej wersji strony | klik w złe miejsce | współrzędne obliczaj w każdym przebiegu |
| logowanie hasłem przez agenta bez zgody | naruszenie zasad zadania | przy ścianie logowania zatrzymaj się i zapytaj; używaj istniejącej sesji przeglądarki |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `browser-use` · danaco-id-1064 · plik `references/formularze-i-dostepnosc.md`
