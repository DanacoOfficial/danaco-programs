---
skill: llama-server
danaco-id: danaco-id-0040
program: llama-server
plik: references/ocena-na-zadaniach.md
temat: "Ocena Bielika i PLLuM na ekstrakcji z faktury, klasyfikacji i streszczeniu: trafność i tok/s"
---

# Ocena na zadaniach

Kiedy czytać ten plik: porównujesz modele, wybierasz opcje albo musisz powiedzieć, czy lokalny model „wystarcza”.

## Metoda

`scripts/ocena-zadan.py PORT --etykieta NAZWA` uruchamia na działającym serwerze trzy zadania z
`assets/zadania-ocena.json`, z `temperature` 0, przez `/apply-template` i `/completion`:

| Zadanie | Wejście | Ograniczenie wyjścia | Miara |
|---|---|---|---|
| ekstrakcja z faktury | 4 faktury w różnych formatach (data słowna, NIP z myślnikami lub `PL`, kwoty ze spacją) | schemat JSON: pięć pól, wzorce na datę i NIP | trafione pola z 20 (kwoty z tolerancją 0,005) |
| klasyfikacja | 10 wiadomości klientów | gramatyka GBNF z pięcioma etykietami | trafione z 10 |
| streszczenie | 2 komunikaty z liczbami i datami | brak; limit 45 słów | streszczenie ma wszystkie wymagane fakty i najwyżej 45 słów |

Dodatkowo skrypt wysyła 2 faktury bez schematu i liczy odpowiedzi, które nie są poprawnym JSON-em. Tempo pochodzi z pola
`timings` (`predicted_per_second`, `prompt_per_second`). Próba jest mała (34 oceniane elementy): wystarcza do
wykrycia dużej różnicy albo pomyłki systematycznej, nie do rankingu. Do własnych zadań skopiuj plik zadań i
podmień przypadki na 10–20 prawdziwych dokumentów z wzorcem.

## Wynik (10.10.2026, Q4_K_M, 8 wątków, `-c 2048 -np 1`, serwer obciążony: load ok. 50)

| Miara | Bielik 11B v3 | PLLuM 12B chat 2512 |
|---|---|---|
| ekstrakcja, pola trafione | 20 z 20 | 20 z 20 |
| ekstrakcja, czas na fakturę | 62 s | 62 s |
| JSON bez schematu poprawny | 2 z 2 | 2 z 2 |
| klasyfikacja, trafione | 10 z 10 | 9 z 10 |
| klasyfikacja, czas na wiadomość | 8,8 s | 5,3 s |
| streszczenie, dobre | 1 z 2 (40 i 39 słów) | 0 z 2 (49 i 51 słów) |
| generowanie, tok/s | 2,4 (ekstrakcja), 1,6 (streszczenie) | 2,0 (ekstrakcja), 1,2 (streszczenie) |
| odczyt promptu, tok/s | 29 | 36 |

## Wnioski

1. **Ekstrakcja ze schematem działa na obu modelach**: wszystkie pola trafione, w tym daty słowne („5 marca 2026”) i NIP
   z myślnikami. Dowodzi to, że do pól z dokumentu lokalny model wystarcza, o ile kody kontrolne sprawdzisz w kodzie.
2. **Klasyfikacja**: Bielik bezbłędnie, PLLuM pomylił jedną wiadomość. Przy 10 przykładach to różnica jednego trafienia,
   więc przed wyborem modelu powtórz pomiar na 30+ własnych przykładach.
3. **Streszczenie to słabe miejsce obu**: PLLuM przekroczył limit słów w obu próbach, Bielik zmieścił się w limicie,
   ale jedno streszczenie pominęło wymaganą datę. Streszczenie z faktami zlecaj Claude, jeśli dane wolno wysłać.
4. **Tempo**: 1–2,5 tokenu/s przy obciążonym serwerze. Faktura z pięcioma polami to ok. 100 tokenów odpowiedzi,
   czyli ok. minuta; 1000 faktur to ok. 17 godzin przy jednym slocie. Dlatego przed partią mierz tempo na wolnym
   serwerze i licz czas (`kontekst-i-watki.md`).
5. **Gramatyka i schemat nie zmieniły trafności na tej próbie**, bo instrukcja była jasna; ich wartość to gwarancja
   kształtu i wzorce (NIP, data), nie poprawa treści.

## Jak powtórzyć

```bash
S=/danaco-nexus/danaco-programs/katalog/skille/llama-server
sh $S/scripts/serwer-proba.sh start 20611 MODEL.gguf -t 8 -c 2048 -np 1
python3 $S/scripts/ocena-zadan.py 20611 --etykieta bielik > wynik.json
sh $S/scripts/serwer-proba.sh stop 20611
```

Całość trwa kilkanaście minut na obciążonym serwerze; uruchom w tle. Port powyżej 20000 w pracy próbnej, a próbę
modelu powyżej 4 GB w sesji domknięcia katalogu przez `ciezka-proba.sh`.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-server` · danaco-id-0040 · plik `references/ocena-na-zadaniach.md`
