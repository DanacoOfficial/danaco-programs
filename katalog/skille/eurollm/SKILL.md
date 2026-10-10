---
name: eurollm
description: "Tłumaczy i redaguje tekst lokalnie modelem EuroLLM-22B-Instruct-2512 (GGUF Q4_K_M, llama.cpp na CPU): na polski i z polskiego oraz między językami UE, z zachowaniem tonu i kontekstu całego dokumentu, bez wysyłania tekstu poza serwer. Używaj zawsze, gdy pada: przetłumacz na polski lub angielski w dobrej jakości, tłumaczenie umowy, oferty, pisma urzędowego, przetłumacz długi dokument z kontekstem, popraw styl tłumaczenia, tekst do publikacji w obcym języku. Szybkie EN-PL dużej ilości tekstu robi translateLocally, rzadkie języki madlad, korektę pisowni languagetool."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie (CPU, model 13,7 GB z dysku, bez sieci, około 24 GB RAM); pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0400
  program: eurollm
  dziedzina: dokumenty
  plik: SKILL.md
  wersja-programu: "EuroLLM-22B-Instruct-2512 Q4_K_M, llama.cpp 0.5.0-dev (308883b)"
---

# eurollm

EuroLLM-22B to wielojęzyczny model językowy finansowany przez UE, szczególnie dobry w tłumaczeniu
na polski i z polskiego. `eurollm` to nakładka powłoki: buduje rozmowę w szablonie ChatML z promptem
systemowym „zwracasz wyłącznie wynik” i uruchamia `llama-completion`. Jedno polecenie to jedna
odpowiedź na stdout.

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `/danaco-nexus/danaco-programs/bin/eurollm "polecenie dla modelu" [opcje llama-completion]` |
| model | `modele/tekst/eurollm-22b-instruct-gguf/EuroLLM-22B-Instruct-2512-Q4_K_M.gguf` (13,7 GB) |
| silnik | `kod/llama-cpp/program/src/build/bin/llama-completion`, wersja 0.5.0-dev (308883b) |
| czas | jedno zdanie: 30 s – 3 min z 4 wątkami, zależnie od obciążenia serwera (ładowanie modelu + kilka tokenów/s) |
| pamięć | około 24 GB przy kontekście 8192 |

## Zmienne i opcje

| Zmienna | Domyślnie | Kiedy zmienić |
|---|---|---|
| `EUROLLM_WATKI` | 16 | na współdzielonym serwerze 4–8 |
| `EUROLLM_TOKENY` | 512 | limit długości odpowiedzi; dla tłumaczenia strony tekstu 1500–2000 |
| `EUROLLM_KONTEKST` | 8192 | prompt plus odpowiedź; dłuższy dokument 16384 (więcej RAM) |
| `EUROLLM_SYSTEM` | „precyzyjny, wielojęzyczny asystent… wyłącznie wynik” | własna rola: glosariusz, rejestr, odbiorca |
| `EUROLLM_LOG=1` | wyłączony | dziennik llama.cpp na stderr przy diagnozie |

Opcje po poleceniu trafiają do `llama-completion` (np. `-n 800`, `--temp 0.4`). Temperatura
domyślna 0.2 daje wierne tłumaczenie; wyżej tylko przy swobodnej redakcji.

## Kiedy co innego

| Zadanie | Program | Dlaczego |
|---|---|---|
| szybkie EN↔PL dużej ilości tekstu | `translateLocally` | ułamek sekundy na zdanie, dobra jakość na polski |
| język rzadki albo spoza UE | `madlad` | ponad 400 języków docelowych |
| korekta pisowni, interpunkcji, gramatyki | `languagetool` | reguły zamiast zgadywania; model poprawia niepełnie |
| tekst po polsku od zera | `bielik`, `pllum` | polskie modele ogólne |
| pliki tłumaczeń PO i XLIFF | `translate-toolkit` | zachowanie struktury pliku |

## Przepisy

Każdy przepis ładuje 13,7 GB modelu, więc trwa od pół minuty do kilku minut.

### Tłumaczenie EN→PL

```bash przepis
export EUROLLM_WATKI=4 EUROLLM_KONTEKST=1024 EUROLLM_TOKENY=40
nice -n 10 eurollm "Przetłumacz na polski: The invoice is payable within 14 days." | sed 's/ *\[end of text\]//'
# oczekiwane: 14 dni
# limit: 900
```

Na końcu odpowiedzi `llama-completion` dopisuje znacznik ` [end of text]` i puste wiersze —
usuwaj go `sed`, zanim wynik trafi do pliku albo dokumentu.

### Tłumaczenie PL→DE z opcją długości

```bash przepis
export EUROLLM_WATKI=4 EUROLLM_KONTEKST=1024
nice -n 10 eurollm "Przetłumacz na niemiecki: Faktura jest płatna w ciągu 14 dni." -n 30 | sed 's/ *\[end of text\]//'
# oczekiwane: 14 Tagen
# limit: 900
```

### Dokument z pliku z własnym promptem systemowym

```bash przepis
printf 'Dear Sir or Madam,\nplease find attached the signed contract.\n' > pismo.txt
export EUROLLM_WATKI=4 EUROLLM_KONTEKST=2048 EUROLLM_TOKENY=80
export EUROLLM_SYSTEM="Tłumaczysz korespondencję firmową na polski w rejestrze formalnym. Zwracasz wyłącznie tłumaczenie."
nice -n 10 eurollm "Przetłumacz na polski: $(cat pismo.txt)" | sed 's/ *\[end of text\]//' > pismo-pl.txt
cat pismo-pl.txt
# oczekiwane: załącz
# limit: 900
```

Tekst pliku wchodzi do promptu, więc musi zmieścić się w `EUROLLM_KONTEKST` razem z odpowiedzią
(orientacyjnie 1 token ≈ 3–4 znaki polskiego tekstu). Dłuższy dokument dziel na części po kilka
akapitów i tłumacz kolejno z tym samym promptem systemowym, w którym podasz glosariusz nazw
i terminów — inaczej model może tłumaczyć ten sam termin różnie w różnych częściach.

## Jakość i kontrola

- Wynik przejrzyj: model bywa wierny sensowi, ale zmienia szyk, skraca zdania i czasem pomija
  fragment przy zbyt małym `EUROLLM_TOKENY` (odpowiedź urywa się w pół zdania).
- Liczby, kwoty, daty i nazwy własne porównaj z oryginałem.
- Prośba o korektę daje poprawki niepełne — w próbie poprawił „sie” i przecinek, ale zostawił
  „napewno”. Do korekty używaj `languagetool`, model tylko do stylu.
- Tłumaczenie na język obcy dla klienta powinien przejrzeć znający język.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| ` [end of text]` na końcu wyniku | znacznik końca z `llama-completion` | `sed 's/ *\[end of text\]//'` |
| odpowiedź urwana | `EUROLLM_TOKENY` za małe | podnieś limit albo dziel tekst |
| pusty wynik, kod różny od 0 | prompt i odpowiedź nie mieszczą się w kontekście, brak pamięci | `EUROLLM_LOG=1`, większy `EUROLLM_KONTEKST`, krótsze części |
| minuty na jedno zdanie | ładowanie 13,7 GB i obciążony serwer | całość w jednym wywołaniu, `EUROLLM_WATKI=4–8` |
| komentarze zamiast samego tłumaczenia | własny `EUROLLM_SYSTEM` bez „wyłącznie wynik” | dopisz to zdanie do promptu systemowego |
| serwer zwalnia | 16 wątków domyślnie, kilka modeli naraz | `nice -n 10`, 4 wątki, jeden duży model na raz |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `eurollm` · danaco-id-0400 · plik `SKILL.md`
