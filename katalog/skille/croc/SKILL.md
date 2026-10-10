---
name: croc
description: "croc 11.5 przesyła pliki i katalogi między komputerami po kodzie słownym, z szyfrowaniem end-to-end (PAKE), wznawianiem i własnym przekaźnikiem (croc relay z hasłem): przekazanie dużego pliku klientowi albo odebranie pliku z jego komputera, gdy druga strona nie ma konta SSH ani wspólnej sieci. Kod podaje się wyłącznie zmienną CROC_SECRET, nadawca z --no-local nie otwiera portów na wszystkich interfejsach. Używaj zawsze, gdy pada „wyślij plik klientowi”, „odbierz plik od użytkownika”, „croc”, „przekaż duży plik bez chmury”. Kopie między serwerami Danaco to rsync, udostępnienie przez chmurę rclone, przesył przez SSH scp."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: uruchamianie po nazwie; pozostałe serwery: serwer MCP danaco-programy, narzędzie uruchom"
metadata:
  danaco-id: danaco-id-0260
  program: croc
  dziedzina: devops
  plik: SKILL.md
  wersja-programu: "11.5.4"
---

# croc

Nadawca i odbiorca łączą się przez przekaźnik i uzgadniają klucz z wspólnego kodu słownego;
przekaźnik widzi tylko zaszyfrowany strumień. Domyślnym przekaźnikiem jest publiczny
`croc.schollz.com:9009` — dla danych klientów stawiaj własny (`croc relay`) z hasłem.

## Na tym serwerze

| Element | Wartość (sprawdzone 10.10.2026) |
|---|---|
| polecenie | `croc` → wersja 11.5.4 |
| przekaźnik | `croc relay --host 127.0.0.1 --port BAZA` zajmuje 5 portów: `BAZA`…`BAZA+4`; hasło przez `CROC_PASS` (domyślnie `pass123`) |
| kod | tylko `CROC_SECRET`; `--code` i kod jako argument są odrzucane (widać je w `ps`) |
| wydajność | lokalnie 20 MB w ułamku sekundy (1,4 GB/s), 200 MB w 1,5 s |

Kiedy co innego: serwery z SSH — `rsync`, `scp`; chmura klienta — `rclone`; FTP — `lftp`;
stała sieć — `tailscale`.

## Przepisy

### Przekazanie przez własny przekaźnik i odmowa przy złym haśle

```bash przepis
# limit: 120
head -c 20M /dev/urandom > raport.bin
bash "$SKILL_DIR/scripts/proba-przekazania.sh" raport.bin
# oczekiwane: odebrano, sha256 zgodne
# oczekiwane: złe hasło przekaźnika: kod=1
# oczekiwane: bad password
```

Skrypt losuje kod i hasło przekaźnika do plików 0600, uruchamia przekaźnik na wolnej puli
pięciu portów `127.0.0.1`, nadawcę z `--no-local`, odbiorcę z `--yes --overwrite --out`, porównuje
sumy i sprawdza, że obca osoba ze złym hasłem nie skorzysta z przekaźnika.

### Kod podany w wierszu poleceń

```bash przepis
echo dane > plik.txt
timeout 10 croc --relay 127.0.0.1:1 send --code ala-ma-kota-12 plik.txt < /dev/null > wynik.txt 2>&1; echo "kod=$?"
grep -o 'you need to set the environmental variable CROC_SECRET'  wynik.txt
# oczekiwane: kod=0
# oczekiwane: you need to set the environmental variable CROC_SECRET
```

croc 11 odmawia wysłania z kodem w wierszu poleceń, ale kończy się kodem 0 — w skrypcie
sprawdzaj wynik transferu (sumy po stronie odbiorcy), nie sam kod wyjścia.

### Wersja i opcje

```bash przepis
croc --version
croc send --help | grep -o -E -- '--no-local|--zip|--throttleUpload' | sort -u
# oczekiwane: croc version 11.5.4
# oczekiwane: --no-local
# oczekiwane: --zip
```

## Wzorzec przekazania klientowi

```bash
umask 077
python3 -c "import secrets; print('-'.join(secrets.token_hex(3) for _ in range(3)))" > kod
python3 -c "import secrets; print(secrets.token_hex(8))" > haslo-przekaznika
CROC_PASS="$(< haslo-przekaznika)" croc relay --port 9109 > relay.log 2>&1 < /dev/null & echo $! > relay.pid
CROC_PASS="$(< haslo-przekaznika)" CROC_SECRET="$(< kod)" croc --relay HOST:9109 send --no-local paczka.zip
# odbiorca u siebie:
CROC_PASS=… CROC_SECRET=… croc --relay HOST:9109 --yes --out odbior
```

1. Przekaźnik publiczny tylko na porty z puli zadania, za zgodą właściciela; zapora musi
   przepuścić wszystkie pięć portów.
2. Kod przekaż innym kanałem niż informację o pliku; po odbiorze zatrzymaj przekaźnik
   (`kill $(cat relay.pid)`).
3. Dołącz sumy (`sha256sum > SHA256SUMS`) — odbiorca sprawdza je u siebie.
4. Dane wrażliwe zaszyfruj dodatkowo plikowo (`age`, `gpg`) — croc chroni transmisję, nie plik
   po odebraniu.
5. Wolne łącze: `--throttleUpload 5M`; przerwany transfer wznawia się po ponownym uruchomieniu
   (bez `--overwrite` odbiorca pyta o wznowienie). Wiele małych plików: `--zip`.

## Pułapki

| Objaw | Przyczyna | Naprawa |
|---|---|---|
| dane klienta idą przez obcy serwer | domyślny przekaźnik `croc.schollz.com` | własny `croc relay` i `--relay HOST:PORT` |
| ktoś korzysta z twojego przekaźnika | domyślne hasło `pass123` | `CROC_PASS` z losowego pliku 0600 |
| nadawca otwiera porty `9009–9013` na wszystkich interfejsach | lokalny przekaźnik nadawcy | `--no-local` |
| „you need to set … CROC_SECRET”, kod 0 | kod w wierszu poleceń | `CROC_SECRET` |
| odbiór pyta o nadpisanie albo czeka | istniejący plik, brak terminala | `--yes --overwrite --out KATALOG`, `< /dev/null` |
| `could not connect …: bad password` | inne hasło przekaźnika | to samo `CROC_PASS` po obu stronach |
| `--classic` czeka na potwierdzenie | tryb klasyczny jest interaktywny | nie używaj w skryptach |

## Pliki paczki

- `scripts/proba-przekazania.sh` — pełne przekazanie przez lokalny przekaźnik z kontrolą sum
  i próbą złego hasła; użyj, by sprawdzić croc albo ustawienia przed przekazaniem klientowi.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `croc` · danaco-id-0260 · plik `SKILL.md`
