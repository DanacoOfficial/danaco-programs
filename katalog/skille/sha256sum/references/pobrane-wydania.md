---
skill: sha256sum
danaco-id: danaco-id-0338
program: sha256sum
plik: references/pobrane-wydania.md
temat: "Weryfikacja pobranych wydań z plikiem SHA256SUMS: --ignore-missing, zgodność algorytmu, źródło sumy, kolejność postępowania"
---

# Weryfikacja pobranych wydań

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy pobrałeś plik (wydanie programu, obraz, archiwum) razem z listą sum od wydawcy
i masz sprawdzić, czy plik nie jest uszkodzony ani podmieniony.

## Spis treści

1. Co dostajesz od wydawcy
2. Kolejność postępowania
3. Plik SHA256SUMS i --ignore-missing
4. Suma podana w tekście
5. Algorytm musi się zgadzać
6. Skąd brać sumę
7. Co zrobić przy niezgodności
8. Typowe błędy

## 1. Co dostajesz od wydawcy

Wydawcy publikują zwykle plik `SHA256SUMS` (lista `suma  nazwa` dla wszystkich plików wydania) albo sumę
obok linku. Weryfikacja sprawdza, czy pobrany plik ma tę samą sumę co opublikowana.

## 2. Kolejność postępowania

1. Pobierz plik wydania i plik sum do tego samego katalogu.
2. Przejdź do tego katalogu.
3. Uruchom `sha256sum -c --ignore-missing SHA256SUMS`.
4. Oczekuj dla pobranego pliku wiersza `nazwa: OK` i kodu 0.
5. Dopiero potem rozpakuj lub uruchom plik.
6. Zapisz wynik weryfikacji (nazwa pliku, suma, źródło sumy) w dokumentacji zadania.

## 3. Plik SHA256SUMS i --ignore-missing

Plik sum z cudzego wydania zawiera nazwy wielu plików (dla wszystkich platform). `sha256sum -c` bez
`--ignore-missing` zgłosi brak tych plików, których nie pobrano, i zakończy się błędem. Z
`--ignore-missing` pomija pliki nieobecne i sprawdza tylko te, które masz:

```
sha256sum -c --ignore-missing SHA256SUMS
```

Uwaga: jeśli żaden z plików z listy nie jest obecny, a opcja pomija wszystko, nie ma nic do sprawdzenia;
upewnij się w wyjściu, że pobrany plik faktycznie został zweryfikowany (wiersz `OK`). Ścieżki w pliku
sum są względne, więc uruchamiaj polecenie w katalogu z pobranymi plikami.

## 4. Suma podana w tekście

Gdy wydawca podaje tylko skrót (np. na stronie), zbuduj wiersz sam i sprawdź:

```
echo "SKROT_Z_STRONY  nazwa-pliku.tar.gz" | sha256sum -c -
```

Dwie spacje między skrótem a nazwą są wymagane. Wynik `nazwa-pliku.tar.gz: OK` oznacza zgodność.

## 5. Algorytm musi się zgadzać

Zgodność z sumami producenta sprawdzaj algorytmem, który producent publikuje. Sumy MD5, SHA-1, SHA-512
i BLAKE3 mają inną długość i inne wartości niż SHA-256; porównanie skrótu SHA-256 z sumą MD5 zawsze da
niezgodność. Programy: `md5sum`, `b3sum` (BLAKE3, szybszy dla bardzo dużych plików, ale wydawcy publikują
zwykle SHA-256).

## 6. Skąd brać sumę

| Źródło sumy | Wiarygodność |
|---|---|
| strona wydawcy po HTTPS, inne miejsce niż plik | dobra |
| plik sum pobrany z tego samego serwera co plik | tylko wykrywa uszkodzenie, nie podmianę |
| suma podana przez klienta lub w wiadomości | zależna od kanału |
| podpis kryptograficzny wydawcy | najlepsza |

Suma pobrana z tego samego miejsca co plik wykrywa uszkodzenie transferu, ale nie podmianę: kto podmieni
plik, podmieni sumę.

## 7. Co zrobić przy niezgodności

1. Nie uruchamiaj i nie rozpakowuj pliku.
2. Pobierz plik ponownie i sprawdź jeszcze raz (uszkodzenie transferu).
3. Sprawdź, czy porównujesz właściwy plik i właściwy algorytm.
4. Jeśli niezgodność trwa, zgłoś to właścicielowi z nazwą pliku, obiema sumami i źródłem.

## 8. Typowe błędy

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| brak plików z listy | cudzy `SHA256SUMS` ma wiele nazw | `--ignore-missing` |
| „nie znaleziono pliku” dla pobranego | zły katalog | przejdź do katalogu z plikami |
| `FAILED` po poprawnym pobraniu | uszkodzony transfer albo zły algorytm | pobierz ponownie, sprawdź algorytm |
| komunikat o niepoprawnym formacie wierszy sum | zła liczba spacji lub zły format wiersza | `skrót  nazwa` z dwiema spacjami |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `sha256sum` · danaco-id-0338 · plik `references/pobrane-wydania.md`
