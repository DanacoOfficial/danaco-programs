---
skill: journalctl
danaco-id: danaco-id-1201
program: journalctl
plik: references/sledzenie-na-zywo.md
temat: "Śledzenie dziennika na żywo z filtrem i limitem czasu: -f, -n 0, timeout, kursor, odtwarzanie awarii pod obserwacją"
---

# Śledzenie na żywo

## Kiedy czytać ten plik

Gdy awaria jest powtarzalna lub trwa i chcesz zobaczyć wpisy w chwili, gdy powstają; gdy testujesz naprawę;
gdy czekasz, aż usługa zgłosi określony komunikat.

## 1. Zasady

1. `-f` nie kończy się sam. Zawsze `timeout N` (sekundy); kod `124` oznacza upłynięcie limitu, nie błąd.
2. `-n 0` pomija historię i pokazuje tylko nowe wpisy; bez niego `-f` zaczyna od 10 ostatnich.
3. Filtr zawężający stosuj od razu (`-u`, `-t`, `-p`, `-g`), inaczej zalejesz sobie wynik (godzinowo
   ok. 29 tysięcy wpisów na danaco-nexus).
4. Wynik kieruj do pliku w `$TMPDIR`, a na ekran pokazuj `tail` i policzone liczby; długi strumień nie trafia do rozmowy.
5. Przed raportem zamaskuj (`scripts/maskuj-sekrety.sh`).

## 2. Wzorce

```bash
# nowe ostrzeżenia i błędy jednej usługi przez 60 s
timeout 60 sudo journalctl -q --no-pager -f -n 0 -u usluga.service -p warning -o short-iso

# nowe wpisy z wzorcem (PCRE2) w całym systemie przez 2 minuty
timeout 120 sudo journalctl -q --no-pager -f -n 0 -g 'Out of memory|Failed with result' -o short-iso

# kilka usług naraz (filtry tego samego pola łączą się alternatywą)
timeout 60 sudo journalctl -q --no-pager -f -n 0 -u ssh.service -u cron.service -o short-iso

# zakończ, gdy pojawi się szukany wiersz (pierwszy pasujący, potem koniec)
timeout 300 sudo journalctl -q --no-pager -f -n 0 -u usluga.service -g 'Started|Listening' -o cat | head -n 1
```

W próbie: `timeout 5 journalctl -q -f -n 0 -t znacznik -p warning -o cat` wypisał dokładnie jeden wpis
dodany po 1 sekundzie i zakończył się kodem 124 (przepis 10 w `SKILL.md`).

## 3. Obserwacja awarii pod kontrolą

Do nauki i dowodu odtwarzaj awarię na własnej jednostce, nie na usłudze serwera:

```bash
( sleep 1; bash $SKILL_DIR/scripts/jednostka-probna.sh exit >/dev/null ) &
timeout 8 journalctl -q --no-pager -f -n 0 -g 'danaco-proba' -o short-iso | cut -c1-160
wait
```

Sprawdzone scenariusze (`exit`, `oom`, `timeout`, `restart`, `lancuch`) i wiersze, które zostawiają w
dzienniku, opisuje `references/usluga-i-zaleznosci.md`. Własne jednostki mają nazwy `danaco-proba-*`, opcję
`--collect` (znikają po zakończeniu) i działają jako jednostki użytkownika; stan sprawdź po próbie
(`systemctl --user list-units --all 'danaco-proba-*'`, program `systemctl`).

## 4. Śledzenie a kursor

Dla monitorowania w pętli lepszy od `-f` bywa kursor: wywołanie okresowe czyta tylko nowe wpisy i kończy się
samo, bez procesu w tle:

```bash
journalctl -q --no-pager -u usluga.service --cursor-file=$TMPDIR/usluga.cur -p warning -o short-iso
```

Pierwsze wywołanie zwraca cały dopasowany dziennik (dodaj `--since -5min`), kolejne tylko nowsze wpisy
(`references/okno-czasu-i-kursory.md`).

## 5. Pułapki

| Pułapka | Skutek |
|---|---|
| `-f` bez `timeout` | wywołanie wisi i blokuje sesję |
| `-f` bez `-n 0` | najpierw 10 starych wpisów, łatwo wziąć je za nowe |
| `-f` bez uprawnień | cisza, bo konto widzi tylko własne wpisy |
| `-f` z opcją `--user` | w próbie 11.10.2026 nie pokazał wpisów jednostki użytkownika; śledź bez `--user` z filtrem `-g` lub `-t` |
| duży strumień do rozmowy | zalane okno kontekstu; kieruj do pliku i licz |
| kod 124 traktowany jako błąd | to limit czasu; sprawdzaj, czy wynik zawiera szukany wiersz |

---

© 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
Skill `journalctl` · danaco-id-1201 · plik `references/sledzenie-na-zywo.md`
