---
skill: jwebserver
danaco-id: danaco-id-1086
program: jwebserver
plik: references/dziennik-i-api.md
temat: "Dziennik żądań, osadzanie SimpleFileServer w kodzie Java i wybór serwera statycznego"
---

# Dziennik, API i wybór serwera

Kiedy czytać ten plik: analizujesz, co serwer odpowiedział klientowi, osadzasz serwer plików w teście Java albo wybierasz między `jwebserver`, `caddy` i `vite preview`.

## Dziennik

Poziom `info` (domyślny) pisze po jednym wierszu na żądanie w formacie podobnym do Common Log Format:

```
127.0.0.1 - - [10/paź/2026:19:52:54 +0000] "GET /a.html HTTP/1.1" 200 -
```

Poziom `verbose` dopisuje ścieżkę pliku na dysku (`Resource requested: …`) oraz nagłówki żądania (`> …`) i odpowiedzi (`< …`). Dla żądania, którego adresu nie da się przełożyć na plik, ścieżka brzmi `could not resolve request URI path`, co odpowiada odpowiedzi 404. Poziom `none` wycisza dziennik, ale komunikat startowy (adres i katalog) zostaje.

Przy diagnozie, dlaczego klient dostaje 404, uruchom `-o verbose` i porównaj ścieżkę z `Resource requested` z układem katalogu. Wielkość liter w nazwach plików ma znaczenie.

## Osadzenie w kodzie Java

Ten sam serwer jest dostępny jako API `com.sun.net.httpserver.SimpleFileServer` (moduł `jdk.httpserver`), co przydaje się w teście, który potrzebuje lokalnego serwera na czas jednego przebiegu:

```java
var adres = new InetSocketAddress(InetAddress.getLoopbackAddress(), 20850);
var serwer = SimpleFileServer.createFileServer(adres, Path.of("/sciezka/bezwzgledna"), SimpleFileServer.OutputLevel.NONE);
serwer.start();
```

Dla własnej obsługi (przepisywanie tras, nagłówki, typy zawartości) zbuduj `HttpServer` z własnym `HttpHandler`; gotowy przykład z przepisywaniem tras i typami `charset=utf-8` to `scripts/serwer-spa.java`. Programy Java uruchamiaj z `-Xmx`, bo domyślna sterta na tym serwerze to 30 GB.

## Wybór serwera statycznego

| Potrzeba | Narzędzie |
|---|---|
| podgląd katalogu, szybki test statusów, brak instalacji | `jwebserver` |
| trasy aplikacji jednostronicowej, moduły `.mjs`, bez zależności poza JDK | `scripts/serwer-spa.java` |
| podgląd buildu projektu Vite z jego konfiguracją | `vite preview` |
| HTTPS, nagłówki, kompresja, przepisywanie, proxy | `caddy` |
| zrzut ekranu lub test strony w przeglądarce | `playwright` na adresie lokalnym serwera |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `jwebserver` · danaco-id-1086 · plik `references/dziennik-i-api.md`
