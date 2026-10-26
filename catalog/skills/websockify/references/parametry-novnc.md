---
skill: websockify
danaco-id: danaco-id-0363
program: websockify
plik: references/parametry-novnc.md
temat: "Parametry adresu klienta noVNC 1.6: połączenie, skalowanie, jakość, tryb tylko do oglądania, ponowne łączenie"
---

# Parametry adresu klienta noVNC

## Kiedy czytać ten plik

Sięgnij po ten plik, gdy budujesz adres dla człowieka albo strojenie obrazu: noVNC czyta ustawienia z zapytania (`?`) i z fragmentu (`#`)
adresu, a wartości domyślne to te z pliku `app/ui.js` pakietu w `/usr/share/novnc`.

## Parametry (wartości domyślne z noVNC 1.6)

| Parametr | Domyślnie | Znaczenie |
|---|---|---|
| `autoconnect` | false | `1` łączy od razu po wczytaniu strony |
| `host`, `port` | puste, 0 | adres mostu; domyślnie ten, z którego pobrano stronę |
| `path` | websockify | ścieżka WebSocket mostu; za proxy z prefiksem np. `ekran/websockify` |
| `encrypt` | zależnie od https | `1` wymusza `wss://` |
| `resize` | off | `scale` dopasowuje obraz do okna, `remote` zmienia rozdzielczość ekranu zdalnego |
| `view_clip` | false | obcina obraz zamiast przewijać |
| `quality` | 6 | jakość obrazu 0–9 (wyżej lepiej, więcej danych) |
| `compression` | 2 | kompresja 0–9 (wyżej mniej danych, więcej pracy procesora) |
| `view_only` | false | `1` — oglądanie bez sterowania; dla pokazu klientowi |
| `shared` | true | pozwala na kilku klientów naraz |
| `show_dot` | false | kropka w miejscu kursora, gdy ekran zdalny go ukrywa |
| `reconnect`, `reconnect_delay` | false, 5000 | `1` łączy ponownie po zerwaniu, opóźnienie w ms |
| `bell` | on | dźwięk dzwonka |
| `logging` | warn | poziom dziennika w konsoli przeglądarki: `debug`, `info`, `warn`, `error` |
| `password` | puste | hasło VNC; patrz niżej |

## Adresy gotowe do użycia

| Cel | Adres |
|---|---|
| podgląd z dopasowaniem do okna | `vnc.html?autoconnect=1&resize=scale` |
| pokaz klientowi bez możliwości klikania | `vnc.html?autoconnect=1&resize=scale&view_only=1` |
| łącze wolne | `...&quality=3&compression=7` |
| za proxy pod `/ekran/` | `vnc.html?autoconnect=1&resize=scale&path=ekran/websockify` |
| ciągły podgląd odporny na zerwania | `...&reconnect=1&reconnect_delay=2000` |

Hasło podawaj we fragmencie (`#password=...`), nie w zapytaniu: fragment nie jest wysyłany do serwera i nie trafia do jego logów.
`vnc_lite.html` to uproszczony klient bez panelu ustawień; `vnc.html` ma pełny panel i czyta wszystkie parametry z tabeli.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `websockify` · danaco-id-0363 · plik `references/parametry-novnc.md`
