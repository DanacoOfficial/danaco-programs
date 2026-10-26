---
skill: llama-server
danaco-id: danaco-id-0040
program: llama-server
plik: references/przeplyw-pracy.md
temat: "Od zlecenia do działającego potoku na lokalnym modelu"
---

# Przepływ pracy

Kiedy czytać ten plik: dostajesz zadanie, w którym ma pracować lokalny model.

1. **Decyzja** (`kiedy-lokalny-model.md`): dane poufne albo praca masowa? Jeśli nie, zadanie robi Claude w sesji i
   koniec.
2. **Zadanie wąskie i sprawdzalne**: ekstrakcja pól, klasyfikacja do listy, krótkie streszczenie. Zapisz
   schemat albo gramatykę oraz instrukcję po polsku z formatami (data, liczby).
3. **Próbka wzorcowa**: 10–20 prawdziwych dokumentów z ręcznie ustaloną odpowiedzią. Bez niej nie ma pomiaru. Jeśli
   dokumenty są poufne, wzorce przygotuj na serwerze, nie w sesji.
4. **Model**: Bielik; PLLuM dla tekstów urzędowych (`dobor-modelu-i-kwantyzacji.md`).
5. **Serwer**: `scripts/serwer-proba.sh start PORT MODEL -t 8 -c N -np 1`, port powyżej 20000 w pracy próbnej, klucz
   API w pliku 600, `trap ... stop`.
6. **Pomiar**: `scripts/ocena-zadan.py PORT` na własnych zadaniach (skopiuj `assets/zadania-ocena.json` i podmień
   przypadki). Wynik: trafność na pole, tempo, liczba niepoprawnych JSON bez schematu.
7. **Pętla poprawy**: zmień jedno (instrukcja, schemat, model, kontekst), zmierz ponownie. Próg wdrożenia ustalony
   przed pomiarem; typowo 95% pól trafionych dla ekstrakcji, 90% dla klasyfikacji, reszta do człowieka.
8. **Kontrole w kodzie**: suma kontrolna NIP, netto + VAT = brutto, daty, zgodność z listą.
9. **Wdrożenie**: jednostka systemd projektu, `127.0.0.1`, `--api-key-file`, `--metrics` do nadzoru; partia
   dopiero po pomiarze tempa na dziesięciu dokumentach.
10. **Zatrzymanie** serwera po próbie; wyniki pomiaru zapisz w katalogu projektu.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `llama-server` · danaco-id-0040 · plik `references/przeplyw-pracy.md`
