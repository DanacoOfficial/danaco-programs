# Uzupełnienie: interpretacja metryk, profile łącza, tematy pomocy

## Progi jakościowe Core Web Vitals (klasyfikacja „Good/Needs improvement/Poor")

Raport HTML `sitespeed.io` etykietuje każdą wartość metryki jedną z trzech kategorii (widoczne wprost
w znacznikach `aria-label`, potwierdzone testem w przepisie 9 głównego pliku skilla). Standardowe
progi Google Core Web Vitals, które `sitespeed.io`/Coach stosują przy tej klasyfikacji:

| Metryka | Dobry | Wymaga poprawy | Słaby |
|---|---|---|---|
| **LCP** (Largest Contentful Paint) | ≤ 2,5 s | 2,5–4,0 s | > 4,0 s |
| **CLS** (Cumulative Layout Shift) | ≤ 0,1 | 0,1–0,25 | > 0,25 |
| **TBT** (Total Blocking Time, proxy dla INP w laboratorium) | ≤ 200 ms | 200–600 ms | > 600 ms |
| **FCP** (First Contentful Paint) | ≤ 1,8 s | 1,8–3,0 s | > 3,0 s |
| **TTFB** (Time To First Byte) | ≤ 0,8 s | 0,8–1,8 s | > 1,8 s |

Ustal z klientem, **który** próg jest wymogiem umownym (jeśli w ogóle), i raportuj wynik zawsze **z
odniesieniem** do tej tabeli, nie jako gołą liczbę milisekund bez kontekstu dla osoby nietechnicznej.

## Pełna lista profili łączności (`-c`/`--browsertime.connectivity.profile`)

Wartości poniżej pochodzą z publicznej dokumentacji projektu Browsertime/sitespeed.io (nazwy
profili potwierdzone bezpośrednio z `--help` zainstalowanej wersji 42.7.0) — **nie zostały
niezależnie zmierzone** w ramach testów tego skilla (sekcja 2 głównego pliku już odnotowuje, że
realny throttling bez `sudo` jest niepewny w piaskownicy, więc pomiar rzeczywistej przepustowości
byłby i tak niemiarodajny). Traktuj poniższe liczby jako orientacyjny punkt odniesienia z
dokumentacji, nie jako potwierdzony wynik testu na tym serwerze.

| Profil | Przepustowość w dół | Przepustowość w górę | Opóźnienie (RTT) |
|---|---|---|---|
| `4g` | ~9 Mbps | ~9 Mbps | ~170 ms |
| `3g` | ~1,6 Mbps | ~0,75 Mbps | ~300 ms |
| `3gfast` | ~1,6 Mbps | ~0,75 Mbps | ~150 ms |
| `3gslow` | ~0,4 Mbps | ~0,4 Mbps | ~400 ms |
| `3gem` (emerging markets) | wartości pośrednie, profil dla rynków z słabszą infrastrukturą | | |
| `2g` | ~0,25 Mbps | ~0,05 Mbps | ~800 ms |
| `cable` | ~5 Mbps | ~1 Mbps | ~28 ms |
| `native` (domyślny) | brak throttlingu — pełna przepustowość hosta | | |
| `custom` | wartości własne przez dodatkowe flagi (`--connectivity.downstreamKbps` itd.) — nietestowane w tym skillu | | |

**Przypomnienie z głównego pliku skilla**: w piaskownicy agenta (bez `sudo`) rzeczywiste zastosowanie
tych profili na poziomie interfejsu sieciowego jest **niepewne** — zawsze zastrzeż to ograniczenie
przy prezentowaniu wyników testu z profilem innym niż `native`.

## Tematy pomocy dostępne przez `sitespeed.io --help TEMAT`

Polecenie bazowe pokazuje tylko skrót opcji najczęściej używanych; pełna dokumentacja per obszar
dostępna przez wskazanie tematu:

```
sitespeed.io --help browser      # opcje specyficzne przeglądarki
sitespeed.io --help video        # nagrywanie wideo (wymaga FFmpeg)
sitespeed.io --help chrome       # flagi specyficzne Chrome (np. własne flagi binarium)
sitespeed.io --help budget       # składnia budżetów wydajności (do zbadania przed realnym wdrożeniem)
sitespeed.io --help crawler      # tryb crawlera (odkrywanie podstron automatycznie z punktu startowego)
sitespeed.io --help compare      # porównanie dwóch przebiegów/raportów
sitespeed.io --help graphite     # eksport szeregów czasowych do Graphite
sitespeed.io --help grafana      # integracja z Grafana (dashboardy trendu w czasie)
sitespeed.io --help metrics      # pełna lista zbieranych metryk i ich znaczenie
sitespeed.io --help api          # użycie programowe jako biblioteka Node.js zamiast CLI
```

Temat `crawler` jest szczególnie wart odnotowania: `sitespeed.io` **potrafi** automatycznie odkrywać
podstrony z punktu startowego (podobnie do `unlighthouse`), ale to zupełnie osobny tryb pracy
wymagający dodatkowej konfiguracji (głębokość, wzorce wykluczeń) — nietestowany w tym skillu, gdzie
skupiono się na trybie „wskazany pojedynczy adres" jako podstawowym, najczęstszym przypadku użycia.

## Tryb API (użycie programowe zamiast CLI)

Temat `--help api` sygnalizuje, że `sitespeed.io`/Browsertime mogą być używane jako **biblioteka
Node.js** (`require('browsertime')`) wewnątrz własnego skryptu, nie tylko jako gotowe polecenie CLI —
przydatne, gdyby zadanie wymagało głębszej integracji (np. własna logika akceptacji/odrzucenia
wyniku wbudowana bezpośrednio w proces testowy, zamiast post-processingu wyniku CLI) — poza zakresem
prostych przepisów tego skilla, ale warta odnotowania jako ścieżka rozwoju dla bardziej
zaawansowanych potrzeb automatyzacji agenta.
