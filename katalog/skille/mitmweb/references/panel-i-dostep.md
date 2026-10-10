---
skill: mitmweb
danaco-id: danaco-id-0073
program: mitmweb
plik: references/panel-i-dostep.md
temat: "Panel mitmweb: adres, token dostępu, tunel SSH, ponawianie i eksport żądań, bezpieczeństwo, procesy"
---

# Panel mitmweb i dostęp do niego

## Kiedy czytać ten plik

Czytaj go, gdy uruchamiasz `mitmweb` dla człowieka, który ma oglądać ruch w przeglądarce, gdy panel zwraca
403, gdy trzeba udostępnić panel poza serwerem albo gdy pytasz, jak bezpiecznie zakończyć pracę z panelem.

## Dwa porty

`mitmweb` otwiera dwa porty, różne w roli:

| Port | Opcja | Rola |
|---|---|---|
| port pośrednika | `--listen-port N` lub `-p N` | tu łączy się klient, którego ruch jest przechwytywany |
| port panelu | `--web-port N` | tu łączy się przeglądarka człowieka |

Domyślnie panel działa na `127.0.0.1:8081`. Wywołanie z rejestru:

```bash
mitmweb --mode reverse:http://127.0.0.1:3000 -p 8080 --web-host 127.0.0.1 --web-port 8081 --no-web-open-browser
```

Opcja `--no-web-open-browser` (w formie ustawienia `--set web_open_browser=false`) zapobiega próbie otwarcia
przeglądarki na serwerze, na którym jej nie ma.

## Token dostępu

Panel jest chroniony tokenem. Adres z tokenem wypisuje `mitmweb` przy starcie w logu. Zapytanie bez tokenu
(na przykład `curl http://127.0.0.1:8081/`) kończy się odpowiedzią 403.

Zasady:

1. Nie udostępniaj adresu z tokenem. Kto go zna, widzi cały przechwycony ruch.
2. Adres z tokenu czytaj z logu `mitmweb.log`, który utworzyłeś w katalogu zadania.
3. Po zakończeniu pracy zatrzymaj proces; token przestaje obowiązywać.

## Dostęp z zewnątrz serwera

Panel nasłuchuje na `127.0.0.1`, więc z innego komputera jest niedostępny. Dostęp daje wyłącznie tunel SSH:

```bash
ssh -L 8081:127.0.0.1:8081 danaco-nexus
```

Po otwarciu tunelu przeglądarka człowieka łączy się z `http://127.0.0.1:8081/` z dopisanym tokenem. Nie
zmieniaj `--web-host` na adres publiczny.

## Co potrafi panel

Według opisu w rejestrze panel pozwala:

- przeglądać listę przepływów i ich szczegóły,
- edytować i ponawiać żądania,
- eksportować żądanie jako polecenie `curl`.

To narzędzie do pokazania ruchu człowiekowi. W skryptach i CI użyj `mitmdump`.

## Procesy i porządek

- Uruchom `mitmweb` w tle i zapisz PID (`echo $! > mitmweb.pid`).
- Po zakończeniu zatrzymaj go po PID: `kill $(cat mitmweb.pid)`.
- Sprawdź, że porty są wolne: `ss -ltn | grep -E ':(8080|8081) '`.
- Nie zostawiaj `mitmweb` uruchomionego na stałe. Proxy uruchamiaj tylko na czas diagnozy.
- Logi i zapisy z ruchem przechowuj w katalogu zadania i usuń po pracy.

## Najczęstsze problemy z panelem

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| 403 przy otwarciu panelu | brak tokenu w adresie | użyj adresu wypisanego w logu przy starcie |
| panel niedostępny z innego komputera | nasłuch na `127.0.0.1` | tunel SSH |
| próba otwarcia przeglądarki kończy się błędem | brak przeglądarki na serwerze | `--no-web-open-browser` |
| port zajęty | pozostały proces | `ss -ltnp`, zatrzymaj po PID |
| klient nie widzi pośrednika | klient łączy się z portem panelu zamiast pośrednika | użyj portu `-p` |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `mitmweb` · danaco-id-0073 · plik `references/panel-i-dostep.md`
