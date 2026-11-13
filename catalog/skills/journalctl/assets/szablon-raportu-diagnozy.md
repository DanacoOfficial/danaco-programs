---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: assets/szablon-raportu-diagnozy.md
temat: "Szablon raportu z diagnozy z dziennika systemd: objaw, dowód, przyczyna, naprawa, potwierdzenie"
---

# Raport z diagnozy: NAZWA USŁUGI LUB ZDARZENIA

| Pole | Wartość |
|---|---|
| Serwer | danaco-nexus albo danaco-kvm-gra2 |
| Okno (UTC) | RRRR-MM-DD GG:MM do RRRR-MM-DD GG:MM, rozruch bieżący albo -1 |
| Uprawnienia | `sudo journalctl` (pełny dziennik) albo konto w grupie `adm` |
| Sprawdzający | konto i data |

## Objaw

Co zauważono, kiedy i skąd wiadomo (1 do 3 zdań).

## Dowód

| Czas (UTC) | Źródło | Wiersz (po masce sekretów) |
|---|---|---|
| GG:MM:SS | jednostka lub program | cytat, do 220 znaków |
| GG:MM:SS | jednostka lub program | cytat |

Liczby: ile wpisów, z jakich źródeł, w jakim oknie (wynik `statystyka-bledow.sh`).
Drugie źródło: jądro, `systemctl show`, `sar`, plik logu aplikacji, `dmesg`.

## Przyczyna

„X zrobiło Y o godzinie Z, bo W." albo „Hipoteza: ..., brakuje: ...".
Skutki (nie przyczyny): lista jednostek i wpisów, które wynikają z przyczyny.
Szum: co policzono i odłożono (źródło, liczba, powód).

## Naprawa

1. Co zmienić, gdzie, kto to robi (zmiany usług wykonuje właściciel).
2. Skutki uboczne i ryzyko.

## Potwierdzenie

Zapytanie przed i po naprawie, okno, wynik (liczba wpisów sprawcy po naprawie, minimum 3 cykle pracy usługi).

## Polecenia do powtórzenia

```bash
sudo journalctl -q --no-pager --since "RRRR-MM-DD GG:MM" --until "RRRR-MM-DD GG:MM" -o json | bash $SKILL_DIR/scripts/statystyka-bledow.sh - 8
```

## Granice dowodu

Czego dziennik nie pokazuje (metryki, pliki logów aplikacji), co mogła usunąć rotacja.

## Poza zakresem (nie wdrożono)

Obserwacje, które zauważono, a które wymagają osobnej decyzji właściciela.

## Następny krok

Jedno zdanie.

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `assets/szablon-raportu-diagnozy.md`
