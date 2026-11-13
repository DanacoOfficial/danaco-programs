---
skill: gradio
danaco-id: danaco-id-0036
program: gradio
plik: references/interface-and-components.md
temat: "Budowa demo w Gradio: Interface, Blocks, komponenty, przykłady, komunikaty błędów, kolejka"
---

# Interfejs, komponenty i układ aplikacji Gradio

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy piszesz własną aplikację Gradio dla klienta: wybierasz między
`gr.Interface` a `gr.Blocks`, dobierasz komponenty, układasz ekran albo potrzebujesz czytelnych
komunikatów błędu. Uruchamianie i testy programowe są w `SKILL.md` i `references/client-and-endpoints.md`.

## Spis treści

1. Interface czy Blocks
2. Komponenty wejścia i wyjścia
3. Przykłady, domyślne wartości i etykiety
4. Błędy, ostrzeżenia i komunikaty
5. Układ w Blocks
6. Kolejka i równoległość
7. Kryteria dobrego demo dla klienta

## 1. Interface czy Blocks

| Potrzeba | Wybór | Dlaczego |
|---|---|---|
| jedna funkcja, kilka pól, jeden wynik | `gr.Interface` | najmniej kodu, układ gotowy |
| kilka kroków na jednym ekranie, zależne pola, zakładki | `gr.Blocks` | pełna kontrola nad układem i zdarzeniami |
| tylko wywoływanie z kodu, bez ekranu | funkcja Pythona bez Gradio | Gradio nie jest tu potrzebne |

Skrypt `$SKILL_DIR/scripts/demo-gradio.py` używa `gr.Interface`: funkcja `oblicz_brutto`, dwa
wejścia (`gr.Number` i `gr.Dropdown`), jedno wyjście (`gr.Textbox`). Zacznij od `Interface`
i przechodź na `Blocks` dopiero, gdy układ przestaje wystarczać.

## 2. Komponenty wejścia i wyjścia

| Komponent | Zastosowanie | Uwagi |
|---|---|---|
| `gr.Number` | liczba | `label` z jednostką, `value` jako typowa wartość |
| `gr.Textbox` | tekst wejściowy i wynikowy | `lines` dla wielu wierszy |
| `gr.Dropdown` | wybór z ograniczonej listy | zamiast wolnego tekstu, gdy wartości są znane |
| `gr.Slider` | liczba z zakresu | `minimum`, `maximum`, `step` |
| `gr.Image` | obraz wejściowy lub wynikowy | `type="pil"` albo ścieżka pliku |
| `gr.File` | plik wejściowy lub do pobrania | plik trafia do katalogu tymczasowego Gradio |

W deklaracji `inputs` i `outputs` kolejność komponentów odpowiada kolejności argumentów
funkcji i wartości zwracanych. Błąd kolejności objawia się komunikatem o złym typie, nie
ostrzeżeniem układu.

Skrót tekstowy `inputs="text"` bywa wygodny w próbach (`gr.Interface(fn=powitaj, inputs="text",
outputs="text")`), ale w demo dla klienta zawsze używaj jawnych komponentów z etykietami.

## 3. Przykłady, domyślne wartości i etykiety

- `examples=[[100, 23], [250, 8]]` w `Interface` dodaje klikalne wiersze przykładowe; każdy
  wiersz ma tyle wartości, ile jest wejść.
- Wartość domyślna `value=` ma pokazywać typowy przypadek, żeby od razu po otwarciu ekranu dało
  się kliknąć przycisk wysłania i zobaczyć wynik.
- Etykieta zawiera jednostkę: `Netto [zł]`, `Stawka VAT [%]`.
- Tytuł (`title`) opisuje funkcję: „Kalkulator VAT”, nie nazwę techniczną skryptu.
- `flagging_mode="never"` wyłącza przycisk zgłaszania, którego klient nie potrzebuje i który
  zapisywałby dane na dysk.

## 4. Błędy, ostrzeżenia i komunikaty

Błąd przeznaczony dla użytkownika zgłaszaj wyjątkiem `gr.Error("treść")`. Użytkownik widzi
wtedy komunikat w oknie aplikacji, a nie ślad stosu:

```python
def oblicz_brutto(netto: float, stawka: int) -> str:
    if netto is None or netto < 0:
        raise gr.Error("Kwota netto musi być liczbą nieujemną.")
```

Dla powiadomień niebędących błędem służą `gr.Warning("treść")` i `gr.Info("treść")` wywołane
wewnątrz funkcji. Zasady treści komunikatu: napisz, co się stało i co użytkownik może zrobić,
bez nazw wewnętrznych i bez żargonu. Klient programowy dostaje przy `gr.Error` wyjątek po stronie
wywołania (`references/client-and-endpoints.md`).

## 5. Układ w Blocks

```python
with gr.Blocks(title="Kalkulator VAT") as demo:
    with gr.Row():
        netto = gr.Number(label="Netto [zł]", value=100)
        stawka = gr.Dropdown([23, 8, 5, 0], value=23, label="Stawka VAT [%]")
    wynik = gr.Textbox(label="Wynik")
    przycisk = gr.Button("Oblicz")
    przycisk.click(oblicz_brutto, inputs=[netto, stawka], outputs=wynik)
```

Zakładki (`gr.Tab`) grupują niezależne funkcje, a `gr.Row` i `gr.Column` układają pola obok
siebie. Zmienna przypisana do `gr.Blocks` nazywa się `demo`, bo tak wywołuje ją
`gradio app.py` w trybie przeładowania (sekcja 5 w `SKILL.md`).

## 6. Kolejka i równoległość

Funkcja, która trwa długo (model ML, przetwarzanie obrazu), blokuje inne żądania, jeśli
kolejka jest wyłączona albo limit równoległości jest zbyt mały. Reguły:

1. Zostaw włączoną kolejkę (domyślnie włączona w aplikacjach z `launch`).
2. Dla funkcji obciążających procesor ogranicz równoległość tak, żeby liczba równoczesnych
   wykonań nie przekraczała liczby rdzeni przeznaczonych dla usługi.
3. Funkcja wywoływana z `gr.Interface` pozostaje zwykłą funkcją Pythona: błędy i czas
   działania obserwuj jak w zwykłym skrypcie.

## 7. Kryteria dobrego demo dla klienta

1. Ekran po otwarciu pokazuje typowy przypadek i działający przycisk.
2. Etykiety mają jednostki, a wybory są ograniczone listą.
3. Błąd użytkownika to `gr.Error` z poradą, nie ślad stosu.
4. Są przykłady do kliknięcia.
5. Aplikacja nasłuchuje na `127.0.0.1`, nie ma `share=True` i nie wysyła telemetrii.
6. Test programowy (`$SKILL_DIR/scripts/klient-gradio.py`) przechodzi dla przykładów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gradio` · danaco-id-0036 · plik `references/interface-and-components.md`
