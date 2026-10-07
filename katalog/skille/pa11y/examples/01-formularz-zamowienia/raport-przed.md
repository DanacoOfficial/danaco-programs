# Raport dostępności (WCAG 2.2 AA, test automatyczny)

Strony: 2. Unikalne problemy: 12 (P1: 9, P2: 3, P3: 0).

Test automatyczny wykrywa część problemów; wymagany jest też przegląd ręczny (klawiatura, czytnik ekranu, powiększenie 200 %, sens tekstów alternatywnych i linków).

| Priorytet | Kryterium | Problem | Strona | Element | Silniki |
|---|---|---|---|---|---|
| P1 – blokuje | 1.1.1 | Obraz bez tekstu alternatywnego | przed_index.html | `html > body > div:nth-child(1) > img` | axe+htmlcs |
| P1 – blokuje | 1.1.1 | Obraz bez tekstu alternatywnego | przed_index.html | `html > body > div:nth-child(2) > a:nth-child(3) > img` | axe |
| P1 – blokuje | 1.1.1 | Obraz bez tekstu alternatywnego | przed_index.html | `html > body > div:nth-child(3) > form > button > img` | axe+htmlcs |
| P1 – blokuje | 1.1.1, 2.4.4 | Link-obraz bez nazwy (obraz bez alt w linku); Link bez dostępnej nazwy | przed_index.html | `html > body > div:nth-child(2) > a:nth-child(3)` | axe+htmlcs |
| P1 – blokuje | 1.3.1, 4.1.2 | Pole formularza bez dostępnej nazwy; Pole formularza bez powiązanej etykiety | przed_index.html | `html > body > div:nth-child(3) > form > input:nth-child(1)` | htmlcs |
| P1 – blokuje | 1.3.1, 4.1.2 | Pole formularza bez dostępnej nazwy; Pole formularza bez powiązanej etykiety | przed_index.html | `html > body > div:nth-child(3) > form > input:nth-child(2)` | htmlcs |
| P1 – blokuje | 1.3.1, 4.1.2 | Pole formularza bez dostępnej nazwy; Pole formularza bez powiązanej etykiety; Pole formularza bez etykiety | przed_index.html | `html > body > div:nth-child(3) > form > input:nth-child(4)` | axe+htmlcs |
| P1 – blokuje | 1.3.1, 4.1.2 | Lista wyboru bez dostępnej nazwy; Pole formularza bez powiązanej etykiety; Lista wyboru bez etykiety | przed_index.html | `html > body > div:nth-child(3) > form > select` | axe+htmlcs |
| P1 – blokuje | 4.1.2 | Przycisk bez dostępnej nazwy | przed_index.html | `html > body > div:nth-child(3) > form > button` | axe+htmlcs |
| P2 – utrudnia | 1.4.3 | Za niski kontrast tekstu; Za niski kontrast tekstu (wymagane 4,5:1, duży tekst 3:1) | przed_index.html | `html > body > div:nth-child(3) > form > div` | axe+htmlcs |
| P2 – utrudnia | 1.4.3 | Za niski kontrast tekstu (wymagane 4,5:1, duży tekst 3:1) | przed_index.html | `html > body > div:nth-child(3) > p:nth-child(2)` | axe |
| P2 – utrudnia | 2.4.1, 3.1.1 | Brak języka strony (lang); Brak sposobu pominięcia powtarzalnych bloków (landmark main / link „przejdź do treści”) | przed_index.html | `html` | axe+htmlcs |
