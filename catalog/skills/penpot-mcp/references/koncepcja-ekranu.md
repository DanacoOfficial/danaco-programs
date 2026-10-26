---
skill: penpot-mcp
danaco-id: danaco-id-0589
program: penpot-mcp
plik: references/koncepcja-ekranu.md
temat: "Koncepcja ekranu przed kształtami: rdzeń produktu, złoża, trzy idee, test, karta; wzór: rejestr spraw kancelarii"
---

# Koncepcja przed kształtami

Kiedy czytać ten plik: przed pierwszym `execute_code`. Typowy błąd agenta: ekran poprawny technicznie, z domyślnym Inter, szarościami i
niebieskim przyciskiem, bez idei. Metoda ogólna: skill `myslenie-koncepcyjne`; wariant dla komponentów React: `references/koncepcja-ekranu.md` w paczce `shadcn`.
Tu tylko to, co specyficzne dla pliku Penpota.

## Rdzeń → złoża → trzy idee → test

1. **Rdzeń w jednym zdaniu:** „Kancelaria patrzy, które sprawy wymagają działania przed piątkiem.” Jeśli rdzeń to „lista spraw”, ekran wyjdzie jak tabela z szablonu.
2. **Złoża znaczeń:** świat prawa (papier, pieczęć, serif aktowy), czas (terminy), powaga bez sztywności.
3. **Trzy idee różne z natury**, po jednym zdaniu: (A) „akta”: papier i granat, nagłówki w kroju szeryfowym, jedna cegła na pilne;
   (B) „kalendarz”: ekran zbudowany wokół osi terminów, sprawy jako wydarzenia; (C) „skrzynka”: wąska lista z podglądem, jak poczta.
4. **Test:** czy z samego ekranu, bez podpisu, widać, że to narzędzie kancelarii, a nie dowolny panel? Czy akcent (cegła) pojawia się tylko tam, gdzie
   jest pilne, czyli w 1–3 miejscach? Czy dwa inne produkty mogłyby mieć ten sam ekran po zmianie logo? Jeśli tak, wróć do kroku 3.
5. **Karta (5 wierszy)** w pliku: rdzeń, idea, paleta z rolami, krój nagłówka i tekstu, jedno zdanie „dlaczego forma i kolor”.

## Co z koncepcji trafia do pliku

| Decyzja | Gdzie w Penpocie |
|---|---|
| role kolorów (papier, tusz, akcent pilności) | zestaw tokenów + kolory biblioteki |
| pismo (nagłówek szeryfowy, tekst bezszeryfowy) | `fontFamily` w skrypcie, najlepiej typografie biblioteki |
| tylko dla pilnego: akcent | token `kolor.ceglasty` użyty w znaczniku „Pilna”, nigdzie indziej |
| rytm (siatka 8) | tokeny `odstep.*`, `gap` i `padding` z listy |

Wzór wykonania: `assets/ekran-rejestr-spraw.png` (idea A). Czego tam brakuje, jako uczciwa uwaga: dolna połowa ekranu jest pusta
(oddech 0,70 w pomiarze), brak stanu pustego i ładowania; w pracy dla klienta dodaj pasek filtrów i panel szczegółów.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `penpot-mcp` · danaco-id-0589 · plik `references/koncepcja-ekranu.md`
