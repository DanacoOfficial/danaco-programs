---
skill: lldb
danaco-id: danaco-id-0775
program: lldb
plik: references/python-lldb-scripts.md
temat: "Skrypty Pythona w lldb: moduł lldb, polecenia własne, pętle po ramkach i wątkach"
---

# Skrypty Pythona w lldb

## Kiedy czytać ten plik

Czytaj go, gdy wynik ma trafić do raportu jako dane, gdy trzeba przejść pętlą po ramkach lub wątkach,
albo gdy zestaw `-o` robi się nieczytelny.

## Spis treści

1. Dwa sposoby
2. Najczęstsze wywołania
3. Przykład pętli
4. Zabezpieczenia

## 1. Dwa sposoby

- Polecenie własne: plik `.py` z funkcją `(debugger, command, result, internal_dict)`, wczytany przez
  `command script import plik.py` i zarejestrowany `command script add -f plik.funkcja nazwa`
  (przepis 5). Po awarii wywołuj je przez `-k nazwa`.
- Interpreter w sesji: `script print(lldb.frame.GetFunctionName())` albo `script` bez argumentów w
  trybie interaktywnym. W trybie wsadowym używaj pierwszego sposobu.

## 2. Najczęstsze wywołania

| Potrzeba | Wywołanie |
|---|---|
| bieżący wątek | `debugger.GetSelectedTarget().GetProcess().GetSelectedThread()` |
| powód zatrzymania | `watek.GetStopDescription(100)` |
| liczba ramek | `watek.GetNumFrames()` |
| ramka N | `watek.GetFrameAtIndex(N)` |
| nazwa funkcji ramki | `ramka.GetFunctionName()` |
| wartość zmiennej | `ramka.FindVariable("n").GetValue()` |
| wiersz źródła | `ramka.GetLineEntry().GetLine()` |

## 3. Przykład pętli

```python
import lldb

def ramki(debugger, command, result, internal_dict):
    watek = debugger.GetSelectedTarget().GetProcess().GetSelectedThread()
    for i in range(min(watek.GetNumFrames(), 20)):
        ramka = watek.GetFrameAtIndex(i)
        print(i, ramka.GetFunctionName(), ramka.GetLineEntry().GetLine())
```

Rejestracja: `command script add -f ramki.ramki ramki`. Ograniczenie `min(…, 20)` chroni raport przy
rekurencji o tysiącach ramek.

## 4. Zabezpieczenia

- `timeout 60` na całym wywołaniu i `< /dev/null`.
- Wyjątek w skrypcie nie kończy lldb, ale komunikat trafia na stderr — przekieruj `2>&1` do pliku.
- Pytanie o potwierdzenie przy `kill` w trybie wsadowym nie występuje; `quit` kończy sesję i proces.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `lldb` · danaco-id-0775 · plik `references/python-lldb-scripts.md`
