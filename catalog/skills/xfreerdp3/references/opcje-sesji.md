---
skill: xfreerdp3
danaco-id: danaco-id-0371
program: xfreerdp3
plik: references/opcje-sesji.md
temat: "Opcje pełnej sesji RDP: ekran, klawiatura, dyski, schowek, dźwięk, RD Gateway, RemoteApp, zabezpieczenia, certyfikaty"
---

# xfreerdp3: opcje sesji

Kiedy czytać ten plik: gdy otwierasz pełną sesję pulpitu (nie samo `+auth-only`) — trzeba dobrać
rozmiar ekranu, polski układ klawiatury, przekazać pliki, uruchomić pojedynczą aplikację zdalną,
przejść przez RD Gateway albo zmienić tryb zabezpieczeń. Opcje sprawdzone w pomocy
`xfreerdp3 --help` wersji 3.32.1; udanej sesji nie dało się sprawdzić na serwerze bez serwera RDP.

## Połączenie i konto

| Opcja | Działanie |
|---|---|
| `/v:host[:port]` | serwer; port domyślny 3389 |
| `/u:użytkownik`, `/d:domena` | konto; także `/u:DOMENA\użytkownik` albo `użytkownik@domena` |
| `/p:hasło` | hasło w argumentach — widoczne w `ps`; zamiast tego `/args-from:stdin|env:…|file:…` albo `/from-stdin:force` |
| `+admin` | sesja konsoli (administracyjna) |
| `/timeout:ms` | limit nawiązania połączenia (domyślnie 15000) |
| `+auto-reconnect`, `/auto-reconnect-max-retries:N` | ponowne łączenie po zerwaniu |
| `/log-level:ERROR` | mniej szumu w dzienniku (`TRACE` do diagnozy) |

## Ekran

| Opcja | Działanie |
|---|---|
| `/size:1280x800`, `/size:80%` | rozmiar pulpitu; na Xvfb nie większy niż ekran Xvfb |
| `/w:`, `/h:` | szerokość, wysokość osobno |
| `+f` | pełny ekran (na Xvfb: cały ekran wirtualny) |
| `+dynamic-resolution` | pulpit podąża za rozmiarem okna |
| `/scale:100|140|180` | skalowanie |
| `/bpp:16|24|32` | głębia koloru |
| `/gfx`, `+rfx` | kodeki grafiki (szybszy obraz na wolnym łączu) |
| `-wallpaper`, `-themes`, `/network:lan` | mniej danych, czytelniejsze zrzuty |

Zrzut sesji robisz z ekranu Xvfb: `import -window root pulpit.png` albo `ffmpeg -f x11grab`.
Daj sesji kilkanaście sekund na zalogowanie i odrysowanie pulpitu, zanim zrobisz zrzut.

## Klawiatura

`/kbd:layout:0x00000415` — polski (programisty), `/list:kbd` wypisuje dostępne układy (`grep -i
polish`). Bez właściwego układu znaki z AltGr (ą, ę, ż) nie docierają. Do wpisywania tekstu w sesji
służy `xdotool` na ekranie Xvfb z sesją.

## Przekazywanie zasobów

| Opcja | Działanie |
|---|---|
| `/drive:nazwa,ścieżka` | katalog serwera jako dysk w sesji Windows („Ten komputer”) |
| `+home-drive` | katalog domowy — na tym serwerze zamknięty, używaj `/drive` z katalogiem projektu |
| `/clipboard`, `-clipboard` | wspólny schowek (domyślnie włączony; `-clipboard` wyłącza, `/clipboard:direction-to:…` ogranicza kierunek) |
| `/sound`, `/microphone` | dźwięk i mikrofon (na serwerze bez urządzeń audio bez znaczenia) |
| `/printer` | drukarki |

## RD Gateway i aplikacja zdalna

- `/gateway:g:rdg.firma.pl,u:jan,d:FIRMA,p:hasło` — połączenie przez RD Gateway (HTTPS 443);
  hasło RD Gateway też lepiej przekazać przez `/args-from`.
- `/app:program:||kalkulator` (alias RemoteApp) albo `/app:program:C:\Windows\notepad.exe` — jedna
  aplikacja zamiast całego pulpitu; serwer musi mieć publikację RemoteApp.

## Zabezpieczenia i certyfikat

| Opcja | Działanie |
|---|---|
| `/sec:nla` | tylko NLA (logowanie przed sesją; wymagane do `+auth-only`) |
| `/sec:tls`, `/sec:rdp` | starsze tryby, gdy serwer nie ma NLA |
| `/cert:tofu` | zaufaj przy pierwszym połączeniu, zapisz odcisk w `~/.config/freerdp`; zmiana odcisku = błąd |
| `/cert:ignore` | bez sprawdzania — wyłącznie do prób |
| `/cert:fingerprint:sha256:…` | przypięty odcisk — najpewniejsze dla stałego serwera klienta |
| `/cert:deny` | odrzuć każdy nieznany certyfikat (skrypty bez pytań) |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `xfreerdp3` · danaco-id-0371 · plik `references/opcje-sesji.md`
