---
skill: python-api-pl
danaco-id: danaco-id-0105
program: python-api-pl
plik: references/ksef-przelewy24-and-xml-signature.md
temat: "Biblioteki do KSeF 2.0, Przelewy24 i podpisu XAdES w python-api-pl: zakres, granice paczki, bezpieczna praca z kluczami"
---

# KSeF, Przelewy24 i podpis XML w python-api-pl

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy zlecenie dotyczy integracji z Krajowym Systemem e-Faktur, płatnościami
Przelewy24 albo podpisem XML (XAdES) w Pythonie, i musisz ustalić, co daje środowisko
`python-api-pl`, czego ta paczka nie opisuje i do którego skilla sięgnąć po resztę.

## Spis treści

1. Zakres tej paczki
2. KSeF 2.0 i faktury FA(3)
3. Przelewy24
4. Podpis XML i XAdES
5. Generowanie klas ze schematów XSD
6. Walidacja danych
7. Praca z kluczami i certyfikatami
8. Testowanie bez ryzyka

## 1. Zakres tej paczki

Środowisko `python-api-pl` dostarcza biblioteki. Gotowe polecenia i szczegółowe procedury dla
poszczególnych usług opisują osobne skille:

| Usługa | Skill |
|---|---|
| wystawianie i odbiór faktur KSeF | `ksef` |
| płatności online | skill o bibliotekach płatności (Przelewy24 i inne) |
| zapytania do publicznych rejestrów bez kodu | `api-pl`, `gus-regon`, `biala-lista-vat`, `nbp-kursy` |

Ten plik opisuje tylko, jakie biblioteki są w środowisku i jak podejść do pracy z nimi. Sygnatur
funkcji ani adresów usług nie podajemy tu z pamięci; weryfikuj je w zainstalowanej wersji
biblioteki, zanim napiszesz kod.

## 2. KSeF 2.0 i faktury FA(3)

Biblioteki `ksef-client` (moduł `ksef_client`) i `ksef2` (moduł `ksef2`) obsługują KSeF 2.0 oraz
faktury w schemacie FA(3). Przed napisaniem kodu:

1. sprawdź import obu modułów (`sprawdz-biblioteki.py`);
2. przeczytaj dokumentację zainstalowanej wersji (wersje odczytasz skryptem paczki);
3. ustal środowisko usługi (testowe, produkcyjne) i sposób uwierzytelniania;
4. klucze i tokeny podawaj zmiennymi środowiska, nigdy w kodzie;
5. gotowe narzędzia wiersza poleceń dla KSeF są w skillu `ksef`; piszesz własny kod, gdy
   integracja ma być częścią większego programu.

## 3. Przelewy24

Biblioteka `przelewy24-python` (moduł `przelewy24`) to klient płatności. Moduł nazywa się inaczej
niż pakiet, więc importuj `przelewy24`. Klucze sprzedawcy czytaj ze zmiennych środowiska lub
plików sekretów. Prototyp klienta pisz na środowisku testowym usługi.

## 4. Podpis XML i XAdES

`signxml` i `xmlsec` służą do podpisu dokumentów XML, w tym w profilu XAdES. Zasady:

- klucz prywatny i certyfikat trzymaj w pliku z prawami 0600 poza repozytorium;
- sprawdź w zainstalowanej wersji `signxml`, jakie algorytmy i profile są dostępne, zanim je
  zaprogramujesz; API różni się między wersjami;
- po podpisaniu zweryfikuj podpis tą samą biblioteką, a dla XAdES także zgodnie z wymaganiami
  odbiorcy dokumentu;
- nie podpisuj dokumentów produkcyjnych kluczem testowym i odwrotnie.

Moduł `xmlsec` wymaga biblioteki systemowej; jest już w środowisku, a nie instaluje się go w
projekcie.

## 5. Generowanie klas ze schematów XSD

`xsdata` generuje klasy Pythona ze schematów XSD (np. schematu faktury) i serializuje je do XML.
Zalety: typy zamiast ręcznego składania XML, walidacja struktury, mniej błędów w polach. Wygenerowane
klasy zapisuj w katalogu projektu, nie w środowisku.

## 6. Walidacja danych

`pydantic` waliduje dane wejściowe (NIP, kwoty, daty) przed wysłaniem do usługi. Zasada: odrzucaj
błędne dane wcześnie, z komunikatem dla użytkownika, zamiast czekać na błąd usługi. Numer NIP ma
sumę kontrolną, numer rachunku także; kontrola formatu po stronie programu oszczędza zapytania.

## 7. Praca z kluczami i certyfikatami

| Zasada | Powód |
|---|---|
| zmienne środowiska lub pliki 0600 | sekret nie trafia do repozytorium |
| nie wypisywać wartości na ekran i w logi | wycieki przez dzienniki |
| obecność sprawdzać skryptem `sprawdz-sekrety.py` | bez ujawniania wartości |
| osobne klucze dla testu i produkcji | brak pomyłek środowisk |
| klucze dostarcza zlecenie | agent nie szuka kluczy po dysku |

## 8. Testowanie bez ryzyka

1. Zacznij od importu bibliotek i sprawdzenia wersji.
2. Pisz klienta na środowisku testowym usługi.
3. Zmierz, co zwraca usługa dla poprawnych i błędnych danych (kody błędów), i obsłuż oba przypadki.
4. Zapisz w raporcie, które środowisko usługi było użyte.
5. Nie wysyłaj dokumentów produkcyjnych bez wyraźnego zlecenia.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `python-api-pl` · danaco-id-0105 · plik `references/ksef-przelewy24-and-xml-signature.md`
