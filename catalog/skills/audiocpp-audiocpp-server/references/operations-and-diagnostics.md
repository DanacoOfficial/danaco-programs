---
skill: audiocpp-audiocpp-server
danaco-id: danaco-id-0486
program: audiocpp-audiocpp_server
plik: references/operations-and-diagnostics.md
temat: "Eksploatacja serwera audio.cpp: kontrola stanu health, lista modeli, interfejs WWW, test startu, zatrzymanie, błędy startu i wybór portu"
---

# Eksploatacja i diagnostyka serwera audio.cpp

## Kiedy czytać ten plik

Czytaj go, gdy sprawdzasz, czy serwer działa i co ma załadowane, gdy wykonujesz test startu na porcie próbnym, gdy zatrzymujesz serwer po pracy albo gdy start
kończy się błędem. Opcje uruchomienia i konfigurację opisuje `references/server-configuration.md`.

## Kontrola stanu

Serwer wystawia punkty kontrolne na adresie lokalnym:

| Adres | Odpowiedź |
|---|---|
| `/health` | JSON ze stanem: `{"status":"ok","backend":"cpu","models":0,"ui":true,"ui_management":false}` |
| `/v1/models` | lista załadowanych modeli: `{"object":"list","data":[]}` |
| `/` | interfejs WWW, kod HTTP 200 przy włączonej opcji `--ui` |

```bash
curl -s http://127.0.0.1:28090/health
curl -s http://127.0.0.1:28090/v1/models
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:28090/
```

Liczba `models` w odpowiedzi `/health` to liczba modeli załadowanych w danej chwili. Przy `lazy_load: true` pozostaje 0, dopóki nie przyjdzie pierwsze żądanie.

## Test startu na porcie próbnym

Skrypt `scripts/serwer-probny.sh [PORT]` uruchamia serwer z interfejsem na `127.0.0.1`, czeka na odpowiedź `/health` (do 20 prób co sekundę), wypisuje wiersze
`health=...` i `interfejs=...`, po czym zatrzymuje serwer. Kod wyjścia 1 oznacza brak odpowiedzi; przyczynę znajdziesz w dzienniku
`$TMPDIR/serwer-audiocpp-PORT.log`.

## Zatrzymanie serwera

Zatrzymuj tylko serwer, który sam uruchomiłeś. Uruchomiony w tle w bieżącej powłoce zatrzymasz poleceniem `kill %1` albo `kill PID`. Cudzych procesów nie zatrzymuj
bez polecenia właściciela: sprawdź najpierw właściciela i polecenie procesu (`ps -o pid,user,cmd -p PID`).

## Wybór portu

```bash
ss -ltn | grep ':28090 ' || echo "port wolny"
```

Jeśli port jest zajęty, wybierz inny powyżej 20000. Kolizja portu powoduje błąd startu, a nie przejęcie istniejącego serwera.

## Błędy startu

| Komunikat lub objaw | Przyczyna | Naprawa |
|---|---|---|
| `missing required --config` | brak konfiguracji i trybu interfejsu | `--ui` albo `--config server.json` |
| `model directory contains 5 GGUF files` | pakiet z wieloma plikami wag (MiniMax Music 3) | generuj przez `audiocpp-audiocpp_cli` |
| błąd inicjalizacji GPU | domyślny backend | `--backend cpu` |
| port zajęty | inny proces na porcie | wybierz inny port |
| odpowiedź 503 na żądanie | model zajęty dłużej niż `--busy-timeout-ms` | zwiększ limit albo ogranicz równoległość |
| brak odpowiedzi z innego komputera | serwer na 127.0.0.1 | tunel SSH po stronie użytkownika |

## Bezpieczeństwo eksploatacji

1. Serwer nie ma uwierzytelniania, więc zostaje na adresie lokalnym.
2. Interfejs przyjmuje pliki od użytkownika; nie wystawiaj go niezaufanym osobom.
3. Dziennik serwera może zawierać treść żądań; zapisuj go w `$TMPDIR` i usuń po pracy.
4. Serwer próbny zatrzymaj zaraz po teście.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `audiocpp-audiocpp-server` · danaco-id-0486 · plik `references/operations-and-diagnostics.md`
