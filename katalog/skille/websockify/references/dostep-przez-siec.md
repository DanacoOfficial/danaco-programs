---
skill: websockify
danaco-id: danaco-id-0363
program: websockify
plik: references/dostep-przez-siec.md
temat: "Udostępnienie podglądu ekranu człowiekowi: tunel SSH, Caddy pod prefiksem ścieżki, tokeny, hasło, czas życia procesów"
---

# Dostęp do podglądu ekranu przez sieć

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy człowiek ma obejrzeć ekran spoza serwera: wybierasz sposób dostępu, przygotowujesz konfigurację
proxy albo ograniczasz, kto i jak długo może patrzeć.

## Wybór dostępu

| Sposób | Kiedy | Uwagi |
|---|---|---|
| tunel SSH `ssh -L PORT:127.0.0.1:PORT danaco-nexus` | oglądający ma konto SSH | nic nie jest wystawione, szyfrowanie z SSH; domyślny wybór |
| Caddy z prefiksem ścieżki | oglądający nie ma SSH, serwer ma domenę | konfigurację przygotowujesz, wdrożenie robi właściciel; nowa domena wymaga jego zgody |
| bez pośrednika | nigdy | most bez TLS i VNC bez szyfrowania nie wychodzą poza 127.0.0.1 |

Most zawsze nasłuchuje na `127.0.0.1:PORT`: port bez adresu słucha na wszystkich interfejsach i wystawia ekran.

## Caddy pod prefiksem

Przetestowane na serwerze: instancja Caddy przekazuje WebSocket i stronę noVNC pod prefiksem `/ekran/`.

```
{
	admin off
	auto_https off
}

http://127.0.0.1:PORT_CADDY {
	handle_path /ekran/* {
		reverse_proxy 127.0.0.1:PORT_MOSTU
	}
}
```

`handle_path` zdejmuje prefiks, więc most widzi zwykłe ścieżki. Caddy przekazuje Upgrade do WebSocket bez dodatkowych
ustawień (próba: uzgodnienie 101 i ramka przez `/ekran/websockify`, `vnc.html` 200). W adresie dla człowieka noVNC musi znać
nowy prefiks: `vnc.html?autoconnect=1&resize=scale&path=ekran/websockify`. Konfigurację sprawdź
`caddy validate --config Caddyfile --adapter caddyfile`; wersja produkcyjna dostaje blok witryny z domeną i TLS od właściciela.
Pamiętaj o limitach czasu proxy: ekran bez ruchu nie może być zrywany szybciej niż ustawiony `--idle-timeout`.

## Hasło i adres

Hasło VNC ma 8 znaków (limit protokołu), losowe, w pliku z prawami 0600 (`x11vnc -storepasswd`). Do adresu dla człowieka dodawaj
je w **fragmencie**, nie w zapytaniu: `...vnc.html?autoconnect=1#password=HASLO`. Fragment nie trafia do serwera ani do jego logów,
a zapytanie (`?password=`) owszem. Najlepiej przekazać hasło osobnym kanałem i nie wpisywać go do adresu w ogóle.

## Kilka ekranów pod jednym portem (tokeny)

Plik `token: host:port` i `--token-plugin TokenFile --token-source plik` kierują połączenie `?token=` do właściwego celu, bez
restartu przy zmianie pliku. Zrób to w osobnym procesie bez `--web` (z `--web` połączenia z tokenem były zrywane); stronę noVNC
serwuje wtedy inny proces lub proxy. Każdy token to uprawnienie do ekranu: nazwy losowe, plik 0600, wpis usuwany po pokazie.

## Czas życia

| Mechanizm | Zastosowanie |
|---|---|
| `--idle-timeout N` | most kończy się po N sekundach bez połączeń: zawsze ustawiaj na pokazach |
| `--timeout N` | koniec, gdy nikt się nie połączył w N sekund |
| `--run-once` | jedno połączenie i koniec: pokaz jednorazowy |
| `-viewonly`, `-timeout` w x11vnc | oglądający nie steruje, serwer VNC sam się kończy |

Procesy zatrzymuj po numerze PID (`podglad.sh stop KATALOG` robi to z pliku `pids`), nigdy po nazwie: na wspólnym koncie zabijesz mosty innych.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `websockify` · danaco-id-0363 · plik `references/dostep-przez-siec.md`
