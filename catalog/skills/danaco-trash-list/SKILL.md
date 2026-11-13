---
name: danaco-trash-list
description: "danaco-trash-list: skrypt naprawczy kosza serwera danaco-nexus. Zakłada katalog /danaco-nexus/danaco-trash i przywraca mu właściciela root:danaco-official oraz tryb 3770 (setgid utrzymuje grupę wpisów, sticky chroni cudze wpisy), z którego korzysta nakładka rm przenosząca usuwane pliki do kosza. Uruchamia go co 15 minut danaco-trash-permissions.timer; ręcznie tylko jako root. Skrypt paczki sprawdza stan kosza bez roota. Sięgaj po ten skill przy zleceniach: rm zgłasza brak prawa zapisu do kosza, Permission denied przy usuwaniu, sprawdź konfigurację kosza, prawa kosza po zmianie właściciela katalogów, czy kosz jest zapisywalny dla konta `danaco-official`, kiedy kosz się opróżnia."
license: "© 2025–2026 Danaco Holding Group Sp. z o.o., wszelkie prawa zastrzeżone."
compatibility: "danaco-nexus: /usr/local/sbin/danaco-trash-permissions (naprawa przez sudo), odczyt stanu bez roota; pozostałe serwery: nie dotyczy"
metadata:
  danaco-id: danaco-id-1224
  program: danaco-trash-list
  dziedzina: diagnostyka
  plik: SKILL.md
  wersja-programu: "skrypt serwera 2026-10"
---

# danaco-trash-list — prawa kosza serwera

Na danaco-nexus `rm` jest nakładką (`/danaco-nexus/danaco-programs/bin/rm`), która nie kasuje plików,
tylko przenosi je do kosza `/danaco-nexus/danaco-trash`, odwzorowując pełną ścieżkę źródłową. Kosz
działa tylko wtedy, gdy ma właściwe prawa. `danaco-trash-list` (`/usr/local/sbin/danaco-trash-permissions`) to krótki,
idempotentny skrypt, który je przywraca:

```text
install -d -m 3770 -o root -g danaco-official /danaco-nexus/danaco-trash
chown root:danaco-official /danaco-nexus/danaco-trash
chmod 3770 /danaco-nexus/danaco-trash
```

| Element | Wartość | Po co |
|---|---|---|
| właściciel | `root:danaco-official` | konto `danaco-official` (grupa `danaco-official`) wrzuca wpisy |
| tryb | `3770` = setgid + sticky + `rwxrwx---` | setgid: wpisy dziedziczą grupę; sticky: nie da się usunąć cudzego wpisu |
| ACL | `u:danaco-diagnostic-service:rwx` i domyślne ACL dla tego konta | usługa panelu diagnostyki też może wrzucać i odczytywać wpisy |
| uruchamianie | `danaco-trash-permissions.timer`: 2 min po starcie, potem co 15 min | prawa wracają same po przypadkowej zmianie |
| opróżnianie | `danaco-trash-cleanup.timer` o 21:45 UTC: wpisy starsze niż 24 h | przed nocną kopią OVH o 22:00 |

Skrypt nie ma opcji: każde wywołanie (także `--help`) wykonuje naprawę. Bez roota kończy się
`Operation not permitted` i niczego nie zmienia.

## 1. Kiedy inny program

| Pytanie | Program |
|---|---|
| usunięcie pliku | `rm` (nakładka, przenosi do kosza) |
| rozmiar kosza, liczba wpisów, następne czyszczenie | `danaco-diagnostic` (klucz `kosz`) |
| kosz nad katalogiem projektów (FUSE) | `danaco-trash-fuse` |
| natychmiastowe opróżnienie | tylko na polecenie właściciela: `sudo /usr/bin/rm -rf /danaco-nexus/danaco-trash/<wpis>` |

## 2. Szybki start

```bash
bash $SKILL_DIR/scripts/sprawdz-kosz.sh
sudo danaco-trash-list && stat -c '%U:%G %a' /danaco-nexus/danaco-trash
```

Pierwsze: kontrola bez roota (właściciel, tryb, ACL usługi panelu diagnostyki, timer). Drugie: naprawa, gdy kontrola
zgłosi błąd.

## 3. Przepisy

### Przepis 1: prawa kosza

```bash przepis
stat -c '%U:%G %a' /danaco-nexus/danaco-trash
# oczekiwane: root:danaco-official 3770
```

### Przepis 2: kontrola kosza bez roota

```bash przepis
bash $SKILL_DIR/scripts/sprawdz-kosz.sh
# oczekiwane: właściciel root:danaco-official: tak
# oczekiwane: kosz poprawny
```

### Przepis 3: składnia skryptu i brak skutków bez roota

```bash przepis
bash -n /usr/local/sbin/danaco-trash-permissions && echo "składnia poprawna"
danaco-trash-list 2>&1 || echo "kod=$?"
# oczekiwane: składnia poprawna
# oczekiwane: Operation not permitted
```

### Przepis 4: naprawa z roota

```bash przepis-bez-uruchomienia
# powód: wymaga roota (sudo) i zmienia właściciela oraz prawa katalogu
sudo danaco-trash-list && stat -c '%U:%G %a' /danaco-nexus/danaco-trash
```

## 4. Pułapki

1. `danaco-trash-list --help` nie wyświetla pomocy, tylko uruchamia naprawę.
2. Skrypt nie opróżnia kosza i nie zmienia ACL — ACL kont innych niż `danaco-diagnostic-service` ustawia się osobno.
3. Pliki z dysku systemowego `/` trafiają do kosza kopią (nakładka pilnuje zapasu miejsca), pliki
   z `/danaco-nexus` — przemianowaniem; dlatego duże usunięcia z `/` trwają dłużej.
4. `sudo rm` i `/usr/bin/rm` omijają kosz i kasują od razu — tylko na wyraźne polecenie właściciela.
5. Kosz rośnie do opróżnienia o 21:45 UTC; przy braku miejsca sprawdź `kosz.rozmiar_b` w
   `danaco-diagnostic`, nie kasuj wpisów samodzielnie.

## 5. Scenariusze

| Zlecenie | Co zrobić |
|---|---|
| „rm: brak prawa zapisu do kosza” | `sprawdz-kosz.sh`; przy błędzie `sudo danaco-trash-list`; timer i tak naprawi w ciągu 15 min |
| „Ile zajmuje kosz?” | `danaco-diagnostic` (`kosz`), ewentualnie `sudo du -sh /danaco-nexus/danaco-trash` |
| „Przywróć usunięty plik” | wpis w koszu ma pełną ścieżkę źródłową; przenieś go z powrotem `mv` |

## 6. Pliki paczki

| Plik | Kiedy po niego sięgnąć |
|---|---|
| [scripts/sprawdz-kosz.sh](scripts/sprawdz-kosz.sh) | gdy chcesz bez roota sprawdzić właściciela, tryb, ACL usługi panelu diagnostyki i timer kosza |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `danaco-trash-list` · danaco-id-1224 · plik `SKILL.md`
