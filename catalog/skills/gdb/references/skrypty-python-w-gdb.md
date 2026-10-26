---
skill: gdb
danaco-id: danaco-id-0708
program: gdb
plik: references/skrypty-python-w-gdb.md
temat: "Skrypty Pythona w gdb: wynik jako dane, pętle po ramkach i wątkach, kończenie bez zawieszenia"
---

# Skrypty Pythona w gdb

## Kiedy czytać ten plik

Czytaj go, gdy wynik debugowania ma trafić do raportu jako dane, gdy trzeba przejść pętlą po
ramkach albo wątkach, albo gdy liczba `-ex` rośnie ponad kilka.

## Spis treści

1. Uruchamianie
2. Najczęstsze wywołania
3. Pętla po ramkach i wątkach
4. Zabezpieczenia przed zawieszeniem

## 1. Uruchamianie

```
timeout 60 gdb -batch -x skrypt.py --args ./prog arg < /dev/null
```

`gdb -batch -ex 'python print(gdb.VERSION)'` pokazuje wersję interpretera gdb (17.1). Moduł `gdb`
jest dostępny tylko w gdb; zwykły `python3 skrypt.py` go nie ma.

## 2. Najczęstsze wywołania

| Potrzeba | Wywołanie |
|---|---|
| wykonać polecenie gdb i wziąć tekst | `gdb.execute("bt", to_string=True)` |
| wartość wyrażenia jako liczba | `int(gdb.parse_and_eval("n"))` |
| bieżąca ramka i jej nazwa | `gdb.selected_frame().name()` |
| ramka wyżej | `gdb.selected_frame().older()` |
| pułapka z warunkiem | `gdb.execute("break poziom if n == 1")` |
| wartość pola struktury | `gdb.parse_and_eval("s")["pole"]` |
| tekst C jako napis Pythona | `gdb.parse_and_eval("nazwa").string()` |

## 3. Pętla po ramkach i wątkach

```python
import gdb
gdb.execute("run")
ramka = gdb.newest_frame()
while ramka is not None:
    print(ramka.level(), ramka.name(), ramka.find_sal().line)
    ramka = ramka.older()
for watek in gdb.selected_inferior().threads():
    watek.switch()
    print("wątek", watek.num, gdb.selected_frame().name())
```

Pętla po ramkach kończy się, gdy `older()` zwróci `None`. Przy rekurencji o tysiącach ramek ogranicz
licznik, żeby raport nie urósł do megabajtów.

## 4. Zabezpieczenia przed zawieszeniem

- `timeout 60` na całym wywołaniu i `< /dev/null`, żeby program nie czekał na wejście.
- `gdb.execute("kill")` na końcu zakończy program; gdb w trybie wsadowym odpowiada na pytanie
  „Kill the program being debugged?” sam („answered Y; input not from terminal”).
- Wyjątek Pythona nie przerywa gdb; dodaj `try … except gdb.error as e: print("błąd:", e)` wokół
  `parse_and_eval` na zmiennych, które mogą być poza zakresem.
- Zmienne `<optimized out>` rzucają `gdb.error` przy konwersji `int(...)`; obsłuż je albo zbuduj z `-O0`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `gdb` · danaco-id-0708 · plik `references/skrypty-python-w-gdb.md`
