---
skill: linkinator
danaco-id: danaco-id-1090
program: linkinator
plik: references/scenariusze-kontroli.md
temat: "Scenariusze kontroli linków: przed publikacją, po migracji, mapa witryny, strony za logowaniem, Markdown, cudze serwisy"
---

# Scenariusze kontroli

## Kiedy czytać ten plik

Gdy zadanie wychodzi poza zwykłą kontrolę katalogu zbudowanej strony.

## Przed publikacją

`linkinator dist --recurse --check-fragments --check-css --clean-urls` (ostatnie tylko, gdy produkcja ukrywa rozszerzenia). Dla linków do własnej domeny produkcyjnej, których jeszcze nie ma w katalogu, użyj przepisania: `--url-rewrite-search "https://moja-domena.pl" --url-rewrite-replace "http://localhost:8080"` i uruchom stronę lokalnie (`jwebserver`, `vite preview`, `caddy`), żeby sprawdzić linki bezwzględne.

## Po migracji adresów

1. Z listy starych adresów (mapa witryny lub eksport z poprzedniego serwisu) wykonaj `linkinator --sitemap-url https://stary.pl/sitemap.xml` albo przekaż listę adresów jako kolejne `LOCATION`.
2. `--redirects warn` pokaże adresy, które już przekierowują; `--redirects error` zamieni przekierowania w błędy i pokaże, które linki wewnętrzne trzeba zaktualizować, żeby nie chodziły przez 301.
3. Nowy serwis sprawdź `--sitemap` na jego adresie: każda pozycja mapy ma zwrócić 200.

## Mapa witryny

`linkinator https://domena.pl --sitemap` sprawdza adresy z `/sitemap.xml` (indeksy map są śledzone), a `--sitemap-url URL` wskazuje mapę jawnie. Strony osierocone (są w mapie, nie ma do nich linków) wychodzą dopiero przy porównaniu z wynikiem `--recurse` bez mapy.

## Strona za logowaniem lub z nagłówkiem

`linkinator https://domena.pl --recurse --header "Authorization: Bearer $TOKEN"`. Token pobieraj ze zmiennej środowiska i nie wpisuj w polecenia ani logi; raport JSON nie zawiera nagłówków, ale ścieżki stron prywatnych tak.

## Markdown i dokumentacja

`linkinator docs --markdown --recurse` parsuje pliki Markdown z dysku. Przy dokumentacji w repozytorium szybsze i bogatsze jest `lychee` (równoległe, kotwice, tryb offline); linkinator sprawdza się, gdy potrzebny jest obchód zbudowanej strony.

## Cudze serwisy

- Ogranicz tempo: `--concurrency 5 --timeout 10000`.
- Linkinator nie respektuje `robots.txt`; ogranicz zakres `--skip` do własnych domen, gdy sprawdzasz tylko własną stronę.
- 403 i 429 od serwisów społecznościowych i sklepów to zwykle blokada botów: `--status-code "403:warn" --status-code "429:warn"` i ocena ręczna.
- Błąd połączenia (`[0]`) to inny problem niż 404: domena nie istnieje albo serwer nie odpowiada.

## Strona wymagająca prawdziwego serwera

Gdy ścieżki zależą od serwera (routing, ścieżki od `/`), uruchom serwer statyczny na wolnym porcie na czas kontroli i zamknij go przez `trap … EXIT` albo `timeout`: `timeout 120 jwebserver -d "$PWD/dist" -p 20899 &`, potem `linkinator http://127.0.0.1:20899/ --recurse`. Port wybierz wolny, powyżej 20000.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `linkinator` · danaco-id-1090 · plik `references/scenariusze-kontroli.md`
